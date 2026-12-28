import * as Clipboard from 'expo-clipboard';
import { useFonts } from 'expo-font';
import { Asset, requestPermissionsAsync } from 'expo-media-library';
import * as Sharing from 'expo-sharing';
import { StatusBar } from 'expo-status-bar';
import { ComponentRef, useCallback, useEffect, useRef, useState } from 'react';
import { BackHandler, Linking, PixelRatio, View } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { captureRef } from 'react-native-view-shot';
import { Affiche, Format, HAUTEURS } from './src/Affiche';
import { estLocale, nouvelle, suite } from './src/annonce';
import { adresse, Campagne, confirmer, creer, estExemple, lireServeur, repondre, reprendre, SansReseau } from './src/api';
import { Brief, Commerce, conserver, DEPART, EnAttente, enlever, Fiche, garderAttente, garderCommerce, garderReglages, jeter, lireCarnet, ranger, Reglages, toutEffacer } from './src/carnet';
import { Attente, ChoixStyle, Ecrire, Gardee, Partage, Photo, Prete, Probleme, Questions, Verifier } from './src/ecrans';
import { Accueil, Bienvenue, Detail, Idees, Langue, Menu, MesAffiches, MonCommerce, MonProfil, Onglet, Serveur } from './src/maison';
import { C, IDEES, LANGUES } from './src/theme';
import Voix from './src/Voix';

type Vue =
  | { nom: Onglet | 'bienvenue' | 'langue' | 'monCommerce' | 'serveur' | 'ecrire' | 'campagne' | 'photo' | 'style' | 'prete' | 'detail' | 'restyle' | 'partage' | 'gardee' }
  | { nom: 'voix'; aide?: string }
  | { nom: 'attente'; phrases: string[] }
  | { nom: 'probleme'; message: string; reessayer?: () => void };
const ONGLETS = ['accueil', 'affiches', 'idees', 'commerce'];
const AIDE = 'Dites le produit, le prix, le lieu et le jour.';

