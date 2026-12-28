import * as Haptics from 'expo-haptics';
import * as ImagePicker from 'expo-image-picker';
import * as Speech from 'expo-speech';
import { useEffect, useRef, useState } from 'react';
import { Animated, Easing, Image, KeyboardAvoidingView, Modal, Pressable, ScrollView, StyleSheet, TextInput, useWindowDimensions, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Affiche, Format, Style, STYLES } from './Affiche';
import { Campagne, estExemple } from './api';
import { Fiche } from './carnet';
import { Assemblage, Bouton, ChoixIntention, Confettis, Etapes, Icone, Lien, Page, Puce, Rond, Saisie, Tete, Texte, Titre, useCalme } from './composants';
import { C, F, FORMATS, INTENTIONS, NOMS } from './theme';
import { Relecture } from './Voix';

export const vibrer = () => { Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium).catch(() => {}); };
export const Clavier = ({ children }: { children: React.ReactNode }) => <KeyboardAvoidingView behavior="padding" style={{ flex: 1 }}>{children}</KeyboardAvoidingView>;

/* Écrire, quand l'IA est reliée */
export function Ecrire({ retour, envoyer, main }: { retour: () => void; envoyer: (t: string) => void; main: () => void }) {
  const [t, setT] = useState('');
  return (
    <Clavier><Page fond={C.creme} tete={<Tete gauche={<Rond icone="retour" nom="Retour" onPress={retour} />} />} bas={<Bouton titre="Préparer mon affiche" onPress={() => t.trim() && envoyer(t.trim())} />}>
      <Titre>Écrivez votre annonce</Titre>
      <TextInput autoFocus multiline maxLength={1500} accessibilityLabel="Votre annonce" value={t} onChangeText={setT} placeholderTextColor="#7A7062"
        placeholder="Moins 20 % sur les sandales à Cotonou, vendredi et samedi." style={s.zone} />
      <Lien titre="Répondre à des questions à la place" onPress={main} />
    </Page></Clavier>
  );
}

/* Attente */
export function Attente({ phrases }: { phrases: string[] }) {
  const [n, setN] = useState(0);
  useEffect(() => { const m = setInterval(() => setN((x) => x + 1), 3500); return () => clearInterval(m); }, []);
  return (
    <View accessibilityLiveRegion="polite" style={{ flex: 1, backgroundColor: C.nuit, alignItems: 'center', justifyContent: 'center', padding: 30, gap: 30 }}>
      <Assemblage /><Titre petit centre couleur={C.creme}>{phrases[Math.min(n, phrases.length - 1)]}</Titre>
      <Texte centre couleur={C.lait}>{n > 3 ? 'La première fois est plus longue. Gardez l’application ouverte.' : ' '}</Texte>
    </View>
  );
}

