"""L'application Expo : réglages qui casseraient l'APK sans qu'on le voie dans Expo Go."""
import json
from pathlib import Path

APPLI = Path(__file__).parent.parent / "mobile" / "application"


def test_le_micro_reste_autorise_dans_l_apk():
    """`microphonePermission: false` sur n'importe quel module retire le micro partout."""
    app = json.loads((APPLI / "app.json").read_text(encoding="utf-8"))["expo"]
    assert "android.permission.RECORD_AUDIO" in app["android"]["permissions"]
    for module in app["plugins"]:
        if isinstance(module, list):
            assert module[1].get("microphonePermission") is not False


def test_apk_autonome():
    profil = json.loads((APPLI / "eas.json").read_text(encoding="utf-8"))["build"]["preview"]
    assert profil["android"]["buildType"] == "apk" and "developmentClient" not in profil


def test_exemple_complet():
    e = json.loads((APPLI / "src" / "exemple.json").read_text(encoding="utf-8"))
    assert e["etat"] == "A_CONFIRMER" and e["id"] == "exemple" and not e["questions"]


def test_les_images_des_motifs_existent():
    """Une image oubliée empêche de fabriquer l'APK."""
    import re
    for source in [APPLI / "App.tsx", *(APPLI / "src").glob("*.tsx")]:
        for chemin in re.findall(r"require\('([^']+)'\)", source.read_text(encoding="utf-8")):
            assert (source.parent / chemin).is_file(), f"{source.name} : {chemin}"
