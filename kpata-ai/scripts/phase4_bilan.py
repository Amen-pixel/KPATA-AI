"""Phase 4 : le bilan sur les cinq étages du cahier (§9), par langue.

    python scripts/phase4_bilan.py

Relit les transcriptions et les annonces du dépôt : aucun modèle lourd. Écrit
docs/resultats_phase4.md.
"""
import csv
import sys
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

RACINE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RACINE / "src"), str(RACINE / "scripts")]
warnings.filterwarnings("ignore")

from chaine_complete import DETAIL, NOMS, annonces_et_modeles, passer  # noqa: E402
from kpata import outils  # noqa: E402
from kpata.corpus import charger, groupes  # noqa: E402
from kpata.intention import par_regles  # noqa: E402
from kpata.mesures import (CHAMPS_CRITIQUES, chiffres_conserves, exactitude_critique,  # noqa: E402
                           mesurer_champ, taux_erreur, valeurs_comparables)
from phase2_supervise import GRAINES, f1, predire_croise  # noqa: E402

LANGUE = {"yoruba": "Yorùbá", "hausa": "Hausa"}


def etage_voix():
    d = defaultdict(list)
    with open(RACINE / "data" / "tableau_reference" / "transcriptions_asr.csv", encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            if x["modele"] == outils.MODELE_ASR:
                d[x["langue"]].append((x["reference"], x["transcription"]))
    for langue, paires in d.items():
        a, b = zip(*paires, strict=True)
        yield (f"| {LANGUE[langue]} | {len(a)} | {taux_erreur(a, b):.0%} | {taux_erreur(a, b, garder_tons=False):.0%} | "
               f"{taux_erreur(a, b, unite='caractere'):.0%} | {chiffres_conserves(a, b, langue):.0%} |")


def etage_intention():
    """Le modèle mis en service (régression logistique), sur chaque corpus."""
    for corpus, nom in (("source_fr", "Français"), ("yoruba", "Yorùbá"), ("hausa", "Hausa")):
        annonces = charger(corpus)
        textes = np.array([a["texte"] for a in annonces], dtype=object)
        y = np.array([a["slots"]["intent"] for a in annonces], dtype=object)
        preds = [predire_croise(lambda g: LogisticRegression(C=10, max_iter=2000, class_weight="balanced"),
                                CountVectorizer, textes, y, np.array(groupes(annonces)), g) for g in GRAINES]
        yield (f"| {nom} | {len(annonces)} | {np.mean([accuracy_score(y, p) for p in preds]):.2f} | "
               f"{np.mean([f1(y, p) for p in preds]):.2f} | [matrice](figures/confusion_{corpus}.png) |")
        if corpus == "source_fr":
            p = np.array([par_regles(t) or m for t, m in zip(textes, preds[0], strict=True)], dtype=object)
            yield f"| **Français, règles puis modèle (application)** | {len(annonces)} | {accuracy_score(y, p):.2f} | {f1(y, p):.2f} | |"


def briefs():
    """(entrée, langue) -> (attendus, obtenus), avant toute réponse du commerçant."""
    g = defaultdict(lambda: ([], []))
    for langue, a, modele in annonces_et_modeles():
        outils._comprehension = lambda m=modele: m
        for entree in ("francais", "retour"):
            camp, _ = passer(entree, langue, a, None)
            g[entree, langue][0].append(valeurs_comparables(a["slots"]))
            g[entree, langue][1].append(valeurs_comparables(camp.brief))
    return g


def main():
    b = briefs()
    r = ["# Phase 4 — Évaluation sur cinq étages", "",
         "Généré par `scripts/phase4_bilan.py`. Ne pas modifier à la main. Yorùbá et Hausa sont toujours "
         "séparés : un bon score dans une langue ne prouve rien pour l'autre (cahier §9).", "",
         "## 1. Voix → texte (ASR)", "",
         f"`{outils.MODELE_ASR}`, voix réelles FLEURS.", "",
         "| Langue | Audios | WER | WER sans les tons | CER | Nombres exacts |", "| --- | ---: | ---: | ---: | ---: | ---: |",
         *etage_voix(), "",
         "**Noms propres** (personnes, villes, marques), comptés à la main le 28 décembre 2026 sur 60 phrases "
         "NaijaVoices par langue, hors début de phrase, tons ignorés : **3 sur 7** retrouvés en Yorùbá, **5 sur 11** "
         "en Hausa. C'est très peu de cas, mais le lieu et le nom du commerce doivent donc être vérifiés.", "",
         "## 2. Reconnaître la demande (intention)", "",
         "| Texte | Annonces | Accuracy | Macro-F1 | Confusions |", "| --- | ---: | ---: | ---: | --- |", *etage_intention(), "",
         "Dans l'application, le Yorùbá et le Hausa sont d'abord traduits : c'est donc le français qui sert. Les règles ont été réglées sur ces annonces : le vrai test est dans "
         "`resultats_comprehension.md`.", "",
         "## 3. Extraire les informations (slots)", "",
         "« Traduit puis retraduit » : ce qui reste de l'annonce après un passage par la langue."]
    for (entree, langue), (vrai, obtenu) in b.items():
        r += ["", f"### {LANGUE[langue]}, {NOMS[entree].lower()} ({len(vrai)} annonces)", "",
              "| Champ | Présents | Précision | Rappel | F1 | Exact match | Inventées |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for c in [*CHAMPS_CRITIQUES, "product", "event_name"]:
            m = mesurer_champ([x.get(c) for x in vrai], [x.get(c) for x in obtenu])
            if m["presents"] or m["inventees"]:
                r.append(f"| {c} | {m['presents']} | {m['precision']:.2f} | {m['rappel']:.2f} | {m['f1']:.2f} | "
                         f"{m['exact_match']:.2f} | {m['inventees']} |")
    r += ["", "## 4. Fidélité des informations critiques", "",
          "Annonces où téléphone, prix, réduction, dates et lieu sont TOUS exacts, sans aucune aide.", "",
          "| Langue | Texte français | Traduit puis retraduit |", "| --- | ---: | ---: |"]
    for langue in LANGUE:
        r.append(f"| {LANGUE[langue]} | {exactitude_critique(*b['francais', langue]):.0%} | {exactitude_critique(*b['retour', langue]):.0%} |")
    r += ["", "Ces annonces ont été gardées parce que leurs nombres survivaient à la traduction : le score "
          "« retraduit » est donc trop bon.", "",
          "## 5. Le produit", "",
          "Campagnes livrées, et part livrée sans rien taper ni corriger (`resultats_chaine_complete.md`).", "",
          "| Entrée | Langue | Livrées | Sans aucune aide | Livrées avec une erreur |", "| --- | --- | ---: | ---: | ---: |"]
    g = defaultdict(list)
    with open(DETAIL, encoding="utf-8", newline="") as f:
        for x in csv.DictReader(f):
            g[x["entree"], x["langue"]].append(x)
    for (entree, langue), x in g.items():
        livrees = [y for y in x if y["etat"] == "LIVREE"]
        r.append(f"| {NOMS[entree]} | {LANGUE[langue]} | {len(livrees)} / {len(x)} | "
                 f"{sum(not y['tapes'] and not y['corriges'] for y in livrees)} / {len(x)} | {sum(bool(y['faux']) for y in x)} |")
    r += ["", "**Note humaine : à recueillir.** Grille prête dans `grille_evaluation_humaine.md`.", "",
          "## Ce que ces chiffres ne disent pas", "",
          "- Aucune vraie annonce parlée par un commerçant n'a été évaluée.",
          "- Aucun locuteur n'a relu les textes Yorùbá et Hausa.",
          "- « Livrée avec une erreur : 0 » suppose un commerçant qui relit bien l'écran de vérification.", ""]
    (RACINE / "docs" / "resultats_phase4.md").write_text("\n".join(r), encoding="utf-8", newline="\n")
    print("\n".join(r))


if __name__ == "__main__":
    main()
