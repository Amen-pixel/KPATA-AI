"""Phase 6 : la chaîne complète, du texte à l'affiche, sur des annonces jamais vues.

    python scripts/phase6_evaluer.py

Le modèle est réentraîné sans les annonces testées ni leurs jumelles (D-014).
"""
import sys
import warnings
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))
warnings.filterwarnings("ignore")

from kpata import outils  # noqa: E402
from kpata.comprehension import Comprehension  # noqa: E402
from kpata.corpus import charger, comme_une_transcription, groupes  # noqa: E402
from kpata.mesures import CHAMPS_CRITIQUES, valeurs_comparables  # noqa: E402
from kpata.orchestrateur import Campagne  # noqa: E402


def main():
    annonces = charger()
    y = np.array([a["slots"]["intent"] for a in annonces])
    plis = list(StratifiedGroupKFold(5, shuffle=True, random_state=0).split(y, y, groupes(annonces)))
    lignes, erreurs = [], Counter()
    for forme, change in (("Texte propre", str), ("Forme transcription", comme_une_transcription)):
        c = Counter()
        for train, test in plis:
            modele = Comprehension([annonces[i] for i in train])
            outils._comprehension = lambda m=modele: m
            for i in test:
                a = annonces[i]
                attendu = valeurs_comparables(a["slots"])
                camp = Campagne()
                camp.recevoir_texte(change(a["texte"]))
                obtenu = valeurs_comparables(camp.brief)
                faux = [x for x in CHAMPS_CRITIQUES
                        if obtenu.get(x) is not None and obtenu[x] != attendu.get(x)]
                erreurs.update((forme, x) for x in faux)
                pret = camp.etat == "A_CONFIRMER"
                c["total"] += 1
                c["faux"] += bool(faux)
                if a["pret_attendu"]:
                    c["pretes"] += 1
                    c["question"] += not pret
                    if pret:
                        camp.confirmer()
                        c["livrees"] += camp.etat == "LIVREE"
                        juste = not faux and all(obtenu.get(x) == attendu.get(x)
                                                 for x in [*CHAMPS_CRITIQUES, "intent", "product", "event_name"])
                        c["parfaites"] += juste and camp.etat == "LIVREE"
                else:
                    c["incompletes"] += 1
                    c["bloquees"] += not pret
        lignes.append((forme, c))
        print(forme, dict(c))
    r = ["# Résultats de la Phase 6 — chaîne complète", "",
         "Généré par `scripts/phase6_evaluer.py`. Ne pas modifier à la main.", "",
         "> Textes **français écrits par l'équipe**. Ni la transcription, ni la traduction ne sont",
         "> dans cette mesure : les résultats sur une vraie note vocale seront plus bas.", "",
         "| Mesure | " + " | ".join(f for f, _ in lignes) + " |", "| --- | ---: | ---: |"]

    def ligne(nom, n, total):
        r.append(f"| {nom} | " + " | ".join(f"{c[n]} / {c[total]}" for _, c in lignes) + " |")
    ligne("Annonces complètes : campagne juste sans aucune correction", "parfaites", "pretes")
    ligne("Annonces complètes : Kpata pose quand même une question", "question", "pretes")
    ligne("Annonces incomplètes : bien arrêtées, question posée", "bloquees", "incompletes")
    ligne("Annonces avec une information critique fausse dans le brief", "faux", "total")
    r += ["", "« Juste » : intention, produit, prix, réduction, dates, lieu et téléphone tous exacts.",
          "Une information fausse reste visible à l'étape de confirmation, avant toute affiche." "",
          "Les règles ont été réglées sur une partie de ces annonces (D-021) : ces scores sont trop bons. "
          "Voir aussi `resultats_comprehension.md`.", ""]
    if erreurs:
        r += ["Informations fausses : " + ", ".join(f"{x} ({f.lower()}) {n}" for (f, x), n in erreurs.items()) + ".", ""]
    (RACINE / "docs" / "resultats_phase6.md").write_text("\n".join(r), encoding="utf-8")


if __name__ == "__main__":
    main()
