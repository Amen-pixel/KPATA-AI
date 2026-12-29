# Phase 4 — Évaluation sur cinq étages

Généré par `scripts/phase4_bilan.py`. Ne pas modifier à la main. Yorùbá et Hausa sont toujours séparés : un bon score dans une langue ne prouve rien pour l'autre (cahier §9).

## 1. Voix → texte (ASR)

`facebook/mms-1b-all`, voix réelles FLEURS.

| Langue | Audios | WER | WER sans les tons | CER | Nombres exacts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Yorùbá | 100 | 57% | 28% | 19% | 63% |
| Hausa | 100 | 26% | 26% | 7% | 10% |

**Noms propres** (personnes, villes, marques), comptés à la main le 28 décembre 2026 sur 60 phrases NaijaVoices par langue, hors début de phrase, tons ignorés : **3 sur 7** retrouvés en Yorùbá, **5 sur 11** en Hausa. C'est très peu de cas, mais le lieu et le nom du commerce doivent donc être vérifiés.

## 2. Reconnaître la demande (intention)

| Texte | Annonces | Accuracy | Macro-F1 | Confusions |
| --- | ---: | ---: | ---: | --- |
| Français | 150 | 0.67 | 0.63 | [matrice](figures/confusion_source_fr.png) |
| **Français, règles puis modèle (application)** | 150 | 0.94 | 0.94 | |
| Yorùbá | 26 | 0.28 | 0.18 | [matrice](figures/confusion_yoruba.png) |
| Hausa | 44 | 0.39 | 0.32 | [matrice](figures/confusion_hausa.png) |

Dans l'application, le Yorùbá et le Hausa sont d'abord traduits : c'est donc le français qui sert. Les règles ont été réglées sur ces annonces : le vrai test est dans `resultats_comprehension.md`.

## 3. Extraire les informations (slots)

« Traduit puis retraduit » : ce qui reste de l'annonce après un passage par la langue.

### Yorùbá, texte français (26 annonces)

| Champ | Présents | Précision | Rappel | F1 | Exact match | Inventées |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| phone | 26 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| price | 8 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| promotion | 1 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| start_date | 8 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| end_date | 1 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| location | 23 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| product | 17 | 0.82 | 0.82 | 0.82 | 0.81 | 2 |
| event_name | 2 | 0.50 | 1.00 | 0.67 | 0.92 | 2 |

### Yorùbá, traduit puis retraduit (26 annonces)

| Champ | Présents | Précision | Rappel | F1 | Exact match | Inventées |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| phone | 26 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| price | 8 | 1.00 | 0.25 | 0.40 | 0.77 | 0 |
| promotion | 1 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| start_date | 8 | 1.00 | 0.75 | 0.86 | 0.92 | 0 |
| end_date | 1 | 0.00 | 0.00 | 0.00 | 0.96 | 0 |
| location | 23 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| product | 17 | 0.25 | 0.12 | 0.16 | 0.38 | 1 |
| event_name | 2 | 0.00 | 0.00 | 0.00 | 0.92 | 0 |

### Hausa, texte français (44 annonces)

| Champ | Présents | Précision | Rappel | F1 | Exact match | Inventées |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| phone | 44 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| price | 12 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| promotion | 11 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| start_date | 13 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| end_date | 4 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| location | 39 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| product | 33 | 0.88 | 0.85 | 0.86 | 0.84 | 2 |
| event_name | 4 | 0.60 | 0.75 | 0.67 | 0.95 | 1 |

### Hausa, traduit puis retraduit (44 annonces)

| Champ | Présents | Précision | Rappel | F1 | Exact match | Inventées |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| phone | 44 | 1.00 | 0.98 | 0.99 | 0.98 | 0 |
| price | 12 | 1.00 | 0.58 | 0.74 | 0.89 | 0 |
| promotion | 11 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| start_date | 13 | 1.00 | 0.77 | 0.87 | 0.93 | 0 |
| end_date | 4 | 1.00 | 0.25 | 0.40 | 0.93 | 0 |
| location | 39 | 1.00 | 0.95 | 0.97 | 0.95 | 0 |
| product | 33 | 0.33 | 0.24 | 0.28 | 0.36 | 3 |
| event_name | 4 | 0.50 | 0.25 | 0.33 | 0.91 | 1 |

## 4. Fidélité des informations critiques

Annonces où téléphone, prix, réduction, dates et lieu sont TOUS exacts, sans aucune aide.

| Langue | Texte français | Traduit puis retraduit |
| --- | ---: | ---: |
| Yorùbá | 100% | 69% |
| Hausa | 100% | 80% |

Ces annonces ont été gardées parce que leurs nombres survivaient à la traduction : le score « retraduit » est donc trop bon.

## 5. Le produit

Campagnes livrées, et part livrée sans rien taper ni corriger (`resultats_chaine_complete.md`).

| Entrée | Langue | Livrées | Sans aucune aide | Livrées avec une erreur |
| --- | --- | ---: | ---: | ---: |
| Texte français | Yorùbá | 18 / 18 | 12 / 18 | 0 |
| Texte français | Hausa | 31 / 31 | 23 / 31 | 0 |
| Traduit puis retraduit | Yorùbá | 18 / 18 | 2 / 18 | 0 |
| Traduit puis retraduit | Hausa | 31 / 31 | 3 / 31 | 0 |

**Note humaine : à recueillir.** Grille prête dans `grille_evaluation_humaine.md`.

## Ce que ces chiffres ne disent pas

- Aucune vraie annonce parlée par un commerçant n'a été évaluée.
- Aucun locuteur n'a relu les textes Yorùbá et Hausa.
- « Livrée avec une erreur : 0 » suppose un commerçant qui relit bien l'écran de vérification.
