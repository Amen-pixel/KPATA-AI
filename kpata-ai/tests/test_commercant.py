"""Le commerçant simulé, qui sert à mesurer la chaîne complète."""
from kpata import outils
from kpata.commercant import ecarts, terminer
from kpata.orchestrateur import Campagne

VRAI = {"language": "yoruba", "intent": "offre_limitee", "product": "riz jollof", "price": "₦2000",
        "start_date": "samedi", "location": "Ibadan", "phone": "08123456006"}


class Boite:
    def __init__(self, compris):
        self.compris = compris

    def __getattr__(self, nom):
        return getattr(outils, nom)

    def extract_business_brief(self, texte, langue, oral=False):
        return {**self.compris}, {}, {}


def mener(**compris):
    c = Campagne(boite=Boite({"language": "francais", **compris}))
    c.recevoir_texte("x")
    return c, terminer(c, VRAI)


def test_tout_compris_rien_a_faire():
    _, b = mener(**{k: v for k, v in VRAI.items() if k != "language"})
    assert b["etat"] == "LIVREE" and not b["tapes"] and not b["corriges"] and not b["faux"]


def test_il_repond_et_corrige():
    c, b = mener(intent="promotion", product="poules", price="2000 naira", location="Ibadan", start_date="samedi")
    assert b["etat"] == "LIVREE" and b["faux"] == []
    assert "phone" in b["tapes"] and {"intent", "product"} <= set(b["corriges"])
    assert ecarts(c.brief, VRAI) == []


def test_un_mauvais_type_d_annonce_ne_bloque_plus():
    c, b = mener(intent="evenement", location="Ibadan", start_date="samedi", phone="08123456006")
    assert "intent" in b["corriges"] and b["etat"] == "LIVREE" and b["faux"] == []


def test_il_n_invente_rien():
    c = Campagne(boite=Boite({"language": "francais", "intent": "promotion", "product": "sacs", "location": "Kano"}))
    c.recevoir_texte("x")
    b = terminer(c, {"intent": "promotion", "product": "sacs", "location": "Kano", "promotion": "20%"})
    assert b["etat"] == "A_COMPLETER" and "phone" not in b["tapes"]
