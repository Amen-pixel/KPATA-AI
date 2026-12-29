"""Repasse le contrôle de fidélité sur les traductions déjà produites.

À lancer quand controle_traduction.py change : inutile de relancer NLLB, les
traductions et les retraductions sont conservées, y compris pour les rejets.

    python scripts/recontroler_traductions.py
"""
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

from kpata.controle_traduction import controler, resumer  # noqa: E402

DOSSIER = RACINE / "data" / "briefs"


def lire(nom):
    return json.loads((DOSSIER / nom).read_text(encoding="utf-8"))


def ecrire(nom, contenu):
    (DOSSIER / nom).write_text(json.dumps(contenu, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    anciens_rejets = lire("rejets_traduction.json")
    nouveaux_rejets = []
    for langue in ("yoruba", "hausa"):
        avant = lire(f"briefs_{langue}_auto.json")
        textes = {a["id"]: (a["transcript"], a) for a in avant}
        textes |= {r["id"]: (r["traduction"], r) for r in anciens_rejets if r["langue"] == langue}
        acceptees = []
        for source in lire(f"a_traduire_{langue}.json"):
            if source["id"] not in textes:
                continue
            traduction, trace = textes[source["id"]]
            commun = {"texte_source_fr": source["transcript_source_fr"],
                      "retro_traduction": trace["retro_traduction"], "modele": trace["modele"]}
            ok, raisons = controler(source, traduction, trace["retro_traduction"])
            if ok:
                acceptees.append({**{c: source[c] for c in ("id", "slots", "pret_attendu", "piege")},
                                  "transcript": traduction, "source": "traduit_auto",
                                  "annotateur": source.get("annotateur", "TZ"),
                                  "langue_cible": langue, **commun})
            else:
                nouveaux_rejets.append({"id": source["id"], **commun, "langue": langue,
                                        "traduction": traduction, "raisons": raisons})
        ecrire(f"briefs_{langue}_auto.json", acceptees)
        print(f"{langue:8} {len(avant)} -> {len(acceptees)} acceptées sur {len(textes)}")
    ecrire("rejets_traduction.json", nouveaux_rejets)
    for famille, nombre in resumer(nouveaux_rejets)[:6]:
        print(f"  {nombre:>3}x  {famille}")


if __name__ == "__main__":
    main()
