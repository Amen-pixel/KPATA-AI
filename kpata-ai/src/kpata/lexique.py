"""Lexique des produits de commerce, français - Hausa - Yorùbá (D-021).

La traduction automatique perd souvent le produit. On le cherche donc directement
dans la langue du commerçant. AUCUN MOT N'A ÉTÉ RELU PAR UN LOCUTEUR : le lexique a
été écrit par une IA (`statut` = a_valider). Il propose, le commerçant vérifie.
"""
import csv
import re
from functools import lru_cache
from pathlib import Path

from .corpus import MOT
from .normalisation import sans_accent

FICHIER = Path(__file__).parent / "donnees" / "lexique_produits.csv"
# Produits et services français sans équivalent dans le lexique : servent seulement à
# lire les textes français.
FRANCAIS_SEULS = (
    "accessoires|abonnement internet|ampoules|assiettes|bagues|ballons|batteries|bazin|bière|boubous|bois|bouteilles|"
    "briques|câbles|cahiers|carburant|carreaux|cartables|cartouches|casquettes|casques|ceintures|chapeaux|chargeurs|"
    "chemises|colliers|costumes|couches|coupe|cours|crédit téléphonique|cuisinières|déjeuner|petit déjeuner|dîner|"
    "eau|écouteurs|épices|essence|fenêtres|fers à repasser|friperie|fromages|glaces|gombo|inscription|jupes|lampes|"
    "lavage|lits|location|maillots|maçonnerie|manucure|maquillage|mèches|miroirs|montures|noix de coco|noix de cajou|"
    "pantalons|panneaux solaires|papayes|pâtes|pédicure|peinture|pizza|pizzas|portes|poterie|poulailler|produits|"
    "radios|rideaux|salades|sandwichs|séance photo|serviettes|spaghetti|tables|taxi-moto|tôles|tricots|uniformes|"
    "ustensiles|vaisselle|vidange|yaourt|yaourts").split("|")
_ADJECTIFS = (r"rouges?|frais|fraiches?|congeles?|braisee?s?|torrefiee?s?|solaires?|portables?|naturels?|liquides?|noirs?|"
              r"fumes?|grillee?s?|neufs?|neuves?|speciales?|aseoke|bazin|usages?|bio|local|locaux|locales?|maison|sur mesure|"
              r"scolaires?|detachees?|cailles?|jollof|au gras")
_NON = {"moins", "partir", "prix", "nouveau", "la", "le", "les", "votre", "notre", "mon", "ma"}


def _cle(texte):
    t = sans_accent(texte).replace("ɗ", "d").replace("ɓ", "b").replace("ƙ", "k").replace("’", "'").replace("œ", "oe")
    return " ".join(re.findall(r"[\w']+", t))


@lru_cache(maxsize=1)
def lignes():
    with open(FICHIER, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=4)
def _index(langue):
    """[(mot sans accent, mot écrit, nom français)], les expressions longues d'abord."""
    entrees = []
    for x in lignes():
        for mot in filter(None, x[langue].split("|")):
            entrees.append((_cle(mot), mot, x["francais"].split("|")[0] if langue != "francais" else mot))
    if langue == "francais":
        entrees += [(_cle(m), m, m) for m in FRANCAIS_SEULS]
    return sorted(entrees, key=lambda e: -len(e[0]))


def _voyelles_pointees(texte):
    import unicodedata
    return "\u0323" in unicodedata.normalize("NFD", texte)


