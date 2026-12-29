"""Type d'annonce, nom du commerce, dates et lexique des produits (D-021)."""
import pytest

from kpata import outils
from kpata.corpus import charger, charger_variees
from kpata.extraction import extraire_champs
from kpata.intention import par_regles
from kpata.lexique import dans_le_francais, lignes, meme_produit, proposer, trouver


@pytest.mark.parametrize("texte, attendu", [
    ("Nous inaugurons notre magasin lundi à Kano.", "ouverture"),
    ("Mon salon a ouvert samedi à Lagos.", "ouverture"),
    ("Grand concert samedi à Cotonou.", "evenement"),
    ("Je lance ma marque de savons.", "lancement"),
    ("Moins 20 % jusqu'à samedi sur les pagnes.", "offre_limitee"),
    ("Pour la fête des mères, moins 20 % sur les robes.", "promotion"),
    ("Le ciment est de retour à Niamey.", "restock"),
    ("Garage ouvert tous les jours à Parakou.", None),
])
def test_type_selon_le_guide(texte, attendu):
    assert par_regles(texte) == attendu


@pytest.mark.parametrize("texte, attendu", [
    ("Chez Tanti Rose, le riz est à 500 F.", "Chez Tanti Rose"),
    ("Garage Koffi, vidange à 3 000 F.", "Garage Koffi"),
    ("chez tanti rose, le riz est à 500 f.", None),     # sans majuscule, on ne devine pas
    ("Des pagnes à Cotonou.", None),
])
def test_nom_du_commerce(texte, attendu):
    assert extraire_champs(texte)["business_name"] == attendu


def test_jusqua_est_une_fin():
    champs = extraire_champs("Moins 10 % jusqu'à samedi à Cotonou.")
    assert (champs["start_date"], champs["end_date"]) == (None, "samedi")


def test_lexique_bien_forme():
    assert len(lignes()) >= 95
    for x in lignes():
        assert x["francais"] and (x["hausa"] or x["yoruba"])
        assert x["statut"] in ("a_valider", "valide")


def test_trouver_sans_les_tons_et_avec_article():
    assert [f for f, _ in trouver("Lò rá àpó irèsi kán", "yoruba")] == ["riz"]
    assert [f for f, _ in trouver("sabulu da burodin mu", "hausa")] == ["savons", "pain"]
    assert trouver("du riz", "francais") == []


@pytest.mark.parametrize("texte, langue, traduit, attendu", [
    ("shinkafa a Kano", "hausa", "riz parfumé", ("riz parfumé", "accord")),
    ("shinkafa a Kano", "hausa", None, ("riz", "lexique")),
    ("shinkafa a Kano", "hausa", "savons", ("riz ou savons", "desaccord")),
    ("siminti, 6000 a jaka", "hausa", None, ("ciment", "lexique")),
    ("Ina kwana", "hausa", "savons", ("savons", None)),
])
def test_lexique_et_traduction(texte, langue, traduit, attendu):
    assert proposer(texte, langue, traduit) == attendu


def test_le_desaccord_est_demande_jamais_affiche():
    pytest.importorskip("sklearn")
    brief, douteux, _ = outils.extract_business_brief(
        "Shinkafa ta dawo Kano, 08133456012", "hausa", "Les savons sont de retour à Kano, 08133456012")
    assert brief["product"] is None
    assert "riz" in douteux["product"] and "savons" in douteux["product"]


def test_le_produit_du_lexique_est_signale():
    pytest.importorskip("sklearn")
    brief, _, lecture = outils.extract_business_brief(
        "Shinkafa ta dawo Kano, 08133456012", "hausa", "Il est de retour à Kano, 08133456012")
    assert brief["product"] == "riz"
    assert any("riz" in a for a in lecture["alertes"])


def test_meme_produit():
    assert meme_produit("wax", "pagne") and not meme_produit("riz", "mil")
    assert not meme_produit(None, "riz")
    assert dans_le_francais("des œufs frais à 100 F") == "œufs frais"


def test_annonces_variees_a_part():
    variees = charger_variees()
    assert len(variees) == 112
    assert len(charger_variees("reglage")) == len(charger_variees("test")) == 56
    # Elles ne se mélangent pas au jeu de l'équipe.
    assert not {a["texte"] for a in variees} & {a["texte"] for a in charger()}
