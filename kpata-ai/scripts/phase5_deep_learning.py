"""Phase 5 : un petit réseau de neurones (MLP, PyTorch) face aux modèles classiques.

    pip install -r requirements-ml.txt torch
    python scripts/phase5_deep_learning.py

Mêmes annonces, mêmes découpages par familles et mêmes graines que la Phase 2 : la
comparaison est donc juste. Les réglages du réseau sont fixés à l'avance, jamais
choisis sur les annonces de test. Écrit docs/resultats_phase5.md.
"""
import csv
import sys
import warnings
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier
from torch import nn

RACINE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RACINE / "src"), str(RACINE / "scripts")]
warnings.filterwarnings("ignore")

from kpata.corpus import charger, groupes  # noqa: E402
from kpata.mesures import chiffres_conserves, taux_erreur  # noqa: E402
from phase2_supervise import GRAINES, f1, predire_croise  # noqa: E402

torch.set_num_threads(2)
ENCRE, GRIS, OR, VERT = "#211A10", "#6b6256", "#F5B014", "#1F5C46"


class MLP(BaseEstimator, ClassifierMixin):
    """Entrée (mots) -> 64 neurones, ReLU, dropout -> 7 intentions.
    PyTorch calcule la rétropropagation avec loss.backward()."""

    def __init__(self, graine=0, caches=(64,), epoques=150, pas=3e-3, decroissance=1e-3, dropout=.4):
        self.graine, self.caches, self.epoques = graine, caches, epoques
        self.pas, self.decroissance, self.dropout = pas, decroissance, dropout

    def fit(self, x, y):
        torch.manual_seed(self.graine)
        self.classes_, cible = np.unique(np.asarray(y, dtype=str), return_inverse=True)
        x, cible = torch.tensor(x.toarray(), dtype=torch.float32), torch.tensor(cible)
        couches, entree = [], x.shape[1]
        for n in self.caches:
            couches += [nn.Linear(entree, n), nn.ReLU(), nn.Dropout(self.dropout)]
            entree = n
        self.reseau_ = nn.Sequential(*couches, nn.Linear(entree, len(self.classes_)))
        # Une intention rare pèse autant qu'une intention fréquente.
        poids = len(cible) / (len(self.classes_) * torch.bincount(cible).float())
        erreur = nn.CrossEntropyLoss(weight=poids)
        optimiseur = torch.optim.AdamW(self.reseau_.parameters(), lr=self.pas, weight_decay=self.decroissance)
        self.pertes_ = []
        self.reseau_.train()
        for _ in range(self.epoques):
            optimiseur.zero_grad()
            perte = erreur(self.reseau_(x), cible)
            perte.backward()
            optimiseur.step()
            self.pertes_.append(perte.item())
        self.reseau_.eval()
        return self

    def predict(self, x):
        with torch.no_grad():
            sortie = self.reseau_(torch.tensor(x.toarray(), dtype=torch.float32))
        return self.classes_[sortie.argmax(1).numpy()].astype(object)


MODELES = {
    "Régression logistique": lambda g: LogisticRegression(C=10, max_iter=2000, class_weight="balanced"),
    "SVM linéaire": lambda g: LinearSVC(class_weight="balanced"),
    "Decision Tree": lambda g: DecisionTreeClassifier(random_state=g, class_weight="balanced"),
    "Gradient Boosting": lambda g: GradientBoostingClassifier(random_state=g),
    "Perceptron (sans couche cachée)": lambda g: MLP(g, caches=()),
    "MLP (64 neurones)": lambda g: MLP(g),
    "MLP (128 puis 64)": lambda g: MLP(g, caches=(128, 64)),
}
RESEAUX = [m for m in MODELES if "MLP" in m or "Perceptron" in m]


def comparer(corpus):
    annonces = charger(corpus)
    textes = np.array([a["texte"] for a in annonces], dtype=object)
    y = np.array([a["slots"]["intent"] for a in annonces], dtype=object)
    familles = np.array(groupes(annonces))
    lignes = []
    for nom_v, vecteur in (("Bag-of-Words", CountVectorizer), ("TF-IDF", TfidfVectorizer)):
        for nom, fabrique in MODELES.items():
            preds = [predire_croise(fabrique, vecteur, textes, y, familles, g) for g in GRAINES]
            scores = [f1(y, p) for p in preds]
            lignes.append((nom, nom_v, np.mean([(p == y).mean() for p in preds]), np.mean(scores), np.std(scores)))
            print(f"  {corpus:10} {nom_v:13} {nom:32} F1 {np.mean(scores):.2f} ± {np.std(scores):.2f}", flush=True)
    return len(annonces), sorted(lignes, key=lambda x: -x[3])


