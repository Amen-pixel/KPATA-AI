"""Phase 3 : familles de demandes et annonces atypiques, sans utiliser les étiquettes.

    python scripts/phase3_clustering.py [--corpus yoruba|hausa]
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import DBSCAN, AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import adjusted_rand_score, silhouette_score

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

from kpata.corpus import charger, masquer, MOT  # noqa: E402
from kpata.schema import INTENTS  # noqa: E402


def figure_pca(points, y, variance, chemin):
    fig, axes = plt.subplots(2, 4, figsize=(11, 5.8), sharex=True, sharey=True, facecolor="#fcfcfb")
    for ax, intention in zip(axes.flat, INTENTS):
        ici = y == intention
        ax.scatter(*points[~ici].T, s=16, color="#d9d8d4", linewidths=0)
        ax.scatter(*points[ici].T, s=34, color="#2a78d6", edgecolors="#fcfcfb", linewidths=.8)
        ax.set_title(f"{intention.replace('_', ' ')} ({ici.sum()})", loc="left", fontsize=10,
                     color="#0b0b0b")
        ax.set_facecolor("#fcfcfb")
        ax.tick_params(length=0, labelbottom=False, labelleft=False)
        ax.spines[:].set_color("#e4e3df")
    axes.flat[-1].axis("off")
    axes.flat[-1].text(0, .5, "Un point = une annonce.\nBleu : l'intention du titre.\n"
                       f"Gris : toutes les autres.\n\nLes 2 axes gardent {variance:.0%}\n"
                       "de l'information.", va="center", color="#52514e", fontsize=9.5)
    fig.suptitle("Les annonces vues par la PCA, une intention à la fois", x=.02, ha="left",
                 color="#0b0b0b", fontsize=13)
    fig.tight_layout()
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(chemin, dpi=150)


def main():
    parseur = argparse.ArgumentParser()
    parseur.add_argument("--corpus", choices=["source_fr", "yoruba", "hausa"], default="source_fr")
    corpus = parseur.parse_args().corpus
    annonces = charger(corpus)
    textes = [a["texte"] for a in annonces]
    y = np.array([a["slots"]["intent"] for a in annonces])
    vecteur = TfidfVectorizer(preprocessor=masquer, min_df=2, sublinear_tf=True,
                              token_pattern=MOT)
    x = vecteur.fit_transform(textes).toarray()
    mots = vecteur.get_feature_names_out()

    essais = {k: silhouette_score(x, KMeans(k, n_init=20, random_state=0).fit_predict(x))
              for k in range(2, min(13, len(x) - 1))}
    k = len(INTENTS)
    km = KMeans(k, n_init=20, random_state=0).fit(x)
    familles = {"K-Means": km.labels_,
                "Hiérarchique": AgglomerativeClustering(k).fit_predict(x),
                "DBSCAN": DBSCAN(eps=.65, min_samples=3, metric="cosine").fit_predict(x)}

    pca = PCA(2, random_state=0)
    points = pca.fit_transform(x)
    figure = RACINE / "docs" / "figures" / f"pca_{corpus}.png"
    figure_pca(points, y, pca.explained_variance_ratio_.sum(), figure)

    r = [f"# Résultats de la Phase 3 — corpus `{corpus}`", "",
         "Généré par `scripts/phase3_clustering.py`. Ne pas modifier à la main.", "",
         f"{len(annonces)} annonces. Les algorithmes ne voient pas les intentions ; on s'en sert "
         "seulement après, pour comparer.", "", "## 1. Vue d'ensemble (PCA)", "",
         f"![PCA](figures/{figure.name})", "", "## 2. Les familles trouvées ressemblent-elles aux intentions ?", "",
         "ARI : 0 = hasard, 1 = groupes identiques aux intentions.", "",
         "| Algorithme | Groupes | ARI |", "| --- | ---: | ---: |"]
    for nom, g in familles.items():
        n = len(set(g) - {-1})
        bruit = f" (+ {np.sum(g == -1)} isolées)" if -1 in g else ""
        ari = adjusted_rand_score(y, g)
        r.append(f"| {nom} | {n}{bruit} | {ari:.2f} |")
        print(f"  {nom:13} {n} groupes{bruit}  ARI {ari:.2f}")
    r += ["", "Silhouette du K-Means selon le nombre de groupes : "
          + ", ".join(f"{a} → {b:.2f}" for a, b in essais.items())
          + ". Plus c'est proche de 1, plus les groupes sont nets.", "",
          "## 3. Contenu des groupes K-Means", "",
          "| Groupe | Annonces | Mots typiques | Intentions dedans |", "| --- | ---: | --- | --- |"]
    for g in range(k):
        typiques = ", ".join(mots[i] for i in km.cluster_centers_[g].argsort()[::-1][:6])
        dedans = ", ".join(f"{i} {n}" for i, n in Counter(y[km.labels_ == g]).most_common(3))
        r.append(f"| {g + 1} | {np.sum(km.labels_ == g)} | {typiques} | {dedans} |")

    # Atypique : la plus proche voisine est loin.
    sim = x @ x.T
    np.fill_diagonal(sim, 0)
    seules = sim.max(axis=1).argsort()[:10]
    r += ["", "## 4. Annonces les plus atypiques", "",
          "Celles qui ressemblent le moins à toutes les autres.", "",
          "| Annonce | Intention | Prête ? |", "| --- | --- | --- |"]
    r += [f"| {textes[i]} | {y[i]} | {'oui' if annonces[i]['pret_attendu'] else 'non'} |" for i in seules]
    if corpus == "source_fr":
        r += ["", "## Limite", "", "Textes français. La comparaison des mots Yorùbá et Hausa demandée "
              "par le cahier (Phase 3) reste à faire après la traduction, avec `--corpus`."]
    else:
        r += ["", "## Limite", "", "Traductions automatiques non relues (D-010, D-012) et très peu "
              "nombreuses : à lire comme un essai de la méthode."]
    sortie = RACINE / "docs" / f"resultats_phase3_{corpus}.md"
    sortie.write_text("\n".join(r) + "\n", encoding="utf-8")
    print("rapport ->", sortie.relative_to(RACINE))


if __name__ == "__main__":
    main()
