"""La chaîne complète, de la voix à l'affiche, en Yorùbá et en Hausa.

    python scripts/chaine_complete.py                    # sans modèle lourd
    python scripts/chaine_complete.py --voix --texte     # Colab : voix, MMS, NLLB

Quatre entrées de plus en plus difficiles, sur les mêmes annonces :
  1. francais  : le texte français écrit par l'équipe ;
  2. retour    : le texte Yorùbá/Hausa et sa traduction déjà gardée dans le dépôt ;
  3. texte     : le texte Yorùbá/Hausa, traduit maintenant ;
  4. voix      : ce même texte lu par une voix de synthèse, puis transcrit et traduit.

La voix est SYNTHÉTIQUE : une seule voix, sans bruit. Elle ne prononce pas les
chiffres (D-011) : prix, dates et numéro sont donc toujours tapés, comme pour une
vraie note vocale (D-017). Ce test vérifie que tout s'enchaîne ; il ne remplace pas
de vraies notes vocales. Les audios ne sont pas gardés dans le dépôt.

Le modèle de compréhension est réentraîné sans l'annonce testée ni ses jumelles.
"""
import argparse
import csv
import json
import sys
import tempfile
import warnings
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

RACINE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RACINE / "src"), str(RACINE / "scripts")]
warnings.filterwarnings("ignore")

from kpata import outils  # noqa: E402
from kpata.commercant import terminer  # noqa: E402
from kpata.comprehension import Comprehension  # noqa: E402
from kpata.corpus import charger, charger_variees, groupes  # noqa: E402
from kpata.orchestrateur import Campagne  # noqa: E402

LANGUES = ("yoruba", "hausa")
NOMS = {"francais": "Texte français", "retour": "Traduit puis retraduit",
        "texte": "Texte Yorùbá/Hausa", "voix": "Voix de synthèse"}
DETAIL = RACINE / "data" / "tableau_reference" / "chaine_complete.csv"


def annonces_et_modeles():
    """Les annonces traduites, chacune avec un modèle qui n'a pas vu sa famille."""
    toutes = charger()
    y = np.array([a["slots"]["intent"] for a in toutes])
    plis = StratifiedGroupKFold(5, shuffle=True, random_state=0).split(y, y, groupes(toutes))
    modele_de = {}
    for train, test in plis:
        m = Comprehension([toutes[i] for i in train] + charger_variees())
        modele_de.update({(toutes[i]["fichier"], toutes[i]["id"]): m for i in test})
    for langue in LANGUES:
        chemin = RACINE / "data" / "briefs" / f"briefs_{langue}_auto.json"
        for a in json.loads(chemin.read_text(encoding="utf-8")):
            yield langue, a, modele_de[f"a_traduire_{langue}", a["id"]]


def faire_entendre(langue, texte, dossier, voix={}):
    """Le texte lu par MMS-TTS, dans un fichier audio."""
    from synthese_vocale import Synthetiseur, ecrire_wav
    if langue not in voix:
        voix.clear()
        voix[langue] = Synthetiseur(langue)
    chemin = Path(dossier) / "note.wav"
    ecrire_wav(chemin, *voix[langue].synthetiser(texte))
    return chemin