/* Une question à la fois */
const CHIFFRES = ['price', 'promotion', 'phone'];
const grouper = (v: string, champ: string) => (champ === 'phone' ? v.replace(/(\d{2})(?=\d)/g, '$1 ') : v.replace(/\B(?=(\d{3})+(?!\d))/g, ' '));
function Pave({ champ, valeur, changer, unites, unite, choisir }: { champ: string; valeur: string; changer: (v: string) => void; unites: string[]; unite: string; choisir: (u: string) => void }) {
  const max = champ === 'phone' ? 14 : 8, { height } = useWindowDimensions(), h = height < 700 ? 46 : 58;
  const Touche = ({ t, nom, onPress }: { t?: string; nom?: string; onPress: () => void }) => (
    <Pressable accessibilityRole="button" accessibilityLabel={nom ?? t} onPress={() => { Haptics.selectionAsync().catch(() => {}); onPress(); }} android_ripple={{ color: '#211A1020' }}
      style={{ width: '31.6%', height: h, borderRadius: 18, overflow: 'hidden', backgroundColor: t ? C.blanc : 'transparent', alignItems: 'center', justifyContent: 'center' }}>
      {t ? <Texte fort style={{ fontSize: 25, lineHeight: 30 }}>{t}</Texte> : <Icone nom="efface" taille={28} />}
    </Pressable>
  );
  return (
    <>
      <View style={{ flex: 1, minHeight: height < 700 ? 92 : 104, alignItems: 'center', justifyContent: 'center', gap: height < 700 ? 4 : 12 }} accessibilityLiveRegion="polite">
        <Titre centre t={champ === 'phone' ? 36 : height < 700 ? 46 : 60}>{valeur ? grouper(valeur, champ) : champ === 'phone' ? '…' : '0'}</Titre>
        {unites.length ? <View style={{ flexDirection: 'row', gap: 8 }} accessibilityRole="radiogroup">{unites.map((u) => <Pressable key={u} accessibilityRole="radio" accessibilityState={{ checked: u === unite }} onPress={() => choisir(u)} style={{ minHeight: 44, justifyContent: 'center', paddingHorizontal: 18, borderRadius: 22, backgroundColor: u === unite ? C.nuit : C.blanc }}><Texte fort couleur={u === unite ? C.creme : C.nuit}>{u}</Texte></Pressable>)}</View> : null}
      </View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', rowGap: 8 }}>
        {['1', '2', '3', '4', '5', '6', '7', '8', '9'].map((t) => <Touche key={t} t={t} onPress={() => changer((valeur + t).slice(0, max))} />)}
        <Touche t={champ === 'phone' ? '00' : '000'} onPress={() => (valeur || champ === 'phone') && changer((valeur + (champ === 'phone' ? '00' : '000')).slice(0, max))} />
        <Touche t="0" onPress={() => changer((valeur + '0').slice(0, max))} />
        <Touche nom="Effacer un chiffre" onPress={() => changer(valeur.slice(0, -1))} />
      </View>
    </>
  );
}
export function Questions({ c, parle, quitter, repondre }: { c: Campagne; parle: boolean; quitter: () => void; repondre: (v: Record<string, string | null>) => void }) {
  const [rang, setRang] = useState(0);
  const [toutes, setToutes] = useState<Record<string, string | null>>({});
  const [v, setV] = useState<Record<string, string>>({});
  const [unite, setUnite] = useState('');
  const [erreur, setErreur] = useState('');
  const [type, setType] = useState(false);
  const q = c.questions[rang], intention = q.champs[0] === 'intent', actuel = c.brief.intent;
  // « Réduction ou prix ? » : on montre d'abord la réduction, et on peut passer au prix.
  const [choisi, setChoisi] = useState<string | null>(null);
  const champ = choisi ?? q.champs[0], pave = !intention && CHIFFRES.includes(champ);
  const unites = champ === 'price' ? ['F CFA', 'naira'] : champ === 'promotion' ? ['%', 'F CFA', 'naira'] : [];
  // Naira si Kpata l'a entendu, ou si le numéro est du Nigeria.
  const naira = /naira|₦/i.test(q.entendu ?? '') || /^(\+?234|0[789][01]\d)/.test((c.brief.phone ?? '').replace(/\s/g, ''));
  const u = unites.includes(unite) ? unite : champ === 'price' && naira ? 'naira' : unites[0] ?? '';
  const dire = () => { Speech.stop(); Speech.speak(q.question, { language: 'fr-FR', rate: 0.92 }); };
  useEffect(() => { if (parle) dire(); return () => { Speech.stop(); }; }, [q.question, parle]);

  function suivant(nouvelles: Record<string, string | null>) {
    const r = { ...toutes, ...nouvelles };
    setErreur(''); setV({}); setToutes(r); setChoisi(null);
    if (rang + 1 < c.questions.length) setRang(rang + 1); else repondre(r);
  }
  function valider() {
    if (pave) {
      const n = v[champ] ?? '';
      if (!n || (champ === 'phone' ? n.length < 8 : !Number(n))) return setErreur(champ === 'phone' ? 'Ce numéro est trop court.' : 'Tapez le montant pour continuer.');
      if (champ === 'promotion' && u === '%' && Number(n) > 95) return setErreur('Cette réduction est trop grande. Vérifiez-la.');
      return suivant({ [champ]: champ === 'phone' ? grouper(n, champ) : `${grouper(n, champ)} ${u}` });
    }
    const r = Object.fromEntries(Object.entries(v).map(([k, x]) => [k, x.trim()]).filter(([, x]) => x));
    if (Object.keys(r).length) suivant(r); else setErreur(q.facultatif ? 'Écrivez la réponse, ou touchez « Il n’y en a pas ».' : 'Écrivez la réponse pour continuer.');
  }
  return (
    <Clavier><Page fond={C.sable} tete={<Tete gauche={<Rond icone="croix" nom="Quitter cette annonce" onPress={quitter} fond={C.blanc} />} centre={c.questions.length > 1 ? <Etapes n={rang + 1} sur={c.questions.length} /> : null} droite={<Rond icone="son" nom="Écouter la question" onPress={dire} fond={C.or} />} />}
      bas={intention ? null : <View style={{ flexDirection: 'row', gap: 10 }}>{q.facultatif ? <Bouton ton="clair" titre="Il n’y en a pas" onPress={() => suivant(Object.fromEntries(q.champs.map((x) => [x, null])))} style={{ flex: 1, paddingHorizontal: 10 }} /> : null}<Bouton titre="Suivant" onPress={valider} style={{ flex: 1 }} /></View>}>
      <View style={{ gap: 8 }}><Titre>{q.champs.length > 1 && champ === 'price' ? 'Quel est le prix ?' : q.champs.length > 1 && champ === 'promotion' ? 'Quelle est la réduction ?' : q.question}</Titre>
        {q.entendu ? <Texte couleur={C.doux}>{`J’ai entendu « ${q.entendu} ». ${pave ? 'Tapez' : 'Écrivez'}-le vous-même pour être sûr.`}</Texte> : null}</View>
      {intention ? <ChoixIntention choisir={(x) => suivant({ intent: x })} />
        : pave ? <Pave champ={champ} valeur={v[champ] ?? ''} changer={(t) => { setErreur(''); setV({ [champ]: t }); }} unites={unites} unite={u} choisir={setUnite} />
          : q.champs.map((x, i) => <Saisie key={rang + x} champ={x} nomme={q.champs.length > 1} valeur={v[x] ?? ''} changer={(t) => setV({ ...v, [x]: t })} autoFocus={i === 0} returnKeyType="next" onSubmitEditing={valider} />)}
      {pave && q.champs.length > 1 ? <Lien titre={champ === 'price' ? 'C’est une réduction' : 'C’est un prix'} onPress={() => { setV({}); setErreur(''); setChoisi(q.champs.find((x) => x !== champ) ?? null); }} /> : null}
      {erreur ? <View accessibilityLiveRegion="assertive"><Texte fort couleur="#A32D12">{erreur}</Texte></View> : null}
      {actuel && !intention && rang === 0 ? <Lien titre={`Ce n’est pas « ${INTENTIONS[actuel][0].toLowerCase()} » ? Changer`} onPress={() => setType(true)} /> : null}
      <Feuille ouverte={type} titre="Que voulez-vous annoncer ?" fermer={() => setType(false)}><ChoixIntention actuelle={actuel} choisir={(x) => { setType(false); repondre({ intent: x }); }} /></Feuille>
    </Page></Clavier>
  );
}

