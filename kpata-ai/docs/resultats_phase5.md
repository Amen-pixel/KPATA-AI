# Résultats de la Phase 5 — Deep Learning

Généré par `scripts/phase5_deep_learning.py`. Ne pas modifier à la main.

## 1. Un réseau de neurones pour reconnaître l'intention

Réseau : mots de l'annonce → 64 neurones (ReLU, dropout 0,4) → 7 intentions. PyTorch, AdamW, 150 passages. Réglages fixés avant l'expérience, jamais ajustés sur le test. Mêmes découpages par familles que la Phase 2, 3 graines.

![Comparaison](figures/phase5_mlp.png)

### Corpus `source_fr` (150 annonces)

| Modèle | Représentation | Accuracy | Macro-F1 |
| --- | --- | ---: | ---: |
| SVM linéaire | Bag-of-Words | 0.71 | 0.67 ± 0.01 |
| SVM linéaire | TF-IDF | 0.70 | 0.67 ± 0.01 |
| Régression logistique | TF-IDF | 0.67 | 0.64 ± 0.02 |
| Régression logistique | Bag-of-Words | 0.67 | 0.63 ± 0.02 |
| Gradient Boosting | TF-IDF | 0.66 | 0.63 ± 0.03 |
| Gradient Boosting | Bag-of-Words | 0.64 | 0.61 ± 0.05 |
| **MLP (128 puis 64)** | Bag-of-Words | 0.63 | 0.60 ± 0.03 |
| **MLP (128 puis 64)** | TF-IDF | 0.61 | 0.58 ± 0.02 |
| **MLP (64 neurones)** | Bag-of-Words | 0.60 | 0.58 ± 0.02 |
| Decision Tree | Bag-of-Words | 0.59 | 0.56 ± 0.04 |
| **MLP (64 neurones)** | TF-IDF | 0.58 | 0.56 ± 0.02 |
| Decision Tree | TF-IDF | 0.55 | 0.52 ± 0.05 |
| **Perceptron (sans couche cachée)** | TF-IDF | 0.53 | 0.50 ± 0.02 |
| **Perceptron (sans couche cachée)** | Bag-of-Words | 0.53 | 0.50 ± 0.01 |

Meilleur réseau : MLP (128 puis 64), 0.60. Meilleur modèle classique : SVM linéaire, 0.67. Écart : -0.07.

### Corpus `yoruba` (26 annonces)

| Modèle | Représentation | Accuracy | Macro-F1 |
| --- | --- | ---: | ---: |
| Decision Tree | Bag-of-Words | 0.36 | 0.29 ± 0.05 |
| Decision Tree | TF-IDF | 0.29 | 0.27 ± 0.04 |
| Gradient Boosting | Bag-of-Words | 0.37 | 0.27 ± 0.03 |
| **MLP (128 puis 64)** | TF-IDF | 0.32 | 0.24 ± 0.02 |
| **MLP (64 neurones)** | TF-IDF | 0.29 | 0.22 ± 0.03 |
| Régression logistique | TF-IDF | 0.31 | 0.20 ± 0.01 |
| **MLP (128 puis 64)** | Bag-of-Words | 0.29 | 0.20 ± 0.01 |
| SVM linéaire | TF-IDF | 0.29 | 0.19 ± 0.01 |
| SVM linéaire | Bag-of-Words | 0.29 | 0.19 ± 0.00 |
| Gradient Boosting | TF-IDF | 0.27 | 0.19 ± 0.02 |
| Régression logistique | Bag-of-Words | 0.28 | 0.18 ± 0.02 |
| **Perceptron (sans couche cachée)** | Bag-of-Words | 0.23 | 0.17 ± 0.03 |
| **MLP (64 neurones)** | Bag-of-Words | 0.24 | 0.16 ± 0.02 |
| **Perceptron (sans couche cachée)** | TF-IDF | 0.21 | 0.15 ± 0.01 |

Meilleur réseau : MLP (128 puis 64), 0.24. Meilleur modèle classique : Decision Tree, 0.29. Écart : -0.05.

### Corpus `hausa` (44 annonces)

| Modèle | Représentation | Accuracy | Macro-F1 |
| --- | --- | ---: | ---: |
| Gradient Boosting | Bag-of-Words | 0.45 | 0.38 ± 0.03 |
| Decision Tree | TF-IDF | 0.40 | 0.35 ± 0.07 |
| Decision Tree | Bag-of-Words | 0.41 | 0.34 ± 0.07 |
| **MLP (128 puis 64)** | Bag-of-Words | 0.39 | 0.33 ± 0.06 |
| **MLP (128 puis 64)** | TF-IDF | 0.38 | 0.32 ± 0.03 |
| Régression logistique | Bag-of-Words | 0.39 | 0.32 ± 0.02 |
| Gradient Boosting | TF-IDF | 0.39 | 0.31 ± 0.00 |
| Régression logistique | TF-IDF | 0.37 | 0.31 ± 0.06 |
| SVM linéaire | TF-IDF | 0.36 | 0.31 ± 0.05 |
| SVM linéaire | Bag-of-Words | 0.38 | 0.31 ± 0.05 |
| **MLP (64 neurones)** | Bag-of-Words | 0.36 | 0.30 ± 0.05 |
| **MLP (64 neurones)** | TF-IDF | 0.34 | 0.29 ± 0.04 |
| **Perceptron (sans couche cachée)** | Bag-of-Words | 0.36 | 0.29 ± 0.02 |
| **Perceptron (sans couche cachée)** | TF-IDF | 0.33 | 0.27 ± 0.02 |

Meilleur réseau : MLP (128 puis 64), 0.33. Meilleur modèle classique : Gradient Boosting, 0.38. Écart : -0.04.

> Yorùbá et Hausa : traductions automatiques non relues, et trop peu d'annonces pour départager les modèles.

## 2. Modèles vocaux pré-entraînés

FLEURS, voix réelles, mêmes audios pour les trois modèles. Nombres en chiffres **et en mots** (D-018).

| Modèle | Langue | Audios | WER | WER sans les tons | CER | Nombres exacts |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| openai/whisper-small | yoruba | 100 | 117% | 113% | 82% | 11% |
| openai/whisper-small | hausa | 100 | 91% | 91% | 38% | 15% |
| openai/whisper-large-v3 | yoruba | 100 | 101% | 86% | 47% | 53% |
| openai/whisper-large-v3 | hausa | 100 | 87% | 87% | 31% | 20% |
| facebook/mms-1b-all | yoruba | 100 | 57% | 28% | 19% | 63% |
| facebook/mms-1b-all | hausa | 100 | 26% | 26% | 7% | 10% |

Gain de MMS sur Whisper small : yoruba, WER de 117% à 57% ; hausa, WER de 91% à 26%.

## Limites

- Aucun modèle vocal n'a été réentraîné (fine-tuning) : le cahier le propose sans l'exiger, et il faudrait des heures de voix d'annonces que nous n'avons pas.
- Pas d'analyse par locuteur : l'export de FLEURS utilisé ici ne garde pas l'identité des voix.
- Les réseaux de neurones apprennent mieux avec beaucoup de données. Avec 26 à 150 annonces, ce résultat ne dit rien de leur valeur avec un grand corpus.
