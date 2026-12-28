"""Mesures d'évaluation, sans dépendance : champs extraits et transcription."""
import re
import unicodedata

from .normalisation import normaliser_brief, sans_accent
from .nombres import en_chiffres

# Une seule erreur sur l'un d'eux rend l'affiche fausse (cahier §7).
CHAMPS_CRITIQUES = ["phone", "price", "promotion", "start_date", "end_date", "location"]


def valeurs_comparables(champs):
    """Forme normalisée, pour que '20%' et '20 pour cent' soient égaux."""
    propre = normaliser_brief(champs)
    return {c: (sans_accent(v).strip() if v not in (None, "") else None)
            for c, v in propre.items()}


def mesurer_champ(attendus, predits):
    """Précision, rappel, F1, exact match, et nombre de valeurs inventées."""
    vp = fp = fn = exacts = inventees = 0
    for a, p in zip(attendus, predits, strict=True):
        exacts += a == p
        vp += a is not None and a == p
        fp += p is not None and a != p
        fn += a is not None and a != p
        inventees += a is None and p is not None
    precision = vp / (vp + fp) if vp + fp else 0.0
    rappel = vp / (vp + fn) if vp + fn else 0.0
    f1 = 2 * precision * rappel / (precision + rappel) if precision + rappel else 0.0
    return {"precision": precision, "rappel": rappel, "f1": f1,
            "exact_match": exacts / len(attendus) if attendus else 0.0,
            "presents": vp + fn, "inventees": inventees}


def exactitude_critique(attendus, predits, champs=CHAMPS_CRITIQUES):
    """Critical Field Accuracy : part des annonces où TOUS les champs critiques
    sont exacts. Un seul numéro faux et l'annonce compte comme un échec."""
    bons = sum(all(a.get(c) == p.get(c) for c in champs)
               for a, p in zip(attendus, predits, strict=True))
    return bons / len(attendus) if attendus else 0.0


def _distance(a, b):
    ligne = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        diagonale, ligne[0] = ligne[0], i
        for j, y in enumerate(b, 1):
            diagonale, ligne[j] = ligne[j], min(ligne[j] + 1, ligne[j - 1] + 1,
                                                diagonale + (x != y))
    return ligne[-1]


def preparer_transcription(texte, garder_tons=True):
    """Minuscules, sans ponctuation. En Yorùbá les tons changent le sens : on
    mesure donc avec et sans, et on donne les deux."""
    t = unicodedata.normalize("NFC", str(texte)).lower().replace("’", "'")
    if not garder_tons:
        t = sans_accent(t)
    t = unicodedata.normalize("NFD", t)
    t = "".join(c if c.isalnum() or unicodedata.combining(c) or c == "'" else " " for c in t)
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", t)).strip()


def taux_erreur(references, hypotheses, unite="mot", garder_tons=True):
    """WER (unite='mot') ou CER (unite='caractere') sur tout le corpus."""
    erreurs = total = 0
    for ref, hyp in zip(references, hypotheses, strict=True):
        r, h = (preparer_transcription(t, garder_tons) for t in (ref, hyp))
        r, h = (r.split(), h.split()) if unite == "mot" else (list(r), list(h))
        erreurs += _distance(r, h)
        total += len(r)
    return erreurs / total if total else 0.0


def chiffres_conserves(references, hypotheses, langue="francais"):
    """Part des phrases contenant un nombre en chiffres où TOUS ces nombres se
    retrouvent dans la transcription. None si aucune phrase n'en contient.
    Avec `langue`, les nombres écrits en mots comptent aussi (D-018)."""
    def nombres(t):
        t = en_chiffres(t, langue)
        return sorted(re.findall(r"\d+", re.sub(r"(?<=\d)[ .,](?=\d)", "", t)))
    paires = [(nombres(r), nombres(h)) for r, h in zip(references, hypotheses, strict=True)]
    utiles = [r == h for r, h in paires if r]
    return sum(utiles) / len(utiles) if utiles else None
