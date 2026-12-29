import * as ImagePicker from 'expo-image-picker';
import { useState } from 'react';
import { Image, Pressable, ScrollView, StyleSheet, TextInput, useWindowDimensions, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Affiche, STYLES } from './Affiche';
import { adresse, changerServeur } from './api';
import { contenu } from './annonce';
import { Commerce, EnAttente, Fiche, Reglages, VIDE } from './carnet';
import { Bascule, Bouton, Etapes, Icone, Lien, Logo, Motif, Oiseau, Page, Puce, Rond, Tete, Texte, Titre } from './composants';
import { Clavier, Feuille } from './ecrans';
import { C, F, IDEES, LANGUES, METIERS } from './theme';

const CARTE = require('../assets/motifs/carte.png'), ONDE = require('../assets/motifs/onde.png'), FRISE = require('../assets/motifs/frise.png');
export type Onglet = 'accueil' | 'affiches' | 'idees' | 'commerce';

/* Le menu du bas, avec le micro au centre */
export function Menu({ actif, aller, parler }: { actif: Onglet; aller: (o: Onglet) => void; parler: () => void }) {
  const b = useSafeAreaInsets();
  const Un = ({ o, nom, icone }: { o: Onglet; nom: string; icone: string }) => (
    <Pressable accessibilityRole="tab" accessibilityState={{ selected: o === actif }} onPress={() => aller(o)} style={{ flex: 1, minHeight: 54, alignItems: 'center', justifyContent: 'center', gap: 3 }}>
      <Icone nom={icone} taille={25} couleur={o === actif ? C.brique : C.doux} /><Texte petit fort={o === actif} couleur={o === actif ? C.nuit : C.doux} style={{ fontSize: 13, lineHeight: 16 }}>{nom}</Texte>
    </Pressable>
  );
  return (
    <View accessibilityRole="tablist" style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 6, paddingTop: 6, paddingBottom: b.bottom + 6, backgroundColor: C.blanc, borderTopWidth: 1, borderTopColor: C.gris }}>
      <Un o="accueil" nom="Accueil" icone="accueil" /><Un o="affiches" nom="Affiches" icone="images" />
      <Pressable accessibilityRole="button" accessibilityLabel="Parler" onPress={parler} style={({ pressed }) => ({ width: 70, height: 70, marginTop: -34, marginHorizontal: 4, borderRadius: 35, borderWidth: 5, borderColor: C.blanc, backgroundColor: C.or, alignItems: 'center', justifyContent: 'center', transform: [{ scale: pressed ? 0.95 : 1 }] })}><Icone nom="micro" taille={30} /></Pressable>
      <Un o="idees" nom="Idées" icone="idee" /><Un o="commerce" nom="Commerce" icone="commerce" />
    </View>
  );
}

