"""QA Agent (cahier §12) : relit la campagne et la compare au brief d'origine.

Chaque problème dit QUI doit recommencer : `copy`, `layout` ou `visual`. Le
contrôle ne corrige rien lui-même.
"""
import re
from dataclasses import dataclass

from .affiche import FORMATS
from .generation_texte import CHAMPS_A_CONSERVER, _prix, champs_oublies
from .normalisation import sans_accent

TAILLE_MINI = 26          # en pixels sur 1080 de large : lisible sur un téléphone
CONTRASTE_MINI = 4.5      # seuil WCAG AA


@dataclass(frozen=True)
class Probleme:
    agent: str
    champ: str
    message: str


def _luminance(couleur):
    valeurs = [int(couleur[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, v, b = (x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in valeurs)
    return .2126 * r + .7152 * v + .0722 * b


def contraste(a, b):
    haut, bas = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (haut + .05) / (bas + .05)


def _nombres(texte):
    """'+229 01 96' et '2 500 F' -> nombres recollés."""
    return set(re.findall(r"\d+", re.sub(r"(?<=\d)[ .](?=\d)", "", str(texte))))


def _nombres_du_brief(brief):
    return set().union(*(_nombres(v) for c, v in brief.items() if v is not None))


def _inventes(brief, texte, agent):
    return [Probleme(agent, "nombre", f"nombre {n} absent du brief")
            for n in sorted(_nombres(texte) - _nombres_du_brief(brief))]


def controler_texte(brief, texte):
    problemes = [Probleme("copy", c, f"{c} absent du texte") for c in champs_oublies(brief, texte)]
    return problemes + _inventes(brief, texte, "copy")


def controler_affiche(brief, affiche):
    w, h = FORMATS[affiche.format]
    problemes = []
    if affiche.image.size != (w, h):
        problemes.append(Probleme("visual", "image", "mauvaises dimensions"))
    # Le téléphone est affiché avec des espaces : on compare sans espaces.
    lu = sans_accent(re.sub(r"\s", "", " | ".join(b.texte for b in affiche.blocs)))
    for champ in CHAMPS_A_CONSERVER:
        valeur = _prix(brief) if champ == "price" else brief.get(champ)
        if not valeur:
            continue
        cible = re.escape(sans_accent(re.sub(r"\s", "", str(valeur))))
        if not re.search(r"(?<!\d)" + cible + r"(?!\d)", lu):
            problemes.append(Probleme("layout", champ, f"{champ} absent de l'affiche"))
    for bloc in affiche.blocs:
        problemes += _inventes(brief, bloc.texte, "layout")
        x0, y0, x1, y1 = bloc.boite
        if x0 < 0 or y0 < 0 or x1 > w or y1 > h:
            problemes.append(Probleme("layout", bloc.champ, "texte hors de l'image"))
        if bloc.taille < TAILLE_MINI:
            problemes.append(Probleme("layout", bloc.champ, "texte trop petit"))
        if contraste(bloc.couleur, bloc.fond) < CONTRASTE_MINI:
            problemes.append(Probleme("visual", bloc.champ, "contraste trop faible"))
    for i, a in enumerate(affiche.blocs):
        for b in affiche.blocs[i + 1:]:
            if (min(a.boite[2], b.boite[2]) > max(a.boite[0], b.boite[0])
                    and min(a.boite[3], b.boite[3]) > max(a.boite[1], b.boite[1]) + 1):
                problemes.append(Probleme("layout", a.champ, f"chevauche {b.champ}"))
    return problemes


def valider_campagne(brief, texte, affiches):
    """Liste vide = la campagne peut être livrée."""
    problemes = controler_texte(brief, texte)
    for affiche in affiches.values():
        problemes += controler_affiche(brief, affiche)
    return problemes
