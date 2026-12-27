# Résultats de la Phase 3 — corpus `source_fr`

Généré par `scripts/phase3_clustering.py`. Ne pas modifier à la main.

150 annonces. Les algorithmes ne voient pas les intentions ; on s'en sert seulement après, pour comparer.

## 1. Vue d'ensemble (PCA)

![PCA](figures/pca_source_fr.png)

## 2. Les familles trouvées ressemblent-elles aux intentions ?

ARI : 0 = hasard, 1 = groupes identiques aux intentions.

| Algorithme | Groupes | ARI |
| --- | ---: | ---: |
| K-Means | 7 | 0.32 |
| Hiérarchique | 7 | 0.25 |
| DBSCAN | 11 (+ 2 isolées) | 0.06 |

Silhouette du K-Means selon le nombre de groupes : 2 → 0.04, 3 → 0.05, 4 → 0.05, 5 → 0.06, 6 → 0.06, 7 → 0.06, 8 → 0.06, 9 → 0.07, 10 → 0.08, 11 → 0.08, 12 → 0.09. Plus c'est proche de 1, plus les groupes sont nets.

## 3. Contenu des groupes K-Means

| Groupe | Annonces | Mots typiques | Intentions dedans |
| --- | ---: | --- | --- |
| 1 | 18 | ma, dans, boutique, grande, numtel, à | evenement 6, promotion 5, restock 3 |
| 2 | 17 | lance, je, de, numtel, mon, f | lancement 13, ouverture 2, promotion 1 |
| 3 | 40 | numpct, moins, sur, les, à, numtel | promotion 31, offre_limitee 9 |
| 4 | 25 | num, le, à, f, sac, est | ouverture 5, evenement 5, restock 5 |
| 5 | 15 | j, reçu, ai, la, numtel, prochaine | restock 6, evenement 3, ouverture 3 |
| 6 | 21 | naira, num, mon, la, à, sont | annonce_service 6, restock 6, ouverture 3 |
| 7 | 14 | je, répare, téléphones, j, numtel, à | annonce_service 9, offre_limitee 2, ouverture 2 |

## 4. Annonces les plus atypiques

Celles qui ressemblent le moins à toutes les autres.

| Annonce | Intention | Prête ? |
| --- | --- | --- |
| Je fais le transfert d'argent et le retrait à Zinder. 95 30 10 17. | annonce_service | oui |
| Mon auto-école à Calavi donne 10 000 F de réduction sur l'inscription. Appelez le 0196777888. | promotion | oui |
| Course de chevaux le 14 mars à Katsina. 08133456009. | evenement | oui |
| Je fais la couture sur mesure à Kétou. 0197111007. | annonce_service | oui |
| Mon restaurant ouvre bientôt à Osogbo. 08123456011. | ouverture | oui |
| Séance photo à moins 25% à Ouidah ce mois-ci. Contact : 0197888999. | promotion | oui |
| Samedi uniquement, le riz jollof est à ₦2000 à Ibadan. 08123456006. | offre_limitee | oui |
| Les sacs passent de 12 000 à 9 000 naira à Abeokuta. +234 805 222 3344. | promotion | oui |
| Coiffeur : moins 30% mercredi et jeudi. Mon numéro 0196112233. | promotion | non |
| Au restaurant à Porto-Novo, poulet braisé à 2 500 F jeudi et vendredi seulement. Numéro : +229 01 96 55 44 33. | offre_limitee | oui |

## Limite

Textes français. La comparaison des mots Yorùbá et Hausa demandée par le cahier (Phase 3) reste à faire après la traduction, avec `--corpus`.
