"""Le serveur de l'application mobile."""
import io
import sys
import wave
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
pytest.importorskip("sklearn")
from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mobile.serveur as serveur  # noqa: E402

ANNONCE = "Moins 20% sur les sandales en cuir à Cotonou, vendredi et samedi. 0197000000"


@pytest.fixture
def client():
    serveur.campagnes.clear()
    return TestClient(serveur.app)


def creer(client, texte=ANNONCE, langue="francais"):
    r = client.post("/api/campagnes", data={"langue": langue, "texte": texte})
    assert r.status_code == 200, r.text
    return r.json()


def note_vocale(format="mp4", codec="aac", secondes=1.0, rythme=44100):
    """Une note comme celle d'un téléphone : M4A, 44,1 kHz."""
    av = pytest.importorskip("av")
    import numpy as np
    tampon = io.BytesIO()
    with av.open(tampon, "w", format=format) as sortie:
        piste = sortie.add_stream(codec, rate=rythme, layout="mono")
        son = (np.sin(np.arange(int(rythme * secondes)) * .05) * .3).astype("float32")
        for i in range(0, len(son), 1024):
            t = av.AudioFrame.from_ndarray(son[None, i:i + 1024], format="fltp", layout="mono")
            t.rate, t.pts = rythme, i
            sortie.mux(piste.encode(t))
        sortie.mux(piste.encode(None))
    return tampon.getvalue()


@pytest.mark.parametrize("format, codec, rythme", [("mp4", "aac", 44100), ("ogg", "libopus", 48000)])
def test_les_notes_vocales_deviennent_du_wav(tmp_path, format, codec, rythme):
    son = note_vocale(format, codec, 2.0, rythme)
    serveur.en_wav(son, tmp_path / "n.wav")
    with wave.open(str(tmp_path / "n.wav")) as w:
        assert (w.getframerate(), w.getnchannels()) == (16000, 1) and 1.8 < w.getnframes() / 16000 < 2.2


def test_une_note_trop_longue_est_coupee(tmp_path, monkeypatch):
    monkeypatch.setattr(serveur, "DUREE_AUDIO", 1)
    serveur.en_wav(note_vocale(secondes=4), tmp_path / "n.wav")
    with wave.open(str(tmp_path / "n.wav")) as w:
        assert w.getnframes() / 16000 < 1.2


def test_du_texte_aux_trois_affiches(client):
    c = creer(client)
    base = f"/api/campagnes/{c['id']}"
    if c["etat"] == "A_COMPLETER":
        c = client.post(base + "/reponses", json={"intent": "promotion"}).json()
    assert c["etat"] == "A_CONFIRMER" and c["brief"]["phone"] == "+229 01 97 00 00 00"
    c = client.post(base + "/confirmer").json()
    assert c["etat"] == "LIVREE" and set(c["formats"]) == {"carre", "portrait", "statut"} and c["texte"]
    image = client.get(base + "/affiches/statut.png")
    assert Image.open(io.BytesIO(image.content)).size == (1080, 1920)
    assert image.headers["cache-control"] == "no-store"


def test_une_question_puis_la_reponse(client):
    c = creer(client, "Moins 20% sur les sandales en cuir à Cotonou")
    assert ["phone"] in [q["champs"] for q in c["questions"]]
    c = client.post(f"/api/campagnes/{c['id']}/reponses",
                    json={"phone": "01 97 00 00 00", "intent": "promotion", "start_date": "vendredi"}).json()
    assert c["etat"] == "A_CONFIRMER"


def test_un_nombre_douteux_montre_ce_qui_a_ete_entendu(client, monkeypatch):
    monkeypatch.setattr(serveur.Campagne, "recevoir_audio",
                        lambda self, chemin: self.recevoir_texte("Sandales à Cotonou, 5000 F. 0197000000", oral=True))
    r = client.post("/api/campagnes", data={"langue": "francais"}, files={"audio": ("note.m4a", note_vocale())})
    prix = next(q for q in r.json()["questions"] if q["champs"] == ["price"])
    assert "5000" in prix["entendu"].replace(" ", "") and prix["facultatif"]
    assert "Kpata a entendu" not in prix["question"]


def test_les_mauvaises_demandes_sont_refusees_clairement(client):
    assert client.post("/api/campagnes", data={"langue": "klingon", "texte": "x"}).status_code == 422
    assert client.post("/api/campagnes", data={"langue": "hausa"}).status_code == 422
    assert client.post("/api/campagnes", data={"langue": "hausa"}, files={"audio": ("a", b"pas du son")}).status_code in (422, 503)
    assert client.get("/api/campagnes/inconnue").status_code == 404
    c = creer(client, "Bonjour")
    base = f"/api/campagnes/{c['id']}"
    assert client.post(base + "/reponses", json={"currency": "USD"}).status_code == 422
    assert client.post(base + "/reponses", json={"intent": "autre"}).status_code == 422
    assert client.post(base + "/confirmer").status_code == 409
    assert client.get(base + "/affiches/carre.png").status_code == 404


def test_le_nombre_de_campagnes_en_memoire_est_limite(client, monkeypatch):
    monkeypatch.setattr(serveur, "CAMPAGNES_MAX", 3)
    premiere = creer(client)["id"]
    for _ in range(4):
        creer(client)
    assert len(serveur.campagnes) <= 3 and premiere not in serveur.campagnes


def test_l_application_connait_tous_les_champs_et_toutes_les_annonces():
    """Un champ ou une intention ajouté au serveur doit avoir un nom à l'écran."""
    theme = (Path(serveur.__file__).parent / "application" / "src" / "theme.ts").read_text(encoding="utf-8")
    for nom in (*serveur.VISIBLES, *serveur.INTENTS, *serveur.FORMATS):
        assert f"  {nom}:" in theme or f" {nom}:" in theme, nom


def test_reprendre_une_annonce_gardee_sur_le_telephone():
    from mobile.serveur import app as application
    from fastapi.testclient import TestClient as Client
    t = Client(application)
    c = t.post("/api/campagnes", data={"langue": "francais", "texte": "Moins 20 % sur les sandales à Cotonou samedi. 01 97 00 00 00"}).json()
    r = t.post("/api/reprendre", json={"langue": "francais", "brief": c["brief"]}).json()
    assert r["id"] != c["id"] and r["brief"] == c["brief"] and r["etat"] == "A_CONFIRMER"
    # Le serveur contrôle tout à nouveau : une information manquante est redemandée.
    r = t.post("/api/reprendre", json={"langue": "francais", "brief": {**c["brief"], "phone": None}}).json()
    assert r["etat"] == "A_COMPLETER" and any("phone" in q["champs"] for q in r["questions"])
    assert t.post("/api/reprendre", json={"langue": "xx", "brief": {}}).status_code == 422
    assert t.post("/api/reprendre", json={"langue": "hausa", "brief": {"secret": "x"}}).status_code == 422