/* Premier lancement */
export function Bienvenue({ suite }: { suite: () => void }) {
  const { width, height } = useWindowDimensions(), l = Math.min(width * 1.7, 760);
  return (
    <Page fond={C.nuit} defile={false} bas={<Bouton ton="or" titre="Commencer" onPress={suite} />}>
      <View style={{ flex: 1, justifyContent: 'center', marginHorizontal: -22, overflow: 'hidden' }}><Image source={ONDE} style={{ width: l, height: Math.min(l * 0.574, height * 0.44), marginLeft: (width - l) / 2 }} resizeMode="contain" aria-hidden /></View>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 9 }}><Oiseau taille={40} corps={C.creme} aile={C.or} /><Texte fort couleur={C.creme} style={{ fontSize: 22 }}>Kpata AI</Texte></View>
      <Titre couleur={C.creme} t={Math.min(42, width * 0.108)}>Votre voix devient une affiche.</Titre>
      <Texte couleur={C.lait} style={{ fontSize: 18, lineHeight: 25 }}>Parlez dans votre langue. Kpata AI prépare votre publicité en français.</Texte>
    </Page>
  );
}
const MOTIFS: Record<string, [number, [string, string, string]]> = { yoruba: [2, [C.or, C.nuit, C.terre]], hausa: [1, [C.vert, C.or, C.creme]], francais: [3, [C.terre, C.creme, C.or]] };
export const ListeLangues = ({ langue, choisir }: { langue: string; choisir: (l: string) => void }) => (
  <View style={{ gap: 12 }} accessibilityRole="radiogroup">
    {LANGUES.map(([k, nom]) => {
      const on = k === langue;
      return (
        <Pressable key={k} accessibilityRole="radio" accessibilityState={{ checked: on }} onPress={() => choisir(k)} style={[s.langue, on ? { backgroundColor: C.nuit, borderColor: C.nuit } : null]}>
          <Motif n={MOTIFS[k][0]} tons={MOTIFS[k][1]} taille={62} rayon={18} />
          <Titre petit couleur={on ? C.creme : C.nuit} t={24}>{nom}</Titre><View style={{ flex: 1 }} />
          {on ? <View style={{ width: 36, height: 36, borderRadius: 18, backgroundColor: C.or, alignItems: 'center', justifyContent: 'center' }}><Icone nom="ok" taille={20} /></View> : null}
        </Pressable>
      );
    })}
  </View>
);
export const Langue = ({ langue, choisir, retour, suite }: { langue: string; choisir: (l: string) => void; retour: () => void; suite: () => void }) => (
  <Page fond={C.creme} tete={<Tete gauche={<Rond icone="retour" nom="Retour" onPress={retour} />} centre={<Etapes n={1} sur={2} />} />} bas={<Bouton titre="Continuer" onPress={suite} />}>
    <Titre>{'Quelle langue\nparlez-vous ?'}</Titre><ListeLangues langue={langue} choisir={choisir} /><Texte couleur={C.doux}>D’autres langues arriveront. Vous pourrez changer à tout moment.</Texte>
  </Page>
);
export function MonCommerce({ depart, premier, retour, garder }: { depart: Commerce | null; premier: boolean; retour: () => void; garder: (c: Commerce) => void }) {
  const [c, setC] = useState<Commerce>(depart ?? VIDE);
  const [erreur, setErreur] = useState('');
  const Champ = (k: 'nom' | 'lieu' | 'tel', nom: string, ex: string) => (
    <View style={{ gap: 6 }}><Texte petit fort>{nom}</Texte>
      <TextInput accessibilityLabel={nom} value={c[k]} onChangeText={(t) => { setErreur(''); setC({ ...c, [k]: t }); }} placeholder={ex} placeholderTextColor="#7A7062" keyboardType={k === 'tel' ? 'phone-pad' : 'default'} maxLength={k === 'tel' ? 22 : 80} style={s.champ} /></View>
  );
  async function logo() {
    const r = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 0.8, allowsEditing: true, aspect: [1, 1] }).catch(() => null);
    if (r && !r.canceled) setC({ ...c, logo: r.assets[0].uri });
  }
  function valider() {
    const tel = c.tel.replace(/\D/g, '');
    if (c.nom.trim().length < 2) return setErreur('Écrivez le nom de votre commerce.');
    if (tel && tel.length < 8) return setErreur('Ce numéro est trop court.');
    garder({ ...c, nom: c.nom.trim(), lieu: c.lieu.trim(), tel: c.tel.trim() });
  }
  return (
    <Clavier><Page fond={C.creme} tete={<Tete gauche={<Rond icone="retour" nom="Retour" onPress={retour} />} centre={premier ? <Etapes n={2} sur={2} /> : null} />} bas={<Bouton titre={premier ? 'C’est parti' : 'Enregistrer'} onPress={valider} />}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 18 }}>
        <Pressable accessibilityRole="button" accessibilityLabel="Ajouter mon logo" onPress={logo}><Logo uri={c.logo} taille={88} /><View style={s.appareil}><Icone nom="photo" couleur={C.creme} taille={19} /></View></Pressable>
        <View style={{ flex: 1 }}><Titre petit>Votre commerce</Titre></View>
      </View>
      <Texte couleur={C.doux}>Une seule fois. Ces informations restent sur ce téléphone et se mettent toutes seules sur vos affiches.</Texte>
      {Champ('nom', 'Nom du commerce', 'Ex. Chez Tanti Rose')}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }} accessibilityRole="radiogroup">{METIERS.map((m) => <Puce key={m} titre={m} choisie={m === c.metier} onPress={() => setC({ ...c, metier: m === c.metier ? '' : m })} />)}</View>
      {Champ('lieu', 'Lieu', 'Ex. Cotonou, marché Dantokpa')}
      {Champ('tel', 'Téléphone', 'Ex. 01 97 00 00 00')}
      {erreur ? <View accessibilityLiveRegion="assertive"><Texte fort couleur="#A32D12">{erreur}</Texte></View> : null}
    </Page></Clavier>
  );
}