def trouver(texte, langue, oral=False):
    """Les produits cités dans un texte Hausa ou Yorùbá : [(nom français, mot lu)], dans
    l'ordre du texte. Le même endroit ne donne qu'un produit : l'expression la plus longue.

    `oral` : le modèle vocal invente des mots de trois lettres, on ne s'y fie pas."""
    if langue not in ("hausa", "yoruba"):
        return []
    import unicodedata
    plat, trouves = f" {_cle(texte)} ", []
    # En Yorùbá, un mot court sans ses points devient ambigu : ọjà/oja, aṣọ/aso.
    mots = {unicodedata.normalize("NFC", _sans_tons(m)) for m in re.findall(MOT, texte.lower())}
    exact = langue == "yoruba" and _voyelles_pointees(texte)
    # En Hausa, « le pain » se dit burodi + n : burodin.
    article = "(?:n|r)?" if langue == "hausa" else ""
    for cle, mot, francais in _index(langue):
        if oral and len(cle) <= 3:
            continue
        for m in re.finditer(rf"(?<= ){re.escape(cle)}{article}(?= )", plat):
            if exact and len(cle) <= 4 and unicodedata.normalize("NFC", _sans_tons(mot.lower())) not in mots:
                continue
            trouves.append((m.start(), francais, mot))
            plat = plat[:m.start()] + "#" * len(m.group()) + plat[m.end():]
    return [(f, m) for _, f, m in sorted(trouves)]


# « 5 000 F le sac » : le sac est une unité de vente, pas le produit.
CONTENANTS = {"sacs"}


def proposer(texte, langue, produit_traduit, oral=False):
    """Compare le produit de la traduction à ceux lus dans la langue du commerçant.

    Renvoie (produit, statut) :
      "accord"    : les deux disent pareil, on garde la traduction (plus précise) ;
      "lexique"   : la traduction n'a pas de produit connu, on propose celui du lexique ;
      "desaccord" : deux produits différents, « A ou B », à demander au commerçant ;
      None        : le lexique ne trouve rien, la traduction reste telle quelle."""
    noms = list(dict.fromkeys(f for f, _ in trouver(texte, langue, oral)))
    if len(noms) > 1:
        noms = [n for n in noms if n not in CONTENANTS] or noms
    # « tissus » et « tissu aseoke » : le plus précis suffit.
    noms = [n for n in noms if not any(n != m and meme_produit(n, m) and len(n) < len(m) for m in noms)]
    if not noms:
        return produit_traduit, None
    if any(meme_produit(produit_traduit, n) for n in noms):
        return produit_traduit, "accord"
    if len(noms) == 1 and not (produit_traduit and dans_le_francais(produit_traduit)):
        return noms[0], "lexique"
    connus = [produit_traduit] if produit_traduit and dans_le_francais(produit_traduit) else []
    return " ou ".join([*noms, *connus][:3]), "desaccord"


def _sans_tons(mot):
    """Enlève les tons mais garde les points dessous : ẹ̀wà -> ẹwa."""
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", mot) if not unicodedata.combining(c) or c == "\u0323")


def meme_produit(a, b):
    """« babouches » et « Babouches », « pagne » et « wax » : même ligne du lexique."""
    if not a or not b:
        return False
    a, b = _cle(str(a)), _cle(str(b))
    if a == b or a.rstrip("s") == b.rstrip("s") or f" {a} " in f" {b} " or f" {b} " in f" {a} ":
        return True
    return any({a, b} <= {_cle(m) for m in x["francais"].split("|")} for x in lignes())


@lru_cache(maxsize=1)
def _motif_francais():
    noms = "|".join(re.escape(c).replace("oe", "(?:oe|œ)") for c, _, _ in _index("francais"))
    return re.compile(rf"(?<![\w'-])({noms})(?![\w-])(?: ({_ADJECTIFS})(?![\w-]))?"
                      rf"((?: (?:de |d'|en |sans |pour )(?:la |l')?(?!\d)[\w-]+)(?: (?:{_ADJECTIFS})(?![\w-]))?)?")


def dans_le_francais(texte):
    """Le premier produit connu d'un texte français, avec son complément :
    « les robes de soirée à moins 50 % » -> « robes de soirée »."""
    # Une lettre donne une lettre : les positions restent celles du texte d'origine.
    plat = "".join((sans_accent(c) or " ")[0] for c in texte.replace("’", "'"))
    for m in _motif_francais().finditer(plat):
        fin = m.end(3) if m.group(3) and m.group(3).split()[-1].split("'")[-1] not in _NON else (m.end(2) if m.group(2) else m.end(1))
        return texte[m.start():fin].strip()
    return None
