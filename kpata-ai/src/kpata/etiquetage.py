"""Extraction du produit et du lieu par un modèle appris (Phase 2).

Chaque mot reçoit une étiquette (B-produit, I-produit, B-lieu, I-lieu, O) avec
une régression logistique sur des indices simples : le mot, ses voisins, sa forme.
Sert de comparaison avec les règles de `extraction.py`.
"""
import re

from .normalisation import sans_accent

CHAMPS = ("product", "location")
ALIAS = {"abomey-calavi": ["calavi"]}


def mots(texte):
    return re.findall(r"[\w₦+%’'-]+|[.,;:]", texte)


def _indices(jetons, i):
    def mot(k):
        return sans_accent(jetons[k]) if 0 <= k < len(jetons) else "<bord>"
    m = jetons[i]
    return {"mot": "<num>" if m[0].isdigit() else mot(i), "fin": mot(i)[-3:],
            "maj": m[0].isupper(), "debut": i == 0, "chiffre": any(c.isdigit() for c in m),
            "p1": mot(i - 1), "p2": mot(i - 2), "s1": mot(i + 1), "s2": mot(i + 2),
            "p1p2": mot(i - 2) + " " + mot(i - 1)}


def etiqueter(texte, slots):
    """Étiquettes de référence, en retrouvant la valeur annotée dans le texte.
    Une valeur reformulée par l'annotateur (absente du texte) reste sans étiquette."""
    jetons = mots(texte)
    bas = [sans_accent(j) for j in jetons]
    etiquettes = ["O"] * len(jetons)
    for champ in CHAMPS:
        valeur = slots.get(champ)
        if not valeur:
            continue
        for forme in [valeur, *ALIAS.get(sans_accent(valeur), [])]:
            cible = [sans_accent(j) for j in mots(forme)]
            # Sans ponctuation dans le texte, « Cadjèhoun, Cotonou » perd sa virgule.
            for essai in (cible, [c for c in cible if c != ","]):
                debut = next((k for k in range(len(bas) - len(essai) + 1)
                              if bas[k:k + len(essai)] == essai), None)
                if debut is not None:
                    break
            if debut is not None:
                for k in range(len(essai)):
                    etiquettes[debut + k] = ("B-" if k == 0 else "I-") + champ
                break
    return jetons, etiquettes


class ExtracteurAppris:
    def fit(self, textes, slots):
        from sklearn.feature_extraction import DictVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        x, y = [], []
        for texte, s in zip(textes, slots, strict=True):
            jetons, etiquettes = etiqueter(texte, s)
            x += [_indices(jetons, i) for i in range(len(jetons))]
            y += etiquettes
        self.modele = make_pipeline(DictVectorizer(), LogisticRegression(C=5, max_iter=2000))
        self.modele.fit(x, y)
        return self

    def predire(self, texte):
        jetons = mots(texte)
        if not jetons:
            return dict.fromkeys(CHAMPS)
        etiquettes = self.modele.predict([_indices(jetons, i) for i in range(len(jetons))])
        resultat = {}
        for champ in CHAMPS:
            debut = next((i for i, e in enumerate(etiquettes) if e == "B-" + champ), None)
            if debut is None:
                resultat[champ] = None
                continue
            fin = debut + 1
            while fin < len(jetons) and etiquettes[fin] == "I-" + champ:
                fin += 1
            valeur = " ".join(jetons[debut:fin]).replace(" ,", ",")
            if champ == "location" and sans_accent(valeur) == "calavi":
                valeur = "Abomey-Calavi"
            resultat[champ] = valeur
        return resultat