/* Accueil */
export function Accueil({ commerce, fiches, attente, parler, ecrire, voir, tout, idees, profil, renvoyer }: { commerce: Commerce | null; fiches: Fiche[]; attente: EnAttente | null; parler: () => void; ecrire: () => void; voir: (f: Fiche) => void; tout: () => void; idees: () => void; profil: () => void; renvoyer: () => void }) {
  return (
    <Page fond={C.creme} sansBas>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}><View style={{ flex: 1 }}><Texte couleur={C.doux}>Bonjour,</Texte><Titre petit t={29}>{commerce?.nom || 'Bienvenue'}</Titre></View><Pressable accessibilityRole="button" accessibilityLabel="Mon commerce" onPress={profil}><Logo uri={commerce?.logo} taille={52} /></Pressable></View>
      {attente ? <Pressable accessibilityRole="button" onPress={renvoyer} style={s.attente}><Icone nom="relance" /><View style={{ flex: 1 }}><Texte fort>Une annonce attend le réseau</Texte><Texte petit>Touchez pour la renvoyer.</Texte></View></Pressable> : null}
      <View style={{ borderRadius: 32, backgroundColor: C.nuit, overflow: 'hidden', paddingTop: 12 }}>
        <Image source={CARTE} resizeMode="cover" style={{ width: '100%', height: 138 }} aria-hidden />
        <View style={{ padding: 20, paddingTop: 14, gap: 15 }}>
          <Titre petit couleur={C.creme} t={27}>{'Que vendez-vous\naujourd’hui ?'}</Titre>
          <View style={{ flexDirection: 'row', gap: 10 }}><Bouton ton="or" icone="micro" titre="Parler" onPress={parler} style={{ flex: 1 }} /><Rond icone="crayon" nom="Écrire mon annonce" onPress={ecrire} couleur={C.creme} fond={C.brun} t={60} /></View>
          {adresse() ? null : <Texte petit couleur={C.lait}>L’IA n’est pas encore reliée : parler montre un exemple. Avec le crayon, vous faites déjà vos vraies affiches.</Texte>}
        </View>
      </View>
      {fiches.length ? <>
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}><Titre petit t={22}>Mes affiches</Titre><Lien titre="Tout voir" onPress={tout} /></View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -22, marginTop: -8, flexGrow: 0 }} contentContainerStyle={{ paddingHorizontal: 22, gap: 12 }}>{fiches.slice(0, 6).map((f) => <Vignette key={f.id} f={f} l={112} voir={voir} />)}</ScrollView>
      </> : null}
      <Pressable accessibilityRole="button" onPress={idees} style={[s.idee, { backgroundColor: C.vert, padding: 12 }]}><Motif n={3} tons={[C.or, C.vert, C.creme]} taille={48} rayon={14} /><Texte fort couleur={C.creme} style={{ flex: 1 }}>Pas d’inspiration ? Voici des idées pour vendre</Texte><Icone nom="suite" couleur={C.creme} taille={22} /></Pressable>
    </Page>
  );
}
const Vignette = ({ f, l, voir }: { f: Fiche; l: number; voir: (f: Fiche) => void }) => (
  <Pressable accessibilityRole="button" accessibilityLabel={`Ouvrir l’affiche ${contenu(f.brief).titre}`} onPress={() => voir(f)} style={{ width: l, gap: 7 }}>
    <View style={{ borderRadius: 15, overflow: 'hidden' }} importantForAccessibility="no-hide-descendants"><Affiche brief={f.brief} style={f.style} photo={f.photo} exemple={f.exemple} largeur={l} /></View>
    <View><Texte petit fort lignes={1} style={{ fontSize: 16 }}>{contenu(f.brief).titre}</Texte>{l > 130 ? <Texte petit couleur={C.doux}>{date(f.le)}</Texte> : null}</View>
  </Pressable>
);
const MOIS = ['janv.', 'févr.', 'mars', 'avril', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];
const date = (iso: string) => { const d = new Date(iso); return `Faite le ${d.getDate()} ${MOIS[d.getMonth()]}`; };

