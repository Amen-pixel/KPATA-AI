# Résultats de la Phase 3 — corpus `hausa`

Généré par `scripts/phase3_clustering.py`. Ne pas modifier à la main.

44 annonces. Les algorithmes ne voient pas les intentions ; on s'en sert seulement après, pour comparer.

## 1. Vue d'ensemble (PCA)

![PCA](figures/pca_hausa.png)

## 2. Les familles trouvées ressemblent-elles aux intentions ?

ARI : 0 = hasard, 1 = groupes identiques aux intentions.

| Algorithme | Groupes | ARI |
| --- | ---: | ---: |
| K-Means | 7 | 0.28 |
| Hiérarchique | 7 | 0.18 |
| DBSCAN | 1 (+ 2 isolées) | -0.01 |

Silhouette du K-Means selon le nombre de groupes : 2 → 0.07, 3 → 0.05, 4 → 0.06, 5 → 0.06, 6 → 0.07, 7 → 0.06, 8 → 0.07, 9 → 0.08, 10 → 0.08, 11 → 0.09, 12 → 0.09. Plus c'est proche de 1, plus les groupes sont nets.

## 3. Contenu des groupes K-Means

| Groupe | Annonces | Mots typiques | Intentions dedans |
| --- | ---: | --- | --- |
| 1 | 3 | sokoto, kan, a, numtel, takalma, na | promotion 1, offre_limitee 1, restock 1 |
| 2 | 10 | ranar, a, ga, num, watan, numtel | evenement 5, offre_limitee 2, promotion 1 |
| 3 | 7 | num, jakar, f, a, dosso, cikin | restock 3, lancement 2, ouverture 1 |
| 4 | 7 | ina, da, sabon, na, kira, numtel | lancement 3, annonce_service 3, restock 1 |
| 5 | 3 | yana, gidan, na, num, f, naira | annonce_service 2, ouverture 1 |
| 6 | 9 | cikin, kashi, num, a, kan, dari | promotion 8, offre_limitee 1 |
| 7 | 5 | ku, da, ina, mai, bude, ne | ouverture 2, annonce_service 2, promotion 1 |

## 4. Annonces les plus atypiques

Celles qui ressemblent le moins à toutes les autres.

| Annonce | Intention | Prête ? |
| --- | --- | --- |
| Gidan sana'ata zai buɗe nan ba da daɗewa ba a Dosso. 94 30 10 11. | ouverture | oui |
| Farashin shinkafa a Tahoua, ku zo nan da nan. 93 30 10 04. | promotion | non |
| An sake samun takardun shaida, naira 500. 08133456012. | restock | non |
| Ina canja wurin kudi da kuma karbar kudi zuwa Zinder. 95 30 10 17. | annonce_service | oui |
| Ina bude kasuwancina a mako mai zuwa. Ku zo. 08133456008. | ouverture | non |
| A ranar 2 ga watan Nuwamba, shagon shan magani na zai buɗe a birnin Zinder. 96 30 10 10. | ouverture | oui |
| Gidan cin abinci a Sokoto, siminti don 5,500 jakar waya 777. | annonce_service | non |
| Gidan daukar hoto na Kaduna yana daukar hotuna na ainihi, naira 1,500. +234 805 311 2234. | annonce_service | oui |
| Gidan shagon yanar gizo na yana yin kwafin a 25 F a shafi, a Niamey. 98 30 10 18. | annonce_service | oui |
| Gidan cin abinci na yana buɗewa a ranar 1 ga Nuwamba a Agadez, abincin yana da 1200 F. 97 30 10 22. | ouverture | oui |

## Limite

Traductions automatiques non relues (D-010, D-012) et très peu nombreuses : à lire comme un essai de la méthode.
