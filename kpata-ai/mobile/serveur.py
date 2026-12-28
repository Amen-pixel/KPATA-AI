"""Serveur de l'application mobile Kpata AI.

    pip install -r requirements-mobile.txt
    uvicorn mobile.serveur:app --port 8000        # depuis kpata-ai/

Le téléphone enregistre et affiche ; tout le calcul se fait ici. Les campagnes restent
en mémoire deux heures au plus : ni note vocale ni numéro n'est écrit sur le disque.
"""
import io
import secrets
import sys
import tempfile
import threading
import time
import wave
from pathlib import Path

from fastapi import Body, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse, Response

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

from kpata.affiche import FORMATS, telephone_lisible  # noqa: E402
from kpata.generation_texte import _prix  # noqa: E402
from kpata.orchestrateur import Campagne  # noqa: E402
from kpata.schema import INTENTS, nouveau_brief  # noqa: E402

LANGUES = ("yoruba", "hausa", "francais")
VISIBLES = ("intent", "product", "event_name", "promotion", "price", "start_date", "end_date",
            "location", "phone", "business_name", "business_type")
DUREE_MAX, CAMPAGNES_MAX = 2 * 3600, 50
AUDIO_MAX, PHOTO_MAX, TEXTE_MAX = 12_000_000, 12_000_000, 1500
DUREE_AUDIO = 70                     # secondes

app = FastAPI(title="Kpata AI", docs_url=None, redoc_url=None, openapi_url=None)
campagnes = {}                       # identifiant -> (heure, Campagne)
travail = threading.Lock()           # les modèles lourds servent une demande à la fois


@app.middleware("http")
async def taille(requete: Request, suite):
    if int(requete.headers.get("content-length") or 0) > AUDIO_MAX + 100_000:
        return JSONResponse({"detail": "Fichier trop lourd."}, 413)
    reponse = await suite(requete)
    if requete.url.path.startswith("/api/"):
        reponse.headers["Cache-Control"] = "no-store"
    return reponse


def garder(campagne):
    limite = time.time() - DUREE_MAX
    for cle in [k for k, (h, _) in campagnes.items() if h < limite]:
        campagnes.pop(cle, None)
    while len(campagnes) >= CAMPAGNES_MAX:
        campagnes.pop(min(campagnes, key=lambda k: campagnes[k][0]), None)
    cle = secrets.token_urlsafe(18)
    campagnes[cle] = (time.time(), campagne)
    return cle


def trouver(cle):
    if cle not in campagnes or campagnes[cle][0] < time.time() - DUREE_MAX:
        raise HTTPException(404, "Cette annonce a expiré. Recommencez.")
    campagnes[cle] = (time.time(), campagnes[cle][1])
    return campagnes[cle][1]


def en_wav(son, chemin):
    """N'importe quelle note vocale (M4A d'Android, OGG de WhatsApp, WAV...) -> WAV
    mono 16 kHz, le format attendu par le modèle vocal. Coupée à DUREE_AUDIO."""
    try:
        import av
    except ImportError as e:
        raise HTTPException(503, "Ce serveur ne sait pas lire les notes vocales (av).") from e
    try:
        with av.open(io.BytesIO(son)) as entree, wave.open(str(chemin), "wb") as sortie:
            sortie.setnchannels(1)
            sortie.setsampwidth(2)
            sortie.setframerate(16000)
            convertir, duree = av.AudioResampler("s16", "mono", 16000), 0
            for trame in entree.decode(audio=0):
                for t in convertir.resample(trame):
                    sortie.writeframes(t.to_ndarray().tobytes())
                    duree += t.samples / 16000
                if duree > DUREE_AUDIO:
                    break
            if not duree:
                raise ValueError("vide")
    except (av.FFmpegError, ValueError, IndexError) as e:
        raise HTTPException(422, "Cet enregistrement est illisible.") from e


def lisible(brief):
    v = {c: brief.get(c) for c in VISIBLES}
    v["price"] = _prix(brief) if v["price"] else None
    v["phone"] = telephone_lisible(v["phone"]) if v["phone"] else None
    return {c: str(x) if x not in (None, "") else None for c, x in v.items()}