export const Demonstration = ({ main }: { main?: () => void }) => (
  <View style={s.entendu}><Texte fort>Ceci est un exemple</Texte><Texte>Kpata AI n’est pas encore relié à son IA, il n’a donc pas compris votre voix.</Texte>{main ? <Lien titre="Faire ma vraie affiche en répondant à des questions" onPress={main} /> : null}</View>
);

/* Vérifier */
export function Verifier({ c, photo, voix, quitter, corriger, suite, main }: { c: Campagne; photo?: string; voix?: string; quitter: () => void; corriger: (v: Record<string, string | null>) => void; suite: () => void; main: () => void }) {
  const [champ, setChamp] = useState<string | null>(null);
  const [v, setV] = useState('');
  const exemple = estExemple(c), b = c.brief, fermer = () => setChamp(null);
  const vedette = b.intent === 'evenement' && b.event_name ? 'event_name' : b.product ? 'product' : b.business_name ? 'business_name' : 'event_name';
  const montants = ['promotion', 'price'].filter((x) => b[x]);
  const lignes = Object.keys(NOMS).filter((x) => b[x] && x !== vedette && !montants.includes(x)), vides = Object.keys(NOMS).filter((x) => !b[x]);
  const ouvrir = (x: string) => { if (!exemple) { setV(b[x] ?? ''); setChamp(x); } };
  return (
    <Page fond={C.creme} tete={<Tete gauche={<Rond icone="croix" nom="Quitter cette annonce" onPress={quitter} />} centre={<Etapes n={1} sur={3} />} />} bas={<Bouton titre="Oui, continuer" onPress={() => { vibrer(); suite(); }} />}>
      <View style={{ gap: 6 }}><Titre>Tout est juste ?</Titre>{exemple ? null : <Texte couleur={C.doux}>Touchez une ligne pour la corriger.</Texte>}</View>
      {exemple ? <Demonstration main={main} /> : null}
      <View style={s.vedette}>
        {photo ? <Image source={{ uri: photo }} style={{ width: 84, height: 84, borderRadius: 18 }} accessibilityIgnoresInvertColors /> : null}
        <View style={{ flex: 1, gap: 3 }}>
          <Pressable disabled={exemple} accessibilityRole="button" accessibilityHint="Toucher pour corriger" onPress={() => ouvrir(vedette)}><Titre t={26}>{(b[vedette] ?? '…').replace(/^./, (x) => x.toUpperCase())}</Titre></Pressable>
          {montants.map((x) => <Pressable key={x} disabled={exemple} accessibilityRole="button" accessibilityHint="Toucher pour corriger" onPress={() => ouvrir(x)}><Texte fort style={{ fontFamily: F.serre, fontSize: 29, lineHeight: 34 }}>{b[x]}</Texte></Pressable>)}
        </View>
        {exemple ? null : <Icone nom="crayon" />}
      </View>
      <View>
        {lignes.map((x) => (
          <Pressable key={x} disabled={exemple} accessibilityRole="button" accessibilityHint="Toucher pour corriger" onPress={() => ouvrir(x)} style={s.ligne}>
            <View style={{ flex: 1 }}><Texte petit couleur={C.doux}>{NOMS[x]}</Texte><Texte fort style={{ fontSize: 19, lineHeight: 25 }}>{x === 'intent' ? INTENTIONS[b[x]!][0] : b[x]}</Texte></View>
            {exemple ? null : <Icone nom="crayon" couleur={C.doux} taille={20} />}
          </Pressable>
        ))}
      </View>
      {vides.length && !exemple ? <Lien titre="Ajouter une information" onPress={() => setChamp('ajouter')} /> : null}
      {c.langue !== 'francais' && c.lecture.source ? (
        <View style={{ gap: 10 }}>
          {(c.lecture.alertes ?? []).map((a) => <View key={a} style={s.alerte}><Texte fort couleur="#6E1F0B">{a}</Texte></View>)}
          <View style={s.compris}><Texte petit couleur={C.doux}>Vous avez dit</Texte><Texte>{c.lecture.source}</Texte>
            <Texte petit couleur={C.doux} style={{ marginTop: 8 }}>J’ai compris en français</Texte><Texte>{c.lecture.francais || 'Rien : la traduction a échoué.'}</Texte></View>
        </View>
      ) : null}
      {voix ? <Relecture uri={voix} titre="Réécouter ma voix" ton="sable" /> : null}
      <Feuille ouverte={champ !== null} fermer={fermer} titre={champ === 'intent' ? 'Que voulez-vous annoncer ?' : champ === 'ajouter' ? 'Que voulez-vous ajouter ?' : NOMS[champ ?? ''] ?? ''}>
        {champ === 'intent' ? <ChoixIntention actuelle={b.intent} choisir={(x) => { fermer(); corriger({ intent: x }); }} />
          : champ === 'ajouter' ? <View style={{ gap: 9 }}>{vides.map((x) => <Bouton key={x} ton="sable" titre={NOMS[x]} onPress={() => ouvrir(x)} />)}</View>
            : champ ? <><Saisie key={champ} champ={champ} valeur={v} changer={setV} autoFocus />
              <Bouton titre="Enregistrer" onPress={() => { fermer(); if (v.trim() && v.trim() !== b[champ]) corriger({ [champ]: v.trim() }); }} />
              {b[champ] ? <Bouton ton="sable" titre="Enlever cette information" onPress={() => { fermer(); corriger({ [champ]: null }); }} /> : null}</> : null}
      </Feuille>
    </Page>
  );
}

