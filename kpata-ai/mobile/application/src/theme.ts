export const C = {
  or: '#F5B014', nuit: '#211A10', creme: '#FFFCF6', vert: '#1F5C46', terre: '#D4501F', brique: '#B53E15',
  doux: '#5F564A', trait: '#E4DCCB', sable: '#F3EDE1', miel: '#F7E7BD', blanc: '#FFFFFF', prune: '#5A1B4B', brun: '#3B3223', lait: '#E3D9C6', gris: '#EBE2D1',
};
export const F = { moyen: 'Archivo-Moyen', fort: 'Archivo-Fort', serre: 'Archivo-Serre' };

export const INTENTIONS: Record<string, [string, string]> = {
  promotion: ['Une promotion', 'Un prix baisse'],
  offre_limitee: ['Une offre de courte durée', 'Seulement quelques jours'],
  lancement: ['Un nouveau produit', 'C’est la première fois'],
  restock: ['Un produit de retour', 'Il est encore disponible'],
  ouverture: ['Une ouverture', 'Mon commerce ouvre'],
  evenement: ['Un événement', 'Une fête, un défilé, une foire'],
  annonce_service: ['Mes services', 'Ce que je sais faire'],
};
export const NOMS: Record<string, string> = {
  intent: 'Annonce', product: 'Produit ou service', event_name: 'Événement', promotion: 'Réduction', price: 'Prix',
  start_date: 'Début', end_date: 'Fin', location: 'Lieu', phone: 'Téléphone',
  business_name: 'Nom du commerce', business_type: 'Type de commerce',
};
export const EXEMPLES: Record<string, string> = {
  product: 'sandales en cuir', event_name: 'Défilé de mode', promotion: '20 %', price: '5 000 F',
  start_date: 'vendredi', end_date: 'samedi', location: 'Cotonou', phone: '01 97 00 00 00',
  business_name: 'Chez Bola', business_type: 'boutique de chaussures',
};
export const FORMATS: Record<string, string> = { carre: 'Carré', portrait: 'Portrait', statut: 'Statut WhatsApp' };
export const PROPORTIONS: Record<string, number> = { carre: 1, portrait: 1080 / 1350, statut: 1080 / 1920 };
export const LANGUES: [string, string][] = [['yoruba', 'Yorùbá'], ['hausa', 'Hausa'], ['francais', 'Français']];
export const METIERS = ['Chaussures', 'Pagnes', 'Nourriture', 'Beauté', 'Couture', 'Téléphones', 'Autre'];
/** Le petit mot en haut de l'affiche. */
export const ETIQUETTES: Record<string, string> = {
  promotion: 'Offre spéciale', offre_limitee: 'Offre limitée', lancement: 'Nouveauté', ouverture: 'Ouverture',
  evenement: 'Rendez-vous', restock: 'De retour', annonce_service: 'Nos services',
};
/** Des idées pour commencer : intention, titre, aide, ce qu'il faut dire. */
export const IDEES: { intent: string; titre: string; aide: string; dire: string; motif: number; tons: [string, string, string]; fond: string; encre: string }[] = [
  { intent: 'restock', titre: 'Nouvel arrivage', aide: 'Le produit est de retour', dire: 'Dites quel produit est arrivé, son prix et votre lieu.', motif: 1, tons: ['#D4501F', '#F5B014', '#FFFCF6'], fond: '#F5B014', encre: '#211A10' },
  { intent: 'promotion', titre: 'Prix en baisse', aide: 'Annoncez une réduction', dire: 'Dites le produit, la réduction et les jours.', motif: 3, tons: ['#F5B014', '#1F5C46', '#FFFCF6'], fond: '#1F5C46', encre: '#FFFCF6' },
  { intent: 'offre_limitee', titre: 'Fin de stock', aide: 'Vendez vite ce qui reste', dire: 'Dites ce qui reste, le prix et le dernier jour.', motif: 4, tons: ['#211A10', '#F5B014', '#FFFCF6'], fond: '#D4501F', encre: '#1A120A' },
  { intent: 'evenement', titre: 'Fête ou marché', aide: 'Dites où vous trouver', dire: 'Dites le nom de l’événement, le jour et le lieu.', motif: 2, tons: ['#5A1B4B', '#F5B014', '#FFFCF6'], fond: '#5A1B4B', encre: '#FFFCF6' },
  { intent: 'annonce_service', titre: 'Votre savoir-faire', aide: 'Couture, livraison, réparation', dire: 'Dites votre service, le prix et votre lieu.', motif: 0, tons: ['#1F5C46', '#FFFCF6', '#F5B014'], fond: '#F3EDE1', encre: '#211A10' },
];
