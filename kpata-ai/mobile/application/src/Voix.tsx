import { RecordingPresets, requestRecordingPermissionsAsync, setAudioModeAsync, useAudioPlayer, useAudioPlayerStatus, useAudioRecorder, useAudioRecorderState } from 'expo-audio';
import { useKeepAwake } from 'expo-keep-awake';
import { useEffect, useRef, useState } from 'react';
import { View } from 'react-native';
import { Bouton, Page, Rond, Texte, Titre } from './composants';
import { C } from './theme';

const REGLAGES = { ...RecordingPresets.HIGH_QUALITY, numberOfChannels: 1, bitRate: 64000, isMeteringEnabled: true };
const BARRES = 34, MAX = 60;
const temps = (x: number) => `${Math.floor(x / 60)}:${String(Math.floor(x % 60)).padStart(2, '0')}`;

export default function Voix({ retour, envoyer, probleme }: { retour: () => void; envoyer: (uri: string) => void; probleme: (m: string) => void }) {
  useKeepAwake();
  const micro = useAudioRecorder(REGLAGES);
  const etat = useAudioRecorderState(micro, 90);
  const [uri, setUri] = useState<string | null>(null);
  const [barres, setBarres] = useState<number[]>([]);
  const arret = useRef(false);
  const secondes = (etat.durationMillis ?? 0) / 1000;

  async function commencer() {
    setUri(null);
    setBarres([]);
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
    setBarres((b) => [...b, Math.max(0.04, Math.min(1, ((etat.metering ?? -160) + 55) / 50))].slice(-BARRES));
    if (secondes >= MAX) finir();
  }, [etat.durationMillis]);

  return (
    <Page fond={C.vert} defile={false} tete={<Rond icone="retour" nom="Retour" onPress={retour} couleur={C.blanc} />}
      bas={uri ? <><Bouton ton="or" titre="Préparer mon affiche" onPress={() => envoyer(uri)} /><Bouton ton="contourClair" titre="Recommencer" onPress={commencer} /></>
        : <><Texte centre couleur={C.blanc}>Une seule annonce à la fois. Une minute au plus.</Texte><Bouton ton="or" titre="J’ai fini" onPress={finir} /></>}>
      <Titre couleur={C.blanc}>{uri ? 'C’est bien ça ?' : 'Je vous écoute'}</Titre>
      <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center', gap: 22 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', width: '100%', height: 170 }}>
          {Array.from({ length: BARRES }, (_, i) => (
            <View key={i} style={{ width: 6, borderRadius: 3, height: barres[i] === undefined ? 6 : 6 + barres[i] * 160, backgroundColor: barres[i] === undefined ? '#ffffff38' : C.or }} />
          ))}
        </View>
        {uri ? <Relecture uri={uri} /> : <Titre petit couleur={C.blanc}>{temps(secondes)}</Titre>}
      </View>
    </Page>
  );
}

function Relecture({ uri }: { uri: string }) {
  const lecteur = useAudioPlayer(uri);
  const etat = useAudioPlayerStatus(lecteur);
  return (
    <View style={{ width: 210 }}>
      <Bouton ton="clair" icone={etat.playing ? 'pause' : 'lecture'} titre={etat.playing ? 'Pause' : 'Réécouter'} onPress={async () => {
        if (etat.playing) return lecteur.pause();
        if (etat.didJustFinish || etat.currentTime >= etat.duration) await lecteur.seekTo(0);
        lecteur.play();
      }} />
    </View>
  );
}
