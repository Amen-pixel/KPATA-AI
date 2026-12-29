import { useFonts } from 'expo-font';
import { StatusBar } from 'expo-status-bar';
import { useCallback, useEffect, useRef, useState } from 'react';
import { BackHandler, View } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { adresse, Campagne, confirmer, creer, estExemple, lireServeur, repondre } from './src/api';
import { Accueil, Attente, Ecrire, Historique, Pret, Probleme, Questions, Serveur, Verifier } from './src/ecrans';
import { effacer, garder, lister, Souvenir } from './src/souvenirs';
import { C } from './src/theme';
import Voix from './src/Voix';

type Vue =
  | { nom: 'chargement' | 'accueil' | 'serveur' | 'voix' | 'ecrire' | 'historique' | 'campagne' }
  | { nom: 'attente'; phrases: string[] }
  | { nom: 'probleme'; message: string; reessayer?: () => void };

export default function App() {
  const [polices] = useFonts({ 'Archivo-Moyen': require('./assets/Archivo-Moyen.ttf'), 'Archivo-Fort': require('./assets/Archivo-Fort.ttf') });
  const [vue, setVue] = useState<Vue>({ nom: 'chargement' });
  const [langue, setLangue] = useState('yoruba');
  const [c, setC] = useState<Campagne | null>(null);
  const [affiches, setAffiches] = useState<Souvenir[]>([]);
  const demande = useRef(0);

  useEffect(() => {
    lireServeur().then(() => setVue({ nom: 'accueil' }));
    lister().then(setAffiches);
  }, []);

  const accueil = useCallback(() => {
    demande.current++; // une réponse qui arrive après l'abandon est ignorée
    setC(null);
    setVue({ nom: 'accueil' });
  }, []);

  useEffect(() => {
    const e = BackHandler.addEventListener('hardwareBackPress', () => {
      if (vue.nom === 'accueil' || vue.nom === 'chargement') return false;
      accueil();
      return true;
    });
    return () => e.remove();
  }, [vue.nom, accueil]);

  async function lancer(phrases: string[], action: () => Promise<Campagne>) {
    const moi = ++demande.current;
    setVue({ nom: 'attente', phrases });
    try {
      const r = await action();
      if (moi !== demande.current) return;
      setC(r);
      if (r.etat === 'BLOQUEE') {
        return setVue({ nom: 'probleme', message: 'L’affiche contenait une erreur, Kpata AI ne l’a pas gardée. ' + r.problemes.join(' ') });
      }
      setVue({ nom: 'campagne' });
      if (r.etat === 'LIVREE' && !estExemple(r)) garder(r).then(lister).then(setAffiches).catch(() => {});
    } catch (e: any) {
      if (moi === demande.current) setVue({ nom: 'probleme', message: e.message, reessayer: () => lancer(phrases, action) });
    }
  }

  const demarrer = (entree: { audio?: string; texte?: string }) => lancer(
    !adresse() ? ['Je prépare un exemple'] : langue === 'francais' && entree.texte ? ['Je lis votre annonce', 'Je prépare les questions']
      : [entree.audio ? 'J’écoute votre annonce' : 'Je lis votre annonce', 'Je traduis en français', 'Je cherche le prix, le lieu et le jour', 'J’ai presque fini'],
    () => creer(langue, entree));
  const corriger = (v: Record<string, string | null>) => lancer(['Je vérifie'], () => repondre(c!.id, v));
  const probleme = (message: string, reessayer?: () => void) => setVue({ nom: 'probleme', message, reessayer });

  if (!polices || vue.nom === 'chargement') return <View style={{ flex: 1, backgroundColor: C.or }} />;
  const sombre = vue.nom === 'voix' || vue.nom === 'attente';
  return (
    <SafeAreaProvider>
      <StatusBar style={sombre ? 'light' : 'dark'} />
      {vue.nom === 'accueil' && <Accueil langue={langue} choisir={setLangue} parler={() => setVue({ nom: 'voix' })} ecrire={() => setVue({ nom: 'ecrire' })}
        historique={affiches.length ? () => setVue({ nom: 'historique' }) : undefined} reglage={() => setVue({ nom: 'serveur' })} />}
      {vue.nom === 'serveur' && <Serveur fini={accueil} retour={accueil} />}
      {vue.nom === 'voix' && <Voix retour={accueil} envoyer={(audio) => demarrer({ audio })} probleme={(m) => probleme(m, () => setVue({ nom: 'voix' }))} />}
      {vue.nom === 'ecrire' && <Ecrire retour={accueil} envoyer={(texte) => demarrer({ texte })} />}
      {vue.nom === 'attente' && <Attente phrases={vue.phrases} />}
      {vue.nom === 'campagne' && c?.etat === 'A_COMPLETER' && <Questions key={JSON.stringify(c.brief)} c={c} quitter={accueil} repondre={corriger} />}
      {vue.nom === 'campagne' && c?.etat === 'A_CONFIRMER' && <Verifier c={c} quitter={accueil} corriger={corriger}
        creer={(photo) => lancer(['Je dessine votre affiche', 'Je relis le prix et le numéro'], () => confirmer(c.id, photo))} />}
      {vue.nom === 'campagne' && c?.etat === 'LIVREE' && <Pret c={c} corriger={() => corriger({})} nouvelle={accueil} probleme={(m) => probleme(m, () => setVue({ nom: 'campagne' }))} />}
      {vue.nom === 'historique' && <Historique liste={affiches} retour={accueil} effacer={async () => { await effacer(); setAffiches([]); accueil(); }} />}
      {vue.nom === 'probleme' && <Probleme message={vue.message} reessayer={vue.reessayer} accueil={accueil} />}
    </SafeAreaProvider>
  );
}
