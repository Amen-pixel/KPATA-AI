import * as Clipboard from 'expo-clipboard';
import * as Haptics from 'expo-haptics';
import * as ImagePicker from 'expo-image-picker';
import * as Sharing from 'expo-sharing';
import { useEffect, useState } from 'react';
import { ActivityIndicator, FlatList, Image, KeyboardAvoidingView, Modal, Pressable, StyleSheet, TextInput, useWindowDimensions, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { adresse, adresseAffiche, Campagne, changerServeur, estExemple } from './api';
import { Bouton, ChoixIntention, Frise, Icone, Lien, Marque, Page, Rond, Saisie, Texte, Titre, Vol } from './composants';
import { Souvenir, telecharger } from './souvenirs';
import { C, F, FORMATS, INTENTIONS, NOMS, PROPORTIONS } from './theme';

const vibrer = () => { Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium).catch(() => {}); };

/* 1. Accueil */
const LANGUES = [['yoruba', 'Yorùbá'], ['hausa', 'Hausa'], ['francais', 'Français']];
export function Accueil(p: { langue: string; choisir: (l: string) => void; parler: () => void; ecrire: () => void; historique?: () => void; reglage: () => void }) {
  const { width, height } = useWindowDimensions();
  const b = useSafeAreaInsets(), rayon = height < 700 ? 108 : 138;
  return (
    <View style={{ flex: 1, backgroundColor: C.or }}>
      <Page fond={C.or} sansBas tete={<Marque>{p.historique ? <Lien titre="Mes affiches" onPress={p.historique} /> : null}<Rond icone="reglage" nom="Adresse du serveur" onPress={p.reglage} /></Marque>}
        bas={<View style={{ paddingBottom: 14 }}><Bouton ton="clair" titre="Écrire mon annonce" onPress={p.ecrire} /></View>}>
        <Titre>{'Parlez.\nVotre affiche\nse prépare.'}</Titre>
        <View style={{ gap: 8 }}>
          <Texte fort>Je parle en</Texte>
          <View style={{ flexDirection: 'row', gap: 8 }} accessibilityRole="radiogroup">
            {LANGUES.map(([cle, nom]) => (
              <Pressable key={cle} accessibilityRole="radio" accessibilityState={{ checked: p.langue === cle }} onPress={() => p.choisir(cle)}
                style={[s.langue, p.langue === cle && { backgroundColor: C.nuit, borderColor: C.nuit }]}>
                <Texte fort couleur={p.langue === cle ? C.blanc : C.nuit}>{nom}</Texte>
              </Pressable>
            ))}
          </View>
        </View>
        <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', paddingVertical: 14, gap: 6 }}>
          <Pressable accessibilityRole="button" accessibilityLabel="Appuyez et parlez" onPress={() => { vibrer(); p.parler(); }}
            style={({ pressed }) => [s.halo, { borderRadius: rayon, transform: [{ scale: pressed ? 0.97 : 1 }] }]}>
            <View style={{ width: rayon, height: rayon, borderRadius: rayon / 2, backgroundColor: C.nuit, alignItems: 'center', justifyContent: 'center' }}><Icone nom="micro" couleur={C.or} taille={rayon * 0.45} /></View>
          </Pressable>
          <Texte fort style={{ fontSize: 21, lineHeight: 27, marginTop: 10 }}>Appuyez et parlez</Texte>
          <Texte centre>{adresse() ? 'Dites le produit, le prix, le lieu et le jour.' : 'Démonstration : vous verrez une affiche d’exemple, pas la vôtre.'}</Texte>
        </View>
      </Page>
      <View style={{ paddingBottom: b.bottom, backgroundColor: C.nuit }}><Frise largeur={width} /></View>
    </View>
  );
}

