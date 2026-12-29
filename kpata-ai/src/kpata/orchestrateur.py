"""Campaign Orchestrator : décide de l'étape suivante et garde l'état du brief.

    A_COMPLETER -> A_CONFIRMER -> LIVREE
                                \\-> BLOQUEE (le contrôle qualité refuse 3 fois)

Rien n'est généré tant que le commerçant n'a pas confirmé le brief : c'est la
dernière protection contre une erreur de transcription.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

from . import outils
from .schema import CHAMPS

ESSAIS_MAX = 3


class Campagne:
    def __init__(self, langue="francais", boite=outils):
        self.langue, self.outils = langue, boite
        self.etat, self.brief, self.questions = "A_COMPLETER", {}, {}
        self.texte, self.affiches, self.photo, self.problemes = None, {}, None, []
        self.versions, self.journal = [], []
        self.douteux = {}      # champ -> valeur entendue, à faire taper par le commerçant
        self.lecture = {}      # ce que Kpata a compris en français, et ses alertes

    def _noter(self, outil, resultat):
        self.journal.append({"heure": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                             "outil": outil, "resultat": resultat})

    # --- comprendre -------------------------------------------------------- #
    def recevoir_audio(self, chemin):
        texte = self.outils.transcribe_audio(chemin, self.langue)
        self._noter("transcribe_audio", texte)
        return self.recevoir_texte(texte, oral=True)

    def recevoir_texte(self, texte, oral=False):
        self.brief, douteux, self.lecture = self.outils.extract_business_brief(texte, self.langue, oral=oral)
        self.douteux = dict(douteux)
        self._noter("extract_business_brief", {"texte": texte, "brief": self.brief, "oral": oral,
                                                "douteux": self.douteux, **self.lecture})
        return self._verifier()

    def repondre(self, **reponses):
        """Réponses aux questions, ou corrections du commerçant."""
        inconnus = set(reponses) - set(CHAMPS)
        if inconnus:
            raise ValueError(f"champ inconnu : {', '.join(sorted(inconnus))}")
        self.brief = {**self.brief, **reponses}
        # Une réponse vide (None) veut dire : il n'y en a pas.
        self.douteux = {c: v for c, v in self.douteux.items() if c not in reponses}
        # Un nouveau prix change peut-être de devise : on la recalcule. Une nouvelle
        # réduction seule ne touche pas à la devise d'un prix déjà connu.
        montant = "price" in reponses or ("promotion" in reponses and not self.brief.get("price"))
        if montant and "currency" not in reponses:
            self.brief["currency"] = None
        self._noter("reponse_commercant", reponses)
        return self._verifier()

    def _verifier(self):
        bilan = self.outils.validate_brief(self.brief)
        self.brief, self.texte, self.affiches = bilan["brief"], None, {}
        self.questions = self.outils.ask_missing_information(bilan)
        # Un champ douteux est toujours redemandé, même s'il est facultatif : sinon
        # le prix dit par le commerçant disparaîtrait sans bruit.
        self.questions = {c: q for c, q in self.questions.items()
                          if not set(c.split(" ou ")) & set(self.douteux)}
        for champ, entendu in self.douteux.items():
            question = outils.QUESTIONS[champ]
            self.questions[champ] = (f"{question} (Kpata a entendu : {entendu})" if entendu else question)
        pret = bilan["pret"] and not self.douteux
        self.etat = "A_CONFIRMER" if pret else "A_COMPLETER"
        self._noter("validate_brief", {"pret": pret, "questions": self.questions})
        return self.etat

    # --- produire ---------------------------------------------------------- #
    def confirmer(self, photo=None):
        if self.etat not in ("A_CONFIRMER", "LIVREE"):
            raise RuntimeError(f"brief pas encore prêt : {', '.join(self.questions)}")
        self.photo = photo
        a_refaire = {"copy", "layout", "visual"}
        for essai in range(1, ESSAIS_MAX + 1):
            if "copy" in a_refaire:
                self.texte = self.outils.generate_french_copy(self.brief)
            if "visual" in a_refaire:
                self._noter("generate_visual_concept", self.outils.generate_visual_concept(self.brief))
            if a_refaire & {"layout", "visual"}:
                self.affiches = self.outils.render_poster(self.brief, self.photo)
            self.problemes = self.outils.validate_final_campaign(self.brief, self.texte, self.affiches)
            self._noter("validate_final_campaign",
                        {"essai": essai, "problemes": [p.message for p in self.problemes]})
            if not self.problemes:
                self.etat = "LIVREE"
                self.versions.append({"brief": dict(self.brief), "texte": self.texte})
                return self.etat
            a_refaire = {p.agent for p in self.problemes}
        # On ne livre jamais une campagne refusée.
        self.etat, self.texte, self.affiches = "BLOQUEE", None, {}
        return self.etat

    # --- garder ------------------------------------------------------------ #
    def enregistrer(self, dossier):
        dossier = Path(dossier)
        dossier.mkdir(parents=True, exist_ok=True)
        (dossier / "campagne.json").write_text(json.dumps(
            {"etat": self.etat, "langue": self.langue, "brief": self.brief,
             "versions": self.versions, "journal": self.journal}, ensure_ascii=False, indent=2),
            encoding="utf-8")
        for nom, affiche in self.affiches.items():
            affiche.image.save(dossier / f"affiche_{nom}.png")
        if self.texte:
            (dossier / "texte.txt").write_text(self.texte, encoding="utf-8")
        return dossier
