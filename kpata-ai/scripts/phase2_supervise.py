"""Phase 2 : classification d'intention et extraction des champs critiques.

    pip install -r requirements-ml.txt
    python scripts/phase2_supervise.py                  # textes français
    python scripts/phase2_supervise.py --corpus yoruba  # après traduire_auto.py

Écrit docs/resultats_phase2_<corpus>.md et une figure dans docs/figures/.
"""
import argparse
import sys
import warnings
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

from kpata.corpus import charger, comme_une_transcription, groupes, masquer, MOT  # noqa: E402
from kpata.etiquetage import ExtracteurAppris  # noqa: E402
from kpata.extraction import extraire_champs  # noqa: E402
from kpata.mesures import (CHAMPS_CRITIQUES, exactitude_critique,  # noqa: E402
                           mesurer_champ, valeurs_comparables)
from kpata.schema import INTENTS  # noqa: E402

# Le paramètre C change de nom dans scikit-learn 1.10 : sans effet sur le résultat.
warnings.filterwarnings("ignore", category=FutureWarning)

GRAINES = (0, 1, 2)
MODELES = {
    "Référence (classe majoritaire)": lambda g: DummyClassifier(),
    "Logistic Regression": lambda g: LogisticRegression(C=10, max_iter=2000, class_weight="balanced"),
    "KNN (k=5)": lambda g: KNeighborsClassifier(5, metric="cosine"),
    "SVM linéaire": lambda g: LinearSVC(class_weight="balanced"),
    "Decision Tree": lambda g: DecisionTreeClassifier(random_state=g, class_weight="balanced"),
    "Random Forest": lambda g: RandomForestClassifier(300, random_state=g, class_weight="balanced"),
    "Gradient Boosting": lambda g: GradientBoostingClassifier(random_state=g),
}
VECTEURS = {"Bag-of-Words": CountVectorizer, "TF-IDF": TfidfVectorizer}


def predire_croise(fabrique, vecteur, textes, y, familles, graine):
    """Chaque annonce est prédite par un modèle qui ne l'a pas vue, ni elle ni
    ses jumelles. Avec familles=None : découpage naïf, pour montrer l'écart."""
    if familles is None:
        plis = StratifiedKFold(5, shuffle=True, random_state=graine).split(textes, y)
    else:
        plis = StratifiedGroupKFold(5, shuffle=True, random_state=graine).split(textes, y, familles)
    pred = np.empty(len(y), dtype=object)
    for train, test in plis:
        modele = make_pipeline(vecteur(preprocessor=masquer, ngram_range=(1, 2),
                                       token_pattern=MOT), fabrique(graine))
        modele.fit(textes[train], y[train])
        pred[test] = modele.predict(textes[test])
    return pred


def f1(y, p):
    return f1_score(y, p, average="macro", labels=INTENTS, zero_division=0)


def intentions(annonces):
    textes = np.array([a["texte"] for a in annonces], dtype=object)
    y = np.array([a["slots"]["intent"] for a in annonces], dtype=object)
    familles = np.array(groupes(annonces))
    lignes = []
    for nom_v, vecteur in VECTEURS.items():
        for nom_m, fabrique in MODELES.items():
            preds = [predire_croise(fabrique, vecteur, textes, y, familles, g) for g in GRAINES]
            naifs = [predire_croise(fabrique, vecteur, textes, y, None, g) for g in GRAINES]
            scores = [f1(y, p) for p in preds]
            lignes.append({"modele": nom_m, "vecteur": nom_v, "preds": preds,
                           "acc": np.mean([accuracy_score(y, p) for p in preds]),
                           "f1": np.mean(scores), "ecart": np.std(scores),
                           "naif": np.mean([f1(y, p) for p in naifs])})
            print(f"  {nom_v:13} {nom_m:32} F1 {lignes[-1]['f1']:.2f}  (naïf {lignes[-1]['naif']:.2f})")
    return textes, y, len(set(familles)), lignes


