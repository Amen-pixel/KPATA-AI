# Bilan de la Phase 0 — Kpata AI

Généré automatiquement par `scripts/bilan_phase0.py` le 27/12/2026.
Ne pas modifier à la main : relancer le script.

**171 annonces analysées**, seuil du feu vert en vigueur : **0.5**.

---

## 1. Nombre d'annonces

### Par langue

| Langue | Annonces |
| --- | --- |
| francais | 50 |
| hausa | 62 |
| yoruba | 59 |


### Par intention et par langue

| Intention | francais | hausa | yoruba | Total |
| --- | --- | --- | --- | --- |
| promotion | 15 | 18 | 14 | 47 |
| lancement | 6 | 6 | 7 | 19 |
| ouverture | 6 | 6 | 7 | 19 |
| evenement | 6 | 7 | 7 | 20 |
| restock | 6 | 9 | 8 | 23 |
| annonce_service | 6 | 10 | 10 | 26 |
| offre_limitee | 5 | 6 | 6 | 17 |


### Par origine du texte

| Source | Annonces |
| --- | --- |
| a_traduire | 100 |
| ecrit_equipe | 50 |
| traduit_auto | 21 |


> `a_traduire` : texte source en français, en attente d'un locuteur natif. Ces annonces ne sont pas utilisables pour mesurer une performance par langue.

> `traduit_auto` et `synthese_vocale` : produits automatiquement (D-010). Elles ne servent **jamais** à mesurer une performance présentée comme réelle.

### Par langue et par origine

| Langue | a_traduire | ecrit_equipe | traduit_auto | Total |
| --- | --- | --- | --- | --- |
| francais | 0 | 50 | 0 | 50 |
| hausa | 50 | 0 | 12 | 62 |
| yoruba | 50 | 0 | 9 | 59 |


### Traduction automatique : taux d'acceptation

| Langue | Traduites | Acceptées | Rejetées | Taux |
| --- | --- | --- | --- | --- |
| yoruba | 50 | 9 | 41 | 18% |
| hausa | 50 | 12 | 38 | 24% |


> **Taux sous 50 % pour : yoruba, hausa.** Les règles de contrôle n'ont pas été assouplies pour faire passer plus d'annonces : c'est un résultat scientifique en soi.

#### Raisons de rejet les plus fréquentes

| Raison | Occurrences |
| --- | --- |
| phone change apres retro-traduction : +N -> None | 72 |
| téléphone N absent de la traduction | 21 |
| pourcentage N absent de la traduction | 11 |
| lieu «…» absent ou traduit | 8 |
| promotion change apres retro-traduction : -N % -> None | 6 |


---

## 2. Feu vert : calculé contre attendu

| Mesure | Nombre | Part |
| --- | --- | --- |
| Prêtes pour la génération | 123 | 72% |
| Non prêtes | 48 | 28% |
| **Accords** avec `pret_attendu` | 171 | 100% |
| **Désaccords** | 0 | 0% |


Aucun désaccord : le moteur donne exactement le feu vert attendu sur l'ensemble des annonces.

---

## 3. Champs qui manquent le plus souvent

| Champ | Annonces concernées | Poids dans C |
| --- | --- | --- |
| location | 14 | 3 |
| product | 13 | 3 |
| promotion ou price | 11 | — |
| event_name | 6 | 3 |
| start_date ou end_date | 5 | — |
| start_date | 3 | 2 |
| phone | 2 | 3 |


### Taux de remplissage de chaque champ

| Champ | Rempli | Part |
| --- | --- | --- |
| language | 171 | 100% |
| intent | 171 | 100% |
| business_type | 171 | 100% |
| phone | 169 | 99% |
| location | 157 | 92% |
| product | 132 | 77% |
| start_date | 58 | 34% |
| price | 54 | 32% |
| promotion | 48 | 28% |
| event_name | 14 | 8% |
| end_date | 7 | 4% |
| business_name | 0 | 0% |
| currency | 0 | 0% |
| tone | 0 | 0% |
| requested_media | 0 | 0% |


> Champs critiques jamais renseignés : business_name.

---

## 4. Valeurs que la normalisation n'a pas traitées

**13 valeurs** sur 171 annonces. Une valeur non traitée n'est pas forcément un bug : la plupart sont des cas invalides volontaires, que la validation doit refuser.

| Champ | Valeurs non traitées |
| --- | --- |
| phone | 6 |
| promotion | 4 |
| start_date | 3 |


### Exemples

