"""La traduction s'améliore-t-elle quand les nombres passent en chiffres ? (D-018)

    python scripts/comparer_traduction.py naijavoices_kpata.csv

Le CSV a les colonnes `langue`, `vrai_texte` et `mms`. Chaque phrase qui contient
un nombre, et 20 autres par langue, est traduite avec et sans la conversion.
À lancer sur Colab (NLLB). Le CSV et le détail produit ne vont PAS sur GitHub :
l'accès à NaijaVoices est contrôlé.
"""
import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from kpata import outils  # noqa: E402
from kpata.fidelite import comparer_nombres, en_boucle  # noqa: E402
from kpata.nombres import en_chiffres, nombres  # noqa: E402


def traduire_sans_conversion(texte, langue):
    """L'ancien comportement, pour comparer."""
    garde, outils.en_chiffres = outils.en_chiffres, lambda t, _: t
    try:
        return outils.traduire_en_francais(texte, langue)
    finally:
        outils.en_chiffres = garde


def choisir(lignes, autres=20):
    """(langue, colonne, texte) : toutes les phrases à nombre, plus quelques autres."""
    choix, compte = [], {}
    for ligne in lignes:
        for colonne in ("vrai_texte", "mms"):
            langue, texte = ligne["langue"], ligne[colonne]
            if any(n >= 10 for n in nombres(texte, langue)):
                choix.append((langue, colonne, texte))
            elif compte.get((langue, colonne), 0) < autres:
                compte[langue, colonne] = compte.get((langue, colonne), 0) + 1
                choix.append((langue, colonne, texte))
    return choix


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("csv")
    p.add_argument("--sortie", default="comparaison_traduction.csv")
    a = p.parse_args()
    with open(a.csv, encoding="utf-8-sig", newline="") as f:
        choix = choisir(list(csv.DictReader(f)))
    detail, bilan = [], {}
    for i, (langue, colonne, texte) in enumerate(choix, 1):
        avant = traduire_sans_conversion(texte, langue)
        change = en_chiffres(texte, langue) != texte
        apres = outils.traduire_en_francais(texte, langue) if change else avant
        b = bilan.setdefault((langue, colonne), dict.fromkeys(
            ("phrases", "nombres", "avant", "apres", "boucles"), 0))
        b["phrases"] += 1
        b["boucles"] += en_boucle(apres)
        if any(n >= 10 for n in nombres(texte, langue)):
            b["nombres"] += 1
            b["avant"] += not comparer_nombres(texte, avant, langue)[0]
            b["apres"] += not comparer_nombres(texte, apres, langue)[0]
        detail.append([langue, colonne, texte, avant, apres])
        if i % 20 == 0:
            print(f"{i}/{len(choix)}", flush=True)
    with open(a.sortie, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([["langue", "source", "texte", "avant", "apres"], *detail])
    print("\n=== RESULTAT TRADUCTION ===")
    print("langue | source | phrases | avec nombre | nombres gardés avant | après | boucles")
    for (langue, colonne), b in bilan.items():
        print(langue, colonne, b["phrases"], b["nombres"], b["avant"], b["apres"], b["boucles"], sep=" | ")


if __name__ == "__main__":
    main()