/* 1 bis. Texte */
export function Ecrire({ retour, envoyer }: { retour: () => void; envoyer: (t: string) => void }) {
  const [t, setT] = useState('');
  return (
    <Clavier><Page fond={C.creme} tete={<Rond icone="retour" nom="Retour" onPress={retour} />} bas={<Bouton titre="Préparer mon affiche" onPress={() => t.trim() && envoyer(t.trim())} />}>
      <Titre petit>Écrivez votre annonce</Titre>
      <TextInput autoFocus multiline maxLength={1500} accessibilityLabel="Votre annonce" value={t} onChangeText={setT} placeholderTextColor="#857B6C"
        placeholder="Moins 20 % sur les sandales à Cotonou, vendredi et samedi. 01 97 00 00 00" style={s.zone} />
    </Page></Clavier>
  );
}
const Clavier = ({ children }: { children: React.ReactNode }) => <KeyboardAvoidingView behavior="padding" style={{ flex: 1 }}>{children}</KeyboardAvoidingView>;

/* 2. Attente */
export function Attente({ phrases }: { phrases: string[] }) {
  const [n, setN] = useState(0);
  useEffect(() => { const m = setInterval(() => setN((x) => x + 1), 3500); return () => clearInterval(m); }, []);
  return (
    <View accessibilityLiveRegion="polite" style={{ flex: 1, backgroundColor: C.nuit, alignItems: 'center', justifyContent: 'center', padding: 30, gap: 26 }}>
      <Vol /><Titre petit centre couleur={C.blanc}>{phrases[Math.min(n, phrases.length - 1)]}</Titre>
      <Texte centre couleur="#D9D0C0">{n > 3 ? 'La première fois est plus longue. Gardez l’application ouverte.' : ' '}</Texte>
    </View>
  );
}

/* 3. Une question à la fois */
export function Questions({ c, quitter, repondre }: { c: Campagne; quitter: () => void; repondre: (v: Record<string, string | null>) => void }) {
  const [rang, setRang] = useState(0);
  const [toutes, setToutes] = useState<Record<string, string | null>>({});
  const [v, setV] = useState<Record<string, string>>({});
  const [erreur, setErreur] = useState('');
  const [type, setType] = useState(false);
  const q = c.questions[rang], intention = q.champs[0] === 'intent', actuel = c.brief.intent;
  function suivant(nouvelles: Record<string, string | null>) {
    const r = { ...toutes, ...nouvelles };
    setErreur(''); setV({}); setToutes(r);
    if (rang + 1 < c.questions.length) setRang(rang + 1); else repondre(r);
  }
  function valider() {
    const r = Object.fromEntries(Object.entries(v).map(([k, x]) => [k, x.trim()]).filter(([, x]) => x));
    if (Object.keys(r).length) suivant(r);
    else setErreur(q.facultatif ? 'Écrivez la réponse, ou touchez « Il n’y en a pas ».' : 'Écrivez la réponse pour continuer.');
  }
  return (
    <Clavier><Page fond={C.creme} tete={<><Rond icone="retour" nom="Quitter cette annonce" onPress={quitter} /><View style={s.avance}><View style={{ width: `${((rang + 1) / (c.questions.length + 1)) * 100}%`, backgroundColor: C.or, borderRadius: 4 }} /></View></>}
      bas={intention ? null : <><Bouton titre="Suivant" onPress={valider} />{q.facultatif ? <Bouton ton="contour" titre="Il n’y en a pas" onPress={() => suivant(Object.fromEntries(q.champs.map((x) => [x, null])))} /> : null}</>}>
      <Titre petit>{q.question}</Titre>
      {q.entendu ? <View style={s.entendu}><Texte>{`J’ai entendu « ${q.entendu} ». Écrivez-le vous-même pour être sûr.`}</Texte></View> : null}
      {intention ? <ChoixIntention choisir={(x) => suivant({ intent: x })} />
        : q.champs.map((x, i) => <Saisie key={rang + x} champ={x} nomme={q.champs.length > 1} valeur={v[x] ?? ''} changer={(t) => setV({ ...v, [x]: t })} autoFocus={i === 0} returnKeyType="next" onSubmitEditing={valider} />)}
      {erreur ? <View accessibilityLiveRegion="assertive"><Texte fort couleur="#A32D12">{erreur}</Texte></View> : null}
      {actuel && !intention ? <Lien titre={`Ce n’est pas « ${INTENTIONS[actuel][0].toLowerCase()} » ? Changer`} onPress={() => setType(true)} /> : null}
      <Feuille ouverte={type} titre="Que voulez-vous annoncer ?" fermer={() => setType(false)}><ChoixIntention actuelle={actuel} choisir={(x) => { setType(false); repondre({ intent: x }); }} /></Feuille>
    </Page></Clavier>
  );
}

