"""Une traduction automatique est-elle suspecte ? (D-018)

À ne pas confondre avec controle_traduction.py, qui compare à un brief connu.
Ici on n'a que le texte du commerçant et sa traduction. Ce contrôle voit les
nombres, la monnaie et les répétitions ; il ne voit pas un contresens (« ne joue pas »
devenu « joue »). C'est pourquoi le commerçant relit toujours.
"""
import re

from .normalisation import sans_accent
from .nombres import illisibles, nombres, quantiemes


def en_boucle(texte):
    """Le même groupe de 1 à 12 mots répété au moins 3 fois de suite."""
    mots = re.findall(r"\w+", sans_accent(texte))
    for taille in range(1, 13):
        suite = 0
        for i in range(taille, len(mots)):
            suite = suite + 1 if mots[i] == mots[i - taille] else 0
            # Les chiffres se répètent normalement dans un numéro : 01 00 00 00.
            if suite >= 2 * taille and not all(m.isdigit() for m in mots[i - taille + 1:i + 1]):
                return True
    return False


def _present(n, autres):
    return n in autres or (n >= 1000 and any(str(n) in str(a) for a in autres))


def comparer_nombres(source, francais, langue):
    """(perdus, ajoutés). Les nombres sous 10 sont ignorés : trop souvent
    « un », « deux » écrits autrement."""
    a, b = nombres(source, langue), nombres(francais, "francais")
    return (sorted(n for n in a if n >= 10 and not _present(n, b)),
            sorted(n for n in b if n >= 10
                   and not _present(n, a | quantiemes(source, langue))))


# Deux familles de monnaies : le naira et le franc CFA. NLLB remplace parfois le
# naira par des livres ou des dollars, avec le bon nombre : le prix serait faux.
FAMILLES = {"naira": r"\bn[ae]ira\w*|\bn[ie]ra\b|\bngn\b|₦",
            "franc CFA": r"\bf?cfa\b|\bsefa\b|\bxof\b|\bfrancs?\b|\d\s*f\b"}
ETRANGERES = {"dollar": (r"\bdollars?\b|\$", r"\bdola\w*|\bdala\w*|\bdollars?\b|\$"),
              "livre sterling": (r"\blivres? sterling\b|£", r"\bfam\b|\bpon\w*|£"),
              "euro": (r"\beuros?\b|€", r"\b[ei]uro\w*|\byuro\w*|€")}


def monnaie_changee(source, francais, langue):
    """Le nom de la monnaie perdue ou apparue, ou None."""
    if langue == "francais":
        return None
    a, b = sans_accent(source), sans_accent(francais)
    for nom, motif in FAMILLES.items():
        if re.search(motif, a) and not re.search(motif, b):
            return nom
    for nom, (en_francais, en_source) in ETRANGERES.items():
        if re.search(en_francais, b) and not re.search(en_source, a):
            return nom
    return None


def alertes(source, francais, langue):
    """Phrases en français, à montrer au commerçant. Vide si rien de suspect."""
    if langue == "francais":
        return []
    if not (francais or "").strip():
        return ["La traduction est vide."]
    trouvees = []
    if en_boucle(francais):
        trouvees.append("La traduction se répète : elle n'est pas fiable.")
    perdus, ajoutes = comparer_nombres(source, francais, langue)
    if perdus:
        trouvees.append("Nombre perdu ou changé dans la traduction : " + ", ".join(map(str, perdus)) + ".")
    if ajoutes:
        trouvees.append("Nombre apparu dans la traduction : " + ", ".join(map(str, ajoutes)) + ".")
    monnaie = monnaie_changee(source, francais, langue)
    if monnaie:
        trouvees.append(f"La monnaie a changé dans la traduction ({monnaie}) : vérifiez le prix.")
    casses = illisibles(source)
    if casses:
        trouvees.append("Nombre mal entendu : " + ", ".join(casses) + ".")
    return trouvees