export function Feuille({ ouverte, titre, fermer, children }: { ouverte: boolean; titre: string; fermer: () => void; children: React.ReactNode }) {
  const b = useSafeAreaInsets(), { height } = useWindowDimensions();
  return (
    <Modal visible={ouverte} transparent animationType="slide" onRequestClose={fermer} statusBarTranslucent navigationBarTranslucent>
      <Clavier>
        <Pressable accessibilityLabel="Fermer" onPress={fermer} style={{ flex: 1, minHeight: 60, backgroundColor: '#211A10A6' }} />
        <View style={{ backgroundColor: '#211A10A6' }}><View style={[s.feuille, { maxHeight: height * 0.78 }]}>
          <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={{ padding: 22, paddingBottom: b.bottom + 24, gap: 16 }}><Titre petit>{titre}</Titre>{children}</ScrollView>
        </View></View>
      </Clavier>
    </Modal>
  );
}

/* Photo */
export function Photo({ photo, exemple, choisir, retour, suite }: { photo?: string; exemple?: boolean; choisir: (uri?: string) => void; retour: () => void; suite: () => void }) {
  const { width } = useWindowDimensions(), t = Math.min(width - 44, 420);
  const [erreur, setErreur] = useState('');
  async function prendre(camera: boolean) {
    setErreur('');
    const o: ImagePicker.ImagePickerOptions = { mediaTypes: ['images'], quality: 0.85, allowsEditing: true, aspect: [1, 1] };
    try {
      if (camera && !(await ImagePicker.requestCameraPermissionsAsync()).granted) return setErreur('Kpata AI n’a pas accès à l’appareil photo. Autorisez-le dans les réglages du téléphone.');
      const r = camera ? await ImagePicker.launchCameraAsync(o) : await ImagePicker.launchImageLibraryAsync(o);
      if (!r.canceled) choisir(r.assets[0].uri);
    } catch { setErreur('La photo n’a pas pu être ouverte. Réessayez.'); }
  }
  return (
    <Page fond={C.creme} tete={<Tete gauche={<Rond icone="retour" nom="Retour" onPress={retour} />} centre={<Etapes n={2} sur={3} />} />}
      bas={<><Bouton titre={photo || exemple ? 'Continuer' : 'Continuer sans photo'} onPress={suite} />{photo ? <Bouton ton="sable" titre="Enlever la photo" onPress={() => choisir(undefined)} /> : null}</>}>
      <Titre>Montrez votre produit</Titre>
      <View style={{ width: t, height: t * 0.96, alignSelf: 'center', borderRadius: 30, overflow: 'hidden', backgroundColor: C.or, alignItems: 'center', justifyContent: 'center' }}>
        {photo ? <Image source={{ uri: photo }} style={{ width: '100%', height: '100%' }} accessibilityLabel="Votre photo" />
          : <Image source={exemple ? require('../assets/motifs/sandales.png') : require('../assets/motifs/rosace.png')} style={{ width: t * 0.7, height: t * 0.7 }} aria-hidden />}
      </View>
      <View style={{ flexDirection: 'row', gap: 10 }}><Bouton ton="sable" icone="photo" titre="Photo" onPress={() => prendre(true)} style={{ flex: 1 }} /><Bouton ton="sable" icone="galerie" titre="Galerie" onPress={() => prendre(false)} style={{ flex: 1 }} /></View>
      {erreur ? <Texte fort couleur="#A32D12">{erreur}</Texte> : <Texte centre couleur={C.doux}>Posez le produit seul, devant un fond simple et en pleine lumière.</Texte>}
    </Page>
  );
}