/* 4. Vérifier */
export function Verifier({ c, quitter, corriger, creer }: { c: Campagne; quitter: () => void; corriger: (v: Record<string, string | null>) => void; creer: (photo?: string) => void }) {
  const [champ, setChamp] = useState<string | null>(null);
  const [v, setV] = useState('');
  const [photo, setPhoto] = useState<string>();
  const remplis = Object.keys(NOMS).filter((x) => c.brief[x]), vides = Object.keys(NOMS).filter((x) => !c.brief[x]);
  const ouvrir = (x: string) => { setV(c.brief[x] ?? ''); setChamp(x); };
  const fermer = () => setChamp(null), exemple = estExemple(c);
  async function prendrePhoto() {
    const r = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 0.8 }).catch(() => null);
    if (r && !r.canceled) setPhoto(r.assets[0].uri);
  }
  return (
    <Page fond={C.creme} tete={<Rond icone="retour" nom="Quitter cette annonce" onPress={quitter} />} bas={<Bouton titre="Oui, créer l’affiche" onPress={() => { vibrer(); creer(photo); }} />}>
      <View style={{ gap: 6 }}><Titre>Tout est juste ?</Titre>{exemple ? <Demonstration /> : <Texte>Touchez une ligne pour la corriger.</Texte>}</View>
      {c.langue !== 'francais' && c.lecture.source ? (
        <View style={{ gap: 10 }}>
          <View style={s.compris}><Texte petit couleur={C.doux}>Vous avez dit</Texte><Texte>{c.lecture.source}</Texte>
            <Texte petit couleur={C.doux} style={{ marginTop: 8 }}>J’ai compris en français</Texte><Texte>{c.lecture.francais || 'Rien : la traduction a échoué.'}</Texte></View>
          {(c.lecture.alertes ?? []).map((a) => <View key={a} style={s.alerte}><Texte fort couleur="#6E1F0B">{a}</Texte></View>)}
        </View>
      ) : null}
      <View style={s.lignes}>
        {remplis.map((x, i) => (
          <Pressable key={x} disabled={exemple} accessibilityRole={exemple ? undefined : 'button'} accessibilityHint={exemple ? undefined : 'Toucher pour corriger'} onPress={() => ouvrir(x)} android_ripple={{ color: C.miel }} style={[s.ligne, i > 0 && { borderTopWidth: 2, borderTopColor: C.creme }]}>
            <View style={{ flex: 1 }}><Texte petit couleur={C.doux}>{NOMS[x]}</Texte><Texte fort style={{ fontSize: 20, lineHeight: 25 }}>{x === 'intent' ? INTENTIONS[c.brief[x]!][0] : c.brief[x]}</Texte></View>
            {exemple ? null : <Icone nom="crayon" couleur={C.doux} taille={21} />}
          </Pressable>
        ))}
      </View>
      {vides.length && !exemple ? <Lien titre="Ajouter une information" onPress={() => setChamp('ajouter')} /> : null}
      {exemple ? null : <Pressable accessibilityRole="button" onPress={prendrePhoto} style={s.photo}>
        {photo ? <Image source={{ uri: photo }} style={{ width: 42, height: 42, borderRadius: 8 }} accessibilityIgnoresInvertColors /> : <Icone nom="photo" />}
        <Texte fort>{photo ? 'Photo ajoutée. Touchez pour changer.' : 'Ajouter une photo du produit'}</Texte>
      </Pressable>}
      <Feuille ouverte={champ !== null} fermer={fermer} titre={champ === 'intent' ? 'Que voulez-vous annoncer ?' : champ === 'ajouter' ? 'Que voulez-vous ajouter ?' : NOMS[champ ?? ''] ?? ''}>
        {champ === 'intent' ? <ChoixIntention actuelle={c.brief.intent} choisir={(x) => { fermer(); corriger({ intent: x }); }} />
          : champ === 'ajouter' ? <View style={{ gap: 9 }}>{vides.map((x) => <Bouton key={x} ton="contour" titre={NOMS[x]} onPress={() => ouvrir(x)} />)}</View>
            : champ ? <><Saisie key={champ} champ={champ} valeur={v} changer={setV} autoFocus />
              <Bouton titre="Enregistrer" onPress={() => { fermer(); if (v.trim() && v.trim() !== c.brief[champ]) corriger({ [champ]: v.trim() }); }} />
              {c.brief[champ] ? <Bouton ton="contour" titre="Enlever cette information" onPress={() => { fermer(); corriger({ [champ]: null }); }} /> : null}</> : null}
      </Feuille>
    </Page>
  );
}

