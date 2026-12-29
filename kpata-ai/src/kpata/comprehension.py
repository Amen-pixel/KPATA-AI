"""Understanding Agent : d'un texte français à un brief (Phase 2 mise en service)."""
import re

from .corpus import MOT, charger, charger_variees, masquer
from .etiquetage import ExtracteurAppris
from .extraction import extraire_champs
from .intention import par_regles
from .lexique import dans_le_francais

CONFIANCE_REGLE = .9


class Comprehension:
    """Règles d'abord. Si elles ne trouvent pas le lieu ou le produit (texte sans
    majuscules, sorti d'un modèle vocal), le modèle appris prend le relais."""

    def __init__(self, annonces=None):
        import warnings
        from sklearn.feature_extraction.text import CountVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        from .corpus import comme_une_transcription
        annonces = annonces or charger() + charger_variees()
        textes, slots = [a["texte"] for a in annonces], [a["slots"] for a in annonces]
        # Les deux formes du même texte : écrite, et comme à la sortie de l'ASR.
        doubles = textes + [comme_une_transcription(t) for t in textes]
        # Régression logistique et non SVM : scores proches, et elle donne une
        # probabilité, nécessaire pour savoir quand poser la question.
        self.intention = make_pipeline(
            CountVectorizer(preprocessor=masquer, ngram_range=(1, 2), token_pattern=MOT),
            LogisticRegression(C=10, max_iter=2000, class_weight="balanced"))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", FutureWarning)
            self.intention.fit(doubles, [s["intent"] for s in slots] * 2)
            self.appris = ExtracteurAppris().fit(doubles, slots * 2)

    def comprendre(self, texte):
        """Renvoie (champs, confiance dans l'intention entre 0 et 1)."""
        champs = extraire_champs(texte)
        appris = self.appris.predire(texte)
        for champ in ("location", "product"):
            champs[champ] = champs[champ] or appris[champ]
        # Le type d'annonce : les règles du guide d'abord, le modèle si elles se taisent.
        champs["intent"], confiance = par_regles(texte), CONFIANCE_REGLE
        if champs["intent"] is None:
            probas = self.intention.predict_proba([texte])[0]
            champs["intent"], confiance = str(self.intention.classes_[probas.argmax()]), float(probas.max())
        # Un mot de produit connu vaut mieux qu'un bout de phrase deviné.
        connu = dans_le_francais(texte)
        lu = champs["product"]
        if connu and champs["intent"] != "evenement" and (
                not lu or not dans_le_francais(lu) or (connu.startswith(lu) and connu != lu)
                or (connu in lu and re.search(r"\d|\bjours?\b", lu))):
            champs["product"] = connu
        if champs["location"] and champs["business_name"] == champs["location"]:
            champs["business_name"] = None
        if champs["intent"] != "evenement":
            champs["event_name"] = None
        return champs, confiance
