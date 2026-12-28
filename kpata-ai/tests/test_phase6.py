import json

import pytest

from kpata import outils
from kpata.affiche import FORMATS, PALETTES, dessiner, telephone_lisible
from kpata.controle_qualite import contraste, controler_affiche, controler_texte
from kpata.corpus import charger
from kpata.orchestrateur import Campagne
from kpata.schema import INTENTS

BRIEF = {"language": "francais", "intent": "promotion", "product": "chaussures",
         "promotion": "20%", "price": "15 000 F", "start_date": "vendredi", "end_date": "samedi",
         "location": "Kano", "phone": "+234 803 301 1223"}


@pytest.fixture
def brief():
    return outils.validate_brief(BRIEF)["brief"]


class FauxOutils:
    """Les vrais outils, sauf la compréhension : pas besoin de scikit-learn."""
    def __init__(self, champs):
        self.champs = champs

    def __getattr__(self, nom):
        return getattr(outils, nom)

    def extract_business_brief(self, texte, langue, oral=False):
        douteux = {c: self.champs[c] for c in ("phone", "price") if oral}
        return {c: v for c, v in self.champs.items() if c not in douteux}, douteux, {}

    def transcribe_audio(self, chemin, langue):
        return "texte"


def campagne(**changements):
    c = Campagne(boite=FauxOutils({**BRIEF, **changements}))
    c.recevoir_texte("peu importe")
    return c


@pytest.mark.parametrize("format", FORMATS)
def test_toutes_les_annonces_pretes_donnent_une_affiche_valide(format):
    for a in charger():
        if a["pret_attendu"]:
            propre = outils.validate_brief(a["slots"])["brief"]
            assert controler_affiche(propre, dessiner(propre, format)) == [], a["texte"]


def test_un_texte_tres_long_reste_dans_l_affiche(brief):
    brief = {**brief, "product": "chaussures de sport et sandales en cuir pour toute la famille",
             "business_name": "Les Grands Magasins Réunis de la Paix et du Progrès"}
    for f in FORMATS:
        assert controler_affiche(brief, dessiner(brief, f)) == []


def test_meme_brief_meme_image(brief):
    assert dessiner(brief).image.tobytes() == dessiner(brief).image.tobytes()


@pytest.mark.parametrize("champ, faux", [("price", 1500), ("phone", "+2348033011224"),
                                         ("location", "Kaduna"), ("promotion", "-30 %"),
                                         ("start_date", "jeudi")])
def test_le_controle_voit_une_affiche_qui_ne_correspond_pas(brief, champ, faux):
    affiche = dessiner({**brief, champ: faux})
    assert champ in {p.champ for p in controler_affiche(brief, affiche)}


def test_le_controle_voit_un_nombre_invente(brief):
    texte = outils.generate_french_copy(brief)
    assert controler_texte(brief, texte) == []
    assert controler_texte(brief, texte + "\nPlus que 3 jours !")[0].agent == "copy"


@pytest.mark.parametrize("intention", INTENTS)
def test_les_couleurs_sont_lisibles(intention):
    fond, encre, bande, encre_bande, _ = PALETTES[intention]
    assert contraste(fond, encre) >= 4.5
    assert contraste(bande, encre_bande) >= 4.5


def test_telephone_lisible():
    assert telephone_lisible("+2290196111004") == "+229 01 96 11 10 04"
    assert telephone_lisible("+2348033011223") == "+234 803 301 1223"


def test_scenario_du_cahier_telephone_manquant():
    c = campagne(phone=None)
    assert c.etat == "A_COMPLETER"
    assert set(c.questions) == {"phone"}
    with pytest.raises(RuntimeError):
        c.confirmer()
    assert c.repondre(phone="12345") == "A_COMPLETER"        # réponse invalide : on redemande
    assert "phone" in c.questions
    assert c.repondre(phone="0803 301 1223") == "A_CONFIRMER"
    assert c.confirmer() == "LIVREE"
    assert set(c.affiches) == set(FORMATS)


def test_corriger_le_prix_recalcule_la_devise():
    c = campagne()
    c.repondre(price="5000 naira")
    assert c.brief["currency"] == "NGN"