function Feuille({ ouverte, titre, fermer, children }: { ouverte: boolean; titre: string; fermer: () => void; children: React.ReactNode }) {
  const b = useSafeAreaInsets();
  return (
    <Modal visible={ouverte} transparent animationType="slide" onRequestClose={fermer} statusBarTranslucent navigationBarTranslucent>
      <Clavier>
        <Pressable accessibilityLabel="Fermer" onPress={fermer} style={{ flex: 1, minHeight: 60, backgroundColor: '#211A10A6' }} />
        <View style={{ backgroundColor: '#211A10A6', flexShrink: 1 }}><View style={[s.feuille, { paddingBottom: b.bottom + 22 }]}>
          <Page fond={C.creme} sansBas><Titre petit>{titre}</Titre>{children}</Page>
        </View></View>
      </Clavier>
    </Modal>
  );
}

const Demonstration = () => (
  <View style={s.entendu}><Texte fort>Ceci est un exemple</Texte><Texte>Kpata AI n’est pas encore relié à son IA. Cette annonce n’est pas la vôtre.</Texte></View>
);

/* 5. Livraison */
export function Pret({ c, corriger, nouvelle, probleme }: { c: Campagne; corriger: () => void; nouvelle: () => void; probleme: (m: string) => void }) {
  const { width, height } = useWindowDimensions();
  const [ici, setIci] = useState(0);
  const [occupe, setOccupe] = useState(false);
  const [copie, setCopie] = useState(false);
  const carte = Math.min(width * 0.74, 420), pas = carte + 16, haut = Math.min(height * 0.44, carte / PROPORTIONS.portrait);
  async function partager() {
    if (occupe) return;
    setOccupe(true);
    try {
      await Sharing.shareAsync(await telecharger(c, c.formats[ici]), { mimeType: 'image/png', dialogTitle: 'Partager mon affiche' });
    } catch {
      probleme('L’affiche n’a pas pu être partagée. Réessayez.');
    } finally {
      setOccupe(false);
    }
  }
  return (
    <Page fond={C.or} tete={<Marque />} bas={<><Bouton icone="partage" titre={occupe ? 'Un instant…' : 'Partager ou enregistrer'} onPress={partager} />
      <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>{estExemple(c) ? null : <Lien titre="Corriger" onPress={corriger} />}<Lien titre="Nouvelle annonce" onPress={nouvelle} /></View></>}>
      <Titre>{estExemple(c) ? 'L’affiche\nd’exemple' : 'Votre affiche\nest prête'}</Titre>
      {estExemple(c) ? <Demonstration /> : null}
      <FlatList horizontal data={c.formats} keyExtractor={(f) => f} showsHorizontalScrollIndicator={false} snapToInterval={pas} decelerationRate="fast"
        style={{ marginHorizontal: -22, flexGrow: 0 }} contentContainerStyle={{ paddingHorizontal: (width - carte) / 2, gap: 16, paddingBottom: 10 }}
        onScroll={(e) => setIci(Math.max(0, Math.min(c.formats.length - 1, Math.round(e.nativeEvent.contentOffset.x / pas))))} scrollEventThrottle={32}
        renderItem={({ item: f }) => {
          const l = Math.min(carte, haut * PROPORTIONS[f]);
          return (
            <View style={{ width: carte, alignItems: 'center', justifyContent: 'center', gap: 9 }}>
              <View style={{ height: haut, justifyContent: 'center' }}><View style={[s.affiche, { width: l, height: l / PROPORTIONS[f] }]}>
                <ActivityIndicator color={C.nuit} style={StyleSheet.absoluteFill} />
                <Image source={{ uri: adresseAffiche(c.id, f) + (estExemple(c) ? '' : `?v=${c.texte?.length}`) }} accessibilityLabel={`Votre affiche, format ${FORMATS[f]}`} style={{ width: '100%', height: '100%', borderRadius: 6 }} /></View></View>
              <Texte fort>{FORMATS[f]}</Texte>
            </View>
          );
        }} />
      <View style={{ flexDirection: 'row', justifyContent: 'center', gap: 8, marginTop: -8 }}>{c.formats.map((f, i) => <View key={f} style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: i === ici ? C.nuit : '#211A1040' }} />)}</View>
      <View style={s.pret}><Texte petit fort>Texte à publier</Texte><Texte>{c.texte}</Texte>
        <Bouton ton="clair" titre={copie ? 'Texte copié' : 'Copier le texte'} onPress={async () => { await Clipboard.setStringAsync(c.texte ?? ''); setCopie(true); }} /></View>
    </Page>
  );
}

