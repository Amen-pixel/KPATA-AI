# Résultats de la Phase 2 — corpus `source_fr`

Généré par `scripts/phase2_supervise.py`. Ne pas modifier à la main.

**150 annonces**, soit seulement **54 familles** d'annonces différentes.

> **Ces résultats sont en français.** Ils valident la méthode et le code. Ils ne
> disent rien sur le Yorùbá ni le Hausa : il faut relancer le script sur chaque
> langue après la traduction (cahier §9).

## 1. Reconnaître l'intention

Validation croisée en 5 parts, répétée 3 fois. Deux annonces presque identiques restent toujours du même côté. La colonne « découpage naïf » montre le score trop optimiste obtenu sans cette précaution.

| Représentation | Modèle | Accuracy | Macro-F1 | Découpage naïf |
| --- | --- | ---: | ---: | ---: |
| Bag-of-Words | SVM linéaire | 0.71 | 0.67 ± 0.01 | 0.97 |
| TF-IDF | SVM linéaire | 0.70 | 0.67 ± 0.01 | 0.96 |
| TF-IDF | Logistic Regression | 0.67 | 0.64 ± 0.02 | 0.96 |
| Bag-of-Words | Logistic Regression | 0.67 | 0.63 ± 0.02 | 0.96 |
| TF-IDF | Gradient Boosting | 0.66 | 0.63 ± 0.03 | 0.95 |
| Bag-of-Words | Random Forest | 0.67 | 0.61 ± 0.03 | 0.94 |
| Bag-of-Words | Gradient Boosting | 0.64 | 0.61 ± 0.05 | 0.95 |
| Bag-of-Words | Decision Tree | 0.59 | 0.56 ± 0.04 | 0.90 |
| TF-IDF | Random Forest | 0.62 | 0.55 ± 0.04 | 0.93 |
| TF-IDF | Decision Tree | 0.55 | 0.52 ± 0.05 | 0.86 |
| Bag-of-Words | KNN (k=5) | 0.54 | 0.49 ± 0.02 | 0.80 |
| TF-IDF | KNN (k=5) | 0.52 | 0.48 ± 0.02 | 0.80 |
| Bag-of-Words | Référence (classe majoritaire) | 0.27 | 0.06 ± 0.00 | 0.06 |
| TF-IDF | Référence (classe majoritaire) | 0.27 | 0.06 ± 0.00 | 0.06 |

![Matrice de confusion](figures/confusion_source_fr.png)

### Exemples d'erreurs

| Annonce | Vraie intention | Prédite |
| --- | --- | --- |
| Quincaillerie à Sèmè-Kpodji, ciment à 5 500 F le sac. Téléphone 12345. | annonce_service | restock |
| Sacs à moins 40% samedi seulement, ma boutique est à Cotonou. 0197555666. | offre_limitee | promotion |
| Grande braderie dimanche au marché de Kano. Mon numéro, 08123456789. | evenement | promotion |
| Il y a une fête chez moi à Maradi, venez nombreux. Mon numéro 90 11 22 33. | evenement | promotion |
| Journée promotionnelle le 30 février à Porto-Novo. 0197888111. | evenement | promotion |
| Nouveau yaourt maison dans ma boutique à Lagos, 500 naira le pot. Appelez le +234 806 111 2233. | lancement | promotion |
| Les cahiers sont de nouveau disponibles, 300 F l'unité. 0197676767. | restock | promotion |
| Mon studio photo à Lagos fait les photos d'identité, 1 500 naira. +234 805 343 4343. | annonce_service | promotion |
| Chez moi à Agadez, le pagne passe de 8 000 à 6 500 F. Mon numéro 95 19 19 19. | promotion | evenement |
| Du 15 au 20 octobre seulement, moins 40% sur les valises à Cotonou. 0197505152. | offre_limitee | promotion |

Confusions les plus fréquentes : offre_limitee → promotion (12) ; evenement → promotion (10) ; annonce_service → restock (3) ; annonce_service → promotion (3).

## 2. Extraire les informations critiques

Règles écrites, et modèle entraîné, sur les 50 annonces françaises. Test sur les 100 autres. « Forme transcription » : le même texte sans majuscules ni ponctuation, comme à la sortie d'un modèle vocal. Le modèle remplace les règles pour le lieu et le produit seulement. Un lieu manqué fausse aussi le téléphone : sans la ville, un numéro du Niger est pris pour un numéro du Bénin.

**Critical Field Accuracy** = part des annonces où téléphone, prix, réduction, dates et lieu sont TOUS exacts.

| Entrée | Méthode | Critical Field Accuracy |
| --- | --- | ---: |
| Texte propre | règles | 100% |
| Texte propre | règles + modèle | 98% |
| Forme transcription | règles | 10% |
| Forme transcription | règles + modèle | 96% |

### Texte propre, règles

| Champ | Présents | Précision | Rappel | F1 | Exact match | Inventées |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| phone | 100 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| price | 30 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| promotion | 28 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| start_date | 31 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| end_date | 9 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| location | 90 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| product | 76 | 0.92 | 0.86 | 0.88 | 0.85 | 4 |
| event_name | 8 | 0.45 | 0.62 | 0.53 | 0.93 | 4 |

### Texte propre, règles + modèle

| Champ | Présents | Précision | Rappel | F1 | Exact match | Inventées |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| phone | 100 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| price | 30 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| promotion | 28 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| start_date | 31 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| end_date | 9 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| location | 90 | 1.00 | 0.98 | 0.99 | 0.98 | 0 |
| product | 76 | 0.87 | 0.68 | 0.76 | 0.76 | 0 |
| event_name | 8 | 0.45 | 0.62 | 0.53 | 0.93 | 4 |

### Forme transcription, règles

| Champ | Présents | Précision | Rappel | F1 | Exact match | Inventées |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| phone | 100 | 0.81 | 0.81 | 0.81 | 0.81 | 0 |
| price | 30 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| promotion | 28 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| start_date | 31 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| end_date | 9 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| location | 90 | 0.00 | 0.00 | 0.00 | 0.10 | 0 |
| product | 76 | 0.88 | 0.74 | 0.80 | 0.76 | 4 |
| event_name | 8 | 0.45 | 0.62 | 0.53 | 0.93 | 4 |

### Forme transcription, règles + modèle

| Champ | Présents | Précision | Rappel | F1 | Exact match | Inventées |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| phone | 100 | 0.98 | 0.98 | 0.98 | 0.98 | 0 |
| price | 30 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| promotion | 28 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| start_date | 31 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| end_date | 9 | 1.00 | 1.00 | 1.00 | 1.00 | 0 |
| location | 90 | 1.00 | 0.96 | 0.98 | 0.96 | 0 |
| product | 76 | 0.88 | 0.68 | 0.77 | 0.76 | 0 |
| event_name | 8 | 0.45 | 0.62 | 0.53 | 0.93 | 4 |

`business_name` n'est pas mesuré : aucune des 150 annonces ne contient de nom commercial. Il faut en ajouter pour couvrir le §7 du cahier.

## Limites

- Très peu de données : un écart de quelques points entre deux modèles ne prouve rien.
- Les annonces sont écrites par l'équipe, dans un style régulier. Un vrai commerçant hésite, se répète et dit les nombres en toutes lettres.
- La forme « transcription » garde les chiffres et l'orthographe : la réalité sera plus dure.
