# Décisions du projet Kpata AI

Toute décision de conception est notée ici : la date, la décision, la raison, et
le statut. Statuts possibles : **proposé** (en attente de l'équipe) ou
**validé par l'équipe**.

Rappel de la règle d'or du cahier des charges : une affiche avec un prix, une
date, un numéro ou un lieu faux est un échec, même si elle est belle. En cas de
doute, le code renvoie `None` et c'est la validation qui refuse.

---

## D-001 — Numéro à 8 chiffres sans indicatif : le Bénin par défaut

- **Date** : 21 octobre 2026
- **Auteur** : Zozerigué (tâche A1)
- **Statut** : proposé
- **Décision** : `normaliser_telephone` accepte un paramètre optionnel
  `pays`. Un numéro de 8 chiffres sans indicatif est traité comme un ancien
  numéro béninois (on ajoute le `01` de tête), sauf si `pays="niger"` est passé.
  `normaliser_brief` passe `pays="niger"` quand le lieu du brief contient une
  ville clairement nigérienne : Niamey, Zinder, Maradi, Tahoua, Agadez, Dosso.
- **Raison** : 8 chiffres sans indicatif est réellement ambigu — le Bénin
  (ancien format) et le Niger ont tous deux des numéros à 8 chiffres. Garder le
  Bénin par défaut ne casse aucun des 67 tests existants, et le lieu du brief
  donne l'information manquante quand elle est disponible.
- **Limite connue** : si le commerçant est au Niger mais que son lieu n'est pas
  dans la liste des six villes (un village, un quartier), son numéro à 8
  chiffres sera préfixé `+229` à tort. Le numéro reste joignable sous sa forme
  nationale mais l'indicatif est faux. Deux pistes pour la Phase 1 : étendre la
  liste des villes, ou demander le pays au commerçant quand le numéro est
  ambigu. À trancher par l'équipe.

## D-002 — Un nombre seul n'est un prix que dans un champ de montant

- **Date** : 21 octobre 2026
- **Auteur** : Zozerigué (tâche A2)
- **Statut** : proposé
- **Décision** : `normaliser_prix` accepte un paramètre optionnel `champ`. Un
  nombre seul (`"3000"`, sans unité) n'est accepté comme prix que si
  `champ="price"` ou `champ="promotion"`. Dans un texte libre, il est refusé.
- **Raison** : dans une transcription, un nombre seul peut être un numéro de
  téléphone, une adresse ou une quantité. Afficher « 3000 F » sur une affiche
  alors que le commerçant donnait un numéro serait exactement l'échec que la
  règle d'or interdit. Quand la valeur vient du champ `price`, l'annotateur a
  déjà fait le travail d'interprétation : on peut lui faire confiance.
- **Conséquence** : un nombre seul n'a pas de devise. `detecter_devise("3000")`
  renvoie `None` et le champ `currency` du brief reste vide. On n'invente pas
  une devise.

## D-003 — Nouveau champ `currency` dans le brief

- **Date** : 21 octobre 2026
- **Auteur** : Zozerigué (tâche A2)
- **Statut** : proposé
- **Décision** : ajout du champ `currency` au schéma du brief. Valeurs
  possibles : `"XOF"` (franc CFA), `"NGN"` (naira), ou `None`. Il est déduit du
  prix ou de la réduction par `normaliser_brief`, jamais inventé, et n'écrase
  pas une devise déjà renseignée. Poids 1 dans le score C, obligatoire pour
  aucune intention.
- **Raison** : le projet couvre le Bénin (franc CFA), le Nigeria (naira) et le
  Niger (franc CFA). « 5000 » n'a pas le même sens dans les deux devises :
  afficher un prix sans sa devise est une information incomplète, donc
  trompeuse. Les réductions en montant gardent le symbole : `-10000 F` ou
  `-10000 ₦`.
- **À trancher** : faut-il rendre `currency` obligatoire dès qu'un `price` est
  présent ? Ce serait cohérent avec la règle d'or, mais cela bloquerait les
  briefs où le prix est un nombre seul. Proposition : non obligatoire en
  Phase 0, à réévaluer en Phase 1.

## D-004 — Les périodes de dates remplissent le début ET la fin

- **Date** : 21 octobre 2026
- **Auteur** : Zozerigué (tâche A3)
- **Statut** : proposé
- **Décision** : nouvelle fonction `extraire_periode(texte)` qui renvoie un
  couple `(début, fin)`. `normaliser_date` renvoie désormais le début de la
  période et non la dernière date trouvée. Dans `normaliser_brief`, une période
  dans `start_date` remplit aussi `end_date`, sans écraser une date de fin déjà
  renseignée. Un jour sans mois suivi de « au \<jour\> \<mois\> » prend le mois
  de la deuxième date : « du 28 octobre au 3 novembre » est correctement lu.
- **Raison** : « du 15 au 20 octobre » donnait « 20 octobre » comme date de
  début. Une affiche annonçant le début d'une promotion le jour de sa fin est
  une information fausse — exactement ce que la règle d'or interdit.
- **Note** : si une seule des deux bornes est valide (« du 28 au 30 février »),
  on ne garde que la borne sûre et la fin reste `None`. On ne garde jamais une
  date qui n'existe pas.

## D-005 — Poids revus selon le QA Agent ; seuil proposé à 0,6

- **Date** : 21 octobre 2026
- **Auteur** : Zozerigué (tâche B)
- **Statut** : proposé
- **Décision appliquée** : les poids suivent la criticité pour le QA Agent
  (cahier §12) et non la place sur l'affiche. `location` passe de 2 à 3 (le QA
  vérifie « lieu exact », et le lieu est obligatoire pour les sept intentions) ;
  `business_name` passe de 2 à 1 (nom propre fragile à l'ASR, non vérifié par
  le QA, `business_type` suffit à rédiger l'affiche).
- **Décision proposée, NON appliquée** : faire passer `SEUIL` de 0,5 à 0,6. La
  constante `SEUIL` reste à 0,5 dans le code ; la valeur proposée est exposée
  sous le nom `SEUIL_PROPOSE` pour pouvoir être testée sans changer le
  comportement du système.
- **Raison** : mesures sur les 20 annonces de `briefs_fr.json` (détail au §5 de
  `schema_annonce.md`). Aucun seuil testé ne produit de faux positif, avec aucun
  barème : le seuil ne protège donc pas de la règle d'or, ce sont les champs
  obligatoires et la validation qui le font. Monter le seuil ne peut que
  refuser des annonces légitimes. Avec les poids d'origine, 0,6 bloquait quatre
  annonces complètes et publiables ; avec le nouveau barème, 0,6 garde 20/20
  d'accords. C'est la seule combinaison qui ajoute une marge de sécurité sans
  rien casser.
- **Réserve** : 20 annonces sont trop peu pour trancher. À réexaminer sur les
  150 annonces de la tâche D, puis sur de vraies transcriptions en Phase 1,
  où l'ASR fera manquer des champs que l'annotation manuelle capture sans peine.

## D-006 — Trois écarts de nommage par rapport au cahier des charges

- **Date** : 21 octobre 2026
- **Auteur** : Zozerigué (tâche B)
- **Statut** : proposé
- **Décision** : le schéma s'écarte du §6 du cahier sur trois points, tous
  documentés au §2 de `schema_annonce.md`.
  1. Le champ `dates` du §6 est éclaté en `start_date` et `end_date`. L'exemple
     du §4 utilise lui-même les deux champs séparés, et le §12 demande au QA de
     vérifier que « les dates sont exactes » : c'est impossible avec un champ
     unique.
  2. Le `media` du §4 garde le nom `requested_media` du §6. Le cahier emploie
     les deux ; on retient celui du schéma de dataset, car c'est une demande de
     l'utilisateur et non le support finalement produit.
  3. `audio_path` et `transcript` (§6) ne sont pas des slots du brief mais des
     champs d'enveloppe de l'annonce. Ils sont décrits séparément au §1 du
     document. `audio_path` reste vide en Phase 0 (annonces écrites à la main)
     et devient obligatoire en Phase 1.
- **Raison** : le cahier des charges prime, mais il se contredit lui-même entre
  §4 et §6 sur les dates et le nom du support. Le choix retenu est celui qui
  rend la vérification du QA Agent possible.

## D-007 — Informations sous-entendues : fêtes à date fixe seulement

- **Date** : 21 octobre 2026
- **Auteur** : Zozerigué (tâche C)
- **Statut** : proposé
- **Décision** : on n'écrit une information déduite que si elle est certaine,
  vérifiable et indépendante de la personne.
  - **Fêtes à date fixe : on écrit la date.** Saint-Valentin (14 février), Noël
    (25 décembre), Nouvel An (1 janvier), fête du travail (1 mai).
  - **Fêtes mobiles : `null`, toujours.** Pâques, Tabaski (Aïd el-Kébir),
    Ramadan, Aïd el-Fitr.
  - **Tout le reste reste `null`** : pas de ville ajoutée à un nom de marché,
    pas de devise déduite du pays, pas de prix déduit de « prix cassés », pas de
    date calendaire déduite de « ce week-end ».
- **Raison** : une date de calendrier publique est identique chaque année, donc
  l'écrire n'est pas un pari. Une fête mobile change de date : écrire une date
  serait inventer une information, ce que la règle d'or interdit. La frontière
  retenue est donc « est-ce vérifiable sans demander à la personne ? ».
- **Conséquence sur l'existant** : l'annonce 16 de `briefs_fr.json`
  (Saint-Valentin) était classée `evenement`. Elle passe en `promotion` : une
  promotion à l'occasion d'une fête annonce la réduction, pas la fête. La date
  du 14 février est conservée, conformément à la règle ci-dessus. Corrigé dans
  `scripts/generer_briefs.py`.
- **À trancher** : faut-il une liste de fêtes dans le code, pour que la
  normalisation fasse ce travail automatiquement plutôt que l'annotateur ? Cela
  relève de la Phase 2 (extraction assistée par modèle).

## D-008 — Aucun texte écrit en Yorùbá ni en Hausa par l'équipe

> **RÉVISÉE le 21 octobre 2026 par D-010.** Aucun locuteur n'a été trouvé, et
> appliquer cette décision à la lettre laissait le projet sans aucune donnée
> dans ses langues cibles. La traduction automatique est désormais autorisée,
> mais **uniquement sous contrôle de fidélité** et marquée `traduit_auto`.
> Ce qui reste valable de D-008 : l'équipe n'écrit toujours aucun texte en
> Yorùbá ni en Hausa de sa propre main, et aucune traduction non contrôlée
> n'entre dans le jeu de données.

- **Date** : 21 octobre 2026
- **Auteur** : Zozerigué (tâche D)
- **Statut** : proposé
- **Décision** : l'équipe n'écrit aucun texte en Yorùbá ni en Hausa, et ne
  propose **aucune traduction automatique**, même marquée comme non vérifiée.
  Les fichiers `a_traduire_yoruba.json` et `a_traduire_hausa.json` contiennent
  le texte source en français (`transcript_source_fr`), les slots déjà annotés,
  et un champ `transcript` laissé à `null` qu'un locuteur natif remplira. Le
  champ `traducteur` recevra ses initiales.
- **Raison** : aucun membre de l'équipe ne parle ces langues. Une traduction
  fausse ne serait pas détectable par nous et contaminerait l'entraînement,
  l'évaluation et les conclusions du projet — le cahier §9 exige de mesurer les
  performances Yorùbá et Hausa séparément, ce qui n'a aucun sens sur des
  données dont on ne peut pas garantir la langue.
- **Choix de ne pas fournir de `proposition_auto`** : le prompt de mission
  l'autorisait pour aider le locuteur. On s'en abstient, car une proposition
  automatique ancre le traducteur sur une formulation peut-être fausse au lieu
  de le laisser traduire librement — et le risque qu'elle soit recopiée sans
  relecture est réel. À rediscuter avec l'équipe si les locuteurs la réclament.
- **Conséquence** : les 100 annonces Yorùbá et Hausa ne sont pas utilisables
  tant que la traduction n'est pas faite. Les tests ne vérifient aujourd'hui que
  la cohérence de leurs slots, pas leur texte. C'est le point bloquant principal
  de la Phase 0 : il faut trouver un locuteur Yorùbá et un locuteur Hausa.

## D-009 — Fusion des PR #1 à #5 sans relecture préalable

- **Date** : 21 octobre 2026
- **Auteur** : décision de l'équipe
- **Statut** : validé par l'équipe
- **Décision** : les Pull Requests #1 à #5 ont été fusionnées dans `main` sans
  relecture préalable, par décision de l'équipe, pour tenir la fin de la
  Phase 0 (25 octobre 2026). **Relecture a posteriori demandée** : Amen pour la
  normalisation (PR #1), Eudes pour le schéma (PR #2, refaite en PR #6). Suivi
  dans l'issue « Relecture a posteriori Phase 0 ».
- **Raison** : l'échéance de la Phase 0 est le 25 octobre et les tâches B et C
  étaient déjà en retard (attendues les 18 et 19 octobre). Fusionner maintenant
  débloque Amen et Eudes, qui travaillent tous deux sur des fichiers dépendant
  du schéma.
- **Écart assumé avec le README** : la règle 2 du `README.md` impose qu'une
  autre personne relise avant toute fusion dans `main`. Cette règle est
  volontairement suspendue pour ces cinq PR. Elle reste la règle par défaut
  pour la suite : cette exception ne crée pas de précédent.
- **Garanties conservées malgré l'absence de relecture** : `pytest` est vert sur
  `main` (830 tests), chaque PR a été fusionnée par un merge commit sans
  réécriture d'historique, et aucun commit n'a été fait directement sur `main`
  en dehors des fusions.
- **Incident technique à connaître** : la PR #1 a été fusionnée avec
  `--delete-branch`. La suppression de sa branche a fermé automatiquement la
  PR #2, qui était basée dessus, et GitHub refuse de rouvrir une PR dont la base
  n'existe plus. Le travail a été repris à l'identique dans la **PR #6**, basée
  sur `main`. Leçon pour la suite : sur une pile de PR, rebasculer les bases sur
  `main` **avant** de fusionner, et ne pas supprimer les branches tant que la
  pile n'est pas entièrement fusionnée.

## D-010 — Construire les données Yorùbá et Hausa sans locuteur humain

- **Date** : 21 octobre 2026
- **Auteur** : Zozerigué, sur décision de l'équipe
- **Statut** : proposé

### Constat

L'équipe n'a trouvé **aucun locuteur Yorùbá ni Hausa** pour traduire et
enregistrer les 100 annonces préparées à la tâche D de la Phase 0. La décision
D-008 interdisait toute traduction automatique : elle est **révisée ici**, parce
que son application stricte laisse le projet sans aucune donnée dans ses langues
cibles, ce qui est pire.

### Plan retenu

1. **Traduction automatique contrôlée** (tâche B). NLLB-200 distillé 600M
   traduit le français vers le Yorùbá et le Hausa, puis retraduit vers le
   français. Une annonce n'est acceptée que si les informations critiques
   survivent au double passage : chaque nombre (téléphone, prix, pourcentage,
   jour) doit apparaître à l'identique, le lieu et le nom du commerce doivent
   être conservés, et la retraduction doit redonner les mêmes valeurs
   normalisées. Toute annonce qui échoue est **rejetée, jamais corrigée à la
   main**.
2. **Voix de synthèse** (tâche C). MMS-TTS lit les traductions acceptées et
   produit des WAV mono 16 kHz, avec `SYNTH` comme identifiant de locuteur.
3. **Voix réelles pour évaluer la transcription**. Les corpus publics Common
   Voice et FLEURS fournissent de vrais enregistrements en Yorùbá et en Hausa.
   C'est la collecte d'Amen ; une note lui est adressée
   (`docs/note_pour_amen.md`) pour proposer d'ajouter FLEURS.
4. **Vérification humaine d'un échantillon** (tâche D). Un protocole prêt à
   l'emploi permet à un relecteur, s'il s'en présente un jour, de mesurer la
   qualité de 20 annonces par langue en une heure.

### Limites, dites franchement

- **Les voix de synthèse sont plus propres qu'un vrai commerçant.** Pas de
  bruit de marché, pas d'hésitation, pas d'accent régional, débit régulier. Tout
  score de transcription obtenu sur ces audios sera **trop optimiste** et ne
  prédit pas la performance en situation réelle.
- **La séparation des données par locuteur n'a aucun sens sur la synthèse.** Il
  n'y a qu'une seule voix par langue. Les splits par locuteur exigés au §6 du
  cahier des charges ne sont possibles que sur les voix réelles (Common Voice,
  FLEURS).
- **La traduction automatique peut produire un Yorùbá ou un Hausa peu naturel.**
  Le contrôle vérifie que les informations critiques sont préservées, pas que la
  phrase est bien tournée. Une traduction peut passer tous les contrôles et
  rester maladroite, voire incompréhensible pour un locuteur. Seule la tâche D
  peut le mesurer.
- **Personne dans l'équipe ne peut relire ces textes.** C'est la limite qui
  englobe toutes les autres.

### Impact sur l'évaluation

Tout résultat du projet sera donné **séparément par langue et par origine des
données** : réelle ou synthétique. Un score global mélangeant les deux n'a pas
de sens et ne sera pas publié. Cette séparation est plus exigeante que le §9 du
cahier des charges, qui demande seulement de distinguer Yorùbá et Hausa.

### Deux nouvelles valeurs pour le champ `source`

- `traduit_auto` : traduction automatique ayant **passé les contrôles** de
  fidélité de la tâche B. Distinct de `traduit_non_verifie`, qui désigne une
  traduction automatique sans aucun contrôle.
- `synthese_vocale` : audio produit par un modèle de synthèse, pas par une voix
  humaine.

Ces deux valeurs ne servent **jamais** à mesurer une performance présentée comme
réelle. Elles sont utilisables pour développer et déboguer la chaîne de
traitement.

### Licences

NLLB-200 et MMS-TTS sont tous deux sous licence **CC-BY-NC 4.0**, donc
**non commerciale**. C'est acceptable pour un projet d'école, mais cela interdit
toute exploitation commerciale de Kpata AI entraîné sur ces données. Le cahier
des charges demande explicitement de vérifier les licences avant réutilisation
commerciale : c'est fait, et c'est bloquant pour un usage commercial. Détail
dans `docs/fiche_donnees.md`.

## D-011 — Synthèse vocale suspendue : les tokenizers MMS-TTS ne lisent pas les chiffres

- **Date** : 27 décembre 2026
- **Auteur** : Zozerigué (tâche B de la Phase 1)
- **Statut** : proposé
- **Décision** : la synthèse vocale est **suspendue**, en attente d'une décision
  de l'équipe. Les traductions acceptées ne sont pas lues par MMS-TTS tant que
  ce point n'est pas tranché.
- **Constat, mesuré avant tout lancement de la synthèse** : pour chaque langue,
  le tokenizer du modèle (`AutoTokenizer.from_pretrained`) a été chargé et les
  caractères des traductions acceptées, en minuscules, ont été comparés à
  `get_vocab()`. Les **chiffres 0 à 9 sont absents du vocabulaire** des deux
  modèles, `facebook/mms-tts-yor` et `facebook/mms-tts-hau` : ils sont ignorés
  en silence, sans erreur. Un prix ou un numéro de téléphone ne serait donc pas
  prononcé dans l'audio, alors que la règle d'or du cahier (§7.2) interdit
  qu'une information critique manque sur l'affiche.
- **Détail des caractères absents** :
  - **yoruba** (9 annonces acceptées, 57 caractères distincts, vocabulaire de
    44 entrées) : les dix chiffres `0` à `9`, `%`, `+`, `,`, `.`, `[`, `]`, les
    lettres `c` et `v`, et **U+0323 (combining dot below)**, le point souscrit
    des voyelles à ton ouvert (`ẹ`, `ọ`). Ce dernier point est aussi grave que
    les chiffres : le point souscrit disparaîtrait, donc la voyelle serait lue
    avec le mauvais ton.
  - **hausa** (12 annonces acceptées, 39 caractères distincts, vocabulaire de
    35 entrées) : les chiffres `0`, `1`, `2`, `3`, `4`, `5`, `7`, `8`, `9`
    (le `6` est présent), `+`, `,`, `.`.
- **Raison** : lancer la synthèse maintenant produirait des audios amputés de
  leurs prix, de leurs numéros et, en yoruba, de leurs tons, sans aucun
  avertissement. Un jeu de données dont on sait qu'il est faux ne doit pas être
  produit.
- **Pistes à trancher par l'équipe** : écrire les nombres en lettres avant la
  synthèse (en yoruba et en hausa, ce qui suppose de faire confiance à une
  conversion que personne dans l'équipe ne peut relire) ; ou renoncer à MMS-TTS
  pour ces annonces et attendre de vraies voix.
- **Ce qui n'a pas été touché** : aucune règle de `extraction.py` ni de
  `controle_traduction.py` n'a été modifiée pour améliorer un score. Les taux
  d'acceptation de la traduction (yoruba 9/50, hausa 12/50) sont ce qu'ils sont.

## D-012 — Correction du contrôle des numéros de téléphone

- **Date** : 27 décembre 2026
- **Auteur** : Zozerigué
- **Statut** : proposé
- **Constat** : tout numéro donné sans indicatif était rejeté, même intact. Le
  contrôle cherchait la forme normalisée (`2290196111004`) dans un texte qui
  contient la forme dite (`0196111004`).
- **Décision** : chaque numéro du texte est normalisé avant la comparaison. La
  règle n'est pas assouplie : un seul chiffre différent provoque un rejet (tests
  ajoutés). Même principe pour les dates impossibles voulues (« 30 février »),
  qui doivent rester telles quelles.
- **Effet**, sur les mêmes traductions, sans relancer NLLB : Yorùbá de 9 à 26 sur
  50, Hausa de 12 à 44 sur 50.
- **Limite importante** : le contrôle protège les informations critiques, pas le
  sens. Des annonces acceptées ont une retraduction fausse (« Le ciment est
  revenu » devient « Smith est retourné »). Une relecture humaine reste nécessaire.
- **Autre cause de rejet** : sur les pourcentages en Yorùbá, NLLB répète parfois
  le même groupe de mots jusqu'à la limite de longueur.

## D-013 — Le générateur ne perd plus aucune information

- **Date** : 27 décembre 2026
- **Auteur** : Zozerigué (fichier d'Eudes, relecture demandée à Eudes)
- **Statut** : proposé
- **Décision** : `champs_oublies` compare le texte produit au brief. Un champ
  oublié est ajouté sur sa propre ligne ; s'il manque encore, le texte est refusé.
- **Raison** : 7 annonces d'ouverture sur 108 perdaient leur produit et leur prix.
  Trois phrases sont aussi reformulées pour éviter les fautes d'accord
  (« téléphones est de nouveau disponible »).

## D-014 — Les annonces jumelles restent du même côté

- **Date** : 27 décembre 2026
- **Auteur** : Zozerigué
- **Statut** : proposé
- **Décision** : les annonces presque identiques forment une famille, et une
  famille n'est jamais coupée entre entraînement et test.
- **Raison** : le fichier Hausa est la transposition du fichier Yorùbá. Un
  découpage au hasard donne un score très supérieur au vrai (les deux sont dans
  `resultats_phase2_source_fr.md`). C'est le score prudent qui compte.

## D-015 — Common Voice se télécharge à la main

- **Date** : 27 décembre 2026
- **Auteur** : Zozerigué
- **Statut** : proposé
- **Constat** : depuis octobre 2025, Common Voice n'est plus sur Hugging Face. Il
  faut un compte sur Mozilla Data Collective et accepter ses conditions.
- **Décision** : commencer l'évaluation vocale avec FLEURS, qui se charge par
  script, et ajouter Common Voice ensuite. Licence à revérifier au téléchargement.

## D-016 — Architecture de la Phase 6

- **Date** : 27 décembre 2026
- **Auteur** : Zozerigué (tâche d'Eudes, relecture demandée à Eudes)
- **Statut** : proposé
- **Le texte de l'affiche est placé par le code**, avec une police fournie dans le
  dépôt (Archivo, licence OFL). Aucune IA n'écrit dans l'image. Le visuel est un
  motif dessiné par le code, ou la photo du commerçant s'il en donne une.
- **Le commerçant confirme le brief avant toute génération.** C'est la dernière
  protection contre une erreur de transcription ou de traduction.
- **Un nombre changé par la traduction est redemandé**, jamais gardé.
- **Contrôle qualité** : il compare texte et affiches au brief, et renvoie vers
  l'agent concerné. Après trois refus, rien n'est livré.
- **Ce que le contrôle ne voit pas** : une erreur déjà présente dans le brief. Il
  vérifie que l'affiche correspond au brief, pas que le brief est vrai.
- **À trancher** : pour le Yorùbá et le Hausa, l'application traduit d'abord en
  français, puis extrait. Le choix du modèle vocal (`MODELE_ASR` dans
  `outils.py`) attend `docs/resultats_asr.md`.

## D-017 — MMS pour la voix, et tous les nombres dits à l'oral sont retapés

- **Date** : 27 décembre 2026
- **Auteur** : Zozerigué (tâche d'Eudes, relecture demandée à Eudes)
- **Statut** : proposé
- **Mesure** : 100 audios réels par langue (FLEURS, test), sur Colab. Tableau dans
  `resultats_asr.md`, phrases dans `data/tableau_reference/transcriptions_asr.csv`.
- **Modèle retenu** : `facebook/mms-1b-all`. WER de 57 % en Yorùbá (28 % sans les
  tons) et 26 % en Hausa. Whisper large fait 101 % et 87 %.
- **Constat sur les nombres**, dans les phrases dont la référence en contient :

  | | Yorùbá | Hausa |
  | --- | ---: | ---: |
  | Phrases | 16 | 20 |
  | Tous les nombres exacts | 11 | 2 |
  | Au moins un nombre faux écrit en chiffres | 2 | 13 |

  Exemples en Hausa : 800 devient 18, 400 devient 40, 40 000 devient 240. Rien ne
  signale l'erreur.
- **Décision** : dans une note vocale, téléphone, prix, réduction et dates
  chiffrées ne sont jamais repris tels quels. Kpata affiche ce qu'il a entendu et
  demande au commerçant de taper la valeur. C'est la règle d'or appliquée à l'oral.
- **Limites** : l'échantillon de nombres est petit. FLEURS contient des phrases
  générales, pas des annonces. Un prix facultatif que Kpata n'entend pas du tout
  n'est pas redemandé : il manque à l'écran de confirmation, où il faut l'ajouter.
- **Licence** : MMS est en CC-BY-NC 4.0, donc sans usage commercial.
- **Reste à tester** : la chaîne complète sur de vraies annonces parlées.

## D-018 — Les nombres passent en chiffres avant la traduction

- **Date** : 28 décembre 2026
- **Auteur** : Zozerigué (tâche d'Eudes, relecture demandée à Eudes)
- **Statut** : proposé
- **Mesure** : MMS sur 60 phrases NaijaVoices par langue, choisies par mots-clés
  (commerce, argent, chiffres). Ce sont des phrases lues, pas des annonces, et
  certaines ne parlent pas de commerce. Les phrases ne sont pas publiées ici.

  | | Yorùbá | Hausa |
  | --- | ---: | ---: |
  | WER | 59 % | 50 % |
  | WER sans les tons | 39 % | 50 % |
  | CER | 22 % | 14 % |
  | Phrases avec un nombre | 7 | 12 |
  | Tous les nombres exacts | 2 | 1 |

- **Constat** : NLLB déforme les nombres écrits en mots (255 devient 215, une année
  disparaît) et peut répéter un groupe de mots en boucle.
- **Décision** :
  1. `nombres.py` convertit les nombres en mots en chiffres avant la traduction.
  2. `fidelite.py` compare les nombres avant et après, et repère les boucles et les
     nombres cassés (« d00 »). Les alertes sont montrées au commerçant.
  3. Un prix perdu ou changé est redemandé, **même facultatif**. Cela réduit la
     limite notée en D-017, sauf si la voix elle-même n'a pas donné le nombre.
  4. Traduction vide ou en boucle : toutes les informations sont redemandées.
  5. L'application affiche la traduction, pour que le commerçant puisse la relire.
- **`chiffres_conserves` compte maintenant aussi les nombres en mots.** Sur FLEURS,
  avec ce calcul, MMS a tous les nombres exacts dans 12 phrases sur 19 en Yorùbá et
  2 sur 20 en Hausa. `resultats_asr.md` garde l'ancien calcul (chiffres seulement) ;
  le choix de MMS ne change pas.
- **Ce que ce contrôle ne voit pas** : un contresens. « Ne joue pas un rôle » est
  devenu « a joué un rôle » sans aucune alerte.
- **Limites** : personne dans l'équipe ne parle Yorùbá ni Hausa. Les règles des
  nombres viennent des règles connues de ces langues et de quelques phrases dont
  on connaît l'original ; un locuteur doit les relire. Un nombre lu
  ainsi n'est jamais publié sans que le commerçant le tape.
- **À vérifier par Amen** : dans `briefs_yoruba_auto.json`, deux annonces ont un
  nombre en mots différent du nombre entre crochets (la livraison à moto à Ibadan,
  et le studio photo à Ibadan). Je ne les ai pas modifiées.
- **Effet mesuré sur NLLB** (28 décembre, Colab, `scripts/comparer_traduction.py`, 99
  textes NaijaVoices). Phrases dont tous les nombres sont gardés par la traduction :

  | | Phrases avec un nombre | Avant | Après |
  | --- | ---: | ---: | ---: |
  | Yorùbá, vrai texte | 5 | 4 | 5 |
  | Yorùbá, sortie de MMS | 1 | 0 | 1 |
  | Hausa, vrai texte | 9 | 6 | 9 |
  | Hausa, sortie de MMS | 4 | 2 | 4 |
  | Total | 19 | 12 | 19 |

  C'est un petit échantillon, et le même texte y figure parfois deux fois (vrai texte
  et MMS). Un nombre mal entendu par MMS reste faux. Une phrase tourne encore en boucle.
- **La monnaie change parfois alors que le nombre est juste** : 200 nairas deviennent
  200 livres sterling. `monnaie_changee` le signale et le prix est redemandé. Sur les
  70 annonces traduites, ce contrôle ne donne aucune fausse alerte.
- **Limite principale désormais : les produits et les noms propres.** Dans ce même
  test, NLLB traduit mal des mots de commerce et change des prénoms. Aucun contrôle
  automatique ne le voit. L'application montre donc aussi le texte d'origine à côté du
  français, mais un commerçant qui ne lit pas le français ne peut pas vérifier seul.

## D-019 — Bilan des Phases 4 et 5

- **Date** : 28 décembre 2026
- **Auteur** : Zozerigué
- **Statut** : proposé
- **Phase 5** : un MLP (PyTorch) comparé aux modèles classiques sur les mêmes
  découpages. Il ne les bat dans aucune des trois langues (français : 0,60 contre 0,67
  de macro-F1). Avec 26 à 150 annonces, ce résultat est attendu : on garde la
  régression logistique dans l'application. Côté voix, le modèle pré-entraîné MMS est
  retenu (D-017), sans réentraînement.
- **Phase 4** : les cinq étages du cahier sont mesurés par langue, sauf la note
  humaine (grille prête, à faire remplir) et les vraies annonces parlées.
- **Commerçant simulé** (`commercant.py`) : il connaît la vraie annonce, répond aux
  questions et corrige l'écran. On compte ce qu'il a dû faire.
- **Constat** : après un aller-retour par la langue, le lieu et le téléphone
  survivent, mais **le produit presque jamais** (0 sur 15 en Yorùbá, 3 sur 26 en Hausa,
  comparaison exacte).
- **Défaut trouvé et corrigé** : quand Kpata se trompait de type d'annonce, il posait
  une question sans rapport et le commerçant restait bloqué. Le type peut maintenant
  être changé dès l'écran des questions.
- **Exception à D-011** : `chaine_complete.py --voix` utilise MMS-TTS pour vérifier que
  la chaîne va au bout. Ces audios sans chiffres ne sont ni gardés ni ajoutés au jeu de
  données.

## D-020 — Une application mobile Expo, Android d'abord

- **Date** : 28 décembre 2026
- **Auteur** : Zozerigué (tâche d'Eudes)
- **Statut** : proposé
- **Décision** : l'application du commerçant est faite avec **Expo (React Native)** et
  s'essaie avec **Expo Go**. L'application Streamlit reste pour les tests de l'équipe.
- **Version** : SDK 58, celle d'Expo Go sur le Play Store en décembre 2026. Il passera
  au SDK 59 début janvier 2027 : il faudra mettre le projet à jour à ce moment-là.
- **Pourquoi un serveur** : les modèles de voix et de traduction pèsent plus de 6 Go.
  Ils ne tiennent pas dans un téléphone. Sans internet, l'application s'ouvre mais ne
  peut pas créer d'affiche.
- **Vie privée** : la note vocale est effacée du serveur dès qu'elle est transcrite. Les
  campagnes y restent au plus deux heures, en mémoire. « Mes affiches » est gardé sur le
  téléphone seulement.
- **À trancher par l'équipe** : où héberger le serveur, avec quel budget, et comment
  limiter l'accès. Il n'y a pas encore de compte utilisateur ni de limite de demandes.
- **Pas encore testé** : un vrai téléphone, et les vrais modèles derrière l'application.
- **Rappel** : MMS et NLLB sont non commerciaux. Il faudra les remplacer avant tout
  usage payant.

## D-021 — Des règles pour le type d'annonce, un lexique pour le produit

- **Date** : 28 décembre 2026
- **Auteur** : Zozerigué
- **Statut** : proposé
- **Constat** : sur des phrases plus libres, le modèle seul ne trouvait le type que dans
  48 % des annonces. Le nom du commerce n'était jamais lu, et le produit se perdait
  presque toujours dans la traduction.
- **Décision** :
  1. `intention.py` applique d'abord les définitions et l'ordre de priorité du guide
     d'annotation. Le modèle appris ne décide que si aucune règle ne s'applique.
  2. `lexique.py` cherche 99 produits directement dans le texte Yorùbá ou Hausa. S'il est
     d'accord avec la traduction, rien ne change. Si la traduction n'a pas de produit
     connu, il en propose un, avec une alerte. S'ils se contredisent, Kpata demande.
  3. 112 annonces variées servent à l'entraînement et au réglage. Elles sont écrites par
     une IA (`source` = `genere_ia`) et rangées à part, dans `data/entrainement/`.
- **Exception à D-008 et D-010** : le lexique contient des mots Yorùbá et Hausa écrits par
  une IA. Ce sont des mots isolés, jamais des textes, jamais montrés au public. Ils sont
  tous marqués `a_valider`. **Un locuteur doit les relire avant la soutenance**
  (`src/kpata/donnees/lexique_produits.csv`).
- **Mesure** : `resultats_comprehension.md`. La même IA a écrit les annonces de test et
  les règles : ces scores sont sûrement trop bons.
- **Limites** : le nom du commerce n'est pas deviné dans une note vocale, faute de
  majuscules. Le produit reste le point le plus faible en Yorùbá et en Hausa.

## D-022 — Un APK de démonstration avec un exemple intégré

- **Date** : 28 décembre 2026
- **Auteur** : Zozerigué
- **Statut** : proposé
- **Décision** : l'application Android est fabriquée en APK sur les serveurs d'Expo (profil
  `preview`). Sans adresse de serveur, elle montre une campagne d'exemple, toujours la même,
  signalée sur chaque écran. Elle ne fait jamais croire que la voix a été comprise.
- **Corrigé** : un réglage du module photo retirait l'accès au micro dans l'APK.
- **Limite** : pour comprendre une vraie annonce, il faut toujours un serveur en `https://`.

## D-023 — Nouveau design : la voix devient un pagne

- **Date** : 28 décembre 2026
- **Auteur** : Zozerigué
- **Statut** : proposé
- **Décision** : l'application est redessinée autour de motifs de pagne. Elle gagne un profil
  du commerce, six styles d'affiches, la photo du produit, les affiches gardées, des idées et
  la lecture des questions en français.
- **Les affiches sont dessinées sur le téléphone** (`src/Affiche.tsx`), à partir du brief que
  le commerçant a confirmé. Le serveur contrôle toujours l'annonce et écrit le texte. La photo
  ne quitte plus le téléphone.
- **Sans serveur**, le commerçant peut faire une vraie affiche en répondant aux questions. Parler
  montre un exemple, signalé comme tel. Rien n'est deviné.
- **Sans réseau**, la note vocale est gardée sur le téléphone et renvoyée quand il le demande.
- **Corrigé** : changer la réduction effaçait la monnaie du prix.
- **À savoir** : le contrôle qualité du serveur porte sur le brief et le texte, pas sur l'image
  dessinée par le téléphone. Les tailles de texte ont été essayées avec des annonces longues.
- **Pas encore fait** : enlever le fond d'une photo, lire les questions en Yorùbá et en Hausa.
- **Pas encore testé** : un vrai téléphone (micro, photo, partage, enregistrement).