def extraction(annonces):
    """Règles écrites sur les 50 annonces françaises, modèle entraîné sur ces
    mêmes 50 : les deux sont testés sur les 100 autres."""
    train = [a for a in annonces if a["fichier"] == "briefs_fr"]
    test = [a for a in annonces if a["fichier"] != "briefs_fr"]
    attendus = [valeurs_comparables(a["slots"]) for a in test]
    resultats = {}
    for forme, change in (("Texte propre", str), ("Forme transcription", comme_une_transcription)):
        appris = ExtracteurAppris().fit([change(a["texte"]) for a in train],
                                        [a["slots"] for a in train])
        regles = [extraire_champs(change(a["texte"])) for a in test]
        modele = [{**r, **appris.predire(change(a["texte"]))} for r, a in zip(regles, test)]
        for nom, p in (("règles", regles), ("règles + modèle", modele)):
            resultats[forme, nom] = [valeurs_comparables(x) for x in p]
    return attendus, resultats


def figure_confusion(y, pred, titre, chemin):
    m = confusion_matrix(y, pred, labels=INTENTS)
    cmap = LinearSegmentedColormap.from_list("bleu", ["#fcfcfb", "#cde2fb", "#2a78d6", "#0d366b"])
    fig, ax = plt.subplots(figsize=(7.2, 5.8), facecolor="#fcfcfb")
    ax.imshow(m, cmap=cmap, vmin=0)
    for i in range(len(INTENTS)):
        for j in range(len(INTENTS)):
            if m[i, j]:
                ax.text(j, i, m[i, j], ha="center", va="center",
                        color="white" if m[i, j] > m.max() * .5 else "#0b0b0b")
    noms = [i.replace("_", " ") for i in INTENTS]
    ax.set_xticks(range(len(noms)), noms, rotation=35, ha="right")
    ax.set_yticks(range(len(noms)), noms)
    ax.set_xticks(np.arange(-.5, len(noms)), minor=True)
    ax.set_yticks(np.arange(-.5, len(noms)), minor=True)
    ax.grid(which="minor", color="#fcfcfb", linewidth=2)
    ax.tick_params(which="both", length=0, colors="#52514e")
    ax.spines[:].set_visible(False)
    ax.set_xlabel("Intention prédite", color="#52514e")
    ax.set_ylabel("Vraie intention", color="#52514e")
    ax.set_title(titre, loc="left", color="#0b0b0b", fontsize=12)
    fig.tight_layout()
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(chemin, dpi=150)


