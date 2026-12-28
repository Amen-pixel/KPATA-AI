"""Fabrique l'exemple intégré à l'application : une campagne réelle de Kpata AI.

    python scripts/exemple_mobile.py     # depuis kpata-ai/, avec requirements-mobile.txt

Sans serveur, l'application montre cet exemple au lieu d'une annonce comprise.
"""
import base64
import io
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RACINE / "src"), str(RACINE)]

from PIL import Image  # noqa: E402

from kpata.orchestrateur import Campagne  # noqa: E402
from mobile.serveur import etat  # noqa: E402

ANNONCE = "Moins 20 % sur les sandales à Cotonou, vendredi et samedi. 01 97 00 00 00"


def main():
    c = Campagne()
    c.recevoir_texte(ANNONCE)
    a_verifier = etat("exemple", c)
    if c.etat != "A_CONFIRMER":
        sys.exit(f"L'annonce d'exemple n'est pas complète : {c.questions}")
    c.confirmer()
    images = {}
    for nom, affiche in c.affiches.items():
        tampon = io.BytesIO()
        affiche.image.convert("RGB").quantize(128, dither=Image.Dither.NONE).save(tampon, "PNG", optimize=True)
        images[nom] = base64.b64encode(tampon.getvalue()).decode()
    sortie = RACINE / "mobile" / "application" / "src" / "exemple.json"
    sortie.write_text(json.dumps({"verifier": a_verifier, "prete": etat("exemple", c), "images": images},
                                 ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(sortie.name, sortie.stat().st_size // 1024, "Ko", a_verifier["brief"])


if __name__ == "__main__":
    main()
