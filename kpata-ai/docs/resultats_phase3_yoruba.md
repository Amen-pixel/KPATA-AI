# Résultats de la Phase 3 — corpus `yoruba`

Généré par `scripts/phase3_clustering.py`. Ne pas modifier à la main.

26 annonces. Les algorithmes ne voient pas les intentions ; on s'en sert seulement après, pour comparer.

## 1. Vue d'ensemble (PCA)

![PCA](figures/pca_yoruba.png)

## 2. Les familles trouvées ressemblent-elles aux intentions ?

ARI : 0 = hasard, 1 = groupes identiques aux intentions.

| Algorithme | Groupes | ARI |
| --- | ---: | ---: |
| K-Means | 7 | 0.07 |
| Hiérarchique | 7 | 0.07 |
| DBSCAN | 1 | 0.00 |

Silhouette du K-Means selon le nombre de groupes : 2 → 0.07, 3 → 0.08, 4 → 0.07, 5 → 0.10, 6 → 0.10, 7 → 0.10, 8 → 0.09, 9 → 0.09, 10 → 0.10, 11 → 0.10, 12 → 0.09. Plus c'est proche de 1, plus les groupes sont nets.

## 3. Contenu des groupes K-Means

| Groupe | Annonces | Mots typiques | Intentions dedans |
| --- | ---: | --- | --- |
| 1 | 3 | ni, num, náà, ti, naira, sí | lancement 1, ouverture 1, restock 1 |
| 2 | 2 | ìlú, abeokuta, ní, aṣọ, ọjọ́, tuntun | lancement 1, evenement 1 |
| 3 | 4 | ṣí, yóò, ilé, mi, ní, osogbo | ouverture 3, annonce_service 1 |
| 4 | 6 | ibadan, ní, num, numtel, ilé, ń | evenement 2, offre_limitee 1, lancement 1 |
| 5 | 4 | ẹ, sí, láti, lórí, wá, nílùú | promotion 2, evenement 1, annonce_service 1 |
| 6 | 5 | mo, ṣe, ń, tẹlifóònù, kétou, numtel | annonce_service 3, lancement 1, ouverture 1 |
| 7 | 2 | oyo, gba, tẹlifóònù, lórí, ní, kan | offre_limitee 1, restock 1 |

## 4. Annonces les plus atypiques

Celles qui ressemblent le moins à toutes les autres.

| Annonce | Intention | Prête ? |
| --- | --- | --- |
| Ẹgbẹ́ ẹgbẹ̀rún márùnléláàádọ́ta [500] ló máa ń fi ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ ẹ̀kẹ́ [234 805 888 9900] ránṣẹ́ sí Ibadan. | lancement | oui |
| Ìwọ̀n owó lórí tẹlifóònù ní Oyo. +234 803 777 8899. | offre_limitee | non |
| Mo jẹ onímọ̀ iná mànàmáná nílùú Lagos, mo ń fi ilé ṣe àtúnṣe. +234 805 202 1222. | annonce_service | oui |
| Ẹ wá sí Ilorin, ẹ tètè dé. 08123456004. | promotion | non |
| A ti ṣe ayẹyẹ kan nílé mi nílùú Lagos, ẹ wá pọ̀. 08123456014. | evenement | non |
| Mo máa ń ṣe aṣọ tí wọ́n bá ṣe ní Kétou. 0197111007. | annonce_service | oui |
| Ilé ìtajà ńlá kan lọ́jọ́ Sunday ní ọjà Ibadan. 08123456013. | evenement | oui |
| Mo ń ṣí ilé ìtajà tẹlifóònù ní Kétou ní ọjọ́ Monday. 0196111004. | ouverture | oui |
| Ilé ìtajà orí Íńtánẹ́ẹ̀tì mi ń ṣe àdàkọ ojúewé náà ní àádọ́ta [50] naira ní Osogbo. 08123456020. | annonce_service | oui |
| Mo ní àǹfààní láti ràn yín lọ́wọ́, ẹ kàn sí mi lórí fóònù 08123456022. | annonce_service | non |

## Limite

Traductions automatiques non relues (D-010, D-012) et très peu nombreuses : à lire comme un essai de la méthode.
