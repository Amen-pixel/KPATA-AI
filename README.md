<div align="center">

<img src=".github/workflows/banniere.svg" width="100%" alt="Kpata AI">

### Une note vocale en Yorùbá ou Hausa devient une affiche en français.

[![Tests](https://github.com/Amen-pixel/KPATA-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/Amen-pixel/KPATA-AI/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.12-1F5C46)
![Expo](https://img.shields.io/badge/Mobile-Expo-211A10)
![Statut](https://img.shields.io/badge/Statut-en%20développement-F5B014)

**[Voir le site](https://kpata-ai.vercel.app/)** · **[Docs](kpata-ai/docs)** · **[Participer](https://kpata-ai.vercel.app/)**

<img src="https://kpata-ai.vercel.app/img/aff-sandales-pagne.webp" width="150" alt="Affiche Pagne"> <img src="https://kpata-ai.vercel.app/img/aff-sandales-marche.webp" width="150" alt="Affiche Marché"> <img src="https://kpata-ai.vercel.app/img/aff-sandales-soleil.webp" width="150" alt="Affiche Soleil"> <img src="https://kpata-ai.vercel.app/img/aff-sandales-nuit.webp" width="150" alt="Affiche Nuit">

</div>

## 💡 Pourquoi Kpata ?

Un commerçant présente, négocie et conseille toute la journée dans sa langue. Pour faire une affiche, il devrait rédiger en français et apprendre un logiciel. **Avec Kpata, il parle.**

Selon AFRISTAT (enquête ERI-ESI 2017-2018), dans l’UEMOA, l’économie informelle représente **92 % des emplois** et **11,4 millions de petites unités de production**, dont **60 % dirigées par des femmes**.

L’affiche est en français parce que beaucoup de publicités de la région se partagent ainsi : le commerçant garde sa langue, et ses clients lisent l’affiche.

## 🎙️ De la voix à l’affiche

| 1. Parler | 2. Vérifier | 3. Choisir | 4. Partager |
| :---: | :---: | :---: | :---: |
| <img src="https://kpata-ai.vercel.app/img/app-parler.webp" width="180" alt="Parler"> | <img src="https://kpata-ai.vercel.app/img/app-verifier.webp" width="180" alt="Vérifier"> | <img src="https://kpata-ai.vercel.app/img/app-style.webp" width="180" alt="Choisir"> | <img src="https://kpata-ai.vercel.app/img/app-prete.webp" width="180" alt="Partager"> |
| Produit, prix, lieu, jour | Corriger en une touche | Six styles | Statut, portrait, carré |

```mermaid
flowchart LR
    A([🎙️ Voix]) --> B[Transcrire] --> C[Traduire] --> D[Comprendre] --> E{Vérifier} --> F([🖼️ Affiche])
```

## 📱 L’application, écran par écran

<table>
<tr><td align="center"><img src="https://kpata-ai.vercel.app/img/app-bienvenue.webp" width="170" alt="Bienvenue"><br><sub>Bienvenue</sub></td><td align="center"><img src="https://kpata-ai.vercel.app/img/app-langue.webp" width="170" alt="Sa langue"><br><sub>Sa langue</sub></td><td align="center"><img src="https://kpata-ai.vercel.app/img/app-accueil.webp" width="170" alt="Accueil"><br><sub>Accueil</sub></td><td align="center"><img src="https://kpata-ai.vercel.app/img/app-parler2.webp" width="170" alt="Parler"><br><sub>Parler</sub></td></tr>
<tr><td align="center"><img src="https://kpata-ai.vercel.app/img/app-prix.webp" width="170" alt="Confirmer le prix"><br><sub>Confirmer le prix</sub></td><td align="center"><img src="https://kpata-ai.vercel.app/img/app-verifier.webp" width="170" alt="Tout vérifier"><br><sub>Tout vérifier</sub></td><td align="center"><img src="https://kpata-ai.vercel.app/img/app-photo.webp" width="170" alt="Montrer le produit"><br><sub>Montrer le produit</sub></td><td align="center"><img src="https://kpata-ai.vercel.app/img/app-style.webp" width="170" alt="Choisir le style"><br><sub>Choisir le style</sub></td></tr>
<tr><td align="center"><img src="https://kpata-ai.vercel.app/img/app-prete.webp" width="170" alt="Affiche prête"><br><sub>Affiche prête</sub></td><td align="center"><img src="https://kpata-ai.vercel.app/img/app-partage.webp" width="170" alt="Partager"><br><sub>Partager</sub></td><td align="center"><img src="https://kpata-ai.vercel.app/img/app-idees.webp" width="170" alt="Idées pour vendre"><br><sub>Idées pour vendre</sub></td><td align="center"><img src="https://kpata-ai.vercel.app/img/app-affiches.webp" width="170" alt="Mes affiches"><br><sub>Mes affiches</sub></td></tr>
</table>

## 🧠 Sous le capot

| Module (`src/kpata/`) | Rôle |
| --- | --- |
| `comprehension.py` | du texte au brief |
| `normalisation.py`, `validation.py` | téléphone, prix, devise, dates, pourcentages |
| `schema.py`, `completude.py` | champs, score et feu vert |
| `orchestrateur.py` | décide de l’étape suivante, garde l’état et l’historique |
| `generation_texte.py` | texte publicitaire par modèles déterministes |
| `affiche.py` | mise en page des trois formats |
| `controle_qualite.py` | contrôle qualité |

Le générateur de texte n’ajoute **aucun prix, date ou contact absent du brief**. Un brief incomplet ou invalide est refusé.

### API du serveur mobile

| Méthode | Route |
| --- | --- |
| GET | `/api/etat` |
| POST | `/api/campagnes` |
| POST | `/api/reprendre` |
| GET | `/api/campagnes/{cle}` |
| POST | `/api/campagnes/{cle}/reponses` |
| POST | `/api/campagnes/{cle}/confirmer` |
| GET | `/api/campagnes/{cle}/affiches/{format}.png` |

Les campagnes restent en mémoire deux heures au plus : ni note vocale ni numéro n’est écrit sur le disque.

## 📊 Où nous en sommes

| Transcription (100 audios réels) | Yorùbá | Hausa |
| --- | :---: | :---: |
| Erreur par mot (WER) | 57 % | 26 % |
| Erreur par caractère (CER) | 19 % | 7 % |
| Nombres exacts | 63 % | 10 % |

> La reconnaissance fait encore des erreurs : le commerçant **vérifie toujours**. La chaîne complète à partir de la voix n’est pas encore mesurée. [Tous les résultats →](kpata-ai/docs/resultats_phase4.md)

## 🗺️ La suite

| Vous dites | Kpata fera | État |
| --- | --- | --- |
| « Moins 20 % sur mes sandales. » | Affiche et texte à publier | 🟡 En développement |
| « J’ai vendu trois sacs de riz à crédit à Moussa. » | Note la vente et la dette | ⚪ Ensuite |
| « Dis-lui que la taille 40 arrive jeudi. » | Envoie le message en français | ⚪ Ensuite |
| « Il me reste deux cartons. » | Prépare la commande fournisseur | ⚪ Ensuite |
| « Qu’est-ce qui est écrit sur cette facture ? » | Explique la photo dans sa langue | ⚪ Ensuite |

Aujourd’hui le Yorùbá et le Hausa ; à terme, deux langues par pays dans seize pays d’Afrique de l’Ouest.

## ⚡ Démarrer

```bash
git clone https://github.com/Amen-pixel/KPATA-AI.git && cd KPATA-AI/kpata-ai
python -m venv .venv && source .venv/bin/activate
pip install -e . pytest && pytest
pip install -r requirements-app.txt && streamlit run app/application.py
```

<details>
<summary><b>📱 Application mobile</b></summary>

```bash
# Terminal 1, depuis kpata-ai/
pip install -r requirements-mobile.txt
uvicorn mobile.serveur:app --host 0.0.0.0 --port 8000

# Terminal 2
cd mobile/application
npm install
npx expo start
```

Voir le [guide de l'application mobile](kpata-ai/mobile/application/LISEZMOI.md).

</details>

<details>
<summary><b>🗂️ Structure et documentation</b></summary>

```
kpata-ai/
├── app/          application Streamlit
├── mobile/       serveur FastAPI et application Expo
├── src/kpata/    cœur : compréhension, validation, orchestration, affiche
├── scripts/      données, entraînement et évaluation
├── tests/        tests automatiques
├── data/         annonces annotées et tableaux de référence
├── docs/         schéma, décisions, résultats
└── notebooks/    traduction et voix sur Google Colab
```

[Schéma](kpata-ai/docs/schema_annonce.md) · [Décisions](kpata-ai/docs/decisions.md) · [Données](kpata-ai/docs/fiche_donnees.md) · [Annotation](kpata-ai/docs/guide_annotation.md) · [Guide de développement](kpata-ai/README.md)

</details>

## ❓ Questions fréquentes

**Peut-on télécharger l’application ?** Pas encore, elle est en test.

**Comprend-elle parfaitement le Yorùbá et le Hausa ?** Non, surtout pour les noms de produits. D’où l’écran de vérification.

## 🤝 Équipe

| Membre | Rôle |
| --- | --- |
| QUENUM Amen | Data engineer |
| TRAORE Zozerigué | Data analyst et Data scientist |
| MEMEDE Eudes Isaï Damasse | AI engineer |

---

<div align="center">
<sub>AMA · PIIA Cohorte 2 · Release visée le 27 février 2027<br>NLLB-200 et MMS : CC BY-NC 4.0, usage non commercial</sub>
</div>