def figure(resultats, chemin):
    noms = {"source_fr": "Français", "yoruba": "Yorùbá", "hausa": "Hausa"}
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.2), sharex=True, facecolor="white")
    for ax, (corpus, (n, lignes)) in zip(axes, resultats.items(), strict=True):
        meilleurs = {}
        for nom, _, _, score, _ in lignes:
            meilleurs[nom] = max(score, meilleurs.get(nom, 0))
        ordre = sorted(meilleurs, key=meilleurs.get)
        ax.barh(range(len(ordre)), [meilleurs[m] for m in ordre], height=.62,
                color=[OR if m in RESEAUX else VERT for m in ordre])
        for i, m in enumerate(ordre):
            ax.text(meilleurs[m] + .015, i, f"{meilleurs[m]:.2f}".replace(".", ","), va="center", color=ENCRE, fontsize=8)
        ax.set_yticks(range(len(ordre)), ordre, fontsize=8, color=ENCRE)
        ax.set_xlim(0, .85)
        ax.set_xticks([])
        ax.tick_params(length=0)
        ax.spines[:].set_visible(False)
        ax.set_title(f"{noms[corpus]} ({n} annonces)", loc="left", fontsize=9, color=ENCRE)
    fig.text(.01, .01, "Macro-F1. En or : réseaux de neurones. En vert : modèles classiques.", fontsize=8, color=GRIS)
    fig.tight_layout(rect=(0, .05, 1, 1))
    fig.savefig(chemin, dpi=160)


def voix():
    """Modèles vocaux pré-entraînés : gain du meilleur sur Whisper small (référence)."""
    d = defaultdict(list)
    with open(RACINE / "data" / "tableau_reference" / "transcriptions_asr.csv", encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            d[x["modele"], x["langue"]].append((x["reference"], x["transcription"]))
    r = []
    for (modele, langue), paires in d.items():
        a, b = zip(*paires, strict=True)
        r.append((modele, langue, len(a), taux_erreur(a, b), taux_erreur(a, b, garder_tons=False),
                  taux_erreur(a, b, unite="caractere"), chiffres_conserves(a, b, langue)))
    return r


def main():
    resultats = {c: comparer(c) for c in ("source_fr", "yoruba", "hausa")}
    figure(resultats, RACINE / "docs" / "figures" / "phase5_mlp.png")
    r = ["# Résultats de la Phase 5 — Deep Learning", "",
         "Généré par `scripts/phase5_deep_learning.py`. Ne pas modifier à la main.", "",
         "## 1. Un réseau de neurones pour reconnaître l'intention", "",
         "Réseau : mots de l'annonce → 64 neurones (ReLU, dropout 0,4) → 7 intentions. PyTorch, "
         "AdamW, 150 passages. Réglages fixés avant l'expérience, jamais ajustés sur le test. "
         "Mêmes découpages par familles que la Phase 2, 3 graines.", "",
         "![Comparaison](figures/phase5_mlp.png)"]
    for corpus, (n, lignes) in resultats.items():
        r += ["", f"### Corpus `{corpus}` ({n} annonces)", "",
              "| Modèle | Représentation | Accuracy | Macro-F1 |", "| --- | --- | ---: | ---: |"]
        r += [f"| {'**' + m + '**' if m in RESEAUX else m} | {v} | {a:.2f} | {s:.2f} ± {e:.2f} |"
              for m, v, a, s, e in lignes]
        cl = next(x for x in lignes if x[0] not in RESEAUX)
        ne = next(x for x in lignes if x[0] in RESEAUX)
        r += ["", f"Meilleur réseau : {ne[0]}, {ne[3]:.2f}. Meilleur modèle classique : {cl[0]}, {cl[3]:.2f}. "
              f"Écart : {ne[3] - cl[3]:+.2f}."]
    r += ["", "> Yorùbá et Hausa : traductions automatiques non relues, et trop peu d'annonces pour départager les modèles.", "",
          "## 2. Modèles vocaux pré-entraînés", "",
          "FLEURS, voix réelles, mêmes audios pour les trois modèles. Nombres en chiffres **et en mots** (D-018).", "",
          "| Modèle | Langue | Audios | WER | WER sans les tons | CER | Nombres exacts |",
          "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    v = voix()
    r += [f"| {m} | {l} | {n} | {w:.0%} | {s:.0%} | {c:.0%} | {x:.0%} |" for m, l, n, w, s, c, x in v]
    base = {l: w for m, l, _, w, *_ in v if m.endswith("small")}
    r += ["", "Gain de MMS sur Whisper small : " + " ; ".join(
        f"{l}, WER de {base[l]:.0%} à {w:.0%}" for m, l, _, w, *_ in v if "mms" in m) + ".", "",
        "## Limites", "",
        "- Aucun modèle vocal n'a été réentraîné (fine-tuning) : le cahier le propose sans l'exiger, et il "
        "faudrait des heures de voix d'annonces que nous n'avons pas.",
        "- Pas d'analyse par locuteur : l'export de FLEURS utilisé ici ne garde pas l'identité des voix.",
        "- Les réseaux de neurones apprennent mieux avec beaucoup de données. Avec 26 à 150 annonces, ce "
        "résultat ne dit rien de leur valeur avec un grand corpus.", ""]
    (RACINE / "docs" / "resultats_phase5.md").write_text("\n".join(r), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