def test_corriger_apres_livraison_garde_les_deux_versions():
    c = campagne()
    c.confirmer()
    assert c.repondre(price="12 000 F") == "A_CONFIRMER"
    assert c.affiches == {}
    c.confirmer()
    assert [v["brief"]["price"] for v in c.versions] == [15000, 12000]


def test_un_echec_de_copy_ne_refait_que_le_texte():
    class Capricieux(FauxOutils):
        textes = affiches = 0

        def generate_french_copy(self, brief):
            self.textes += 1
            bon = outils.generate_french_copy(brief)
            return bon + "\nStock : 99" if self.textes == 1 else bon

        def render_poster(self, brief, photo=None):
            self.affiches += 1
            return outils.render_poster(brief, photo, ("carre",))
    boite = Capricieux(BRIEF)
    c = Campagne(boite=boite)
    c.recevoir_texte("x")
    assert c.confirmer() == "LIVREE"
    assert (boite.textes, boite.affiches) == (2, 1)


def test_une_campagne_refusee_n_est_jamais_livree():
    class Mauvais(FauxOutils):
        def generate_french_copy(self, brief):
            return "Achetez !"
    c = Campagne(boite=Mauvais(BRIEF))
    c.recevoir_texte("x")
    assert c.confirmer() == "BLOQUEE"
    assert c.texte is None and c.affiches == {}


def test_enregistrer_garde_une_trace(tmp_path):
    c = campagne()
    c.confirmer()
    c.enregistrer(tmp_path)
    trace = json.loads((tmp_path / "campagne.json").read_text(encoding="utf-8"))
    assert trace["etat"] == "LIVREE" and trace["journal"]
    assert (tmp_path / "affiche_carre.png").exists()


def test_un_nombre_change_par_la_traduction_est_redemande():
    pytest.importorskip("sklearn")
    brief, douteux, lecture = outils.extract_business_brief(
        "Kaya a Kano 5000. 08033011223", "hausa",
        texte_fr="Nouvel arrivage de sacs à Kano, 500 naira. 08033011223.")
    assert "price" in douteux and brief["price"] is None
    assert brief["phone"] == "08033011223"
    assert any("5000" in a for a in lecture["alertes"])


def test_a_l_oral_tous_les_nombres_sont_redemandes():
    pytest.importorskip("sklearn")
    texte = "Je lance mon jus de bissap à Kano, 18 F le verre. 08033011223."
    ecrit, _, _ = outils.extract_business_brief(texte)
    oral, douteux, _ = outils.extract_business_brief(texte, oral=True)
    assert ecrit["price"] and ecrit["phone"]
    assert oral["price"] is None and oral["phone"] is None
    assert set(douteux) >= {"price", "phone"}


def test_un_prix_facultatif_entendu_est_redemande():
    c = Campagne(boite=FauxOutils(BRIEF))
    assert c.recevoir_audio("note.wav") == "A_COMPLETER"
    assert "15 000 F" in c.questions["price"]
    c.repondre(phone="0803 301 1223")
    assert c.etat == "A_COMPLETER" and set(c.questions) == {"price"}
    assert c.repondre(price="1 500 F") == "A_CONFIRMER"
    assert c.brief["price"] == 1500


def test_repondre_qu_il_n_y_a_pas_de_prix():
    c = Campagne(boite=FauxOutils(BRIEF))
    c.recevoir_audio("note.wav")
    assert c.repondre(phone="0803 301 1223", price=None) == "A_CONFIRMER"
    assert c.brief["price"] is None


def test_changer_la_reduction_garde_la_monnaie_du_prix():
    """« 5 000 naira » devenait « 5 000 » quand la réduction changeait ensuite."""
    from kpata.orchestrateur import Campagne
    from kpata.schema import nouveau_brief
    c = Campagne()
    c.brief = nouveau_brief(language="francais")
    c.repondre(intent="promotion", product="pagnes", price="5 000 naira", location="Kano", phone="0803 301 1223")
    monnaie = c.brief["currency"]
    c.repondre(promotion="15 %")
    assert monnaie and c.brief["currency"] == monnaie and str(c.brief["price"]) == "5000"