/* Mes affiches */
export function MesAffiches({ fiches, voir, parler }: { fiches: Fiche[]; voir: (f: Fiche) => void; parler: () => void }) {
  const { width } = useWindowDimensions(), l = Math.min((width - 58) / 2, 240);
  return (
    <Page fond={C.creme} sansBas>
      <Titre>Mes affiches</Titre>
      {fiches.length ? <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 14, rowGap: 20 }}>{fiches.map((f) => <Vignette key={f.id} f={f} l={l} voir={voir} />)}</View>
        : <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', gap: 16, paddingVertical: 40 }}><Image source={require('../assets/motifs/rosace.png')} style={{ width: 170, height: 170 }} aria-hidden /><Titre petit centre>Votre première affiche vous attend</Titre><Texte centre couleur={C.doux}>Elle sera gardée ici, sur ce téléphone.</Texte><Bouton icone="micro" ton="or" titre="Commencer" onPress={parler} /></View>}
    </Page>
  );
}
export function Detail({ f, retour, partager, relancer, modifier, style, supprimer }: { f: Fiche; retour: () => void; partager: () => void; relancer: () => void; modifier: () => void; style: () => void; supprimer: () => void }) {
  const [sur, setSur] = useState(false), b = useSafeAreaInsets(), k = contenu(f.brief);
  const Ligne = ({ icone, titre, aide, onPress, rouge }: { icone: string; titre: string; aide: string; onPress: () => void; rouge?: boolean }) => (
    <Pressable accessibilityRole="button" onPress={onPress} style={{ flexDirection: 'row', alignItems: 'center', gap: 13, minHeight: 64 }}><View style={{ width: 48, height: 48, borderRadius: 16, backgroundColor: C.sable, alignItems: 'center', justifyContent: 'center' }}><Icone nom={icone} couleur={rouge ? '#A32D12' : C.nuit} /></View><View style={{ flex: 1 }}><Texte fort couleur={rouge ? '#A32D12' : C.nuit} style={{ fontSize: 18 }}>{titre}</Texte><Texte petit couleur={C.doux}>{aide}</Texte></View></Pressable>
  );
  return (
    <View style={{ flex: 1, backgroundColor: C.creme }}>
      <View style={{ position: 'absolute', left: 0, right: 0, top: 0, height: b.top + 290, backgroundColor: C.vert }} />
      <Page fond="transparent" tete={<Tete gauche={<Rond icone="retour" nom="Retour" onPress={retour} fond={C.blanc} />} droite={<Rond icone="partage" nom="Partager" onPress={partager} fond={C.or} />} />}>
        <View style={{ alignItems: 'center' }}><View style={s.ombre}><View style={{ borderRadius: 18, overflow: 'hidden' }}><Affiche brief={f.brief} style={f.style} photo={f.photo} exemple={f.exemple} largeur={244} /></View></View></View>
        <View><Titre petit t={30}>{k.titre}</Titre><Texte couleur={C.doux}>{date(f.le)}</Texte></View>
        <Bouton ton="or" icone="relance" titre="Relancer cette annonce" onPress={relancer} />
        <View><Ligne icone="crayon" titre="Modifier" aide="Changer le prix, le jour ou la photo" onPress={modifier} /><Ligne icone="galerie" titre="Changer de style" aide="Même annonce, autre affiche" onPress={style} /><Ligne icone="poubelle" titre="Supprimer" aide="Elle disparaît de ce téléphone" onPress={() => setSur(true)} rouge /></View>
      </Page>
      <Feuille ouverte={sur} titre="Supprimer cette affiche ?" fermer={() => setSur(false)}><Bouton titre="Oui, supprimer" onPress={() => { setSur(false); supprimer(); }} /><Bouton ton="sable" titre="Non, la garder" onPress={() => setSur(false)} /></Feuille>
    </View>
  );
}