/* Style */
export function ChoixStyle({ f, choisir, retour, suite, mot = 'Créer mon affiche' }: { f: Fiche; choisir: (s: Style) => void; retour: () => void; suite: () => void; mot?: string }) {
  const { width, height } = useWindowDimensions(), b = useSafeAreaInsets();
  const l = Math.min(width - 62, (height - b.top - b.bottom - 384) / 1.25, 420);
  return (
    <Page fond={C.creme} tete={<Tete gauche={<Rond icone="retour" nom="Retour" onPress={retour} />} centre={<Etapes n={3} sur={3} />} />} bas={<Bouton titre={mot} onPress={() => { vibrer(); suite(); }} />}>
      <Titre>Choisissez votre style</Titre>
      <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center' }}><View style={s.ombre}><View style={{ borderRadius: 20, overflow: 'hidden' }}><Affiche brief={f.brief} style={f.style} photo={f.photo} exemple={f.exemple} largeur={Math.max(l, 170)} /></View></View></View>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -22, flexGrow: 0 }} contentContainerStyle={{ paddingHorizontal: 22, paddingVertical: 6, gap: 12 }} accessibilityRole="radiogroup">
        {STYLES.map(([k, nom]) => (
          <Pressable key={k} accessibilityRole="radio" accessibilityLabel={`Style ${nom}`} accessibilityState={{ checked: k === f.style }} onPress={() => { Haptics.selectionAsync().catch(() => {}); choisir(k); }} style={{ alignItems: 'center', gap: 5 }}>
            <View style={{ padding: 3, borderRadius: 16, borderWidth: 3, borderColor: k === f.style ? C.terre : 'transparent' }}><View style={{ borderRadius: 10, overflow: 'hidden' }} importantForAccessibility="no-hide-descendants"><Affiche brief={f.brief} style={k} photo={f.photo} exemple={f.exemple} largeur={72} /></View></View>
            <Texte petit fort>{nom}</Texte>
          </Pressable>
        ))}
      </ScrollView>
    </Page>
  );
}

