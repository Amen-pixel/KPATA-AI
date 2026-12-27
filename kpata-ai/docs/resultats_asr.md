# Résultats de la transcription vocale

Généré par `scripts/evaluer_asr.py`. WER et CER : plus c'est bas, mieux c'est.

Les voix de synthèse donnent un score **trop optimiste** : elles ne remplacent jamais les voix réelles.

| Modèle | Langue | Voix | Audios | WER | WER sans les tons | CER | Nombres exacts |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| openai/whisper-small | yoruba | réelle (FLEURS) | 100 | 117% | 113% | 82% | 19% |
| openai/whisper-small | hausa | réelle (FLEURS) | 100 | 91% | 91% | 38% | 15% |
| openai/whisper-large-v3 | yoruba | réelle (FLEURS) | 100 | 101% | 86% | 47% | 69% |
| openai/whisper-large-v3 | hausa | réelle (FLEURS) | 100 | 87% | 87% | 31% | 15% |
| facebook/mms-1b-all | yoruba | réelle (FLEURS) | 100 | 57% | 28% | 19% | 69% |
| facebook/mms-1b-all | hausa | réelle (FLEURS) | 100 | 26% | 26% | 7% | 10% |
