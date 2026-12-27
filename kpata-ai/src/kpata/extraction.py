"""Extraction des champs critiques d'une annonce par règles (Phase 2, cahier §7).

Entrée : le texte d'une annonce en français. Sortie : les champs du brief.
Même principe que la normalisation : si on n'est pas sûr, on renvoie None et
Kpata posera la question au commerçant. On n'invente jamais une information.

Les règles ont été écrites en regardant uniquement `briefs_fr.json`. Les 100
autres annonces servent de test : ne pas ajuster les règles dessus.
"""
import re

from .normalisation import JOURS, MOIS, extraire_dates, normaliser_telephone, sans_accent

FETES_FIXES = {"saint-valentin": "14 février", "noel": "25 décembre",      # D-007
               "nouvel an": "1 janvier", "fete du travail": "1 mai"}
ALIAS_LIEUX = {"calavi": "Abomey-Calavi"}

NOMBRE = r"\d{1,3}(?:[ .\u00a0]\d{3})+(?!\d)|\d+"
MONTANT = re.compile(
    rf"(?:₦|\bN(?=\d))\s*(?:{NOMBRE})"
    rf"|(?:{NOMBRE})\s*(?:mille\s*)?(?:F\s?CFA|FCFA|CFA|francs?|F|nairas?|₦)(?!\w)"
    rf"|(?:{NOMBRE})\s*mille\b", re.I)
MAJUSCULE = r"[A-ZÀ-ÖØ-ÞẸỌṢ][\w’'-]+"
_JOUR = "|".join(JOURS)
_MOIS = "|".join(MOIS)
MOT_TEMPS = rf"(?:{_JOUR}|demain|aujourd'hui|bientôt|le \d|du \d|ce |cette |la semaine)"


def _telephone(texte):
    """Renvoie (numéro tel que dit, texte sans ce numéro)."""
    candidats = [m for m in re.finditer(r"\+?\d(?:[ .-]?\d){6,}", texte)
                 if normaliser_telephone(m.group())]
    if not candidats:
        # Numéro annoncé mais invalide : on le garde brut, la validation le refusera.
        m = re.search(r"(?:num[ée]ro|t[ée]l[ée]phone|appelez(?:-moi)?|contact)\D{0,15}(\d[\d ]*\d)",
                      texte, re.I)
        if not m:
            return None, texte
        return m.group(1), texte[:m.start(1)] + texte[m.end(1):]
    m = candidats[-1]
    return m.group().strip(), texte[:m.start()] + " . " + texte[m.end():]


def _montants(texte):
    """Renvoie (prix, réduction). Un ancien prix (« au lieu de ») est ignoré."""
    baisse = re.search(rf"\bde ({NOMBRE})\s*(?:F|nairas?|₦)?\s+à\s+({MONTANT.pattern})", texte, re.I)
    if baisse:
        avant, apres = (int(re.sub(r"\D", "", baisse.group(i))) for i in (1, 2))
        if avant > apres:
            unite = re.sub(r"[\d\s.]", "", baisse.group(2))
            return baisse.group(2), f"{avant - apres} {unite}"

    prix = reduction = None
    pct = re.search(r"\d+\s*(?:%|pour\s?cent)", texte, re.I)
    if pct:
        reduction = pct.group()
    for m in MONTANT.finditer(texte):
        gauche, droite = texte[:m.start()].lower(), texte[m.end():].lower()
        if re.search(r"au lieu de\s*$", gauche):
            continue
        if (re.match(r"\s*de (?:réduction|remise|rabais|moins)", droite)
                or re.search(r"(?:moins|remise de|rabais de|réduction de)\s*$", gauche)):
            reduction = reduction or m.group()
        else:
            prix = prix or m.group()
    return prix, reduction


def _dates(texte):
    periode = re.search(rf"\bdu ((?:\d{{1,2}}(?:er)?(?: (?:{_MOIS}))?|{_JOUR})) au "
                        rf"(\d{{1,2}}(?:er)? (?:{_MOIS})|{_JOUR})", texte, re.I)
    if periode:
        return periode.group(), None
    # Les prix et pourcentages ne sont pas des jours du mois.
    propre = re.sub(r"\d+\s*(?:%|pour\s?cent)", " ", MONTANT.sub(" ", texte), flags=re.I)
    trouvees = extraire_dates(propre)
    if trouvees:
        fin = trouvees[1] if len(trouvees) > 1 else None
        return trouvees[0], fin
    invalide = re.search(rf"\b\d{{1,2}} (?:{_MOIS})\b", propre, re.I)
    if invalide:                                   # « 30 février » : à refuser
        return invalide.group(), None
    for fete, date in FETES_FIXES.items():
        if fete in sans_accent(texte):
            return date, None
    return None, None