def etat(cle, c):
    """Tout ce que le téléphone doit savoir pour choisir son écran."""
    return {
        "id": cle, "etat": c.etat, "langue": c.langue, "brief": lisible(c.brief), "lecture": c.lecture,
        "questions": [{"champs": q.split(" ou "), "question": texte.split(" (Kpata a entendu")[0],
                       "entendu": next((str(c.douteux[x]) for x in q.split(" ou ") if c.douteux.get(x)), None),
                       "facultatif": all(x in c.douteux and x != "intent" for x in q.split(" ou "))}
                      for q, texte in c.questions.items()],
        "texte": c.texte, "formats": list(c.affiches),
        "problemes": sorted({p.message for p in c.problemes}) if c.etat == "BLOQUEE" else [],
    }


def nettoyer(champs):
    propres = {k: ((v or "").strip()[:200] or None) for k, v in champs.items()}
    if set(propres) - set(VISIBLES) or propres.get("intent", INTENTS[0]) not in INTENTS:
        raise HTTPException(422, "Information inconnue.")
    return propres


def executer(action):
    """Une seule demande à la fois, et des erreurs que le commerçant comprend."""
    with travail:
        try:
            return action()
        except ImportError as e:
            raise HTTPException(503, f"Ce serveur n'a pas les modèles de voix et de traduction ({e.name}).") from e
        except OSError as e:
            raise HTTPException(503, "Le modèle n'a pas pu être chargé. Réessayez dans un instant.") from e


@app.get("/api/etat")
def sante():
    return {"ok": True, "langues": LANGUES, "intentions": INTENTS}


@app.post("/api/campagnes")
def creer(langue: str = Form(), texte: str = Form(""), audio: UploadFile | None = File(None)):
    if langue not in LANGUES:
        raise HTTPException(422, "Langue inconnue.")
    if audio is None and not texte.strip():
        raise HTTPException(422, "Parlez ou écrivez votre annonce.")
    c = Campagne(langue)
    if audio is not None:
        son = audio.file.read(AUDIO_MAX + 1)
        if len(son) > AUDIO_MAX:
            raise HTTPException(413, "La note vocale est trop longue.")
        with tempfile.TemporaryDirectory() as d:
            chemin = Path(d) / "note.wav"
            en_wav(son, chemin)
            executer(lambda: c.recevoir_audio(chemin))
        if not (c.lecture.get("source") or "").strip():
            raise HTTPException(422, "Je n'ai rien entendu. Réessayez dans un endroit plus calme.")
    else:
        executer(lambda: c.recevoir_texte(texte.strip()[:TEXTE_MAX]))
    return etat(garder(c), c)


@app.post("/api/reprendre")
def reprendre(langue: str = Body(), brief: dict[str, str | None] = Body()):
    """Rouvre une annonce gardée sur le téléphone. Tout est contrôlé comme au premier jour."""
    propres = nettoyer(brief)
    if langue not in LANGUES:
        raise HTTPException(422, "Langue inconnue.")
    c = Campagne(langue)
    c.brief = nouveau_brief(language=langue)
    executer(lambda: c.repondre(**propres))
    return etat(garder(c), c)


@app.get("/api/campagnes/{cle}")
def lire(cle: str):
    return etat(cle, trouver(cle))


@app.post("/api/campagnes/{cle}/reponses")
def repondre(cle: str, champs: dict[str, str | None] = Body()):
    c = trouver(cle)
    propres = nettoyer(champs)
    executer(lambda: c.repondre(**propres))
    return etat(cle, c)


@app.post("/api/campagnes/{cle}/confirmer")
def confirmer(cle: str, photo: UploadFile | None = File(None)):
    from PIL import Image, ImageOps
    c, image = trouver(cle), None
    if c.etat not in ("A_CONFIRMER", "LIVREE"):
        raise HTTPException(409, "Il manque encore une information.")
    if photo is not None:
        try:
            image = Image.open(io.BytesIO(photo.file.read(PHOTO_MAX)))
            image.draft("RGB", (2400, 2400))
            image = ImageOps.exif_transpose(image).convert("RGB")
        except Exception as e:
            raise HTTPException(422, "Cette photo est illisible.") from e
    executer(lambda: c.confirmer(image))
    return etat(cle, c)


@app.get("/api/campagnes/{cle}/affiches/{format}.png")
def affiche(cle: str, format: str):
    c = trouver(cle)
    if format not in FORMATS or format not in c.affiches:
        raise HTTPException(404, "Affiche introuvable.")
    tampon = io.BytesIO()
    c.affiches[format].image.save(tampon, "PNG")
    return Response(tampon.getvalue(), media_type="image/png")
