# Résultats de la Phase 2 — corpus `yoruba`

Généré par `scripts/phase2_supervise.py`. Ne pas modifier à la main.

**26 annonces**, soit seulement **26 familles** d'annonces différentes.

> **Traductions automatiques non relues** (D-010, D-012). Ces scores servent à
> tester la chaîne. Ils ne mesurent pas une performance réelle dans cette langue,
> et il y a trop peu d'annonces pour départager les modèles.

## 1. Reconnaître l'intention

Validation croisée en 5 parts, répétée 3 fois. Deux annonces presque identiques restent toujours du même côté. La colonne « découpage naïf » montre le score trop optimiste obtenu sans cette précaution.

| Représentation | Modèle | Accuracy | Macro-F1 | Découpage naïf |
| --- | --- | ---: | ---: | ---: |
| Bag-of-Words | Decision Tree | 0.36 | 0.29 ± 0.05 | 0.33 |
| TF-IDF | Decision Tree | 0.29 | 0.27 ± 0.04 | 0.25 |
| Bag-of-Words | Gradient Boosting | 0.37 | 0.27 ± 0.03 | 0.26 |
| Bag-of-Words | Random Forest | 0.33 | 0.23 ± 0.03 | 0.20 |
| TF-IDF | Random Forest | 0.29 | 0.21 ± 0.05 | 0.17 |
| TF-IDF | Logistic Regression | 0.31 | 0.20 ± 0.01 | 0.17 |
| TF-IDF | SVM linéaire | 0.29 | 0.19 ± 0.01 | 0.20 |
| Bag-of-Words | SVM linéaire | 0.29 | 0.19 ± 0.00 | 0.20 |
| TF-IDF | Gradient Boosting | 0.27 | 0.19 ± 0.02 | 0.17 |
| Bag-of-Words | Logistic Regression | 0.28 | 0.18 ± 0.02 | 0.16 |
| Bag-of-Words | KNN (k=5) | 0.27 | 0.14 ± 0.02 | 0.14 |
| TF-IDF | KNN (k=5) | 0.27 | 0.13 ± 0.00 | 0.15 |
| Bag-of-Words | Référence (classe majoritaire) | 0.23 | 0.05 ± 0.00 | 0.05 |
| TF-IDF | Référence (classe majoritaire) | 0.23 | 0.05 ± 0.00 | 0.05 |

![Matrice de confusion](figures/confusion_yoruba.png)

### Exemples d'erreurs

| Annonce | Vraie intention | Prédite |
| --- | --- | --- |
| Ẹ wá sí Ilorin, ẹ tètè dé. 08123456004. | promotion | evenement |
| Ní ọjọ́ Sátidé nìkan, ìrẹsì jollof wà ní 2000 ní Ibadan. 08123456006. | offre_limitee | evenement |
| Ìwọ̀n owó lórí tẹlifóònù ní Oyo. +234 803 777 8899. | offre_limitee | evenement |
| Èmi yóò fi omi Bissap mi ránṣẹ́ sí ìlú Lagos, 300 naira ni ìgò náà. 08123456008. | lancement | promotion |
| Ẹgbẹ́ ẹgbẹ̀rún márùnléláàádọ́ta [500] ló máa ń fi ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ [234 805 888 9900] ránṣẹ́ sí Ibadan. | lancement | annonce_service |
| Mo ti ń ṣe ìsọfúnni tuntun nípa sápọn ní ìlú Abeokuta. 08123456009. | lancement | annonce_service |
| Mo n ṣe ifilọlẹ ọja tuntun, pe mi. +234 807 999 0011. | lancement | offre_limitee |
| Ile-iṣẹ irun ori mi ti ṣii ni ọjọ Satidee ni Lagos. Awọn irun ori ni 3,500 naira. 08123456010. | ouverture | offre_limitee |
| A ti ṣe ayẹyẹ kan nílé mi nílùú Lagos, ẹ wá pọ̀. 08123456014. | evenement | lancement |
| Ọjọ́ àkànṣe ní Ibadan ní February 30. +234 807 161 7181. | evenement | offre_limitee |

Confusions les plus fréquentes : offre_limitee → evenement (2) ; lancement → annonce_service (2) ; promotion → evenement (1) ; lancement → promotion (1).

## Limites

- Très peu de données : un écart de quelques points entre deux modèles ne prouve rien.
- Les annonces sont écrites par l'équipe, dans un style régulier. Un vrai commerçant hésite, se répète et dit les nombres en toutes lettres.
- La forme « transcription » garde les chiffres et l'orthographe : la réalité sera plus dure.
