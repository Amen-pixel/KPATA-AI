"""Affiche publicitaire : le texte est placé par le code, jamais par une IA (cahier §11).

Le même brief donne toujours la même image. Chaque texte posé est noté dans
`blocs`, avec sa position et sa taille : c'est ce que le contrôle qualité relit.
"""
import random
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from .generation_texte import _prix, _texte

POLICE = Path(__file__).parent / "polices" / "Archivo.ttf"
FORMATS = {"carre": (1080, 1080), "portrait": (1080, 1350), "statut": (1080, 1920)}
MARGE = 72
TITRES = {"promotion": "Offre spéciale", "offre_limitee": "Offre limitée",
          "lancement": "Nouveauté", "ouverture": "Ouverture", "evenement": "Rendez-vous",
          "restock": "De retour", "annonce_service": "Nos services"}
# fond, texte sur le fond, bandeau du bas, texte du bandeau, motif
PALETTES = {
    "promotion": ("#F2B705", "#1C1A17", "#1C1A17", "#FFF8E7", "#D9480F"),
    "offre_limitee": ("#C8321F", "#FFF8EE", "#2A0F0B", "#FFF8EE", "#F6B63C"),
    "lancement": ("#0F5C4D", "#FDF7E8", "#F4C95D", "#14241F", "#E8743B"),
    "ouverture": ("#1F3A8A", "#FDF7E8", "#F4C95D", "#14183A", "#E4572E"),
    "evenement": ("#5B1A4A", "#FFF4E3", "#F39C3D", "#2B0B22", "#F4D35E"),
    "restock": ("#F3E9D2", "#1D2B24", "#1E5B45", "#FBF6E9", "#D9622B"),
    "annonce_service": ("#DCE6E1", "#12302B", "#12302B", "#F3F7F5", "#E07A2F"),
}


@dataclass
class Bloc:
    champ: str
    texte: str
    boite: tuple
    taille: int
    couleur: str
    fond: str


@dataclass
class Affiche:
    image: Image.Image
    format: str
    blocs: list = field(default_factory=list)


def police(taille, graisse=600, largeur=100):
    f = ImageFont.truetype(str(POLICE), taille)
    f.set_variation_by_axes([graisse, largeur])
    return f


def _majuscule(texte):
    return texte[:1].upper() + texte[1:]


def telephone_lisible(numero):
    """'+2290196111004' -> '+229 01 96 11 10 04'."""
    for indicatif, coupe in (("+229", (2, 2, 2, 2, 2)), ("+234", (3, 3, 4)), ("+227", (2, 2, 2, 2))):
        reste = numero.removeprefix(indicatif)
        if numero.startswith(indicatif) and len(reste) == sum(coupe):
            morceaux, i = [], 0
            for n in coupe:
                morceaux.append(reste[i:i + n])
                i += n
            return " ".join([indicatif, *morceaux])
    return numero


def _dates(brief):
    debut, fin = _texte(brief, "start_date"), _texte(brief, "end_date")
    if debut and fin:
        return f"Du {debut} au {fin}"
    if debut:
        # Une promotion « samedi » peut durer un jour ou commencer samedi : on
        # écrit ce qui a été dit, sans ajouter « à partir de ».
        return _majuscule(debut)
    return f"Jusqu'au {fin}" if fin else None


def contenu(brief):
    """Répartit le brief : message principal, lignes secondaires, bandeau."""
    produit, evenement = _texte(brief, "product"), _texte(brief, "event_name")
    nom, metier = _texte(brief, "business_name"), _texte(brief, "business_type")
    reduction, prix = _texte(brief, "promotion"), _prix(brief)
    intention = brief["intent"]
    if intention == "evenement":
        ordre = [("event_name", evenement), ("product", produit), ("promotion", reduction), ("price", prix)]
        if produit and evenement and produit.lower() in evenement.lower():
            ordre.pop(1)
    elif intention == "ouverture":
        ordre = [("business_name", nom) if nom else ("business_type", metier),
                 ("product", produit), ("price", prix), ("promotion", reduction)]
    elif reduction:
        ordre = [("promotion", reduction), ("product", produit), ("price", prix)]
    elif prix and intention in ("promotion", "offre_limitee"):
        ordre = [("price", prix), ("product", produit)]
    else:
        ordre = [("product", produit), ("price", prix)]
    ordre = [(c, _majuscule(v)) for c, v in ordre if v]
    enseigne = ("business_name", nom) if nom else ("business_type", metier)
    if not enseigne[1] or enseigne[0] == ordre[0][0]:
        enseigne = None
    return {"enseigne": enseigne, "principal": ordre[0], "secondaires": ordre[1:],
            "bandeau": [(c, v) for c, v in (("dates", _dates(brief)),
                                            ("location", _texte(brief, "location")),
                                            ("phone", telephone_lisible(_texte(brief, "phone")))) if v]}


def _couper(dessin, texte, f, largeur):
    lignes, ligne = [], ""
    for mot in texte.split():
        essai = f"{ligne} {mot}".strip()
        if ligne and dessin.textlength(essai, font=f) > largeur:
            lignes.append(ligne)
            ligne = mot
        else:
            ligne = essai
    return [*lignes, ligne]


def _ajuster(dessin, texte, largeur, hauteur, maxi, mini, graisse, chasse, interligne=.98, lignes_max=3):
    """La plus grande taille où le texte tient dans le cadre."""
    for taille in range(maxi, mini - 1, -4):
        f = police(taille, graisse, chasse)
        lignes = _couper(dessin, texte, f, largeur)
        if (len(lignes) <= lignes_max and len(lignes) * taille * interligne <= hauteur
                and all(dessin.textlength(x, font=f) <= largeur for x in lignes)):
            break
    return taille, f, lignes


