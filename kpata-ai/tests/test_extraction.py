import re

import pytest

from kpata.corpus import MOT, charger, groupes, masquer
from kpata.extraction import extraire_champs
from kpata.mesures import (chiffres_conserves, exactitude_critique, mesurer_champ,
                           taux_erreur, valeurs_comparables)


@pytest.mark.parametrize(("texte", "champ", "attendu"), [
    ("Moins 20% sur les sacs à Cotonou. 0197000000.", "promotion", "20%"),
    ("10 000 F de réduction sur l'inscription à Calavi.", "promotion", "10 000 F"),
    ("10 000 F de réduction sur l'inscription à Calavi.", "price", None),
    ("Au lieu de 5 000 F, venez voir mes chaussures.", "price", None),
    ("Le pagne passe de 8 000 à 6 500 F à Agadez.", "price", "6 500 F"),
    ("Le pagne passe de 8 000 à 6 500 F à Agadez.", "promotion", "1500 F"),
    ("Riz à ₦2500 à Lagos.", "price", "₦2500"),
    ("Du 15 au 20 octobre, moins 40% à Cotonou.", "start_date", "Du 15 au 20 octobre"),
    ("Ma boutique à Cadjèhoun, Cotonou.", "location", "Cadjèhoun, Cotonou"),
    ("Venez voir ma boutique.", "location", None),
    ("Venez voir ma boutique.", "phone", None),
    ("Téléphone 12345.", "phone", "12345"),
])
def test_regles(texte, champ, attendu):
    assert extraire_champs(texte)[champ] == attendu


def test_champs_critiques_exacts_sur_les_annonces_ecrites():
    annonces = charger()
    attendus = [valeurs_comparables(a["slots"]) for a in annonces]
    predits = [valeurs_comparables(extraire_champs(a["texte"])) for a in annonces]
    assert exactitude_critique(attendus, predits) == 1.0


def test_les_annonces_jumelles_restent_ensemble():
    annonces = charger()
    g = groupes(annonces)
    par_cle = {(a["fichier"], a["id"]): f for a, f in zip(annonces, g)}
    assert all(par_cle["a_traduire_yoruba", i] == par_cle["a_traduire_hausa", i]
               for i in range(1, 51))


def test_masquer_cache_le_numero():
    assert "97" not in masquer("Appelez le 0197000000, 20% samedi")


def test_mesures():
    m = mesurer_champ(["a", "b", None, None], ["a", "x", "z", None])
    assert m["inventees"] == 1
    assert m["precision"] == pytest.approx(1 / 3)
    assert m["rappel"] == 0.5
    assert m["exact_match"] == 0.5


def test_taux_erreur():
    assert taux_erreur(["un deux trois quatre"], ["un deux six quatre"]) == 0.25
    assert taux_erreur(["Bonjour !"], ["bonjour"]) == 0
    assert taux_erreur(["abcd"], ["abxd"], unite="caractere") == 0.25


def test_les_tons_comptent_seulement_si_on_les_garde():
    assert taux_erreur(["ọjà"], ["oja"]) == 1
    assert taux_erreur(["ọjà"], ["oja"], garder_tons=False) == 0


def test_chiffres_conserves():
    assert chiffres_conserves(["prix 5 000", "bonjour", "le 12"], ["prix 5000", "x", "le 20"]) == 0.5
    assert chiffres_conserves(["bonjour"], ["bonjour"]) is None


def test_un_mot_yoruba_n_est_pas_coupe_par_ses_tons():
    assert re.findall(MOT, "ọgọ́rùn-ún") == ["ọgọ́rùn", "ún"]
