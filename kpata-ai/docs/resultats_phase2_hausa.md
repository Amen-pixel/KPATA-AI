# Résultats de la Phase 2 — corpus `hausa`

Généré par `scripts/phase2_supervise.py`. Ne pas modifier à la main.

**44 annonces**, soit seulement **36 familles** d'annonces différentes.

> **Traductions automatiques non relues** (D-010, D-012). Ces scores servent à
> tester la chaîne. Ils ne mesurent pas une performance réelle dans cette langue,
> et il y a trop peu d'annonces pour départager les modèles.

## 1. Reconnaître l'intention

Validation croisée en 5 parts, répétée 3 fois. Deux annonces presque identiques restent toujours du même côté. La colonne « découpage naïf » montre le score trop optimiste obtenu sans cette précaution.

| Représentation | Modèle | Accuracy | Macro-F1 | Découpage naïf |
| --- | --- | ---: | ---: | ---: |
| Bag-of-Words | Gradient Boosting | 0.45 | 0.38 ± 0.03 | 0.41 |
| TF-IDF | Decision Tree | 0.40 | 0.35 ± 0.07 | 0.45 |
| TF-IDF | Random Forest | 0.45 | 0.35 ± 0.02 | 0.41 |
| Bag-of-Words | Decision Tree | 0.41 | 0.34 ± 0.07 | 0.44 |
| TF-IDF | KNN (k=5) | 0.39 | 0.32 ± 0.03 | 0.32 |
| Bag-of-Words | Logistic Regression | 0.39 | 0.32 ± 0.02 | 0.38 |
| TF-IDF | Gradient Boosting | 0.39 | 0.31 ± 0.00 | 0.44 |
| TF-IDF | Logistic Regression | 0.37 | 0.31 ± 0.06 | 0.38 |
| Bag-of-Words | Random Forest | 0.42 | 0.31 ± 0.03 | 0.40 |
| TF-IDF | SVM linéaire | 0.36 | 0.31 ± 0.05 | 0.37 |
| Bag-of-Words | SVM linéaire | 0.38 | 0.31 ± 0.05 | 0.39 |
| Bag-of-Words | KNN (k=5) | 0.28 | 0.22 ± 0.03 | 0.29 |
| Bag-of-Words | Référence (classe majoritaire) | 0.14 | 0.05 ± 0.00 | 0.06 |
| TF-IDF | Référence (classe majoritaire) | 0.14 | 0.05 ± 0.00 | 0.06 |

![Matrice de confusion](figures/confusion_hausa.png)

### Exemples d'erreurs

| Annonce | Vraie intention | Prédite |
| --- | --- | --- |
| Farashin shinkafa a Tahoua, ku zo nan da nan. 93 30 10 04. | promotion | annonce_service |
| Kashi 25% a kan takalma a ranar Asabar. 08133456003. | promotion | evenement |
| Babban tallace-tallace a shagonmu a Kano. +234 802 304 4556. | promotion | restock |
| Daga ranar 28 ga watan Oktoba zuwa 3 ga watan Nuwamba kawai, naman da aka gasa yana da 1500 a Kano. +234 805 305 5667. | offre_limitee | annonce_service |
| Kwanaki biyu kawai, kashi 20 cikin ɗari a kan kayan daki a Zinder. 94 30 10 06. | offre_limitee | promotion |
| Akwai iyakantaccen tayin a kan wayoyin Sokoto. 08133456005. | offre_limitee | restock |
| Na zuba ruwan 'ya'yan itacen tamarin a Niamey, na zuba 200 F a cikin jakar. 98 30 10 07. | lancement | restock |
| Na fara karatun zanen zanen zanen a Maradi, F8,000 a wata. 90 30 10 08. | lancement | annonce_service |
| Ina kaddamar da sabon salo na turare a Kaduna. 08133456006. | lancement | annonce_service |
| Ina kaddamar da wani sabon abu, ku kira ni. 95 30 10 09. | lancement | annonce_service |

Confusions les plus fréquentes : restock → annonce_service (4) ; lancement → annonce_service (3) ; ouverture → annonce_service (3) ; annonce_service → restock (3).

## Limites

- Très peu de données : un écart de quelques points entre deux modèles ne prouve rien.
- Les annonces sont écrites par l'équipe, dans un style régulier. Un vrai commerçant hésite, se répète et dit les nombres en toutes lettres.
- La forme « transcription » garde les chiffres et l'orthographe : la réalité sera plus dure.
