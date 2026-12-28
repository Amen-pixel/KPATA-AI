"""Chargement des annonces pour le Machine Learning (Phases 2 et 3)."""
import json
import re
from difflib import SequenceMatcher
from pathlib import Path

DOSSIER = Path(__file__).resolve().parents[2] / "data" / "briefs"

# Un mot, accents combinés compris : en Yorùbá, « ọ́ » s'écrit avec un signe à part
# que \w ne reconnaît pas, et le mot serait coupé en deux.
MOT = r"[\w\u0300-\u036f]+"


def charger(corpus="source_fr", dossier=DOSSIER):
    """Liste de {id, fichier, texte, slots, pret_attendu}.

    `source_fr` : les 150 textes français (50 français + 100 à traduire).
    `yoruba` / `hausa` : les traductions automatiques acceptées, quand
    scripts/traduire_auto.py a été lancé.
    """
    fichiers = (["briefs_fr", "a_traduire_yoruba", "a_traduire_hausa"]
                if corpus == "source_fr" else [f"briefs_{corpus}_auto"])
    annonces = []
    for nom in fichiers:
        chemin = Path(dossier) / f"{nom}.json"
        if not chemin.exists():
            raise FileNotFoundError(f"{chemin.name} absent : lance d'abord "
                                    "scripts/traduire_auto.py")
        for a in json.loads(chemin.read_text(encoding="utf-8")):
            annonces.append({"id": a["id"], "fichier": nom,
                             "texte": a.get("transcript") or a["transcript_source_fr"],
                             "slots": a["slots"], "pret_attendu": a["pret_attendu"]})
    return annonces


def charger_variees(partie=None):
    """Les 112 annonces plus parlées (D-021), même forme que `charger`. `partie` :
    "reglage" ou "test"."""
    chemin = DOSSIER.parent / "entrainement" / "annonces_variees.json"
    return [{"id": a["id"], "fichier": "variees", "texte": a["transcript"], "slots": a["slots"], "partie": a["partie"]}
            for a in json.loads(chemin.read_text(encoding="utf-8")) if partie in (None, a["partie"])]


def masquer(texte):
    """Minuscules et chiffres remplacés : le modèle ne doit pas apprendre un
    numéro de téléphone par cœur."""
    t = re.sub(r"\+?\d(?:[ .-]?\d){6,}", " numtel ", texte.lower())
    t = re.sub(r"\d+\s*(?:%|pour\s?cent)", " numpct ", t)
    return re.sub(r"\d[\d .]*", " num ", t)


def comme_une_transcription(texte):
    """Imite la forme d'une sortie vocale : ni majuscules, ni ponctuation. Les
    chiffres sont gardés : c'est donc encore plus facile que la réalité."""
    t = re.sub(r"[^\w\s%₦+'’-]", " ", texte.lower())
    return re.sub(r"\s+", " ", t).strip()


def groupes(annonces, seuil=0.7):
    """Numéro de famille de chaque annonce : deux annonces presque identiques ont
    le même numéro. Sans cela, une annonce serait à l'entraînement et sa jumelle
    au test, et le score serait trop beau."""
    masques = [masquer(a["texte"]) for a in annonces]
    parent = list(range(len(annonces)))

    def racine(i):
        while parent[i] != i:
            i = parent[i]
        return i

    for i in range(len(annonces)):
        for j in range(i):
            # Le fichier Hausa est la transposition du fichier Yorùbá : même id,
            # même annonce avec une autre ville.
            transposee = (annonces[i]["id"] == annonces[j]["id"]
                          and annonces[i]["fichier"].startswith("a_traduire")
                          and annonces[j]["fichier"].startswith("a_traduire"))
            if transposee or SequenceMatcher(None, masques[i], masques[j]).ratio() > seuil:
                parent[racine(i)] = racine(j)
    return [racine(i) for i in range(len(annonces))]
