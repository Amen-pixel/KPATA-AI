import { RecordingPresets, requestRecordingPermissionsAsync, setAudioModeAsync, useAudioPlayer, useAudioPlayerStatus, useAudioRecorder, useAudioRecorderState } from 'expo-audio';
import { useKeepAwake } from 'expo-keep-awake';
import { useEffect, useRef, useState } from 'react';
import { Animated, Image, View } from 'react-native';
import { Bouton, Page, Rond, Tete, Texte, Titre } from './composants';
import { C } from './theme';

const REGLAGES = { ...RecordingPresets.HIGH_QUALITY, numberOfChannels: 1, bitRate: 64000, isMeteringEnabled: true };
const MAX = 60;
const temps = (x: number) => `${Math.floor(x / 60)}:${String(Math.floor(x % 60)).padStart(2, '0')}`;

export default function Voix({ langue, aide, retour, envoyer, probleme }: { langue: string; aide: string; retour: () => void; envoyer: (uri: string) => void; probleme: (m: string) => void }) {
  useKeepAwake();
  const micro = useAudioRecorder(REGLAGES);
  const etat = useAudioRecorderState(micro, 90);
  const [uri, setUri] = useState<string | null>(null);
  const [niveau, setNiveau] = useState(0.3);
  const arret = useRef(false);
  const secondes = (etat.durationMillis ?? 0) / 1000;

  async function commencer() {
    setUri(null);
    arret.current = false;
    try {
      if (!(await requestRecordingPermissionsAsync()).granted) {
        return probleme('Kpata AI n’a pas accès au micro. Autorisez-le dans les réglages du téléphone, ou écrivez votre annonce.');
      }
      await setAudioModeAsync({ allowsRecording: true, playsInSilentMode: true });
      await micro.prepareToRecordAsync();
      micro.record();
    } catch {
      probleme('L’enregistrement n’a pas pu commencer. Réessayez.');
    }
  }

  async function finir() {
    if (arret.current) return;
    arret.current = true;
    try {
      await micro.stop();
      await setAudioModeAsync({ allowsRecording: false, playsInSilentMode: true });
      if (!micro.uri) throw new Error();
      setUri(micro.uri);
    } catch {
      probleme('L’enregistrement n’a pas marché. Réessayez.');
    }
  }

  useEffect(() => { commencer(); }, []);
  useEffect(() => {
    if (!etat.isRecording) return;
    // Le micro donne des décibels : -55 pour le silence, 0 pour très fort.
    setNiveau(Math.max(0.05, Math.min(1, ((etat.metering ?? -160) + 52) / 42)) + (Math.floor(secondes * 11) % 2) * 0.02);
    if (secondes >= MAX) finir();
  }, [etat.durationMillis]);

  return (
    <Page fond={C.nuit} defile={false} tete={<Tete gauche={<Rond icone="croix" nom="Arrêter et revenir" onPress={retour} couleur={C.creme} fond={C.brun} />} centre={<Texte fort couleur={C.or}>{langue}</Texte>} droite={<Texte fort couleur={C.creme} style={{ width: 48, textAlign: 'right' }}>{uri ? '' : temps(secondes)}</Texte>} />}
      bas={uri ? <><Bouton ton="or" titre="Préparer mon affiche" onPress={() => envoyer(uri)} /><Bouton ton="brun" titre="Recommencer" onPress={commencer} /></>
        : <View style={{ alignItems: 'center', gap: 12, paddingBottom: 8 }}><Rond icone="arret" nom="J’ai fini de parler" onPress={finir} fond={C.or} t={92} /><Texte fort couleur={C.creme} style={{ fontSize: 19 }}>J’ai fini</Texte></View>}>
      <View style={{ gap: 9 }}><Titre couleur={C.creme} t={40}>{uri ? 'C’est bien ça ?' : 'Je vous écoute'}</Titre><Texte couleur={C.lait} style={{ fontSize: 18, lineHeight: 25 }}>{uri ? 'Réécoutez avant d’envoyer.' : aide}</Texte></View>
      <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center', gap: 26 }}>
        <Onde niveau={uri ? -1 : etat.isRecording ? niveau : 0.25} />
        {uri ? <Relecture uri={uri} /> : null}
      </View>
    </Page>
  );
}

/** La voix en pagne : chaque barre est une bande de motifs, et les plus fortes sont au centre. */
const BANDES = [require('../assets/motifs/barre0.png'), require('../assets/motifs/barre1.png'), require('../assets/motifs/barre2.png'), require('../assets/motifs/barre3.png'), require('../assets/motifs/barre4.png'), require('../assets/motifs/barre5.png'), require('../assets/motifs/barre6.png'), require('../assets/motifs/barre7.png'), require('../assets/motifs/barre8.png')];
const TAILLES = [4, 7, 9, 5, 6, 8, 5, 7, 4], LB = 32;
function Onde({ niveau }: { niveau: number }) {
  const v = useRef(BANDES.map(() => new Animated.Value(0.3))).current, passe = useRef(BANDES.map(() => 0.3));
  useEffect(() => {
    if (niveau < 0) { [0.5, 0.65, 0.8, 0.7, 0.85, 1, 0.75, 0.7, 0.5].forEach((x, i) => Animated.timing(v[i], { toValue: x, duration: 350, useNativeDriver: true }).start()); return; }
    // Le son part du centre et s'éloigne vers les bords.
    const p = passe.current;
    for (let i = 0; i < 4; i++) { p[i] = p[i + 1]; p[8 - i] = p[7 - i]; }
    p[4] = niveau;
    Animated.parallel(v.map((x, i) => Animated.timing(x, { toValue: Math.max(0.22, Math.min(1, p[i])), duration: 110, useNativeDriver: true }))).start();
  }, [niveau, v]);
  return (
    <View style={{ height: LB * 9, flexDirection: 'row', alignItems: 'center', gap: 8 }} aria-hidden>
      {BANDES.map((b, i) => <Animated.View key={i} style={{ width: LB, height: LB * TAILLES[i], borderRadius: LB / 2, overflow: 'hidden', transform: [{ scaleY: v[i] }] }}><Image source={b} style={{ width: LB, height: LB * TAILLES[i] }} /></Animated.View>)}
    </View>
  );
}

export function Relecture({ uri, titre = 'Réécouter', ton = 'brun' }: { uri: string; titre?: string; ton?: 'brun' | 'sable' | 'miel' }) {
  const lecteur = useAudioPlayer(uri);
  const etat = useAudioPlayerStatus(lecteur);
  return (
    <View style={{ minWidth: 210 }}>
      <Bouton ton={ton} icone={etat.playing ? 'pause' : 'lecture'} titre={etat.playing ? 'Pause' : titre} onPress={async () => {
        if (etat.playing) return lecteur.pause();
        if (etat.didJustFinish || etat.currentTime >= etat.duration) await lecteur.seekTo(0);
        lecteur.play();
      }} />
    </View>
  );
}
