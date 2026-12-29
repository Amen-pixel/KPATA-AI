# La chaîne complète, de la voix à l'affiche

Généré par `scripts/chaine_complete.py`. Ne pas modifier à la main.

Annonces complètes traduites automatiquement. Un commerçant simulé, qui connaît la vraie annonce, répond aux questions, corrige l'écran de vérification et confirme.

> **Pas encore lancé avec la voix.** Il faut Colab : `--texte --voix`.

| Entrée | Langue | Annonces | Demande comprise | Produit compris | Lieu compris | Champs tapés (moyenne) | Champs corrigés (moyenne) | Livrées | Livrées avec une erreur |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Texte français | yoruba | 18 | 16 / 18 | 12 / 15 | 18 / 18 | 0.2 | 0.1 | 18 / 18 | 0 |
| Texte français | hausa | 31 | 30 / 31 | 21 / 26 | 31 / 31 | 0.1 | 0.1 | 31 / 31 | 0 |
| Traduit puis retraduit | yoruba | 18 | 14 / 18 | 2 / 15 | 18 / 18 | 0.8 | 0.7 | 18 / 18 | 0 |
| Traduit puis retraduit | hausa | 31 | 22 / 31 | 5 / 26 | 30 / 31 | 0.7 | 0.7 | 31 / 31 | 0 |

« Compris » : juste du premier coup, avant toute réponse. Un produit compte seulement s'il est identique à l'annotation : « bissap » au lieu de « jus de bissap » compte comme faux.

Les annonces ont été choisies parce que leurs nombres survivaient à la traduction : les résultats « retraduit » et « texte » sont donc un peu trop bons.