/* Mes affiches */
export function Historique({ liste, retour, effacer }: { liste: Souvenir[]; retour: () => void; effacer: () => void }) {
  const [sur, setSur] = useState(false);
  return (
    <Page fond={C.creme} tete={<Rond icone="retour" nom="Retour" onPress={retour} />}>
      <View style={{ gap: 6 }}><Titre>Mes affiches</Titre><Texte>Gardées sur ce téléphone seulement. Touchez une affiche pour la partager.</Texte></View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 14 }}>
        {liste.map((x) => (
          <Pressable key={x.id} accessibilityRole="button" accessibilityLabel={`Partager l’affiche ${x.nom}`} onPress={() => Sharing.shareAsync(x.uri, { mimeType: 'image/png' }).catch(() => {})} style={{ width: '47%' }}>
            <Image source={{ uri: x.uri }} style={{ width: '100%', aspectRatio: PROPORTIONS.portrait, borderRadius: 8, backgroundColor: C.sable }} />
          </Pressable>
        ))}
      </View>
      {sur ? <View style={{ gap: 10 }}><Texte fort>Effacer toutes vos affiches de ce téléphone ?</Texte><Bouton titre="Oui, effacer" onPress={effacer} /><Bouton ton="contour" titre="Non, garder" onPress={() => setSur(false)} /></View>
        : <Lien titre="Effacer mes affiches" onPress={() => setSur(true)} />}
    </Page>
  );
}

