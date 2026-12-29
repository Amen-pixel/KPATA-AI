import AsyncStorage from '@react-native-async-storage/async-storage';
import { Directory, File, Paths } from 'expo-file-system';
import { Platform } from 'react-native';
import type { Style } from './Affiche';

/** Tout ce que le téléphone garde. Rien de ceci n'est envoyé au serveur sans une action du commerçant. */
export type Brief = Record<string, string | null>;
export type Commerce = { nom: string; metier: string; lieu: string; tel: string; logo?: string };
export type Reglages = { langue: string; style: Style; parle: boolean };
export type Fiche = { id: string; brief: Brief; texte: string; langue: string; style: Style; photo?: string; exemple?: boolean; le: string };
export type EnAttente = { audio: string; langue: string };

const MAX = 40;
export const VIDE: Commerce = { nom: '', metier: '', lieu: '', tel: '' };
export const DEPART: Reglages = { langue: 'yoruba', style: 'pagne', parle: false };

async function lire<T>(cle: string, defaut: T): Promise<T> {
  try {
    const v = await AsyncStorage.getItem(cle);
    return v ? JSON.parse(v) : defaut;
  } catch {
    return defaut;
  }
}
const ecrire = (cle: string, v: unknown) => AsyncStorage.setItem(cle, JSON.stringify(v)).catch(() => {});

export const lireCarnet = async () => ({
  commerce: await lire<Commerce | null>('commerce', null),
  reglages: { ...DEPART, ...(await lire<Partial<Reglages>>('reglages', {})) },
  fiches: await lire<Fiche[]>('fiches', []),
  attente: await lire<EnAttente | null>('attente', null),
});
export const garderCommerce = (c: Commerce) => ecrire('commerce', c);
export const garderReglages = (r: Reglages) => ecrire('reglages', r);
export const garderAttente = (a: EnAttente | null) => (a ? ecrire('attente', a) : AsyncStorage.removeItem('attente').catch(() => {}));

/** Ajoute ou remplace une fiche. Les photos des fiches qui partent sont effacées. */
export function ranger(fiches: Fiche[], f: Fiche): Fiche[] {
  const liste = [f, ...fiches.filter((x) => x.id !== f.id)];
  const restent = liste.slice(0, MAX);
  nettoyer([...liste.slice(MAX), ...fiches.filter((x) => x.id === f.id)], restent);
  ecrire('fiches', restent);
  return restent;
}
export function enlever(fiches: Fiche[], id: string): Fiche[] {
  const restent = fiches.filter((x) => x.id !== id);
  nettoyer(fiches.filter((x) => x.id === id), restent);
  ecrire('fiches', restent);
  return restent;
}
function nettoyer(parties: Fiche[], restent: Fiche[]) {
  const utiles = new Set(restent.map((x) => x.photo));
  parties.forEach((x) => x.photo && !utiles.has(x.photo) && jeter(x.photo));
}

/** Copie un fichier temporaire (photo, voix) dans le dossier de l'application. */
export async function conserver(uri: string, dossier: string, ext: string) {
  if (Platform.OS === 'web') return uri;
  const d = new Directory(Paths.document, dossier);
  if (!d.exists) d.create();
  const copie = new File(d, `${Date.now()}.${ext}`);
  await new File(uri).copy(copie);
  return copie.uri;
}
export function jeter(uri: string) {
  if (Platform.OS === 'web') return;
  try {
    const f = new File(uri);
    if (f.exists) f.delete();
  } catch { /* déjà parti */ }
}
export async function toutEffacer(fiches: Fiche[], commerce: Commerce | null, attente: EnAttente | null) {
  [...fiches.map((x) => x.photo), commerce?.logo, attente?.audio].forEach((u) => u && jeter(u));
  await AsyncStorage.multiRemove(['fiches', 'commerce', 'reglages', 'attente']).catch(() => {});
}
