"""Nombres en mots et traductions suspectes (D-018).

Les valeurs marquées (FLEURS) sont vérifiées avec la phrase d'origine connue,
pas par un locuteur."""
import pytest

from kpata import outils
from kpata.fidelite import alertes, comparer_nombres, en_boucle, monnaie_changee
from kpata.mesures import chiffres_conserves
from kpata.nombres import en_chiffres, illisibles, montants, nombres
from kpata.orchestrateur import Campagne


@pytest.mark.parametrize("texte, attendu", [
    ("naira dubu goma", "naira 10000"),
    ("Naira dubu ɗari", "Naira 100000"),
    ("naira ɗari da tamanin", "naira 180"),
    ("naira dubu biyu da ɗari biyar", "naira 2500"),
    ("dubu biyu da ashirin da hudu", "2024"),
    ("dubu 5", "5000"),
    ("naira biyar", "naira 5"),
    ("riga biyu da wando uku", "riga biyu da wando uku"),
    ("zagaya goma", "zagaya goma"),                       # la ville de Goma
    ("kashi 20 cikin ɗari", "kashi 20 cikin ɗari"),       # pour cent
    ("Kaya a Kano 5000. 08033011223", "Kaya a Kano 5000. 08033011223"),
])
def test_hausa(texte, attendu):
    assert en_chiffres(texte, "hausa") == attendu


@pytest.mark.parametrize("texte, attendu", [
    ("igba àti márùndínlọ́gọ́ta náírà", "255 náírà"),
    ("ẹgbẹ̀rún márùn-ún náírà", "5000 náírà"),
    ("ẹgbẹ̀rún méjì àti ẹ̀ẹ́dẹ́gbẹ̀ta náírà", "2500 náírà"),
    ("mítà márùndínlógún", "mítà 15"),                    # (FLEURS)
    ("ọmọ ọdún mẹtàléláàdọ́ta", "ọmọ ọdún 53"),            # (FLEURS)
    ("awon eyan metadinlogun lo ku", "awon eyan 17 lo ku"),   # (FLEURS)
    ("láti ìgbà tí bàbá wọn", "láti ìgbà tí bàbá wọn"),   # le temps, pas 200
    ("ogun náà", "ogun náà"),                             # la guerre, pas 20
])
def test_yoruba(texte, attendu):
    assert en_chiffres(texte, "yoruba") == attendu


def test_francais_lu_mais_jamais_modifie():
    texte = "deux mille cinq cents, quatre-vingt-dix, 5 mille et 15 000 F"
    assert en_chiffres(texte, "francais") == texte
    assert nombres(texte, "francais") >= {2500, 90, 5000, 15000}


def test_montants_et_nombres_casses():
    assert montants("naira dubu goma, 08033011223", "hausa") == [10000]
    assert montants("₦5,000 ko 300 naira", "hausa") == [5000, 300]
    assert illisibles("nera d00 da 8mnin a ranar 15, 5kg, 500F") == ["d00", "8mnin"]


def test_boucle():
    assert en_boucle("la valeur du dollar par rapport à la valeur du dollar par rapport à "
                     "la valeur du dollar par rapport à la valeur")
    assert not en_boucle("Du pain, du riz, du mil et du savon. 01 00 00 00 00.")


def test_nombre_change_ou_perdu():
    source = "ìwọn dọ́là jẹ́ igba àti márùndínlọ́gọ́ta náírà"
    assert comparer_nombres(source, "Le dollar était à 215 naira.", "yoruba") == ([255], [215])
    assert comparer_nombres(source, "Le dollar était à 255 naira.", "yoruba") == ([], [])
    assert alertes("bonjour", "bonjour", "francais") == []
    assert alertes("naira dubu goma", "", "hausa") == ["La traduction est vide."]


def test_monnaie_changee():
    assert monnaie_changee("oní igba náírà", "un sandwich de 200 livres sterling", "yoruba") == "naira"
    assert monnaie_changee("dubu ɗaya ne", "j'ai gagné 1000 dollars", "hausa") == "dollar"
    assert monnaie_changee("naira dubu goma", "10 000 nairas", "hausa") is None
    assert monnaie_changee("5000 FCFA", "5 000 F", "hausa") is None
    assert monnaie_changee("ìwọn dọ́là sí náírà", "un dollar vaut 255 nairas", "yoruba") is None


def test_un_prix_dont_la_monnaie_a_change_est_redemande():
    pytest.importorskip("sklearn")
    brief, douteux, lecture = outils.extract_business_brief(
        "Kaya a Kano naira 5000. 08033011223", "hausa",
        texte_fr="Nouvel arrivage de sacs à Kano, 5000 F. 08033011223.")
    assert brief["price"] is None and "price" in douteux
    assert any("monnaie" in a for a in lecture["alertes"])


def test_pas_d_alerte_sur_un_pourcentage_ou_un_jour():
    assert alertes("kashi 20 cikin 100 a Kano", "Moins 20% à Kano", "hausa") == []
    assert alertes("ní ọjọ́ kẹrìnlá oṣù kẹta", "le 14 mars", "yoruba") == []


def test_mesure_des_nombres_en_mots():
    assert chiffres_conserves(["naira dubu goma"], ["naira dubu goma"], "hausa") == 1
    assert chiffres_conserves(["naira dubu ɗari"], ["nera d00"], "hausa") == 0
    assert chiffres_conserves(["naira dubu goma"], ["x"]) is None


def test_un_prix_perdu_en_francais_est_redemande():
    pytest.importorskip("sklearn")
    brief, douteux, lecture = outils.extract_business_brief(
        "Buhun shinkafa naira dubu goma a Kano. 08033011223", "hausa",
        texte_fr="Sac de riz à Kano. 08033011223.")
    assert douteux["price"] == "10000" and brief["price"] is None
    assert any("10000" in a for a in lecture["alertes"])


def test_une_boucle_est_refaite_mais_tout_est_redemande(monkeypatch):
    pytest.importorskip("sklearn")
    appels = []

    def faux(texte, langue, sans_repetition=False):
        appels.append(sans_repetition)
        return ("Moins 20% sur les sacs à Kano. 08033011223." if sans_repetition
                else "la valeur du dollar " * 5)
    monkeypatch.setattr(outils, "traduire_en_francais", faux)
    c = Campagne("hausa")
    assert c.recevoir_texte("kashi 20 cikin ɗari a Kano. 08033011223") == "A_COMPLETER"
    assert appels == [False, True]
    assert {"intent", "location", "phone", "promotion"} <= set(c.questions)
    assert "se répète" in c.lecture["alertes"][0] and "Kano" in c.lecture["francais"]


def test_une_traduction_vide_ne_plante_pas():
    pytest.importorskip("sklearn")
    brief, douteux, lecture = outils.extract_business_brief("Kaya a Kano", "hausa", texte_fr="")
    assert "intent" in douteux and lecture["alertes"] == ["La traduction est vide."]