| Fichier | id | Champ | Valeur brute |
| --- | --- | --- | --- |
| a_traduire_hausa.json | 8 | promotion | `200%` |
| a_traduire_hausa.json | 9 | phone | `55` |
| a_traduire_hausa.json | 33 | start_date | `32 mars` |
| a_traduire_hausa.json | 46 | phone | `777` |
| a_traduire_yoruba.json | 8 | promotion | `150%` |
| a_traduire_yoruba.json | 9 | phone | `12345` |
| a_traduire_yoruba.json | 33 | start_date | `30 février` |
| a_traduire_yoruba.json | 46 | phone | `999` |
| briefs_fr.json | 14 | promotion | `150%` |
| briefs_fr.json | 15 | phone | `12345` |
| briefs_fr.json | 26 | start_date | `30 février` |
| briefs_hausa_auto.json | 8 | promotion | `200%` |
| briefs_hausa_auto.json | 46 | phone | `777` |


---

## 5. Répartition des scores de complétude C

Sur l'ensemble : **minimum 0.22**, **moyenne 0.67**, **maximum 0.85**.

### Par intention

| Intention | Annonces | C min | C moyen | C max |
| --- | --- | --- | --- | --- |
| promotion | 47 | 0.35 | 0.65 | 0.80 |
| lancement | 19 | 0.22 | 0.59 | 0.72 |
| ouverture | 19 | 0.43 | 0.72 | 0.79 |
| evenement | 20 | 0.39 | 0.65 | 0.72 |
| restock | 23 | 0.44 | 0.70 | 0.81 |
| annonce_service | 26 | 0.31 | 0.70 | 0.81 |
| offre_limitee | 17 | 0.50 | 0.74 | 0.85 |


### Par langue

| Langue | Annonces | C min | C moyen | C max |
| --- | --- | --- | --- | --- |
| francais | 50 | 0.22 | 0.69 | 0.85 |
| hausa | 62 | 0.22 | 0.67 | 0.85 |
| yoruba | 59 | 0.22 | 0.67 | 0.85 |


### Distribution

| Tranche de C | Annonces |
| --- | --- |
| 0.2 à 0.3 | 4 |
| 0.3 à 0.4 | 9 |
| 0.4 à 0.5 | 5 |
| 0.5 à 0.6 | 14 |
| 0.6 à 0.7 | 48 |
| 0.7 à 0.8 | 49 |
| 0.8 à 0.9 | 42 |


Annonces sous le seuil (0.5) : **18** sur 171.

---

## 6. Annotation

| Annotateur | Annonces | Accords moteur/attendu |
| --- | --- | --- |
| AQ | 20 | 20 |
| TZ | 151 | 151 |


> La double annotation (1 annonce sur 5) n'a pas encore été faite : les annonces ont un seul annotateur. Le taux d'accord entre annotateurs sera mesuré ici dès que la seconde passe sera faite.

---

## 7. Générateur de texte (à compléter par Eudes)

_Section réservée._ Le générateur de texte à base de templates (cahier §5) n'est pas encore disponible. Quand il le sera, cette section devra présenter :

- le nombre de campagnes générées sans intervention humaine ;
- les champs critiques correctement reportés sur l'affiche (`CriticalFieldAccuracy`, cahier §7.2) ;
- les cas où le texte généré a inventé une information absente du brief ;
- le résultat du QA Agent (cahier §12) sur chaque campagne.

---

## 8. Ce qui reste à faire avant la Phase 1

### Bloquant

1. **Faire traduire les 100 annonces** en Yorùbá et en Hausa par des locuteurs natifs. Sans elles, le projet n'a aucune donnée dans ses langues cibles, et l'évaluation séparée par langue exigée au §9 du cahier est impossible. Il faut identifier un locuteur Yorùbá et un locuteur Hausa.
2. **Valider les décisions en attente** de `docs/decisions.md` : elles sont toutes au statut « proposé ». Les plus structurantes sont le barème des poids et le seuil (D-005), car le code des trois membres en dépend.

### À faire

3. **Double annotation** d'une annonce sur cinq, puis mesure du taux d'accord par champ (section 6).
4. **Enregistrer les notes vocales** : `audio_path` est vide partout, les annonces sont écrites à la main. La Phase 1 demande de vrais enregistrements, avec un identifiant de locuteur anonymisé pour permettre les splits par locuteur.
5. **Tableau de référence du jeu de données** (`data/tableau_reference/`), attendu en Phase 1.
6. **Générateur de texte à base de templates** (cahier §5), qui complétera la section 7 de ce bilan.

### Points de vigilance

7. Les annonces sont **écrites par l'équipe**, donc plus propres que de vraies transcriptions. Les scores de cette page sont optimistes : l'ASR de la Phase 1 produira des textes bruités, avec des champs manquants que l'annotation manuelle capture sans peine.
8. Le **seuil devra être réévalué** sur les 150 annonces traduites, puis sur de vraies transcriptions.
