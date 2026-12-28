import AsyncStorage from '@react-native-async-storage/async-storage';
import { Directory, File, Paths } from 'expo-file-system';
import { Platform } from 'react-native';
import { adresseAffiche, Campagne, estExemple, imageExemple } from './api';

/** « Mes affiches » : gardées sur ce téléphone seulement. */
export type Souvenir = { id: string; nom: string; uri: string };
const MAX = 20;

export async function lister(): Promise<Souvenir[]> {
  try {
    return JSON.parse((await AsyncStorage.getItem('affiches')) ?? '[]');
  } catch {
    return [];
  }
}

export async function telecharger(c: Campagne, format: string): Promise<string> {
  if (Platform.OS === 'web') return adresseAffiche(c.id, format);
  const f = new File(Paths.cache, `kpata_${format}_${Date.now()}.png`);
  if (estExemple(c)) {
    f.write(Uint8Array.from(atob(imageExemple(format)), (x) => x.charCodeAt(0)));
    return f.uri;
  }
  return (await File.downloadFileAsync(adresseAffiche(c.id, format), f)).uri;
}

export async function garder(c: Campagne) {
  let uri = await telecharger(c, 'portrait');
  if (Platform.OS !== 'web') {
    const dossier = new Directory(Paths.document, 'affiches');
    if (!dossier.exists) dossier.create();
    const copie = new File(dossier, `${c.id}_${Date.now()}.png`);
    await new File(uri).copy(copie);
    uri = copie.uri;
  }
  const avant = await lister();
  const liste = [{ id: c.id, nom: c.brief.product ?? c.brief.event_name ?? 'Affiche', uri }, ...avant.filter((x) => x.id !== c.id)];
  await AsyncStorage.setItem('affiches', JSON.stringify(liste.slice(0, MAX)));
  [...avant.filter((x) => x.id === c.id), ...liste.slice(MAX)].forEach(jeter);
}

function jeter(s: Souvenir) {
  if (Platform.OS === 'web') return;
  try {
    const f = new File(s.uri);
    if (f.exists) f.delete();
  } catch { /* déjà partie */ }
}

export async function effacer() {
  (await lister()).forEach(jeter);
  await AsyncStorage.removeItem('affiches');
}