/* Affiche prête */
export function Prete({ f, fermer, modifier, partager, enregistrer }: { f: Fiche; fermer: () => void; modifier: () => void; partager: () => void; enregistrer: () => Promise<string> }) {
  const { width, height } = useWindowDimensions(), b = useSafeAreaInsets(), calme = useCalme();
  const v = useRef(new Animated.Value(0)).current;
  const [mot, setMot] = useState('Enregistrer dans le téléphone');
  const l = Math.min(width * 0.7, (height - b.top - b.bottom - 330) / 1.25, 400);
  useEffect(() => {
    Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => {});
    if (calme) v.setValue(1); else Animated.timing(v, { toValue: 1, duration: 800, easing: Easing.out(Easing.back(1.5)), useNativeDriver: true }).start();
  }, [calme, v]);
  return (
    <View style={{ flex: 1, backgroundColor: C.nuit }}>
      <Confettis largeur={width} hauteur={height} />
      <Page fond="transparent" defile={false} tete={<Tete gauche={<Rond icone="croix" nom="Fermer" onPress={fermer} couleur={C.creme} fond={C.brun} />} droite={f.exemple ? undefined : <Rond icone="crayon" nom="Modifier" onPress={modifier} couleur={C.creme} fond={C.brun} />} />}
        bas={<><Bouton ton="or" icone="partage" titre="Partager" onPress={partager} /><Bouton ton="brun" icone="bas" titre={mot} onPress={async () => { setMot('Un instant…'); setMot(await enregistrer()); }} /></>}>
        <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', gap: 22 }}>
          <Animated.View style={{ borderRadius: 24, borderWidth: 8, borderColor: C.creme, overflow: 'hidden', transform: [{ scale: v.interpolate({ inputRange: [0, 1], outputRange: [0.3, 1] }) }, { rotate: v.interpolate({ inputRange: [0, 1], outputRange: ['14deg', '-3deg'] }) }] }}>
            <Affiche brief={f.brief} style={f.style} photo={f.photo} exemple={f.exemple} largeur={Math.max(l, 180)} />
          </Animated.View>
          <Titre centre petit couleur={C.creme}>{f.exemple ? 'Voici une affiche d’exemple' : 'Votre affiche est prête !'}</Titre>
        </View>
      </Page>
    </View>
  );
}

