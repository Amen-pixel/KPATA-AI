"""Understanding Agent : d'un texte français à un brief (Phase 2 mise en service)."""
from .corpus import MOT, charger, masquer
from .etiquetage import ExtracteurAppris
from .extraction import extraire_champs


class Comprehension:
    """Règles d'abord. Si elles ne trouvent pas le lieu ou le produit (texte sans
    majuscules, sorti d'un modèle vocal), le modèle appris prend le relais."""

    def __init__(self, annonces=None):
        import warnings
        from sklearn.feature_extraction.text import CountVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        from .corpus import comme_une_transcription
        annonces = annonces or charger()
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
        probas = self.intention.predict_proba([texte])[0]
        champs["intent"] = str(self.intention.classes_[probas.argmax()])
        if champs["intent"] != "evenement":
            champs["event_name"] = None
        return champs, float(probas.max())
