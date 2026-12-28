"""Nombres écrits en mots : 'naira dubu goma' -> 'naira 10000' (D-018).

Le traducteur déforme les nombres écrits en mots (255 devient 215) et garde
bien mieux les chiffres. On convertit donc avant de traduire, puis on compare.

Prudence : aucun membre de l'équipe ne parle Yorùbá ni Hausa. Un nombre lu ici
sert à traduire et à proposer une valeur ; le commerçant doit toujours la taper.
"""
import re

from .corpus import MOT
from .normalisation import sans_accent

MONNAIES = {"naira", "nira", "nera", "cfa", "fcfa", "sefa", "xof", "ngn", "franc", "francs"}

# --- Hausa ---------------------------------------------------------------- #
HA_UNITES = {"daya": 1, "biyu": 2, "uku": 3, "hudu": 4, "biyar": 5, "shida": 6,
             "bakwai": 7, "takwas": 8, "tara": 9}
HA_DIZAINES = {"ashirin": 20, "talatin": 30, "arba'in": 40, "arbain": 40, "hamsin": 50,
               "sittin": 60, "saba'in": 70, "sabain": 70, "tamanin": 80, "casa'in": 90,
               "casain": 90}
HA_GRANDS = {"dubu": 1_000, "miliyan": 1_000_000}

# --- Yorùbá (sans tons, lettres doubles réduites) -------------------------- #
YO_UNITES = {"meji": 2, "meta": 3, "merin": 4, "marun": 5, "mefa": 6, "meje": 7,
             "mejo": 8, "mesan": 9}
YO_DIZAINES = {"ogun": 20, "ogbon": 30, "ogoji": 40, "adota": 50, "ogota": 60,
               "adorin": 70, "ogorin": 80, "adorun": 90, "ogorun": 100}
YO_MOTS = {**YO_UNITES, "mewa": 10, "mokanla": 11, "mejila": 12, "metala": 13, "merinla": 14,
           "medogun": 15, **YO_DIZAINES,
           "igba": 200, "odunrun": 300, "irinwo": 400, "edegbeta": 500, "egbeta": 600,
           "edegberin": 700, "egberin": 800, "edegberun": 900,
           "egbewa": 2000, "egbedogun": 3000, "egbaji": 4000, "egbata": 6000,
           "egbarin": 8000, "egbarun": 10000}
# 45 se dit « cinq ôté de cinquante » : marun-din-l'adota. 41 : mokan-le-l'ogoji.
for _mot, _v in YO_DIZAINES.items():
    for _prefixe, _u in {"mokan": 1, "meji": 2, "meta": 3, "merin": 4, "marun": 5}.items():
        YO_MOTS[f"{_prefixe}dinl{_mot}"] = _v - _u
        YO_MOTS[f"{_prefixe}lel{_mot}"] = _v + _u
# Ces mots ont un autre sens courant (temps, guerre, sagesse...) : on ne les lit
# comme un nombre qu'à côté d'une monnaie ou dans un nombre composé.
YO_ORDINAUX = {"kokanla": 11, "kejila": 12, "ketala": 13, "kerinla": 14, "kedogun": 15}
YO_AMBIGUS = {"igba", "ogun", "ogbon"}
HA_AMBIGUS = {"goma"}          # dix, mais aussi la ville de Goma


def _cle(mot, langue):
    m = sans_accent(mot).replace("ɗ", "d").replace("ɓ", "b").replace("ƙ", "k").replace("’", "'")
    return re.sub(r"([a-z])\1+", r"\1", m) if langue == "yoruba" else m


