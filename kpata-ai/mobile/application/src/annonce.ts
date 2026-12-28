import type { Campagne, Question } from './api';
import type { Brief, Commerce } from './carnet';

/** Une annonce faite à la main, sans serveur : les mêmes questions, et rien n'est deviné. */
export const LOCALE = 'main-';
export const estLocale = (c: { id: string }) => c.id.startsWith(LOCALE);
export const QUESTIONS: Record<string, string> = {
  intent: 'Que voulez-vous annoncer ?', product: 'Quel produit ou service ?', event_name: 'Comment s’appelle l’événement ?',
  price: 'Quel est le prix ?', promotion: 'Quelle est la réduction ?', start_date: 'Quel jour ça commence ?',
  end_date: 'Quel est le dernier jour ?', location: 'Où vous trouver ?', phone: 'Quel numéro appeler ?',
  business_name: 'Quel est le nom de votre commerce ?',
};
const SUITE: Record<string, [string, boolean][]> = { // champ, facultatif
  promotion: [['product', false], ['promotion', true], ['price', true], ['start_date', true], ['end_date', true]],
  offre_limitee: [['product', false], ['price', true], ['promotion', true], ['end_date', false]],
  lancement: [['product', false], ['price', true], ['start_date', true]],
  restock: [['product', false], ['price', true]],
  ouverture: [['business_name', false], ['product', true], ['start_date', false]],
  evenement: [['event_name', false], ['start_date', false], ['price', true]],
  annonce_service: [['product', false], ['price', true]],
};
export function nouvelle(commerce: Commerce | null, langue: string, depart: Brief = {}): Campagne {
  return suite({ id: LOCALE + Date.now(), etat: 'A_COMPLETER', langue, brief: { location: commerce?.lieu || null, phone: commerce?.tel || null, business_name: commerce?.nom || null, ...depart },
    lecture: {}, questions: [], texte: null, formats: [], problemes: [] }, new Set());
}
export function suite(c: Campagne, posees: Set<string>): Campagne {
  const b = c.brief;
  if (!b.intent) return { ...c, etat: 'A_COMPLETER', questions: [question('intent', false)] };
  const reste = [...SUITE[b.intent], ['location', false], ['phone', false]] as [string, boolean][];
  const questions = reste.filter(([k, facultatif]) => !b[k] && !(facultatif && posees.has(k))).map(([k, f]) => question(k, f));
  return questions.length ? { ...c, etat: 'A_COMPLETER', questions } : { ...c, etat: 'A_CONFIRMER', questions: [] };
}
const question = (k: string, facultatif: boolean): Question => ({ champs: [k], question: QUESTIONS[k], entendu: null, facultatif });

const maj = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);
export function quand(b: Brief): string | null {
  const jour = (d: string) => /^\d/.test(d);
  const { start_date: d, end_date: f } = b;
  if (d && f && d !== f) return `Du ${d} au ${f}`;
  if (f && !d) return /^(demain|aujourd|ce |cette )/i.test(f) ? `Jusqu’à ${f}` : `Jusqu’${jour(f) ? 'au' : 'à'} ${f}`;
  return d ? (jour(d) ? `Le ${d}` : maj(d)) : null;
}
/** Ce qui se lit en premier sur l'affiche, puis le reste. Tout vient du brief confirmé. */
export function contenu(b: Brief) {
  const titre = b.intent === 'evenement' ? b.event_name ?? b.product : b.intent === 'ouverture' ? b.business_name ?? b.business_type ?? b.product : b.product ?? b.event_name;
  const fort = b.promotion ?? b.price, autre = b.promotion && b.price ? b.price : null;
  const nom = b.business_name && b.business_name !== titre ? b.business_name : null;
  const second = b.product && b.product !== titre && !(titre ?? '').toLowerCase().includes(b.product.toLowerCase()) ? maj(b.product) : null;
  return { titre: maj(titre ?? 'Votre annonce'), fort, autre, nom, second, quand: quand(b), lieu: b.location, tel: b.phone };
}
export function legende(b: Brief) {
  const c = contenu(b);
  const prix = [c.second, c.fort, c.autre && `Prix : ${c.autre}`].filter(Boolean).join('. ');
  return [`${c.titre}${prix ? '. ' + prix : ''}.`, c.quand && `${c.quand}.`, c.lieu && `${c.nom ? c.nom + ', ' : ''}${c.lieu}.`, c.tel && `Appelez le ${c.tel}.`].filter(Boolean).join('\n');
}
