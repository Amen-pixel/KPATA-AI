import AsyncStorage from '@react-native-async-storage/async-storage';
import { fetch } from 'expo/fetch';
import { File } from 'expo-file-system';
import { Platform } from 'react-native';

export type Question = { champs: string[]; question: string; entendu: string | null; facultatif: boolean };
export type Campagne = {
  id: string; etat: 'A_COMPLETER' | 'A_CONFIRMER' | 'LIVREE' | 'BLOQUEE'; langue: string;
  brief: Record<string, string | null>;
  lecture: { source?: string; francais?: string; alertes?: string[] };
  questions: Question[]; texte: string | null; formats: string[]; problemes: string[];
};

let serveur = '';
export const adresse = () => serveur;

export async function lireServeur() {
  serveur = (await AsyncStorage.getItem('serveur').catch(() => null)) ?? process.env.EXPO_PUBLIC_KPATA_SERVEUR ?? '';
  return serveur;
}

/** Essaie l'adresse avant de la garder : une faute de frappe se voit tout de suite. */
export async function changerServeur(saisie: string) {
  let a = saisie.trim().replace(/\/+$/, '');
  if (!a) throw new Error('Collez l’adresse du serveur.');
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

async function appeler(chemin: string, options: { method: string; body?: any; headers?: Record<string, string> }): Promise<Campagne> {
  let r;
  try {
    r = await fetch(serveur + '/api' + chemin, options);
  } catch {
    throw new Error('Pas de connexion avec Kpata AI. Vérifiez internet, puis réessayez.');
  }
  const corps: any = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof corps.detail === 'string' ? corps.detail : 'Le service ne répond pas. Réessayez.');
  return corps;
}

async function joindre(f: FormData, nom: string, uri: string) {
  if (Platform.OS === 'web') f.append(nom, await (await globalThis.fetch(uri)).blob(), nom);
  else f.append(nom, new File(uri) as any);
}

export async function creer(langue: string, entree: { audio?: string; texte?: string }) {
  const f = new FormData();
  f.append('langue', langue);
  if (entree.audio) await joindre(f, 'audio', entree.audio);
  else f.append('texte', entree.texte ?? '');
  return appeler('/campagnes', { method: 'POST', body: f });
}

export const repondre = (id: string, champs: Record<string, string | null>) =>
  appeler(`/campagnes/${id}/reponses`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(champs) });

export async function confirmer(id: string, photo?: string) {
  const f = new FormData();
  f.append('origine', 'mobile');
  if (photo) await joindre(f, 'photo', photo);
  return appeler(`/campagnes/${id}/confirmer`, { method: 'POST', body: f });
}

export const adresseAffiche = (id: string, format: string) => `${serveur}/api/campagnes/${id}/affiches/${format}.png`;