def _petit(m, i, en_chiffres=False):
    """Hausa, nombre inférieur à 1000 à partir du mot i -> (valeur, suivant)."""
    def mot(j):
        return m[j] if j < len(m) else ""
    if en_chiffres and re.fullmatch(r"[1-9]\d{0,2}", mot(i)):
        return int(mot(i)), i + 1
    total, debut = 0, i
    if mot(i) == "dari":
        total, i = 100, i + 1
        if mot(i) in HA_UNITES:
            total, i = 100 * HA_UNITES[mot(i)], i + 1
        if mot(i) != "da":
            return total, i
        i += 1
    avant = i
    if mot(i) == "goma":
        total, i = total + 10, i + 1
        if mot(i) == "sha" and mot(i + 1) in HA_UNITES:
            total, i = total + HA_UNITES[mot(i + 1)], i + 2
    elif mot(i) in HA_DIZAINES:
        total, i = total + HA_DIZAINES[mot(i)], i + 1
        if mot(i) == "da" and mot(i + 1) in HA_UNITES:
            total, i = total + HA_UNITES[mot(i + 1)], i + 2
    elif mot(i) in HA_UNITES:
        total, i = total + HA_UNITES[mot(i)], i + 1
    if i == avant and total:       # « dari da » suivi d'autre chose : 'da' veut dire « et »
        i -= 1
    return (total, i) if total else (None, debut)


def _lire_hausa(m, i):
    total, plafond, fin = 0, 10 ** 9, i
    while i < len(m):
        if m[i] in HA_GRANDS and HA_GRANDS[m[i]] < plafond:
            plafond = HA_GRANDS[m[i]]
            v, i = _petit(m, i + 1, en_chiffres=True)
            total += plafond * (v or 1)
        else:
            v, j = _petit(m, i)
            if v is None:
                break
            total, fin = total + v, j
            break
        fin = i
        if i < len(m) and m[i] == "da":
            i += 1
    return (total, fin) if total else (None, fin)


def _lire_yoruba(m, i):
    def simple(j):
        if j < len(m) and m[j] in YO_MOTS:
            # « marun-un », « ogorun-un », « merin-in » : la fin répétée fait partie du mot.
            return YO_MOTS[m[j]], j + 1 + (j + 1 < len(m) and m[j + 1] in ("un", "in", "an"))
        return None, j
    if m[i] == "egberun":
        i += 1
        j = i + (i < len(m) and m[i] == "lona")
        v, k = simple(j)
        if v is None and j < len(m) and re.fullmatch(r"[1-9]\d{0,2}", m[j]):
            v, k = int(m[j]), j + 1
        if i < len(m) and m[i] == "kan":
            v, k = 1, i + 1
        total, i = (1000 * v, k) if v and v < 1000 else (1000, i)
    else:
        total, i = simple(i)
        if total is None:
            return None, i
    # « igba ati marundinlogota » : 200 + 55.
    if total >= 100 and i < len(m) and m[i] in ("ati", "le"):
        v, k = simple(i + 1)
        if v and v < (1000 if total >= 1000 else 100):
            return total + v, k
    return total, i


LECTEURS = {"hausa": _lire_hausa, "yoruba": _lire_yoruba}


def en_chiffres(texte, langue):
    """Le même texte, avec les nombres écrits en mots remplacés par des chiffres.
    Un petit nombre seul ('biyu', 'meji') est laissé, sauf à côté d'une monnaie."""
    if langue not in LECTEURS:
        return texte
    jetons = list(re.finditer(MOT + r"(?:['’]" + MOT + ")?", texte))
    m = [_cle(j.group(), langue) for j in jetons]
    morceaux, position, i = [], 0, 0
    while i < len(m):
        valeur, fin = LECTEURS[langue](m, i)
        if valeur is None or fin <= i:
            i += 1
            continue
        voisins = set(m[max(0, i - 1):i]) | set(m[fin:fin + 1])
        monnaie = bool(voisins & MONNAIES)
        ambigu = fin == i + 1 and m[i] in (YO_AMBIGUS if langue == "yoruba" else HA_AMBIGUS)
        # ìgbà (le temps) porte des tons, igba (200) n'en porte pas.
        if ambigu and m[i] == "igba" and sans_accent(jetons[i].group()) != jetons[i].group().lower():
            monnaie = False
        apres_chiffre = i > 0 and m[i - 1].isdigit()     # « 5 dubu » : on n'y touche pas
        # « kashi 20 cikin ɗari » : 20 pour cent. Ce cent-là n'est pas un nombre à part.
        pour_cent = valeur == 100 and i > 0 and m[i - 1] in ("cikin", "ninu")
        if not apres_chiffre and not pour_cent and (monnaie or (valeur >= 10 and not ambigu)):
            morceaux += [texte[position:jetons[i].start()], str(valeur)]
            position = jetons[fin - 1].end()
        i = fin
    return "".join(morceaux) + texte[position:]


