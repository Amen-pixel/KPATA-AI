"""Compare des modèles de transcription en Yorùbá et en Hausa (tâche d'Eudes).

Demande une carte graphique : à lancer depuis notebooks/kpata_colab.ipynb.
Voix réelles : FLEURS (test). Voix de synthèse : manifeste de synthese_vocale.py.
Les deux ne sont JAMAIS mélangées dans un même score (D-010).
"""
import argparse
import csv
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

from kpata.mesures import chiffres_conserves, taux_erreur  # noqa: E402

FLEURS = {"yoruba": "yo_ng", "hausa": "ha_ng"}
MMS = {"yoruba": "yor", "hausa": "hau"}
MODELES = ["openai/whisper-small", "openai/whisper-large-v3", "facebook/mms-1b-all"]


def lire_fleurs(langue, limite):
    from datasets import load_dataset
    # En flux : on ne télécharge que ce qu'on lit.
    flux = load_dataset("google/fleurs", FLEURS[langue], split="test", streaming=True,
                        trust_remote_code=True)
    return [(e["audio"]["array"], e["transcription"]) for e in flux.take(limite)]


def lire_synthese(langue, limite):
    import soundfile as sf
    manifeste = RACINE / "data" / "audio" / "synthese" / "manifeste_synthese.csv"
    if not manifeste.exists():
        return []
    with open(manifeste, encoding="utf-8") as f:
        lignes = [x for x in csv.DictReader(f) if x["language"] == langue][:limite]
    return [(sf.read(RACINE / "data" / "audio" / x["audio_path"])[0], x["transcript"])
            for x in lignes]


def charger_modele(nom, langue):
    """Renvoie une fonction audio (16 kHz) -> texte."""
    import torch
    appareil = "cuda" if torch.cuda.is_available() else "cpu"
    if "mms" in nom:
        from transformers import AutoProcessor, Wav2Vec2ForCTC
        proc = AutoProcessor.from_pretrained(nom, target_lang=MMS[langue])
        modele = Wav2Vec2ForCTC.from_pretrained(nom, target_lang=MMS[langue],
                                                ignore_mismatched_sizes=True).to(appareil).eval()

        def transcrire(audio):
            entree = proc(audio, sampling_rate=16000, return_tensors="pt").to(appareil)
            with torch.no_grad():
                ids = modele(**entree).logits.argmax(-1)[0]
            return proc.decode(ids)
        return transcrire

    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    proc = WhisperProcessor.from_pretrained(nom)
    precision = torch.float16 if appareil == "cuda" else torch.float32
    modele = WhisperForConditionalGeneration.from_pretrained(nom, torch_dtype=precision)
    modele = modele.to(appareil).eval()

    def transcrire(audio):
        x = proc(audio, sampling_rate=16000, return_tensors="pt").input_features
        with torch.no_grad():
            ids = modele.generate(x.to(appareil, precision), language=langue, task="transcribe",
                                  max_new_tokens=200)
        return proc.batch_decode(ids, skip_special_tokens=True)[0]
    return transcrire


def main():
    parseur = argparse.ArgumentParser(description=__doc__)
    parseur.add_argument("--limite", type=int, default=100, help="audios par langue et par origine")
    parseur.add_argument("--modeles", nargs="+", default=MODELES)
    args = parseur.parse_args()
    import gc

    import torch
    corpus = {(langue, origine): lire(langue, args.limite)
              for langue in FLEURS
              for origine, lire in (("réelle (FLEURS)", lire_fleurs), ("synthèse", lire_synthese))}
    resultats, details = [], []
    for nom in args.modeles:
        for langue in FLEURS:
            transcrire = charger_modele(nom, langue)
            for (l, origine), exemples in corpus.items():
                if l != langue or not exemples:
                    continue
                refs = [t for _, t in exemples]
                hyps = [transcrire(a) for a, _ in exemples]
                ligne = [nom, langue, origine, len(refs), taux_erreur(refs, hyps),
                         taux_erreur(refs, hyps, garder_tons=False),
                         taux_erreur(refs, hyps, unite="caractere"),
                         chiffres_conserves(refs, hyps, langue)]
                resultats.append(ligne)
                details += [[nom, langue, origine, r, h] for r, h in zip(refs, hyps)]
                print(ligne)
            del transcrire
            gc.collect()
            torch.cuda.empty_cache()

    def fmt(v):
        return "—" if v is None else f"{v:.0%}"
    r = ["# Résultats de la transcription vocale", "",
         "Généré par `scripts/evaluer_asr.py`. WER et CER : plus c'est bas, mieux c'est.", "",
         "Les voix de synthèse donnent un score **trop optimiste** : elles ne remplacent jamais "
         "les voix réelles.", "",
         "| Modèle | Langue | Voix | Audios | WER | WER sans les tons | CER | Nombres exacts |",
         "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    r += [f"| {m} | {l} | {o} | {n} | {fmt(a)} | {fmt(b)} | {fmt(c)} | {fmt(d)} |"
          for m, l, o, n, a, b, c, d in resultats]
    (RACINE / "docs" / "resultats_asr.md").write_text("\n".join(r) + "\n", encoding="utf-8")
    with open(RACINE / "data" / "tableau_reference" / "transcriptions_asr.csv", "w",
              encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([["modele", "langue", "voix", "reference", "transcription"], *details])
    print("rapport -> docs/resultats_asr.md")


if __name__ == "__main__":
    main()