def _lieu(texte):
    m = re.search(rf"(?:\bà|\bÀ|\bmarché d[e']) ?({MAJUSCULE}(?: {MAJUSCULE})*"
                  rf"(?:, {MAJUSCULE}(?=[,.;]|$| (?!ouvr)))?)", texte)
    if not m:
        return None
    lieu = m.group(1)
    return ALIAS_LIEUX.get(sans_accent(lieu), lieu)


ARTICLE = r"(?:les |la |le |l['’]|des |du |de la |mes |mon |ma |un |une |nos |notre )"
FIN = (rf"(?= à | dans | chez | pour | au | {MOT_TEMPS}|,|\.|;|$| est | sont | passe | fait )")
MOTIFS_PRODUIT = [
    r"^([^,.]+?) à moins ",
    rf"\bsur {ARTICLE}(.+?){FIN}",
    rf"\barrivage d(?:e |['’])(.+?){FIN}",
    rf"\breçu (?:du |des |de la |de l['’]|les )(.+?){FIN}",
    rf"\blance (?:une nouvelle gamme de |un service de |{ARTICLE})(.+?){FIN}",
    rf"^nouve(?:au|lle)s? (.+?){FIN}",
    rf"{ARTICLE}([^,.]+?) (?:est|sont) (?:à |revenu|de nouveau|de retour)",
    rf"{ARTICLE}([^,. ]+) passe de ",
    rf"\bfait {ARTICLE}(.+?){FIN}",
    rf"\bvoir {ARTICLE}(.+?){FIN}",
    r",\s*([a-zà-ÿ][^,.\d]+?) à (?=[\d₦])",
    rf"^([^,.\d]+?) à {MAJUSCULE}, moins",
]


def _produit(texte):
    m = re.search(r"\br[ée]pare (?:les |des |vos )(.+?)(?= à |,|\.)", texte, re.I)
    if m:
        return "réparation de " + m.group(1)
    for motif in MOTIFS_PRODUIT:
        m = re.search(motif, texte, re.I)
        if m and 2 <= len(m.group(1)) <= 40 and "moins" not in m.group(1):
            return m.group(1).strip()
    m = re.search(r"\b(?:boutique|magasin|dépôt|vendeu(?:r|se)) (?:de |d['’])(.+?)(?= à |,|\.| fait )",
                  texte, re.I)
    return m.group(1).strip() if m else None


def _evenement(texte):
    m = re.search(rf"\borganise (?:une? |le |la )(.+?)(?= {MOT_TEMPS}| à |,|\.)", texte, re.I)
    if not m:
        m = re.search(rf"^((?:grande? |petite? )?(?:journée|portes|foire|braderie|défilé|soirée|"
                      rf"fête|concert|salon|exposition|vente|kermesse|marché)[^,.]*?)"
                      rf"(?= {MOT_TEMPS}| à | au |,|\.)", texte, re.I)
    if not m:
        return None
    nom = m.group(1).strip()
    return nom[0].upper() + nom[1:]


def _commerce(texte):
    m = re.search(rf"\b(?:mon|ma|notre) ([^,.]+?)(?= à | ouvre| fait| donne|,|\.| {MOT_TEMPS})",
                  texte, re.I)
    return None if not m or "numéro" in m.group(1).lower() else m.group(1)


def extraire_champs(texte):
    """« Moins 20 % sur les sacs à Cotonou. 0197... » -> dictionnaire de champs."""
    telephone, reste = _telephone(texte)
    prix, reduction = _montants(reste)
    debut, fin = _dates(reste)
    return {"phone": telephone, "price": prix, "promotion": reduction,
            "start_date": debut, "end_date": fin, "location": _lieu(reste),
            "product": _produit(reste), "event_name": _evenement(reste),
            "business_type": _commerce(reste)}
