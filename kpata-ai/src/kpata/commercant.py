"""Un commerçant simulé, pour tester la chaîne sans personne devant l'écran.

Il connaît la vraie annonce. Il répond aux questions, corrige ce qui est faux à
l'écran de vérification, puis confirme. On compte ce qu'il a dû faire : c'est la
mesure « campagne sans correction humaine » du cahier (§9).
"""
from .mesures import valeurs_comparables

CHAMPS_VISIBLES = ("intent", "product", "event_name", "promotion", "price",
                   "start_date", "end_date", "location", "phone")


def ecarts(brief, vrai):
    """Champs dont la valeur affichée n'est pas la vraie."""
    a, b = valeurs_comparables(brief), valeurs_comparables(vrai)
    return [c for c in CHAMPS_VISIBLES if a.get(c) != b.get(c)]


def terminer(campagne, vrai, tours=5):
    """Mène une campagne jusqu'à la livraison. Renvoie ce qu'il a fallu faire :
    {'compris', 'tapes', 'corriges', 'etat', 'faux'}."""
    compris = [c for c in CHAMPS_VISIBLES if vrai.get(c) and c not in ecarts(campagne.brief, vrai)]
    tapes, corriges = set(), []
    for _ in range(tours):
        if campagne.etat == "A_COMPLETER":
            reponses = {c: vrai.get(c) for q in campagne.questions for c in q.split(" ou ")}
            # Il ne peut pas inventer ce que l'annonce ne dit pas.
            utiles = {c: v for c, v in reponses.items() if v or c in campagne.douteux}
            if not utiles and "intent" in ecarts(campagne.brief, vrai):
                # Question sans rapport : Kpata s'est trompé de type d'annonce.
                corriges.append("intent")
                campagne.repondre(intent=vrai["intent"])
                continue
            if not utiles:
                break
            tapes |= {c for c, v in utiles.items() if v}
            campagne.repondre(**utiles)
        elif campagne.etat == "A_CONFIRMER":
            # Corriger l'intention peut faire naître une nouvelle question : on reboucle.
            faux = ecarts(campagne.brief, vrai)
            if faux:
                corriges += [c for c in faux if c not in corriges]
                campagne.repondre(**{c: vrai.get(c) for c in faux})
            if campagne.etat == "A_CONFIRMER":
                campagne.confirmer()
        else:
            break
    return {"compris": compris, "tapes": sorted(tapes), "corriges": corriges, "etat": campagne.etat,
            "faux": ecarts(campagne.brief, vrai) if campagne.etat == "LIVREE" else []}
