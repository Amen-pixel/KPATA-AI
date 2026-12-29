"""Application Kpata AI.   streamlit run app/application.py"""
import io
import sys
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

import streamlit as st
from PIL import Image

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

from kpata.generation_texte import _prix  # noqa: E402
from kpata.orchestrateur import Campagne  # noqa: E402
from kpata.schema import INTENTS  # noqa: E402

LANGUES = {"Yorùbá": "yoruba", "Hausa": "hausa", "Français (essai)": "francais"}
INTENTIONS = {"promotion": "Une promotion", "offre_limitee": "Une offre limitée dans le temps",
              "lancement": "Un nouveau produit", "ouverture": "Une ouverture",
              "evenement": "Un événement", "restock": "Un produit de retour",
              "annonce_service": "Mes services"}
NOMS = {"intent": "Annonce", "business_name": "Nom du commerce", "business_type": "Type de commerce",
        "product": "Produit ou service", "event_name": "Événement", "promotion": "Réduction",
        "price": "Prix", "start_date": "Début", "end_date": "Fin", "location": "Lieu",
        "phone": "Téléphone"}
FORMATS = {"carre": "Carré", "portrait": "Portrait", "statut": "Statut WhatsApp"}

st.set_page_config(page_title="Kpata AI", layout="centered")
etat = st.session_state


def lancer(action):
    try:
        with st.spinner("Kpata analyse votre demande…"):
            action()
    except ImportError as e:
        st.error(f"Il manque une bibliothèque ({e.name}). Installez requirements-app.txt, "
                 "et requirements-phase1.txt pour la voix et la traduction.")
        st.stop()
    except OSError as e:
        st.error(f"Le modèle n'a pas pu être chargé. Vérifiez la connexion. Détail : {e}")
        st.stop()
    st.rerun()


def recommencer():
    etat.pop("campagne", None)


def etape_demande():
    st.title("Décrivez votre offre")
    langue = LANGUES[st.radio("Langue", list(LANGUES), horizontal=True)]
    audio = st.audio_input("Enregistrez votre note vocale")
    fichier = st.file_uploader("Ou envoyez un fichier audio", ["wav", "mp3", "m4a", "ogg", "opus"])
    texte = st.text_area("Ou écrivez votre annonce", placeholder="Moins 20 % sur les sacs à Kano, "
                         "vendredi et samedi. 0803 301 1223")
    if st.button("Continuer", type="primary"):
        source = audio or fichier
        if not source and not texte.strip():
            st.warning("Enregistrez une note vocale ou écrivez votre annonce.")
            return
        c = Campagne(langue)

        def comprendre():
            if source:
                with tempfile.TemporaryDirectory() as d:
                    chemin = Path(d) / (getattr(source, "name", "") or "note.wav")
                    chemin.write_bytes(source.getvalue())
                    c.recevoir_audio(chemin)
            else:
                c.recevoir_texte(texte)
            etat.campagne = c
        lancer(comprendre)


def champ_reponse(champ, question, facultatif=False):
    if champ == "intent":
        return st.selectbox(question, INTENTS, index=None, format_func=INTENTIONS.get,
                            placeholder="Choisissez", key="q_intent")
    return st.text_input(question, key=f"q_{champ}",
                         help="Laissez vide s'il n'y en a pas." if facultatif else None)


def montrer_lecture(c):
    """Le commerçant voit la traduction : lui seul peut repérer un contresens."""
    if c.langue == "francais" or not c.lecture:
        return
    st.write("Kpata a entendu ou lu :")
    st.info(c.lecture["source"])
    st.write("Kpata a compris ceci. La traduction automatique peut se tromper :")
    st.info(c.lecture["francais"] or "Rien : la traduction a échoué.")
    for alerte in c.lecture["alertes"]:
        st.warning(alerte)


