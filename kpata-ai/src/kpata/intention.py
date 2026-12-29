"""Reconnaître le type d'annonce avec les règles du guide d'annotation (D-021).

Les sept définitions, et l'ordre de priorité en cas d'hésitation, sont ceux de
`docs/guide_annotation.md` §2 et §4.3 : ce fichier ne fait que les traduire en code.
Quand aucune règle ne parle, le modèle appris décide.

Entrée en français. Tout est comparé sans accent ni majuscule : la sortie d'un modèle
vocal n'en a pas.
"""
import re

from .normalisation import JOURS, MOIS, sans_accent

_JOUR = "|".join(JOURS)
_MOIS = "|".join(sans_accent(m) for m in MOIS)
_FIN = rf"(?:{_JOUR}|demain|ce soir|week-?end|la fin|fin |\d)"
MANIFESTATIONS = (r"portes ouvertes|braderie|defile|concert|foire|kermesse|tournoi|exposition|soiree|degustation|"
                  r"vide-?grenier|projection|concours|course (?:de|a|des) (?:chevaux|pirogues?|velos?|pied|moto)|"
                  r"marche de nuit|spectacle|ceremonie|conference|seance de (?:lecture|dedicace)|rencontre avec|"
                  r"journee (?:speciale|promotionnelle|de|du|des)|atelier gratuit|festival|match|gala|fete")

# Une fête n'est qu'un prétexte dans « pour la fête des mères, moins 20 % ».
_PRETEXTE = re.compile(r"\b(?:pour|a l'occasion de|a l'occasion du|avant|robes? de|tenues? de|habits? de)\s+"
                       r"(?:la |le |les |l'|votre |vos )?(?:fetes?|noel|tabaski|soirees?|ceremonies?)")

REGLES = [      # dans l'ordre de priorité du guide
    ("ouverture", r"\bouvr(?:e|es|ent|ir|ira|irons|ons)\b|\bouverture\b|\binaugur|\bouvert[es]? depuis|\b(?:a|ai|avons|ont) ouvert\b|"
                  r"\bs'installe\b|\bdeuxieme (?:boutique|salon|magasin)"),
    ("evenement", rf"\b(?:{MANIFESTATIONS})\b|\bvenez nombreu|\borganis(?:e|ons|ent)\b"),
    ("lancement", r"\blanc(?:e|ons|ent|er|ement)\b|\bdesormais\b|\bpour la premiere fois\b|\bjamais (?:fait|vu)\b|"
                  r"\bpremiere (?:sortie|fois)\b|\bj'ajoute\b|\btout nouveau\b|\ba partir de \w+,? (?:je|nous|on) |"
                  r"\b(?:notre|nos|ma|mes|mon|un|une|le|la|sa) nouve(?:au|aux|l|lle|lles) (?!lot|stock|arrivage)|"
                  r"^nouve(?:au|aux|lle|lles) (?!stock|lot|arrivage)"),
    ("offre_limitee", rf"\bseulement\b|\buniquement\b|\brien que\b|\boffre (?:limitee|valable)|\bquantite limitee|"
                      rf"\bjusqu(?:'|e |')?(?:a|au) {_FIN}|\b(?:dernier|derniers|dernieres) (?:jours?|heures?)|"
                      rf"\bne (?:dure|reste) que\b|\bil reste \w+ jours?|\bs'arrete\b|\bpendant \w+ (?:heures?|jours?)|"
                      rf"\bpremiers? (?:clients?|jours?|acheteurs?)"),
    ("promotion", r"%|\bpour ?cent\b|\breductions?\b|\bpromos?\b|\bpromotions?\b|\bremises?\b|\brabais\b|\bsoldes?\b|"
                  r"\bprix casses?\b|\bcasse les prix\b|\bau lieu de\b|\bmoins cher|\bbaiss|\bmoitie prix\b|"
                  r"\bpasse(?:nt)? (?:de|a) \S*\d|\bcoutai"),
    ("restock", r"\brecus?\b|\brecue?s\b|\brecevoir\b|\barrivages?\b|\brevenue?s?\b|\bde (?:retour|nouveau)\b|\ba nouveau\b|"
                r"\brupture\b|\breapprovisionn|\blivres? ce matin|\bnouveau (?:lot|stock)|\bstock\b|\brentrees? (?:a|au|en)\b|"
                r"\b(?:est|sont|vient d')\s*arriv(?:e|es|ee|ees|er)\b|\bencore (?:du|de la|des)\b"),
]
REGLES = [(nom, re.compile(motif)) for nom, motif in REGLES]
# « ouvert tous les jours » et « portes ouvertes » ne sont pas une ouverture.
_PAS_OUVERTURE = re.compile(r"portes ouvertes|inscriptions ouvertes|ouvert(?:e|s)? (?:tous|toute|de |du |7)|ouvre ses portes")


def _aplatir(texte):
    return re.sub(r"\s+", " ", sans_accent(texte).replace("’", "'")).strip()


def indices(texte):
    """Les types dont le guide reconnaît un signe dans le texte, par priorité."""
    t = _aplatir(texte)
    t = _PAS_OUVERTURE.sub(lambda m: {"portes ouvertes": "portes ouvertes", "ouvre ses portes": "ouvre"}.get(m.group(), " "), t)
    t = _PRETEXTE.sub(" ", t)
    return [nom for nom, motif in REGLES if motif.search(t)]


def par_regles(texte):
    """Le type d'annonce selon le guide, ou None si aucune règle ne s'applique."""
    trouves = indices(texte)
    return trouves[0] if trouves else None
