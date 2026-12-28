"""Mesure de la compréhension (D-021) : type d'annonce, champs, produit.

    python scripts/mesurer_comprehension.py

Les règles ont été réglées sur les 56 annonces « reglage ». Les 56 annonces « test »
n'ont servi qu'à compter : leurs erreurs n'ont pas été lues. Écrit
docs/resultats_comprehension.md.
"""
import sys
import warnings
from pathlib import Path

from sklearn.metrics import accuracy_score, f1_score

RACINE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RACINE / "src"), str(RACINE / "scripts")]
warnings.filterwarnings("ignore")

from chaine_complete import annonces_et_modeles, passer  # noqa: E402
from kpata import outils  # noqa: E402
from kpata.comprehension import Comprehension  # noqa: E402
from kpata.corpus import charger, charger_variees, comme_une_transcription  # noqa: E402
from kpata.lexique import lignes, meme_produit  # noqa: E402
from kpata.mesures import mesurer_champ, valeurs_comparables  # noqa: E402

CHAMPS = {"phone": "Téléphone", "price": "Prix", "promotion": "Réduction", "start_date": "Début", "end_date": "Fin",
          "location": "Lieu", "product": "Produit", "business_name": "Nom du commerce", "event_name": "Événement"}


def comparable(slots):
    d = valeurs_comparables(slots)
    return {c: d.get(c) or slots.get(c) for c in CHAMPS}


def intentions(modele, annonces):
    vrai = [a["slots"]["intent"] for a in annonces]
    seul = list(modele.intention.predict([a["texte"] for a in annonces]))
    ensemble = [modele.comprendre(a["texte"])[0]["intent"] for a in annonces]
    return [(accuracy_score(vrai, p), f1_score(vrai, p, average="macro")) for p in (seul, ensemble)]


def produit(avec_lexique):
    """{langue: (annonces, bon, faux affiché, demandé, bon parmi les propositions)} sur les traductions du dépôt."""
    d, normal = {}, outils.proposer
    if not avec_lexique:
        outils.proposer = lambda texte, langue, produit, oral=False: (produit, None)
    try:
        for langue, a, modele in annonces_et_modeles():
            vrai = a["slots"].get("product")
            if not vrai:
                continue
            outils._comprehension = lambda m=modele: m
            camp = passer("retour", langue, a, None)[0]
            lu = camp.brief.get("product")
            n = d.setdefault(langue, [0, 0, 0, 0, 0])
            n[4] += not lu and any(meme_produit(vrai, x) for x in (camp.douteux.get("product") or "").split(" ou "))
            n[0] += 1
            n[1 if meme_produit(vrai, lu) else 2 if lu else 3] += 1
    finally:
        outils.proposer = normal
    return d


def main():
    modele = Comprehension(charger() + charger_variees("reglage"))
    test = charger_variees("test")
    (a1, f1_), (a2, f2) = intentions(modele, test)
    r = ["# La compréhension, mesurée sur des annonces mises de côté", "",
         "Généré par `scripts/mesurer_comprehension.py`. Ne pas modifier à la main.", "",
         "> Les 112 annonces variées ont été **écrites par une IA**, en français, pour imiter une façon plus libre "
         "de parler. La même IA a écrit les règles : même si les erreurs de la partie test n'ont pas été lues, ces "
         "scores sont **sûrement trop bons**. Seules de vraies annonces diront le vrai niveau.", "",
         f"## Type d'annonce ({len(test)} annonces de test)", "", "| Méthode | Accuracy | Macro-F1 |", "| --- | ---: | ---: |",
         f"| Modèle seul | {a1:.0%} | {f1_:.2f} |", f"| Règles du guide, puis modèle | {a2:.0%} | {f2:.2f} |", "",
         f"## Les informations ({len(test)} annonces de test)", "",
         "« Sans majuscules » imite la sortie du modèle vocal.", "",
         "| Champ | Présents | Trouvés (texte écrit) | Trouvés (sans majuscules) | Inventés |",
         "| --- | ---: | ---: | ---: | ---: |"]
    vrai = [comparable(a["slots"]) for a in test]
    formes = [[comparable(modele.comprendre(f(a["texte"]))[0]) for a in test] for f in (str, comme_une_transcription)]
    for c, nom in CHAMPS.items():
        x, y = (mesurer_champ([v[c] for v in vrai], [o[c] for o in obtenu]) for obtenu in formes)
        r.append(f"| {nom} | {x['presents']} | {x['rappel']:.0%} | {y['rappel']:.0%} | {x['inventees']} |")
    avec = [a for a in test if a["slots"].get("product")]
    sens = sum(meme_produit(a["slots"]["product"], modele.comprendre(a["texte"])[0]["product"]) for a in avec)
    r += ["", f"Le produit est compté mot pour mot. En acceptant le même produit dit autrement (« sac de maïs » pour "
          f"« maïs ») : **{sens} sur {len(avec)}**.", "",
          "Le nom du commerce n'est jamais deviné dans un texte sans majuscules : le commerçant l'écrit lui-même.", "",
          "## Le produit, à partir du Yorùbá et du Hausa", "",
          f"Traductions NLLB du dépôt, avec et sans le lexique de {len(lignes())} produits.", "",
          "| Langue | Annonces | Lexique | Bon produit | Mauvais produit affiché | Demandé au commerçant | dont le bon est proposé |",
          "| --- | ---: | --- | ---: | ---: | ---: | ---: |"]
    for avec_lexique in (False, True):
        for langue, (n, bon, faux, vide, propose) in produit(avec_lexique).items():
            r.append(f"| {langue} | {n} | {'avec' if avec_lexique else 'sans'} | {bon} | {faux} | {vide} | {propose} |")
    r += ["", "Le lexique a été écrit par une IA et **aucun locuteur ne l'a relu**. Ces annonces sont aussi traduites par "
          "une machine. Ce résultat reste donc à confirmer avec de vraies phrases.", ""]
    (RACINE / "docs" / "resultats_comprehension.md").write_text("\n".join(r), encoding="utf-8", newline="\n")
    print("\n".join(r))


if __name__ == "__main__":
    main()