/* Partager */
export function Partage({ f, format, choisir, fermer, envoyer, client, copier }: { f: Fiche; format: Format; choisir: (x: Format) => void; fermer: () => void; envoyer: () => Promise<void>; client: () => void; copier: () => void }) {
  const [occupe, setOccupe] = useState(false), [copie, setCopie] = useState(false);
  const { height } = useWindowDimensions();
  const Ligne = ({ icone, titre, aide, onPress }: { icone: string; titre: string; aide: string; onPress: () => void }) => (
    <Pressable accessibilityRole="button" onPress={onPress} style={{ flexDirection: 'row', alignItems: 'center', gap: 13, minHeight: 62 }}>
      <View style={{ width: 48, height: 48, borderRadius: 16, backgroundColor: C.sable, alignItems: 'center', justifyContent: 'center' }}><Icone nom={icone} /></View>
      <View style={{ flex: 1 }}><Texte fort style={{ fontSize: 18 }}>{titre}</Texte><Texte petit couleur={C.doux}>{aide}</Texte></View><Icone nom="suite" couleur={C.doux} taille={20} />
    </Pressable>
  );
  return (
    <Page fond={C.creme} tete={<Tete gauche={<Rond icone="croix" nom="Fermer" onPress={fermer} />} />} bas={<Bouton ton="or" icone="partage" titre={occupe ? 'Un instant…' : 'Envoyer l’affiche'} onPress={async () => { if (occupe) return; setOccupe(true); await envoyer(); setOccupe(false); }} />}>
      <Titre>Partager</Titre>
      <View style={{ flexDirection: 'row', gap: 8, backgroundColor: C.sable, borderRadius: 24, padding: 6 }} accessibilityRole="radiogroup">
        {(Object.keys(FORMATS) as Format[]).reverse().map((k) => (
          <Pressable key={k} accessibilityRole="radio" accessibilityState={{ checked: k === format }} onPress={() => choisir(k)} style={{ flex: 1, minHeight: 50, borderRadius: 18, alignItems: 'center', justifyContent: 'center', backgroundColor: k === format ? C.or : 'transparent' }}><Texte fort>{k === 'statut' ? 'Statut' : FORMATS[k]}</Texte></Pressable>
        ))}
      </View>
      <View style={{ height: Math.max(230, Math.min(330, height * 0.36)), alignItems: 'center', justifyContent: 'center' }}><View style={s.ombre}><View style={{ borderRadius: 14, overflow: 'hidden' }}><Affiche brief={f.brief} style={f.style} format={format} photo={f.photo} exemple={f.exemple} largeur={Math.max(230, Math.min(330, height * 0.36)) * (360 / { carre: 400, portrait: 450, statut: 640 }[format])} /></View></View></View>
      <View style={s.compris}><Texte petit fort couleur={C.doux}>Texte à publier</Texte><Texte>{f.texte}</Texte></View>
      <View><Ligne icone="copie" titre={copie ? 'Texte copié' : 'Copier le texte'} aide="Pour le coller sous l’affiche" onPress={() => { copier(); setCopie(true); }} /><Ligne icone="bulle" titre="Écrire à un client" aide="Ouvre WhatsApp avec le texte" onPress={client} /></View>
    </Page>
  );
}