/* Idées */
export const Idees = ({ choisir }: { choisir: (i: (typeof IDEES)[number]) => void }) => (
  <Page fond={C.creme} sansBas>
    <Titre>Des idées pour vendre</Titre><Texte couleur={C.doux}>Touchez une idée pour commencer.</Texte>
    {IDEES.map((i) => (
      <Pressable key={i.titre} accessibilityRole="button" onPress={() => choisir(i)} style={({ pressed }) => [s.idee, { backgroundColor: i.fond, transform: [{ scale: pressed ? 0.98 : 1 }] }]}>
        <Motif n={i.motif} tons={i.tons} taille={74} rayon={18} /><View style={{ flex: 1, gap: 3 }}><Titre petit couleur={i.encre} t={21}>{i.titre}</Titre><Texte petit couleur={i.encre}>{i.aide}</Texte></View><Icone nom="suite" couleur={i.encre} taille={22} />
      </Pressable>
    ))}
  </Page>
);

/* Mon commerce et les réglages */
export function MonProfil({ commerce, reglages, changer, modifier, serveur, effacer }: { commerce: Commerce | null; reglages: Reglages; changer: (r: Partial<Reglages>) => void; modifier: () => void; serveur: () => void; effacer: () => void }) {
  const [feuille, setFeuille] = useState<'' | 'langue' | 'style' | 'effacer'>(''), b = useSafeAreaInsets(), fermer = () => setFeuille('');
  const Ligne = ({ nom, v, onPress }: { nom: string; v: string; onPress: () => void }) => (
    <Pressable accessibilityRole="button" onPress={onPress} style={s.ligne}><View style={{ flex: 1 }}><Texte petit couleur={C.doux}>{nom}</Texte><Texte fort style={{ fontSize: 18 }}>{v}</Texte></View><Icone nom="suite" couleur={C.doux} taille={20} /></Pressable>
  );
  return (
    <View style={{ flex: 1, backgroundColor: C.creme }}>
      <Image source={FRISE} style={{ position: 'absolute', left: 0, top: 0, width: 720, height: b.top + 96 }} resizeMode="cover" aria-hidden />
      <Page fond="transparent" sansBas>
        <View style={{ marginTop: 22, alignSelf: 'flex-start', borderRadius: 60, borderWidth: 6, borderColor: C.creme }}><Logo uri={commerce?.logo} taille={92} /></View>
        <View style={{ marginTop: -4 }}><Titre petit t={31}>{commerce?.nom || 'Mon commerce'}</Titre>{commerce?.metier ? <Texte couleur={C.doux}>{commerce.metier}</Texte> : null}</View>
        <View><Ligne nom="Lieu et téléphone" v={[commerce?.lieu, commerce?.tel].filter(Boolean).join('\n') || 'À compléter'} onPress={modifier} /><Ligne nom="Ma langue" v={LANGUES.find(([k]) => k === reglages.langue)![1]} onPress={() => setFeuille('langue')} /><Ligne nom="Mon style préféré" v={STYLES.find(([k]) => k === reglages.style)![1]} onPress={() => setFeuille('style')} /><Ligne nom="Connexion à l’IA" v={adresse() ? 'Reliée' : 'Pas encore reliée'} onPress={serveur} /></View>
        <Pressable accessibilityRole="switch" accessibilityState={{ checked: reglages.parle }} onPress={() => changer({ parle: !reglages.parle })} style={s.parle}><Icone nom="son" couleur={C.or} taille={30} /><View style={{ flex: 1 }}><Texte fort couleur={C.creme} style={{ fontSize: 18 }}>Kpata AI parle</Texte><Texte petit couleur={C.lait}>Les questions sont lues en français</Texte></View><Bascule on={reglages.parle} /></Pressable>
        <Lien titre="Effacer toutes mes données" onPress={() => setFeuille('effacer')} />
      </Page>
      <Feuille ouverte={feuille === 'langue'} titre="Ma langue" fermer={fermer}><ListeLangues langue={reglages.langue} choisir={(langue) => { changer({ langue }); fermer(); }} /></Feuille>
      <Feuille ouverte={feuille === 'style'} titre="Mon style préféré" fermer={fermer}><View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>{STYLES.map(([k, nom]) => <Puce key={k} titre={nom} choisie={k === reglages.style} onPress={() => { changer({ style: k }); fermer(); }} />)}</View></Feuille>
      <Feuille ouverte={feuille === 'effacer'} titre="Effacer toutes vos données ?" fermer={fermer}><Texte>Votre commerce, vos affiches et vos réglages seront effacés de ce téléphone. On ne peut pas revenir en arrière.</Texte><Bouton titre="Oui, tout effacer" onPress={() => { fermer(); effacer(); }} /><Bouton ton="sable" titre="Non, garder" onPress={fermer} /></Feuille>
    </View>
  );
}