# --- Français ------------------------------------------------------------- #
FR = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7,
      "huit": 8, "neuf": 9, "dix": 10, "onze": 11, "douze": 12, "treize": 13, "quatorze": 14,
      "quinze": 15, "seize": 16, "vingt": 20, "vingts": 20, "trente": 30, "quarante": 40,
      "cinquante": 50, "soixante": 60}


def _nombres_francais_en_mots(texte):
    trouves, total, courant, actif = set(), 0, 0, False
    mots = [*re.findall(r"\w+|[^\w\s-]", sans_accent(texte)), "."]
    for mot, suivant in zip(mots, [*mots[1:], "."], strict=True):
        if mot in FR:
            v = FR[mot]
            courant = 80 if v == 20 and courant % 100 == 4 and courant < 100 else courant + v
            actif = True
        elif mot in ("cent", "cents"):
            courant, actif = (courant or 1) * 100, True
        elif mot in ("mille", "milles"):
            total, courant, actif = total + (courant or 1) * 1000, 0, True
        elif mot.isdigit() and not actif and suivant in ("mille", "cent", "cents"):
            courant, actif = int(mot), True
        elif mot == "et" and actif and suivant in ("un", "une", "onze"):
            continue
        else:
            if actif:
                trouves.add(total + courant)
            total, courant, actif = 0, 0, False
    return trouves


NOMBRE = r"\d{1,3}(?:[ .,\u00a0\u202f]\d{3})+(?!\d)|\d+"


def _entier(ecrit):
    return int(re.sub(r"\D", "", ecrit))


def nombres(texte, langue):
    """Ensemble des nombres d'un texte, en chiffres ou en mots."""
    chiffre = re.sub(r"\b(cikin|n[ií]n[uú])\s+100\b", r"\1", en_chiffres(texte, langue))
    ecrits = {_entier(n) for n in re.findall(NOMBRE, chiffre)}
    return ecrits | _nombres_francais_en_mots(texte) if langue == "francais" else ecrits


def quantiemes(texte, langue):
    """Yorùbá : 'ọjọ́ kẹrìnlá' est le 14e jour. 'oṣù kejìlá', le 12e mois, est
    décembre : on ne le compte pas."""
    if langue != "yoruba":
        return set()
    m = [_cle(x, langue) for x in re.findall(MOT, texte)]
    return {YO_ORDINAUX[x] for avant, x in zip(["", *m], m, strict=False)
            if x in YO_ORDINAUX and avant != "osu"}


def montants(texte, langue):
    """Les nombres collés à une monnaie, dans l'ordre du texte."""
    t = sans_accent(en_chiffres(texte, langue))
    noms = "|".join(sorted(MONNAIES, key=len, reverse=True))
    motif = rf"(?:\b(?:{noms})|₦)\s*({NOMBRE})|({NOMBRE})\s*(?:(?:{noms}|f)\b|₦)"
    return [_entier(a or b) for a, b in re.findall(motif, t)]


def illisibles(texte):
    """'d00', '8mnin', 'ɗri5iyar' : des nombres que le modèle vocal a cassés."""
    return [t for t in re.findall(MOT, texte)
            if re.search(r"\d", t) and re.search(r"[^\W\d_]", t)
            and not re.fullmatch(r"\d+(?:f|fcfa|cfa|h|n|kg|g|l|cl|ml|cm|m|k|er|e|eme|ème|go|gb)|[a-z][1-9]\d?|n\d+",
                                 t.lower())]
