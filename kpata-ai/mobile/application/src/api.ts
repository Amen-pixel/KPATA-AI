import AsyncStorage from '@react-native-async-storage/async-storage';
import { fetch } from 'expo/fetch';
import { File } from 'expo-file-system';
import { Platform } from 'react-native';
import exemple from './exemple.json';
import { estLocale, legende, suite } from './annonce';
import type { Brief } from './carnet';

export type Question = { champs: string[]; question: string; entendu: string | null; facultatif: boolean };
export type Campagne = {
  id: string; etat: 'A_COMPLETER' | 'A_CONFIRMER' | 'LIVREE' | 'BLOQUEE'; langue: string;
  brief: Record<string, string | null>;
  lecture: { source?: string; francais?: string; alertes?: string[] };
  questions: Question[]; texte: string | null; formats: string[]; problemes: string[];
};

/** Sans serveur, l'application montre une campagne d'exemple, toujours la même. */
const ID_EXEMPLE = 'exemple';
export const estExemple = (c: Campagne) => c.id === ID_EXEMPLE;
const montrer = async (c: unknown) => { await new Promise((r) => setTimeout(r, 1800)); return c as Campagne; };

let serveur = '';
export const adresse = () => serveur;

export async function lireServeur() {
  serveur = (await AsyncStorage.getItem('serveur').catch(() => null)) ?? process.env.EXPO_PUBLIC_KPATA_SERVEUR ?? '';
  return serveur;
}

/** Essaie l'adresse avant de la garder : une faute de frappe se voit tout de suite. */
export async function changerServeur(saisie: string) {
  let a = saisie.trim().replace(/\/+$/, '');
  if (!a) { // champ vide : retour à l'exemple
    serveur = '';
    await AsyncStorage.removeItem('serveur').catch(() => {});
    return;
  }
  // Une adresse du réseau de la maison (192.168…) n'a pas de https.
  if (!/^https?:\/\//i.test(a)) a = (/^(localhost|\d+\.\d+\.\d+\.\d+)/.test(a) ? 'http://' : 'https://') + a;
  let ok = false;
  try {
    const r = await fetch(a + '/api/etat');
    ok = r.ok && (await r.json()).ok === true;
  } catch { /* message ci-dessous */ }
  if (!ok) throw new Error('Kpata AI ne répond pas à cette adresse. Vérifiez-la, et vérifiez que le serveur est lancé.');
  serveur = a;
  await AsyncStorage.setItem('serveur', a).catch(() => {});
}

export class SansReseau extends Error { constructor() { super('Pas de connexion avec Kpata AI. Vérifiez internet, puis réessayez.'); } }
class Expiree extends Error { constructor() { super('Cette annonce a expiré. Recommencez.'); } }

async function appeler(chemin: string, options: { method: string; body?: any; headers?: Record<string, string> }): Promise<Campagne> {
  let r;
  try {
    r = await fetch(serveur + '/api' + chemin, options);
  } catch {
    throw new SansReseau();
  }
  const corps: any = await r.json().catch(() => ({}));
  if (r.status === 404) throw new Expiree();
  if (!r.ok) throw new Error(typeof corps.detail === 'string' ? corps.detail : 'Le service ne répond pas. Réessayez.');
  return corps;
}

async function joindre(f: FormData, nom: string, uri: string) {
  if (Platform.OS === 'web') f.append(nom, await (await globalThis.fetch(uri)).blob(), nom);
  else f.append(nom, new File(uri) as any);
}

export async function creer(langue: string, entree: { audio?: string; texte?: string }) {
  if (!serveur) return montrer(exemple);
  const f = new FormData();
  f.append('langue', langue);
  if (entree.audio) await joindre(f, 'audio', entree.audio);
  else f.append('texte', entree.texte ?? '');
  return appeler('/campagnes', { method: 'POST', body: f });
}

const json = (corps: unknown) => ({ method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corps) });

/** Rouvre une annonce gardée sur le téléphone : le serveur oublie tout après deux heures. */
export const reprendre = (langue: string, brief: Brief) => appeler('/reprendre', json({ langue, brief }));

/** `posees` : questions facultatives déjà posées, pour ne pas les répéter (annonce faite à la main). */
export async function repondre(c: Campagne, champs: Brief, posees: Set<string>): Promise<Campagne> {
  if (estLocale(c)) {
    Object.keys(champs).forEach((k) => posees.add(k));
    // Comme sur le serveur : une réduction s'écrit toujours avec un moins.
    const p = champs.promotion, propre = p && /^\d/.test(p) ? { ...champs, promotion: '-' + p } : champs;
    return suite({ ...c, brief: { ...c.brief, ...propre } }, posees);
  }
  try {
    return await appeler(`/campagnes/${c.id}/reponses`, json(champs));
  } catch (e) {
    if (e instanceof Expiree) return reprendre(c.langue, { ...c.brief, ...champs });
    throw e;
  }
}

/** Le serveur relit l'annonce une dernière fois et écrit le texte. L'affiche est dessinée sur le téléphone. */
export async function confirmer(c: Campagne): Promise<Campagne> {
  if (estLocale(c) || estExemple(c)) return { ...c, etat: 'LIVREE', texte: legende(c.brief) };
  try {
    return await appeler(`/campagnes/${c.id}/confirmer`, { method: 'POST' });
  } catch (e) {
    if (!(e instanceof Expiree)) throw e;
    const d = await reprendre(c.langue, c.brief);
    return d.etat === 'A_CONFIRMER' ? appeler(`/campagnes/${d.id}/confirmer`, { method: 'POST' }) : d;
  }
}