/* Adresse du serveur : pour l'équipe, tant que Kpata AI n'a pas d'adresse fixe. */
export function Serveur({ fini, retour }: { fini: () => void; retour: () => void }) {
  const [a, setA] = useState(adresse()), [erreur, setErreur] = useState(''), [occupe, setOccupe] = useState(false);
  async function essayer() {
    setOccupe(true); setErreur('');
    try { await changerServeur(a); fini(); } catch (e: any) { setErreur(e.message); }
    setOccupe(false);
  }
  return (
    <Clavier><Page fond={C.creme} tete={<Tete gauche={<Rond icone="retour" nom="Retour" onPress={retour} />} />} bas={<Bouton titre={occupe ? 'J’essaie…' : a.trim() ? 'Se connecter' : 'Enregistrer'} onPress={() => !occupe && essayer()} />}>
      <Titre>Connexion à l’IA</Titre>
      <Texte>Kpata AI comprend votre voix sur un serveur. Collez ici l’adresse donnée par l’équipe. Sans adresse, l’application montre un exemple quand vous parlez.</Texte>
      <TextInput value={a} onChangeText={setA} accessibilityLabel="Adresse du serveur" placeholder="https://…" placeholderTextColor="#7A7062" autoCapitalize="none" autoCorrect={false} keyboardType="url" onSubmitEditing={essayer} style={s.champ} />
      {erreur ? <View accessibilityLiveRegion="assertive"><Texte fort couleur="#A32D12">{erreur}</Texte></View> : null}
    </Page></Clavier>
  );
}

const s = StyleSheet.create({
  langue: { flexDirection: 'row', alignItems: 'center', gap: 14, padding: 13, borderRadius: 24, borderWidth: 2, borderColor: C.trait, backgroundColor: C.blanc },
  champ: { fontFamily: F.moyen, fontSize: 18, color: C.nuit, backgroundColor: C.blanc, borderWidth: 2, borderColor: C.trait, borderRadius: 16, paddingHorizontal: 16, minHeight: 56 },
  appareil: { position: 'absolute', right: -5, bottom: -3, width: 38, height: 38, borderRadius: 19, backgroundColor: C.nuit, borderWidth: 3, borderColor: C.creme, alignItems: 'center', justifyContent: 'center' },
  idee: { flexDirection: 'row', alignItems: 'center', gap: 14, borderRadius: 26, padding: 13 },
  attente: { flexDirection: 'row', alignItems: 'center', gap: 13, borderRadius: 22, padding: 15, backgroundColor: C.or },
  ligne: { minHeight: 66, flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: C.trait },
  parle: { flexDirection: 'row', alignItems: 'center', gap: 14, padding: 16, borderRadius: 24, backgroundColor: C.nuit },
  ombre: { borderRadius: 18, backgroundColor: C.creme, elevation: 12, shadowColor: '#000', shadowOpacity: 0.3, shadowRadius: 18, shadowOffset: { width: 0, height: 12 } },
});