def _motif(dessin, zone, couleurs, graine):
    """Bande de formes simples, dans l'esprit des tissus tissés."""
    x0, y0, x1, y1 = zone
    hasard = random.Random(graine)
    cote = (x1 - x0) / 9
    rangs = max(1, round((y1 - y0) / cote))
    h = (y1 - y0) / rangs
    figures = [hasard.randrange(4) for _ in range(3)]
    for r in range(rangs):
        for c in range(9):
            x, y = x0 + c * cote, y0 + r * h
            a, b = couleurs[(r + c) % 2], couleurs[(r + c + 1) % 2]
            dessin.rectangle((x, y, x + cote, y + h), fill=a)
            forme = figures[(r + min(c, 8 - c)) % 3]
            if forme == 0:
                dessin.polygon([(x, y + h), (x + cote / 2, y), (x + cote, y + h)], fill=b)
            elif forme == 1:
                dessin.polygon([(x + cote / 2, y), (x + cote, y + h / 2), (x + cote / 2, y + h),
                                (x, y + h / 2)], fill=b)
            elif forme == 2:
                for k in (0, 2, 4):
                    dessin.rectangle((x, y + k * h / 5, x + cote, y + (k + 1) * h / 5), fill=b)
            else:
                dessin.pieslice((x, y, x + cote, y + 2 * h), 180, 360, fill=b)


def dessiner(brief, format="carre", photo=None):
    """`brief` : normalisé et complet. `photo` : image du produit, facultative."""
    w, h = FORMATS[format]
    fond, encre, bande, encre_bande, accent = PALETTES[brief["intent"]]
    c = contenu(brief)
    echelle = 2                                    # dessin en double, puis réduction : bords nets
    image = Image.new("RGB", (w, h), fond)
    d = ImageDraw.Draw(image)
    blocs = []

    def ecrire(champ, lignes, x, y, f, taille, couleur, sur, interligne=.98):
        haut, droite = y, x
        for ligne in lignes:
            d.text((x, y + taille * .8), ligne, font=f, fill=couleur, anchor="ls")
            droite = max(droite, x + d.textlength(ligne, font=f))
            y += taille * interligne
        blocs.append(Bloc(champ, " ".join(lignes), (x, haut, droite, y), taille, couleur, sur))
        return y

    utile = w - 2 * MARGE
    # Bandeau du bas : dates, lieu, téléphone.
    lignes_bas = []
    for champ, texte in c["bandeau"]:
        grand = champ == "phone"
        taille, f, lignes = _ajuster(d, texte, utile, 200, 76 if grand else 48, 34,
                                     800 if grand else 600, 88 if grand else 100, 1.12, 2)
        lignes_bas.append((champ, lignes, f, taille))
    h_bande = 2 * 52 + sum(len(x[1]) * x[3] * 1.12 for x in lignes_bas) + 14 * (len(lignes_bas) - 1)
    haut_bande = h - h_bande
    # Le statut WhatsApp est recouvert en haut et en bas par l'application.
    if format == "statut":
        haut_bande -= 150
    h_visuel = {"carre": 150, "portrait": 330, "statut": 560}[format]
    if photo is not None:
        h_visuel = {"carre": 330, "portrait": 520, "statut": 760}[format]
    haut_visuel = haut_bande - h_visuel

    if photo is not None:
        image.paste(ImageOps.fit(ImageOps.exif_transpose(photo).convert("RGB"), (w, round(h_visuel))),
                    (0, round(haut_visuel)))
    else:
        toile = Image.new("RGB", (w * echelle, round(h_visuel) * echelle), fond)
        _motif(ImageDraw.Draw(toile), (0, 0, *toile.size), (accent, bande), brief["intent"])
        image.paste(toile.resize((w, round(h_visuel)), Image.LANCZOS), (0, round(haut_visuel)))
    d.rectangle((0, haut_bande, w, h), fill=bande)
    y = haut_bande + 52
    for champ, lignes, f, taille in lignes_bas:
        y = ecrire(champ, lignes, MARGE, y, f, taille, encre_bande, bande, 1.12) + 14

    # En-tête : type d'annonce, puis enseigne.
    y = MARGE + (150 if format == "statut" else 0)
    y = ecrire("titre", [TITRES[brief["intent"]]], MARGE, y, police(46, 700), 46, encre, fond)
    if c["enseigne"]:
        champ, texte = c["enseigne"]
        taille, f, lignes = _ajuster(d, _majuscule(texte), utile, 90, 36, 28, 500, 100, 1.1, 2)
        y = ecrire(champ, lignes, MARGE, y + 10, f, taille, encre, fond, 1.1)

    # Le message principal prend toute la place restante.
    reste = haut_visuel - 40 - y - 30
    petits = []
    for champ, texte in c["secondaires"]:
        taille, f, lignes = _ajuster(d, texte, utile, reste * .3, 84, 40, 700, 92, 1.04, 2)
        petits.append((champ, lignes, f, taille))
    h_petits = sum(len(x[1]) * x[3] * 1.04 + 12 for x in petits)
    champ, texte = c["principal"]
    texte = texte.replace("- ", "-")
    taille, f, lignes = _ajuster(d, texte, utile, reste - h_petits, 330, 60, 900, 72, .92,
                                 1 if champ in ("price", "promotion") else 3)
    bloc_total = len(lignes) * taille * .92 + h_petits
    y = haut_visuel - 40 - bloc_total
    y = ecrire(champ, lignes, MARGE, y, f, taille, encre, fond, .92) + 12
    for champ, lignes, f, taille in petits:
        y = ecrire(champ, lignes, MARGE, y, f, taille, encre, fond, 1.04) + 12
    return Affiche(image, format, blocs)