export default function App() {
  const [polices] = useFonts({ 'Archivo-Moyen': require('./assets/Archivo-Moyen.ttf'), 'Archivo-Fort': require('./assets/Archivo-Fort.ttf'), 'Archivo-Serre': require('./assets/Archivo-Serre.ttf') });
  const [pile, setPile] = useState<Vue[]>([]);
  const [commerce, setCommerce] = useState<Commerce | null>(null);
  const [reglages, setReglages] = useState<Reglages>(DEPART);
  const [fiches, setFiches] = useState<Fiche[]>([]);
  const [attente, setAttente] = useState<EnAttente | null>(null);
  const [c, setC] = useState<Campagne | null>(null);   // l'annonce en cours
  const [f, setF] = useState<Fiche | null>(null);      // son affiche
  const [voix, setVoix] = useState<string>();
  const [format, setFormat] = useState<Format>('statut');
  const [cliche, setCliche] = useState<{ f: Fiche; format: Format } | null>(null);
  const demande = useRef(0), posees = useRef(new Set<string>()), toile = useRef<ComponentRef<typeof View>>(null), image = useRef<() => void>(() => {});
  const vue = pile[pile.length - 1];

  const aller = (v: Vue) => setPile((p) => [...p, v]);
  const remplacer = (v: Vue) => setPile((p) => [...p.slice(0, -1), v]);
  const retour = useCallback(() => setPile((p) => (p.length > 1 ? p.slice(0, -1) : p)), []);
  const maison = useCallback((o: Onglet = 'accueil') => { demande.current++; setPile([{ nom: o }]); }, []);

  useEffect(() => {
    Promise.all([lireCarnet(), lireServeur()]).then(([x]) => {
      setCommerce(x.commerce); setReglages(x.reglages); setFiches(x.fiches); setAttente(x.attente);
      setPile([{ nom: x.commerce ? 'accueil' : 'bienvenue' }]);
    });
  }, []);
  useEffect(() => {
    const e = BackHandler.addEventListener('hardwareBackPress', () => {
      if (!vue || vue.nom === 'bienvenue' || vue.nom === 'accueil') return false;
      if (vue.nom === 'prete' || vue.nom === 'attente' || vue.nom === 'probleme' || ONGLETS.includes(vue.nom)) maison(); else retour();
      return true;
    });
    return () => e.remove();
  }, [vue, retour, maison]);

  /* --- parler à l'IA --- */
  async function lancer(phrases: string[], action: () => Promise<Campagne>, apres: (r: Campagne) => void, panne?: () => void) {
    const moi = ++demande.current;
    const poser = (v: Vue) => setPile((p) => [...p.filter((x) => x.nom !== 'attente' && x.nom !== 'probleme'), v]);
    poser({ nom: 'attente', phrases });
    try {
      const r = await action();
      if (moi !== demande.current) return;
      setPile((p) => p.filter((x) => x.nom !== 'attente'));
      if (r.etat === 'BLOQUEE') return poser({ nom: 'probleme', message: 'L’annonce contenait une erreur, Kpata AI ne l’a pas gardée. ' + r.problemes.join(' ') });
      apres(r);
    } catch (e: any) {
      if (moi !== demande.current) return;
      if (panne && e instanceof SansReseau) { setPile((p) => p.filter((x) => x.nom !== 'attente')); return panne(); }
      poser({ nom: 'probleme', message: e.message, reessayer: () => lancer(phrases, action, apres, panne) });
    }
  }
  const montrer = (r: Campagne) => { setC(r); setPile((p) => [...p.filter((x) => !['campagne', 'voix', 'ecrire', 'gardee'].includes(x.nom)), { nom: 'campagne' }]); };

  /** Le nom, le lieu et le numéro du commerce répondent aux questions déjà connues. Ce que la voix a dit passe d'abord. */
  async function completer(r: Campagne): Promise<Campagne> {
    if (!commerce || estExemple(r)) return r;
    const demandes = r.questions.flatMap((q) => q.champs), x: Brief = {};
    if (commerce.tel && demandes.includes('phone')) x.phone = commerce.tel;
    if (commerce.lieu && demandes.includes('location')) x.location = commerce.lieu;
    if (commerce.nom && !r.brief.business_name) x.business_name = commerce.nom;
    return Object.keys(x).length ? repondre(r, x, posees.current) : r;
  }
  function brouillon(photo?: string, id = 'f' + Date.now()) {
    setF({ id, brief: {}, texte: '', langue: reglages.langue, style: reglages.style, photo, le: new Date().toISOString() });
  }
  function demarrer(e: { audio?: string; texte?: string }, langue = reglages.langue) {
    brouillon(); setVoix(e.audio); posees.current = new Set();
    lancer(!adresse() ? ['Je prépare un exemple'] : [e.audio ? 'J’écoute votre annonce' : 'Je lis votre annonce', ...(langue === 'francais' ? [] : ['Je traduis en français']), 'Je cherche le prix, le lieu et le jour', 'J’ai presque fini'],
      async () => completer(await creer(langue, e)),
      (r) => { if (e.audio && attente) { jeter(attente.audio); setAttente(null); garderAttente(null); } montrer(r); },
      e.audio ? async () => {
        // Pas de réseau : la voix est gardée sur le téléphone.
        const audio: string = attente && attente.audio === e.audio ? attente.audio : await conserver(e.audio!, 'voix', 'm4a').catch(() => e.audio!);
        if (attente && attente.audio !== audio) jeter(attente.audio);
        const a = { audio, langue }; setAttente(a); garderAttente(a); setPile([{ nom: 'accueil' }, { nom: 'gardee' }]);
      } : undefined);
  }
  /** Sans IA : les mêmes questions, et le commerçant répond lui-même. */
  function alaMain(depart: Brief = {}) { brouillon(); setVoix(undefined); posees.current = new Set(); montrer(nouvelle(commerce, reglages.langue, depart)); }
  const corriger = (v: Brief) => { if (c && estLocale(c)) repondre(c, v, posees.current).then(setC); else lancer(['Je vérifie'], () => repondre(c!, v, posees.current), montrer); };

  function creerAffiche() {
    lancer(['Je prépare votre affiche', 'Je relis le prix et le numéro'], () => confirmer(c!), (r) => {
      setC(r);
      if (r.etat !== 'LIVREE') return montrer(r);
      const fiche: Fiche = { ...f!, brief: r.brief, texte: r.texte ?? '', langue: r.langue, exemple: estExemple(r) || undefined };
      setF(fiche);
      if (!fiche.exemple) setFiches((x) => ranger(x, fiche));
      setPile([{ nom: 'accueil' }, { nom: 'prete' }]);
    });
  }
  /** Rouvre une affiche gardée, sur le serveur si possible, sinon à la main. */
  function rouvrir(x: Fiche, relance: boolean) {
    const brief = relance ? { ...x.brief, start_date: null, end_date: null } : x.brief;
    const main = () => { posees.current = new Set(relance ? [] : Object.keys(brief)); return suite({ id: 'main-' + Date.now(), etat: 'A_COMPLETER', langue: x.langue, brief, lecture: {}, questions: [], texte: null, formats: [], problemes: [] }, posees.current); };
    setVoix(undefined);
    setF({ ...x, id: relance ? 'f' + Date.now() : x.id, le: relance ? new Date().toISOString() : x.le });
    if (!adresse()) return montrer(main());
    lancer(['Je rouvre votre annonce'], () => reprendre(x.langue, brief), montrer, () => montrer(main()));
  }

  /* --- l'image de l'affiche --- */
  async function photographier(x: Fiche, fmt: Format) {
    const chargee = new Promise<void>((ok) => { image.current = ok; setTimeout(ok, 2500); });
    setCliche({ f: x, format: fmt });
    try {
      await chargee;
      await new Promise((ok) => setTimeout(ok, 450)); // le temps que le fond soit dessiné
      return await captureRef(toile, { format: 'png', width: 1080, height: HAUTEURS[fmt] * 3, fileName: 'Kpata_AI_' });
    } finally { setCliche(null); }
  }
  async function envoyer() {
    try { await Sharing.shareAsync(await photographier(f!, format), { mimeType: 'image/png', dialogTitle: 'Partager mon affiche' }); }
    catch { aller({ nom: 'probleme', message: 'L’affiche n’a pas pu être partagée. Réessayez.', reessayer: retour }); }
  }
  async function enregistrer() {
    try {
      if (!(await requestPermissionsAsync(true)).granted) return 'Autorisez l’accès aux photos';
      await Asset.create(await photographier(f!, 'portrait'));
      return 'Enregistrée dans vos photos';
    } catch { return 'Ça n’a pas marché. Réessayer'; }
  }
  const choisirPhoto = async (uri?: string) => { const photo = uri ? await conserver(uri, 'photos', 'jpg').catch(() => uri) : undefined; setF((x) => x && { ...x, photo }); };
  const changer = (r: Partial<Reglages>) => { const n = { ...reglages, ...r }; setReglages(n); garderReglages(n); };
  async function garder(x: Commerce) {
    const n = { ...x, logo: x.logo && x.logo !== commerce?.logo ? await conserver(x.logo, 'photos', 'jpg').catch(() => x.logo) : x.logo };
    if (commerce?.logo && commerce.logo !== n.logo) jeter(commerce.logo);
    setCommerce(n); garderCommerce(n); maison(commerce ? 'commerce' : 'accueil');
  }

  if (!polices || !vue) return <View style={{ flex: 1, backgroundColor: C.nuit }} />;
  const sombre = ['bienvenue', 'voix', 'attente', 'prete', 'detail'].includes(vue.nom), onglet = ONGLETS.includes(vue.nom);
  const parler = () => aller({ nom: 'voix' }), ecrire = () => (adresse() ? aller({ nom: 'ecrire' }) : alaMain());
  const brief = c?.brief ?? {}, essai: Fiche | null = f && c ? { ...f, brief, exemple: estExemple(c) || undefined } : f;
  return (
    <SafeAreaProvider>
      <StatusBar style={sombre ? 'light' : 'dark'} />
      {cliche ? <View style={{ position: 'absolute', left: -6000, top: 0 }}><View ref={toile} collapsable={false}><Affiche brief={cliche.f.brief} style={cliche.f.style} photo={cliche.f.photo} exemple={cliche.f.exemple} format={cliche.format} largeur={1080 / PixelRatio.get()} pret={() => image.current()} /></View></View> : null}
      <View style={{ flex: 1, backgroundColor: C.creme }}>
        {vue.nom === 'bienvenue' && <Bienvenue suite={() => aller({ nom: 'langue' })} />}
        {vue.nom === 'langue' && <Langue langue={reglages.langue} choisir={(langue) => changer({ langue })} retour={retour} suite={() => aller({ nom: 'monCommerce' })} />}
        {vue.nom === 'monCommerce' && <MonCommerce depart={commerce} premier={!commerce} retour={retour} garder={garder} />}
        {vue.nom === 'accueil' && <Accueil commerce={commerce} fiches={fiches} attente={attente} parler={parler} ecrire={ecrire} voir={(x) => { setC(null); setF(x); aller({ nom: 'detail' }); }} tout={() => maison('affiches')} idees={() => maison('idees')} profil={() => maison('commerce')} renvoyer={() => attente && demarrer({ audio: attente.audio }, attente.langue)} />}
        {vue.nom === 'affiches' && <MesAffiches fiches={fiches} voir={(x) => { setC(null); setF(x); aller({ nom: 'detail' }); }} parler={adresse() ? parler : ecrire} />}
        {vue.nom === 'idees' && <Idees choisir={(i: (typeof IDEES)[number]) => (adresse() ? aller({ nom: 'voix', aide: i.dire }) : alaMain({ intent: i.intent }))} />}
        {vue.nom === 'commerce' && <MonProfil commerce={commerce} reglages={reglages} changer={changer} modifier={() => aller({ nom: 'monCommerce' })} serveur={() => aller({ nom: 'serveur' })} effacer={async () => { await toutEffacer(fiches, commerce, attente); setFiches([]); setCommerce(null); setAttente(null); setReglages(DEPART); setPile([{ nom: 'bienvenue' }]); }} />}
        {vue.nom === 'serveur' && <Serveur fini={() => maison('commerce')} retour={retour} />}
        {vue.nom === 'voix' && <Voix langue={LANGUES.find(([k]) => k === reglages.langue)![1]} aide={vue.aide ?? AIDE} retour={retour} envoyer={(audio) => demarrer({ audio })} probleme={(m) => remplacer({ nom: 'probleme', message: m, reessayer: () => remplacer({ nom: 'voix' }) })} />}
        {vue.nom === 'ecrire' && <Ecrire retour={retour} envoyer={(texte) => demarrer({ texte })} main={() => alaMain()} />}
        {vue.nom === 'attente' && <Attente phrases={vue.phrases} />}
        {vue.nom === 'campagne' && c?.etat === 'A_COMPLETER' && <Questions key={JSON.stringify([c.brief, c.questions])} c={c} parle={reglages.parle} quitter={() => maison()} repondre={corriger} />}
        {vue.nom === 'campagne' && c && c.etat !== 'A_COMPLETER' && <Verifier c={c} photo={f?.photo} voix={voix} quitter={() => maison()} corriger={corriger} suite={() => aller({ nom: 'photo' })} main={() => alaMain()} />}
        {vue.nom === 'photo' && essai && <Photo photo={essai.photo} exemple={essai.exemple} choisir={choisirPhoto} retour={retour} suite={() => aller({ nom: 'style' })} />}
        {vue.nom === 'style' && essai && <ChoixStyle f={essai} choisir={(style) => setF({ ...f!, style })} retour={retour} suite={creerAffiche} />}
        {vue.nom === 'prete' && f && <Prete f={f} fermer={() => maison()} modifier={() => aller({ nom: 'campagne' })} partager={() => { setFormat('statut'); aller({ nom: 'partage' }); }} enregistrer={enregistrer} />}
        {vue.nom === 'partage' && f && <Partage f={f} format={format} choisir={setFormat} fermer={retour} envoyer={envoyer} copier={() => { Clipboard.setStringAsync(f.texte); }} client={() => { Linking.openURL('https://wa.me/?text=' + encodeURIComponent(f.texte)).catch(() => {}); }} />}
        {vue.nom === 'detail' && f && <Detail f={f} retour={retour} partager={() => { setFormat('statut'); aller({ nom: 'partage' }); }} relancer={() => rouvrir(f, true)} modifier={() => rouvrir(f, false)} style={() => aller({ nom: 'restyle' })} supprimer={() => { setFiches((x) => enlever(x, f.id)); maison('affiches'); }} />}
        {vue.nom === 'restyle' && f && <ChoixStyle f={f} mot="Garder ce style" choisir={(style) => setF({ ...f, style })} retour={() => { setF(fiches.find((x) => x.id === f.id) ?? f); retour(); }} suite={() => { setFiches((x) => ranger(x, f)); retour(); }} />}
        {vue.nom === 'gardee' && attente && <Gardee voix={attente.audio} reessayer={() => demarrer({ audio: attente.audio }, attente.langue)} accueil={() => maison()} />}
        {vue.nom === 'probleme' && <Probleme message={vue.message} reessayer={vue.reessayer} accueil={() => maison()} />}
      </View>
      {onglet ? <Menu actif={vue.nom as Onglet} aller={maison} parler={parler} /> : null}
    </SafeAreaProvider>
  );
}