def main():
    parseur = argparse.ArgumentParser()
    parseur.add_argument("--corpus", choices=["source_fr", "yoruba", "hausa"], default="source_fr")
    corpus = parseur.parse_args().corpus
    annonces = charger(corpus)
    textes, y, n_familles, lignes = intentions(annonces)
    meilleur = max(lignes, key=lambda x: x["f1"])
    pred = meilleur["preds"][0]
    figure = RACINE / "docs" / "figures" / f"confusion_{corpus}.png"
    figure_confusion(y, pred, f"{meilleur['modele']} + {meilleur['vecteur']} : où il se trompe", figure)

    r = [f"# Résultats de la Phase 2 — corpus `{corpus}`", "",
         "Généré par `scripts/phase2_supervise.py`. Ne pas modifier à la main.", "",
         f"**{len(annonces)} annonces**, soit seulement **{n_familles} familles** d'annonces différentes."]
    if corpus == "source_fr":
        r += ["", "> **Ces résultats sont en français.** Ils valident la méthode et le code. Ils ne",
              "> disent rien sur le Yorùbá ni le Hausa : il faut relancer le script sur chaque",
              "> langue après la traduction (cahier §9)."]
    else:
        r += ["", "> **Traductions automatiques non relues** (D-010, D-012). Ces scores servent à",
              "> tester la chaîne. Ils ne mesurent pas une performance réelle dans cette langue,",
              "> et il y a trop peu d'annonces pour départager les modèles."]
    r += ["", "## 1. Reconnaître l'intention", "",
          "Validation croisée en 5 parts, répétée 3 fois. Deux annonces presque identiques "
          "restent toujours du même côté. La colonne « découpage naïf » montre le score "
          "trop optimiste obtenu sans cette précaution.", "",
          "| Représentation | Modèle | Accuracy | Macro-F1 | Découpage naïf |",
          "| --- | --- | ---: | ---: | ---: |"]
    for x in sorted(lignes, key=lambda x: -x["f1"]):
        r.append(f"| {x['vecteur']} | {x['modele']} | {x['acc']:.2f} | "
                 f"{x['f1']:.2f} ± {x['ecart']:.2f} | {x['naif']:.2f} |")
    r += ["", f"![Matrice de confusion](figures/{figure.name})", "",
          "### Exemples d'erreurs", "", "| Annonce | Vraie intention | Prédite |", "| --- | --- | --- |"]
    r += [f"| {t} | {v} | {p} |" for t, v, p in zip(textes, y, pred) if v != p][:10]
    r += ["", "Confusions les plus fréquentes : " + " ; ".join(
        f"{v} → {p} ({n})" for (v, p), n in
        Counter((v, p) for v, p in zip(y, pred) if v != p).most_common(4)) + "."]

    if corpus == "source_fr":
        attendus, resultats = extraction(annonces)
        r += ["", "## 2. Extraire les informations critiques", "",
              "Règles écrites, et modèle entraîné, sur les 50 annonces françaises. "
              "Test sur les 100 autres. « Forme transcription » : le même texte sans "
              "majuscules ni ponctuation, comme à la sortie d'un modèle vocal. Le modèle "
              "remplace les règles pour le lieu et le produit seulement. Un lieu manqué fausse aussi "
              "le téléphone : sans la ville, un numéro du Niger est pris pour un numéro du Bénin.", "",
              "**Critical Field Accuracy** = part des annonces où téléphone, prix, réduction, "
              "dates et lieu sont TOUS exacts.", "",
              "| Entrée | Méthode | Critical Field Accuracy |", "| --- | --- | ---: |"]
        for (forme, nom), p in resultats.items():
            cfa = exactitude_critique(attendus, p)
            r.append(f"| {forme} | {nom} | {cfa:.0%} |")
            print(f"  {forme:20} {nom:16} CFA {cfa:.0%}")
        for (forme, nom), p in resultats.items():
            r += ["", f"### {forme}, {nom}", "",
                  "| Champ | Présents | Précision | Rappel | F1 | Exact match | Inventées |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
            for c in [*CHAMPS_CRITIQUES, "product", "event_name"]:
                m = mesurer_champ([a.get(c) for a in attendus], [x.get(c) for x in p])
                r.append(f"| {c} | {m['presents']} | {m['precision']:.2f} | {m['rappel']:.2f} | "
                         f"{m['f1']:.2f} | {m['exact_match']:.2f} | {m['inventees']} |")
        r += ["", "`business_name` n'est pas mesuré : aucune des 150 annonces ne contient de nom "
              "commercial. Il faut en ajouter pour couvrir le §7 du cahier."]
    r += ["", "## Limites", "",
          "- Très peu de données : un écart de quelques points entre deux modèles ne prouve rien.",
          "- Les annonces sont écrites par l'équipe, dans un style régulier. Un vrai commerçant "
          "hésite, se répète et dit les nombres en toutes lettres.",
          "- La forme « transcription » garde les chiffres et l'orthographe : la réalité sera plus dure.", ""]
    sortie = RACINE / "docs" / f"resultats_phase2_{corpus}.md"
    sortie.write_text("\n".join(r), encoding="utf-8")
    print("rapport ->", sortie.relative_to(RACINE))


if __name__ == "__main__":
    main()