def etape_questions(c):
    st.title("Il manque une information" if len(c.questions) == 1 else "Il manque des informations")
    montrer_lecture(c)
    if any(c.douteux.values()):
        st.write("Retapez vous-même ces informations : la voix et la traduction peuvent se tromper.")
    with st.form("questions"):
        reponses = {}
        # Si Kpata s'est trompé de type d'annonce, ses questions n'ont pas de sens :
        # il faut pouvoir le corriger ici, sans tout recommencer.
        actuel = c.brief.get("intent")
        if actuel and "intent" not in c.questions:
            choix = st.selectbox("Type d'annonce compris par Kpata", INTENTS, INTENTS.index(actuel),
                                 format_func=INTENTIONS.get, key="q_type")
            if choix != actuel:
                reponses["intent"] = choix
        for champ, question in c.questions.items():
            if " ou " in champ:
                st.write(question)
                for x, col in zip(champ.split(" ou "), st.columns(2)):
                    with col:
                        reponses[x] = st.text_input(NOMS[x], key=f"q_{x}")
            else:
                reponses[champ] = champ_reponse(champ, question, champ in c.douteux)
        if st.form_submit_button("Continuer", type="primary"):
            remplies = {k: v or None for k, v in reponses.items()
                        if v or (k in c.douteux and k != "intent")}
            if remplies:
                lancer(lambda: c.repondre(**remplies))
            st.warning("Répondez à au moins une question pour continuer.")
    st.button("Recommencer", on_click=recommencer)


def etape_confirmation(c):
    st.title("Vérifiez avant de créer l'affiche")
    st.write("Corrigez ce qui est faux. Videz un champ pour l'enlever.")
    montrer_lecture(c)
    with st.form("brief"):
        corrige = {"intent": st.selectbox(NOMS["intent"], INTENTS, INTENTS.index(c.brief["intent"]),
                                          format_func=INTENTIONS.get)}
        colonnes = st.columns(2)
        actuels = {k: (_prix(c.brief) if k == "price" else c.brief.get(k)) or "" for k in NOMS if k != "intent"}
        for i, (champ, valeur) in enumerate(actuels.items()):
            with colonnes[i % 2]:
                corrige[champ] = st.text_input(NOMS[champ], str(valeur), key=f"c_{champ}")
        photo = st.file_uploader("Photo du produit (facultatif)", ["png", "jpg", "jpeg", "webp"])
        if st.form_submit_button("Tout est juste, créer l'affiche", type="primary"):
            changes = {k: v or None for k, v in corrige.items()
                       if v != (c.brief["intent"] if k == "intent" else actuels[k])}

            def produire():
                if not changes or c.repondre(**changes) == "A_CONFIRMER":
                    c.confirmer(Image.open(photo) if photo else None)
                    c.enregistrer(RACINE / "campagnes" / f"{datetime.now():%Y%m%d-%H%M%S}")
            lancer(produire)
    st.button("Recommencer", on_click=recommencer)


def png(image):
    tampon = io.BytesIO()
    image.save(tampon, "PNG")
    return tampon.getvalue()


def etape_livraison(c):
    st.title("Votre campagne est prête")
    images = {k: png(a.image) for k, a in c.affiches.items()}
    for (nom, donnees), onglet in zip(images.items(), st.tabs([FORMATS[n] for n in images])):
        with onglet:
            st.image(donnees, width=420)
            st.download_button("Télécharger cette affiche", donnees, f"kpata_{nom}.png", "image/png", key=nom)
    st.subheader("Texte à publier")
    st.code(c.texte, language=None, wrap_lines=True)
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as z:
        for nom, donnees in images.items():
            z.writestr(f"kpata_{nom}.png", donnees)
        z.writestr("texte.txt", c.texte)
    st.download_button("Tout télécharger", archive.getvalue(), "campagne_kpata.zip", type="primary")
    a, b = st.columns(2)
    if a.button("Corriger une information"):
        c.repondre()
        st.rerun()
    b.button("Nouvelle campagne", on_click=recommencer)
    with st.expander("Comment Kpata a travaillé"):
        st.json(c.journal, expanded=False)


campagne = etat.get("campagne")
if campagne is None:
    etape_demande()
elif campagne.etat == "A_COMPLETER":
    etape_questions(campagne)
elif campagne.etat == "A_CONFIRMER":
    etape_confirmation(campagne)
elif campagne.etat == "LIVREE":
    etape_livraison(campagne)
else:
    st.title("Campagne arrêtée")
    st.error("Le contrôle qualité a refusé la campagne : "
             + " ; ".join(sorted({p.message for p in campagne.problemes})))
    st.button("Recommencer", on_click=recommencer)