def passer(entree, langue, a, dossier):
    camp = Campagne("francais" if entree == "francais" else langue)
    if entree == "francais":
        camp.recevoir_texte(a["texte_source_fr"])
    elif entree == "retour":
        # La traduction déjà faite et gardée dans le dépôt, sans relancer NLLB.
        normale = outils.traduire_en_francais
        outils.traduire_en_francais = lambda *_, **__: a["retro_traduction"]
        try:
            camp.recevoir_texte(a["transcript"])
        finally:
            outils.traduire_en_francais = normale
    elif entree == "texte":
        camp.recevoir_texte(a["transcript"])
    else:
        camp.recevoir_audio(faire_entendre(langue, a["transcript"], dossier))
    entendu = next((e["resultat"] for e in camp.journal if e["outil"] == "transcribe_audio"), "")
    return camp, entendu


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--texte", action="store_true", help="ajoute l'entrée 3 (NLLB)")
    p.add_argument("--voix", action="store_true", help="ajoute l'entrée 4 (MMS-TTS, MMS, NLLB)")
    p.add_argument("--limite", type=int, help="annonces par langue, pour un essai rapide")
    p.add_argument("--exemples", type=Path, help="dossier où garder 3 campagnes par langue")
    args = p.parse_args()
    entrees = ["francais", "retour"] + ["texte"] * args.texte + ["voix"] * args.voix
    lignes, vus = [], Counter()
    annonces = [(l, a, m) for l, a, m in annonces_et_modeles() if a["pret_attendu"]]
    if args.limite:
        annonces = [x for l in LANGUES for x in [y for y in annonces if y[0] == l][:args.limite]]
    with tempfile.TemporaryDirectory() as dossier:
        for entree in entrees:
            for i, (langue, a, modele) in enumerate(annonces, 1):
                outils._comprehension = lambda m=modele: m
                vrai = {**a["slots"], "language": langue}
                camp, entendu = passer(entree, langue, a, dossier)
                b = terminer(camp, vrai)
                lignes.append({"entree": entree, "langue": langue, "id": a["id"], "entendu": entendu,
                               "francais": camp.lecture.get("francais", ""),
                               "alertes": " / ".join(camp.lecture.get("alertes", [])),
                               "a_comprendre": " ".join(c for c in ("intent", "product", "event_name", "location") if vrai.get(c)),
                               "compris": " ".join(b["compris"]), "tapes": " ".join(b["tapes"]),
                               "corriges": " ".join(b["corriges"]), "etat": b["etat"], "faux": " ".join(b["faux"])})
                if args.exemples and entree == entrees[-1] and vus[langue] < 3 and b["etat"] == "LIVREE":
                    vus[langue] += 1
                    camp.enregistrer(args.exemples / f"{langue}_{a['id']}")
                if i % 10 == 0:
                    print(f"{NOMS[entree]} : {i}/{len(annonces)}", flush=True)
    with open(DETAIL, "w", encoding="utf-8", newline="") as f:
        sortie = csv.DictWriter(f, lignes[0].keys(), lineterminator="\n")
        sortie.writeheader()
        sortie.writerows(lignes)
    rapport(lignes, entrees)


def rapport(lignes, entrees):
    g = defaultdict(list)
    for x in lignes:
        g[x["entree"], x["langue"]].append(x)

    def part(x, champ):
        """Part des annonces où ce champ est compris du premier coup."""
        concernes = [y for y in x if champ in y["a_comprendre"].split()]
        return f"{sum(champ in y['compris'].split() for y in concernes)} / {len(concernes)}"
    r = ["# La chaîne complète, de la voix à l'affiche", "",
         "Généré par `scripts/chaine_complete.py`. Ne pas modifier à la main.", "",
         "Annonces complètes traduites automatiquement. Un commerçant simulé, qui connaît la vraie "
         "annonce, répond aux questions, corrige l'écran de vérification et confirme.", ""]
    if "voix" in entrees:
        r += ["> Voix **de synthèse** : une seule voix par langue, sans bruit, et les chiffres ne sont pas "
              "prononcés. Ce test montre que la chaîne va au bout. Il ne mesure pas de vraies notes vocales.", ""]
    else:
        r += ["> **Pas encore lancé avec la voix.** Il faut Colab : `--texte --voix`.", ""]
    r += ["| Entrée | Langue | Annonces | Demande comprise | Produit compris | Lieu compris | "
          "Champs tapés (moyenne) | Champs corrigés (moyenne) | Livrées | Livrées avec une erreur |",
          "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for (entree, langue), x in g.items():
        n = len(x)
        tapes = sum(len(y["tapes"].split()) for y in x) / n
        corr = sum(len(y["corriges"].split()) for y in x) / n
        r.append(f"| {NOMS[entree]} | {langue} | {n} | {part(x, 'intent')} | {part(x, 'product')} | {part(x, 'location')} | "
                 f"{tapes:.1f} | {corr:.1f} | {sum(y['etat'] == 'LIVREE' for y in x)} / {n} | "
                 f"{sum(bool(y['faux']) for y in x)} |")
        print(r[-1])
    r += ["", "« Compris » : juste du premier coup, avant toute réponse. Un produit compte seulement s'il est "
          "identique à l'annotation : « bissap » au lieu de « jus de bissap » compte comme faux.", "",
          "Les annonces ont été choisies parce que leurs nombres survivaient à la traduction : les résultats "
          "« retraduit » et « texte » sont donc un peu trop bons.", ""]
    (RACINE / "docs" / "resultats_chaine_complete.md").write_text("\n".join(r), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