/* Problème */
export const Probleme = ({ message, reessayer, accueil }: { message: string; reessayer?: () => void; accueil: () => void }) => (
  <Page fond={C.creme} bas={<>{reessayer ? <Bouton titre="Réessayer" onPress={reessayer} /> : null}<Bouton ton={reessayer ? 'contour' : 'nuit'} titre="Retour à l’accueil" onPress={accueil} /></>}>
    <View accessibilityLiveRegion="assertive" style={{ flex: 1, justifyContent: 'center', gap: 12 }}><Titre>Ça n’a pas marché</Titre><Texte>{message}</Texte></View>
  </Page>
);

/* Adresse du serveur : pour l'équipe, tant que Kpata AI n'a pas d'adresse fixe. */
export function Serveur({ fini, retour }: { fini: () => void; retour?: () => void }) {
  const [a, setA] = useState(adresse());
  const [erreur, setErreur] = useState('');
  const [occupe, setOccupe] = useState(false);
  async function essayer() {
    setOccupe(true); setErreur('');
    try { await changerServeur(a); fini(); } catch (e: any) { setErreur(e.message); }
    setOccupe(false);
  }
  return (
    <Clavier><Page fond={C.creme} tete={retour ? <Rond icone="retour" nom="Retour" onPress={retour} /> : <Marque />} bas={<Bouton titre={occupe ? 'J’essaie…' : 'Se connecter'} onPress={() => !occupe && essayer()} />}>
      <Titre petit>Adresse du serveur</Titre>
      <Texte>Kpata AI fait ses calculs sur un serveur. Collez ici l’adresse donnée par l’équipe. Sans adresse, l’application montre un exemple.</Texte>
      <TextInput value={a} onChangeText={setA} accessibilityLabel="Adresse du serveur" placeholder="https://…" placeholderTextColor="#857B6C" autoCapitalize="none" autoCorrect={false} keyboardType="url" onSubmitEditing={essayer} style={s.champ} />
      {erreur ? <View accessibilityLiveRegion="assertive"><Texte fort couleur="#A32D12">{erreur}</Texte></View> : null}
    </Page></Clavier>
  );
}

const champ = { fontFamily: F.moyen, fontSize: 19, color: C.nuit, backgroundColor: C.blanc, borderWidth: 2, borderColor: C.trait, borderRadius: 16, padding: 16 } as const;
const s = StyleSheet.create({
  langue: { flex: 1, minHeight: 52, borderRadius: 16, borderWidth: 2, borderColor: '#211A1040', alignItems: 'center', justifyContent: 'center' },
  halo: { padding: 16, backgroundColor: '#211A101C' },
  zone: { ...champ, minHeight: 200, textAlignVertical: 'top', lineHeight: 27 }, champ,
  avance: { flex: 1, height: 8, borderRadius: 4, backgroundColor: C.trait, flexDirection: 'row' },
  entendu: { backgroundColor: C.miel, borderRadius: 14, padding: 14 },
  compris: { backgroundColor: C.sable, borderRadius: 16, padding: 15 },
  alerte: { backgroundColor: '#F9DDCF', borderRadius: 14, padding: 14 },
  lignes: { backgroundColor: C.blanc, borderRadius: 20, borderWidth: 2, borderColor: C.trait, overflow: 'hidden' },
  ligne: { minHeight: 68, flexDirection: 'row', alignItems: 'center', gap: 14, paddingHorizontal: 16, paddingVertical: 10 },
  photo: { minHeight: 58, flexDirection: 'row', alignItems: 'center', gap: 12, paddingHorizontal: 16, borderWidth: 2, borderStyle: 'dashed', borderColor: '#C9BEA8', borderRadius: 16 },
  feuille: { backgroundColor: C.creme, borderTopLeftRadius: 26, borderTopRightRadius: 26, overflow: 'hidden', flexShrink: 1 },
  affiche: { borderRadius: 6, backgroundColor: '#ffffff40', elevation: 8, shadowColor: '#7A4A00', shadowOpacity: 0.35, shadowRadius: 16, shadowOffset: { width: 0, height: 10 } },
  pret: { backgroundColor: '#ffffff59', borderRadius: 18, padding: 16, gap: 10 },
});
