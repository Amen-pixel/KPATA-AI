"""Les 8 outils de l'agent (cahier §10). Chacun a un contrat simple et se teste seul.

Les modèles lourds (voix, traduction) ne sont chargés qu'à la première
utilisation : le reste fonctionne sans carte graphique ni téléchargement.
"""
import re
from functools import lru_cache

from .affiche import FORMATS, PALETTES, TITRES, dessiner
from .completude import champs_manquants, pret_pour_generation
from .controle_qualite import valider_campagne
from .fidelite import alertes, en_boucle, monnaie_changee
from .lexique import proposer
from .generation_texte import generer_texte_publicitaire
from .normalisation import normaliser_brief
from .nombres import en_chiffres, montants
from .schema import nouveau_brief
from .validation import valider_brief

MODELE_ASR = "facebook/mms-1b-all"        # choisi sur docs/resultats_asr.md (D-017)
LANGUES_ASR = {"yoruba": "yor", "hausa": "hau", "francais": "fra"}
MODELE_TRADUCTION = "facebook/nllb-200-distilled-600M"
CODES = {"yoruba": "yor_Latn", "hausa": "hau_Latn"}
CONFIANCE_MINI = .5
CHAMPS_CHIFFRES = ("phone", "price", "promotion", "start_date", "end_date")

CHAMPS_RELUS = ("product", "event_name", "business_name", "business_type", "location",
                *CHAMPS_CHIFFRES)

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
    "business_name": "Quel est le nom de votre commerce ?",
    "business_type": "Quel est le type de votre commerce ?",
    "price": "Quel est le prix ?",
    "promotion": "Quelle est la réduction ?",
}


def _appareil():
    import torch
    return "cuda" if torch.cuda.is_available() else "cpu"


@lru_cache(maxsize=1)
def _asr(langue):
    from transformers import AutoProcessor, Wav2Vec2ForCTC
    code = LANGUES_ASR[langue]
    return (AutoProcessor.from_pretrained(MODELE_ASR, target_lang=code),
            Wav2Vec2ForCTC.from_pretrained(MODELE_ASR, target_lang=code,
                                           ignore_mismatched_sizes=True).eval().to(_appareil()))


@lru_cache(maxsize=1)
def _traducteur():
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    return (AutoTokenizer.from_pretrained(MODELE_TRADUCTION),
            AutoModelForSeq2SeqLM.from_pretrained(MODELE_TRADUCTION).eval().to(_appareil()))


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
        sortie = modele(**processeur(audio, sampling_rate=16000, return_tensors="pt").to(modele.device)).logits
    return processeur.decode(sortie.argmax(-1)[0]).strip()


def traduire_en_francais(texte, langue, sans_repetition=False):
    """Les nombres écrits en mots passent en chiffres avant la traduction (D-018).

    `sans_repetition` sert à refaire une traduction partie en boucle. Ce n'est pas
    le réglage normal : il abîmerait un numéro comme 01 00 00 00 00."""
    if langue == "francais":
        return texte
    texte = en_chiffres(texte, langue)
    tok, modele = _traducteur()
    tok.src_lang = CODES[langue]
    options = {"no_repeat_ngram_size": 3} if sans_repetition else {}
    sortie = modele.generate(**tok(texte, return_tensors="pt", truncation=True).to(modele.device), **options,
                             forced_bos_token_id=tok.convert_tokens_to_ids("fra_Latn"),
                             max_new_tokens=200, num_beams=4)
    return tok.batch_decode(sortie, skip_special_tokens=True)[0]


def extract_business_brief(texte, langue="francais", texte_fr=None, oral=False):
    """Texte -> (brief, {champ douteux: valeur entendue}, lecture). Un champ douteux
    est vidé : on préfère poser la question que garder une information peu sûre.
    `lecture` = {"source": texte reçu, "francais": texte compris, "alertes": phrases à montrer}.

    `oral` : le texte vient d'une note vocale. Tous les nombres sont alors
    douteux, car le modèle vocal en change certains sans le signaler."""
    if texte_fr is None:
        texte_fr = traduire_en_francais(texte, langue)
    lecture = {"source": texte, "alertes": alertes(texte, texte_fr, langue)}
    monnaie_fausse = monnaie_changee(texte, texte_fr, langue)
    suspecte = langue != "francais" and (not texte_fr.strip() or en_boucle(texte_fr))
    if suspecte and texte_fr.strip():
        # On retraduit pour proposer quelque chose de lisible, mais l'alerte reste.
        texte_fr = traduire_en_francais(texte, langue, sans_repetition=True)
    lecture["francais"] = texte_fr
    champs, confiance = _comprehension().comprendre(texte_fr)
    douteux = {}
    # La traduction perd souvent le produit : on le cherche aussi dans la langue (D-021).
    if langue != "francais" and champs["intent"] not in ("ouverture", "evenement"):
        produit, statut = proposer(texte, langue, champs["product"], oral)
        if statut == "lexique":
            champs["product"] = produit
            lecture["alertes"].append(f"Produit lu directement dans votre langue : {produit}. Vérifiez-le.")
        elif statut == "desaccord":
            douteux["product"] = produit
    brief = nouveau_brief(language=langue, **champs)
    if confiance < CONFIANCE_MINI:
        douteux["intent"] = None
    # Un nombre apparu ou changé pendant la traduction n'est pas fiable non plus.
    source = re.sub(r"(?<=\d)[\s.,](?=\d)", "", texte)
    for champ in CHAMPS_CHIFFRES:
        nombre = re.sub(r"\D", "", str(brief[champ] or ""))
        change = langue != "francais" and nombre not in re.findall(r"\d+", source)
        if nombre and (oral or change):
            douteux[champ] = brief[champ]
    # Le prix dit par le commerçant a disparu ou changé en français : on le
    # redemande, même s'il est facultatif, en montrant ce qu'il a vraiment dit.
    if langue != "francais":
        gardes = {re.sub(r"\D", "", str(brief[c] or "")) for c in ("price", "promotion")}
        perdus = [m for m in montants(texte, langue) if str(m) not in gardes]
        if perdus:
            douteux["price"] = " ou ".join(map(str, dict.fromkeys(perdus)))
        elif monnaie_fausse and brief["price"]:
            douteux["price"] = brief["price"]
    # Traduction vide ou en boucle : plus rien n'est sûr, tout est redemandé.
    if suspecte:
        douteux["intent"] = None
        douteux = {c: brief[c] for c in CHAMPS_RELUS if brief[c]} | douteux
    for champ in douteux:
        brief[champ] = None
    return brief, douteux, lecture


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
