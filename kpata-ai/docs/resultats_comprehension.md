# La compréhension, mesurée sur des annonces mises de côté

Généré par `scripts/mesurer_comprehension.py`. Ne pas modifier à la main.

> Les 112 annonces variées ont été **écrites par une IA**, en français, pour imiter une façon plus libre de parler. La même IA a écrit les règles : même si les erreurs de la partie test n'ont pas été lues, ces scores sont **sûrement trop bons**. Seules de vraies annonces diront le vrai niveau.

## Type d'annonce (56 annonces de test)

| Méthode | Accuracy | Macro-F1 |
| --- | ---: | ---: |
| Modèle seul | 48% | 0.48 |
| Règles du guide, puis modèle | 93% | 0.92 |

## Les informations (56 annonces de test)

« Sans majuscules » imite la sortie du modèle vocal.

| Champ | Présents | Trouvés (texte écrit) | Trouvés (sans majuscules) | Inventés |
| --- | ---: | ---: | ---: | ---: |
| Téléphone | 56 | 100% | 98% | 0 |
| Prix | 19 | 95% | 95% | 0 |
| Réduction | 6 | 83% | 83% | 0 |
| Début | 17 | 94% | 94% | 0 |
| Fin | 3 | 100% | 100% | 0 |
| Lieu | 56 | 98% | 93% | 0 |
| Produit | 43 | 53% | 49% | 4 |
| Nom du commerce | 20 | 100% | 0% | 0 |
| Événement | 8 | 100% | 100% | 0 |

Le produit est compté mot pour mot. En acceptant le même produit dit autrement (« sac de maïs » pour « maïs ») : **35 sur 43**.

Le nom du commerce n'est jamais deviné dans un texte sans majuscules : le commerçant l'écrit lui-même.

## Le produit, à partir du Yorùbá et du Hausa

Traductions NLLB du dépôt, avec et sans le lexique de 99 produits.

| Langue | Annonces | Lexique | Bon produit | Mauvais produit affiché | Demandé au commerçant | dont le bon est proposé |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| yoruba | 17 | sans | 2 | 5 | 10 | 0 |
| hausa | 33 | sans | 12 | 11 | 10 | 0 |
| yoruba | 17 | avec | 4 | 3 | 10 | 1 |
| hausa | 33 | avec | 14 | 7 | 12 | 4 |

Le lexique a été écrit par une IA et **aucun locuteur ne l'a relu**. Ces annonces sont aussi traduites par une machine. Ce résultat reste donc à confirmer avec de vraies phrases.
