export const C = {
  or: '#F5B014', nuit: '#211A10', creme: '#FBF7EE', vert: '#1F5C46', terre: '#C4461A',
  doux: '#5F564A', trait: '#E4DCCB', sable: '#EDE6D6', miel: '#F7E7BD', blanc: '#FFFFFF',
};
export const F = { moyen: 'Archivo-Moyen', fort: 'Archivo-Fort' };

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