/* Problème, et voix gardée quand il n'y a pas de réseau */
export const Probleme = ({ message, reessayer, accueil }: { message: string; reessayer?: () => void; accueil: () => void }) => (
  <Page fond={C.creme} bas={<>{reessayer ? <Bouton titre="Réessayer" onPress={reessayer} /> : null}<Bouton ton={reessayer ? 'sable' : 'nuit'} titre="Retour à l’accueil" onPress={accueil} /></>}>
    <View accessibilityLiveRegion="assertive" style={{ flex: 1, justifyContent: 'center', gap: 12 }}><Titre>Ça n’a pas marché</Titre><Texte>{message}</Texte></View>
  </Page>
);
export const Gardee = ({ voix, reessayer, accueil }: { voix: string; reessayer: () => void; accueil: () => void }) => (
  <Page fond={C.or} tete={<Tete gauche={<Rond icone="croix" nom="Retour à l’accueil" onPress={accueil} fond={C.nuit} couleur={C.creme} />} />} bas={<><Bouton titre="Réessayer maintenant" onPress={reessayer} /><Relecture uri={voix} titre="Réécouter ma voix" ton="miel" /></>}>
    <View accessibilityLiveRegion="assertive" style={{ flex: 1, justifyContent: 'center', gap: 16 }}>
      <View style={{ height: 180, borderRadius: 30, backgroundColor: C.nuit, overflow: 'hidden', justifyContent: 'center' }}><Image source={require('../assets/motifs/carte.png')} resizeMode="contain" style={{ width: '104%', height: 150, marginLeft: '-2%' }} aria-hidden /></View>
      <Titre t={38}>Votre voix est bien gardée</Titre><Texte style={{ fontSize: 18, lineHeight: 26 }}>Il n’y a pas de réseau. Votre annonce vous attend à l’accueil : renvoyez-la quand il revient.</Texte>
    </View>
  </Page>
);

const s = StyleSheet.create({
  zone: { fontFamily: F.moyen, fontSize: 19, lineHeight: 27, color: C.nuit, backgroundColor: C.blanc, borderWidth: 2, borderColor: C.trait, borderRadius: 18, padding: 16, minHeight: 190, textAlignVertical: 'top' },
  entendu: { backgroundColor: C.miel, borderRadius: 18, padding: 15, gap: 3 },
  vedette: { flexDirection: 'row', alignItems: 'center', gap: 14, backgroundColor: C.or, borderRadius: 24, padding: 16, minHeight: 104 },
  compris: { backgroundColor: C.sable, borderRadius: 18, padding: 15, gap: 3 },
  alerte: { backgroundColor: '#F9DDCF', borderRadius: 16, padding: 14 },
  ligne: { minHeight: 64, flexDirection: 'row', alignItems: 'center', gap: 14, paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: C.trait },
  feuille: { backgroundColor: C.creme, borderTopLeftRadius: 30, borderTopRightRadius: 30, overflow: 'hidden' },
  ombre: { borderRadius: 20, backgroundColor: C.creme, elevation: 10, shadowColor: '#5A3A00', shadowOpacity: 0.28, shadowRadius: 20, shadowOffset: { width: 0, height: 12 } },
});
