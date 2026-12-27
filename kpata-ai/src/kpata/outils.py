"""Les 8 outils de l'agent (cahier §10). Chacun a un contrat simple et se teste seul.

Les modèles lourds (voix, traduction) ne sont chargés qu'à la première
utilisation : le reste fonctionne sans carte graphique ni téléchargement.
"""
import re
from functools import lru_cache

from .affiche import FORMATS, PALETTES, TITRES, dessiner
from .completude import champs_manquants, pret_pour_generation
from .controle_qualite import valider_campagne
from .generation_texte import generer_texte_publicitaire
from .normalisation import normaliser_brief
from .schema import nouveau_brief
from .validation import valider_brief

MODELE_ASR = "facebook/mms-1b-all"        # choisi sur docs/resultats_asr.md (D-017)
LANGUES_ASR = {"yoruba": "yor", "hausa": "hau", "francais": "fra"}
MODELE_TRADUCTION = "facebook/nllb-200-distilled-600M"
CODES = {"yoruba": "yor_Latn", "hausa": "hau_Latn"}
CONFIANCE_MINI = .5
CHAMPS_CHIFFRES = ("phone", "price", "promotion", "start_date", "end_date")

QUESTIONS = {
    "intent": "Que voulez-vous annoncer ?",
    "product": "Quel produit ou service voulez-vous mettre en avant ?",
    "promotion ou price": "Quelle est la réduction, ou quel est le prix ?",
    "start_date ou end_date": "Quelles sont les dates de l'offre ?",
    "start_date": "Quelle est la date ?",
    "end_date": "Quelle est la date de fin ?",
    "location": "Où se trouve votre commerce ?",
    "phone": "Quel numéro les clients doivent-ils appeler ?",
    "event_name": "Comment s'appelle votre événement ?",
    "business_name ou business_type": "Quel est le nom ou le type de votre commerce ?",
    "price": "Quel est le prix ?",
    "promotion": "Quelle est la réduction ?",
}


@lru_cache(maxsize=1)
def _asr(langue):
    from transformers import AutoProcessor, Wav2Vec2ForCTC
    code = LANGUES_ASR[langue]
    return (AutoProcessor.from_pretrained(MODELE_ASR, target_lang=code),
            Wav2Vec2ForCTC.from_pretrained(MODELE_ASR, target_lang=code,
                                           ignore_mismatched_sizes=True).eval())


@lru_cache(maxsize=1)
def _traducteur():
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    return (AutoTokenizer.from_pretrained(MODELE_TRADUCTION),
            AutoModelForSeq2SeqLM.from_pretrained(MODELE_TRADUCTION).eval())


@lru_cache(maxsize=1)
def _comprehension():
    from .comprehension import Comprehension
    return Comprehension()


def transcribe_audio(chemin, langue):
    """Fichier audio -> texte dans la langue parlée. Attention : les nombres
    écrits par le modèle ne sont pas fiables (D-017)."""
    import librosa
    import torch
    audio, _ = librosa.load(str(chemin), sr=16000, mono=True)
    processeur, modele = _asr(langue)
    with torch.no_grad():
        sortie = modele(**processeur(audio, sampling_rate=16000, return_tensors="pt")).logits
    return processeur.decode(sortie.argmax(-1)[0]).strip()


def traduire_en_francais(texte, langue):
    if langue == "francais":
        return texte
    tok, modele = _traducteur()
    tok.src_lang = CODES[langue]
    sortie = modele.generate(**tok(texte, return_tensors="pt", truncation=True),
                             forced_bos_token_id=tok.convert_tokens_to_ids("fra_Latn"),
                             max_new_tokens=200, num_beams=4)
    return tok.batch_decode(sortie, skip_special_tokens=True)[0]


def extract_business_brief(texte, langue="francais", texte_fr=None, oral=False):
    """Texte -> (brief, {champ douteux: valeur entendue}). Un champ douteux est
    vidé : on préfère poser la question que garder une information peu sûre.

    `oral` : le texte vient d'une note vocale. Tous les nombres sont alors
    douteux, car le modèle vocal en change certains sans le signaler."""
    texte_fr = texte_fr or traduire_en_francais(texte, langue)
    champs, confiance = _comprehension().comprendre(texte_fr)
    brief = nouveau_brief(language=langue, **champs)
    douteux = {}
    if confiance < CONFIANCE_MINI:
        douteux["intent"] = None
    # Un nombre apparu ou changé pendant la traduction n'est pas fiable non plus.
    source = re.sub(r"(?<=\d)[\s.,](?=\d)", "", texte)
    for champ in CHAMPS_CHIFFRES:
        nombre = re.sub(r"\D", "", str(brief[champ] or ""))
        change = langue != "francais" and nombre not in re.findall(r"\d+", source)
        if nombre and (oral or change):
            douteux[champ] = brief[champ]
    for champ in douteux:
        brief[champ] = None
    return brief, douteux


def validate_brief(brief):
    """{'pret', 'manquants', 'invalides', 'brief' normalisé}."""
    propre = normaliser_brief(brief)
    invalides = valider_brief(propre)
    manquants = [" ou ".join(m) if isinstance(m, tuple) else m for m in champs_manquants(propre)]
    return {"brief": propre, "manquants": manquants, "invalides": invalides,
            "pret": not invalides and pret_pour_generation(propre)}


def ask_missing_information(bilan):
    """Une question par information manquante ou invalide, en français."""
    questions = {c: f"{QUESTIONS.get(c, c)} ({m})" for c, m in bilan["invalides"].items()}
    return questions | {c: QUESTIONS.get(c, c) for c in bilan["manquants"] if c not in questions}


def generate_french_copy(brief):
    return generer_texte_publicitaire(brief)


def generate_visual_concept(brief):
    """Choix visuels, décidés par l'intention. Aucune image n'est inventée."""
    fond, encre, bande, _, accent = PALETTES[brief["intent"]]
    return {"titre": TITRES[brief["intent"]], "fond": fond, "encre": encre,
            "bandeau": bande, "accent": accent}


def render_poster(brief, photo=None, formats=tuple(FORMATS)):
    return {f: dessiner(brief, f, photo) for f in formats}


def validate_final_campaign(brief, texte, affiches):
    return valider_campagne(brief, texte, affiches)
