"""112 annonces françaises plus variées (D-021) -> data/entrainement/annonces_variees.json

    python scripts/generer_annonces_variees.py

Écrites par une IA (Claude), pas par l'équipe : `source` = "genere_ia". Elles sont
plus parlées que les 150 premières et contiennent enfin des noms de commerce.
Les numéros sont inventés. `partie` : "reglage" (on peut regarder les erreurs) ou
"test" (on ne les regarde pas pour ajuster les règles).

Colonnes : texte | produit | nom du commerce | prix | réduction | début | fin | lieu | événement
"""
import json
from pathlib import Path

SORTIE = Path(__file__).resolve().parent.parent / "data" / "entrainement" / "annonces_variees.json"
ANNONCES = {
"promotion": """
Chez Tanti Rose à Cotonou, toutes les robes sont à moins 20 % ce week-end. | robes | Chez Tanti Rose | | 20 % | week-end | | Cotonou |
Bonjour, le sac de charbon coûtait 6 000 F, il est maintenant à 4 500 F, à Parakou. | charbon | | 4 500 F | 1500 F | | | Parakou |
Venez profiter de la promo sur les matelas chez nous à Bohicon, 15 % de remise. | matelas | | | 15 % | | | Bohicon |
Les soldes ont commencé à la Boutique La Grâce, moins 30 % sur les sandales, à Porto-Novo. | sandales | Boutique La Grâce | | 30 % | | | Porto-Novo |
Baisse de prix sur l'huile rouge, 900 F le litre au lieu de 1 200 F, à Ouidah. | huile rouge | | 900 F | | | | Ouidah |
On a cassé les prix sur les ventilateurs, passez nous voir à Natitingou. | ventilateurs | | | | | | Natitingou |
Pour la fête des mères, 2 000 F de réduction sur les foulards à Abomey. | foulards | | | 2 000 F | | | Abomey |
Le kilo de tomates passe à 400 F au marché de Malanville, c'est moins cher que la semaine dernière. | tomates | | 400 F | | | | Malanville |
Mes chers clients, je vous fais 10 % sur toutes les montres, lundi et mardi, à Lokossa. | montres | | | 10 % | lundi | mardi | Lokossa |
Établissements Dossou à Cotonou : remise de 25 % sur les climatiseurs. | climatiseurs | Établissements Dossou | | 25 % | | | Cotonou |
Rentrée scolaire, moins 20 % sur les cartables à Djougou. | cartables | | | 20 % | | | Djougou |
Les pneus de moto sont en promotion chez Moto Plus à Kandi, 7 000 F. | pneus de moto | Moto Plus | 7 000 F | | | | Kandi |
Deux bidons achetés, le troisième à moitié prix, savon liquide à Abomey-Calavi. | savon liquide | | | | | | Abomey-Calavi |
J'ai baissé le prix de mes œufs, 2 000 F le plateau, à Savè. | œufs | | 2 000 F | | | | Savè |
Rabais de 5 000 F sur les portables d'occasion mercredi à Lagos. | portables d'occasion | | | 5 000 F | mercredi | | Lagos |
Pour les fêtes, le poulet congelé est à moins 12 % à Niamey. | poulet congelé | | | 12 % | | | Niamey |
""",
"offre_limitee": """
Dernier jour demain : les robes de soirée à moins 50 % à Cotonou. | robes de soirée | | | 50 % | demain | | Cotonou |
Jusqu'à samedi, la pizza est à 2 000 F chez Mama Pizza à Calavi. | pizza | Mama Pizza | 2 000 F | | | samedi | Abomey-Calavi |
Attention, l'offre ne dure que trois jours, moins 30 % sur les draps à Parakou. | draps | | | 30 % | | | Parakou |
Vendredi seulement, le plat de riz au gras à 700 F, à Porto-Novo. | riz au gras | | 700 F | | vendredi | | Porto-Novo |
Les dix premiers clients auront 20 % sur les lunettes, à Bohicon. | lunettes | | | 20 % | | | Bohicon |
Uniquement ce week-end, les jus naturels à 300 F chez Fraîcheur Adé à Ouidah. | jus naturels | Fraîcheur Adé | 300 F | | week-end | | Ouidah |
Il ne reste que deux jours pour avoir vos chaises à moins 25 % à Kano. | chaises | | | 25 % | | | Kano |
Offre valable du 3 au 6 mars seulement, moins 15 % sur les tapis à Kaduna. | tapis | | | 15 % | du 3 au 6 mars | | Kaduna |
Ça s'arrête dimanche ! Moins 40 % sur les habits d'enfants à Lokossa. | habits d'enfants | | | 40 % | | dimanche | Lokossa |
Pendant 48 heures, la coupe homme est à 500 F au Salon Prestige à Cotonou. | coupe homme | Salon Prestige | 500 F | | | | Cotonou |
Mardi et mercredi uniquement, 1 000 F de remise sur le sac de maïs à Dosso. | maïs | | | 1 000 F | mardi | mercredi | Dosso |
Quantité limitée, vingt casques à 3 500 F, à Natitingou. | casques | | 3 500 F | | | | Natitingou |
Offre valable jusqu'au 15 janvier, moins 10 % sur les bijoux à Abomey. | bijoux | | | 10 % | | 15 janvier | Abomey |
Rien que jeudi, le crédit téléphonique avec 5 % de bonus à Zinder. | crédit téléphonique | | | 5 % | jeudi | | Zinder |
Derniers jours pour les couvertures à moins 35 % à Maradi. | couvertures | | | 35 % | | | Maradi |
Seulement cette semaine, poisson braisé à 1 800 F au Maquis Le Palmier, Cotonou. | poisson braisé | Maquis Le Palmier | 1 800 F | | cette semaine | | Cotonou |
""",
"lancement": """
Désormais je vends aussi des glaces à Cotonou, 200 F la boule. | glaces | | 200 F | | | | Cotonou |
Découvrez notre nouvelle pommade au karité, 1 500 F le pot, chez Beauté Zainab à Parakou. | pommade au karité | Beauté Zainab | 1 500 F | | | | Parakou |
C'est tout nouveau chez nous à Bohicon, le lavage de moto à domicile. | lavage de moto à domicile | | | | | | Bohicon |
Pour la première fois à Ouidah, des chaussures fabriquées à la main, 9 000 F. | chaussures fabriquées à la main | | 9 000 F | | | | Ouidah |
Nous lançons notre café torréfié à Porto-Novo, 1 000 F le paquet. | café torréfié | | 1 000 F | | | | Porto-Novo |
Un nouveau service arrive : on livre vos repas au bureau, à Abomey-Calavi. | livraison de repas | | | | | | Abomey-Calavi |
Venez goûter ma nouvelle recette de beignets à Lokossa, 50 F l'unité. | beignets | | 50 F | | | | Lokossa |
La Maison Bola présente sa nouvelle collection de boubous à Lagos. | boubous | Maison Bola | | | | | Lagos |
À partir de lundi je propose des cours d'anglais à Djougou, 5 000 F par mois. | cours d'anglais | | 5 000 F | | lundi | | Djougou |
Le nouveau savon noir de Dada est arrivé sur le marché à Abomey. | savon noir | | | | | | Abomey |
J'ajoute la pédicure à mes services au salon, 2 500 F, à Cotonou. | pédicure | | 2 500 F | | | | Cotonou |
Première sortie de notre bière de mil sans alcool à Niamey. | bière de mil sans alcool | | | | | | Niamey |
Lancement de notre huile d'arachide Awa samedi à Dosso, 1 300 F le litre. | huile d'arachide | | 1 300 F | | samedi | | Dosso |
Nouvelle formule d'abonnement internet au Cyber Étoile à Kandi, 3 000 F par semaine. | abonnement internet | Cyber Étoile | 3 000 F | | | | Kandi |
On n'avait jamais fait ça : des gâteaux sans sucre, à 1 200 F, à Kano. | gâteaux sans sucre | | 1 200 F | | | | Kano |
Voici mes nouveaux sacs en raphia, faits à Savalou, 6 000 F. | sacs en raphia | | 6 000 F | | | | Savalou |
""",
"ouverture": """
Grande ouverture du Restaurant Chez Mado samedi à Cotonou. | | Restaurant Chez Mado | | | samedi | | Cotonou |
Ça y est, mon garage auto ouvre ses portes lundi à Parakou. | | | | | lundi | | Parakou |
Nous inaugurons notre magasin de meubles le 10 janvier à Porto-Novo. | meubles | | | | 10 janvier | | Porto-Novo |
Votre nouvelle pharmacie, Pharmacie du Marché, est ouverte depuis hier à Bohicon. | | Pharmacie du Marché | | | | | Bohicon |
J'ai le plaisir d'annoncer l'ouverture de ma boutique de pagnes à Ouidah vendredi. | pagnes | | | | vendredi | | Ouidah |
Ouverture prochaine d'une crèche à Abomey-Calavi, inscriptions ouvertes. | | | | | | | Abomey-Calavi |
Salon Zainab ouvre son deuxième salon à Kano le 5 février. | | Salon Zainab | | | 5 février | | Kano |
On ouvre enfin ! Boulangerie La Mie Dorée, dès demain, à Lokossa. | | Boulangerie La Mie Dorée | | | demain | | Lokossa |
Mon poulailler ouvre au public dimanche à Djougou, le poulet est à 3 000 F. | poulet | | 3 000 F | | dimanche | | Djougou |
Un nouveau maquis vient d'ouvrir à Natitingou, venez manger. | | | | | | | Natitingou |
Inauguration de notre station de lavage mercredi à Kaduna. | | | | | mercredi | | Kaduna |
Bientôt chez vous à Abomey, l'ouverture de notre librairie. | | | | | | | Abomey |
Ma cousine ouvre un atelier de couture jeudi à Dosso. | | | | | jeudi | | Dosso |
Le Garage Issa s'installe à Kandi, ouverture le 2 mars. | | Garage Issa | | | 2 mars | | Kandi |
Notre supérette ouvre ce samedi, le pain est offert, à Niamey. | | | | | samedi | | Niamey |
Nouvelle clinique vétérinaire à Malanville, ouverture mardi. | | | | | mardi | | Malanville |
""",
"evenement": """
Concert gratuit samedi soir au Bar Le Baobab à Cotonou. | | Bar Le Baobab | | | samedi | | Cotonou | Concert gratuit
Venez à notre foire artisanale du 12 au 14 mars à Porto-Novo. | | | | | du 12 au 14 mars | | Porto-Novo | Foire artisanale
Tournoi de football dimanche au quartier Zongo, à Parakou, entrée 200 F. | | | 200 F | | dimanche | | Parakou | Tournoi de football
On organise une dégustation de fromages peuls jeudi à Djougou. | fromages peuls | | | | jeudi | | Djougou | Dégustation de fromages peuls
Grande kermesse de l'école le 20 mars à Bohicon, venez en famille. | | | | | 20 mars | | Bohicon | Grande kermesse
Soirée dansante vendredi chez Mado, à Ouidah. | | Chez Mado | | | vendredi | | Ouidah | Soirée dansante
Ne ratez pas l'exposition de peinture mercredi à Abomey. | | | | | mercredi | | Abomey | Exposition de peinture
Course de pirogues le 8 février à Ganvié, tout le monde est invité. | | | | | 8 février | | Ganvié | Course de pirogues
Atelier gratuit de cuisine samedi à Lagos, places limitées. | | | | | samedi | | Lagos | Atelier gratuit de cuisine
Le Salon Élégance organise un concours de tresses dimanche à Kano. | tresses | Salon Élégance | | | dimanche | | Kano | Concours de tresses
Marché de nuit samedi à Lokossa, plus de trente vendeurs. | | | | | samedi | | Lokossa | Marché de nuit
Projection du match vendredi soir à Niamey, boissons fraîches. | boissons | | | | vendredi | | Niamey | Projection du match
Vide-grenier dimanche matin à Abomey-Calavi. | | | | | dimanche | | Abomey-Calavi | Vide-grenier
Fête du riz nouveau le 3 mars à Malanville. | | | | | 3 mars | | Malanville | Fête du riz nouveau
Séance de lecture pour les enfants mercredi à la librairie, à Natitingou. | | | | | mercredi | | Natitingou | Séance de lecture pour les enfants
Rencontre avec les éleveurs lundi à Maradi, on vous attend. | | | | | lundi | | Maradi | Rencontre avec les éleveurs
""",
"restock": """
Bonne nouvelle, le lait en poudre est de retour à Cotonou, 2 800 F la boîte. | lait en poudre | | 2 800 F | | | | Cotonou |
Les tongs que vous cherchiez sont arrivées à Parakou, 1 000 F la paire. | tongs | | 1 000 F | | | | Parakou |
Je viens de recevoir vingt sacs d'oignons à Malanville. | oignons | | | | | | Malanville |
Chez Papa Sika, il y a encore du ciment, on a été livré ce matin, à Bohicon. | ciment | Chez Papa Sika | | | | | Bohicon |
Arrivage de friperie premier choix à Porto-Novo. | friperie | | | | | | Porto-Novo |
Le stock de cartouches de gaz est refait à Ouidah, 5 000 F. | cartouches de gaz | | 5 000 F | | | | Ouidah |
Plus de rupture, le sucre est là, à Lokossa, 700 F le kilo. | sucre | | 700 F | | | | Lokossa |
Les ampoules solaires sont revenues à la Quincaillerie Moderne, à Djougou. | ampoules solaires | Quincaillerie Moderne | | | | | Djougou |
On a de nouveau des ordinateurs portables à Lagos, 90 000 nairas. | ordinateurs portables | | 90 000 nairas | | | | Lagos |
Le poisson frais est arrivé ce matin à Ganvié. | poisson frais | | | | | | Ganvié |
Réapprovisionnement en couches pour bébé à Abomey, 3 500 F le paquet. | couches pour bébé | | 3 500 F | | | | Abomey |
Vous l'attendiez, la farine de blé est à nouveau en rayon à Kano. | farine de blé | | | | | | Kano |
J'ai eu un nouveau lot de téléphones à Niamey. | téléphones | | | | | | Niamey |
Les mangues sont rentrées à Natitingou, 1 500 F le panier. | mangues | | 1 500 F | | | | Natitingou |
Tissus bazin reçus hier chez Maison Adùn, à Kétou, 4 000 F le mètre. | tissus bazin | Maison Adùn | 4 000 F | | | | Kétou |
Il y a encore des semences de maïs, le camion vient d'arriver à Dosso. | semences de maïs | | | | | | Dosso |
""",
"annonce_service": """
Je lave et je repasse vos habits à Cotonou, 100 F la pièce. | lavage et repassage | | 100 F | | | | Cotonou |
Garage Koffi à Parakou, vidange et réparation de voitures. | vidange et réparation de voitures | Garage Koffi | | | | | Parakou |
Besoin d'un maçon à Porto-Novo ? Appelez-moi. | maçonnerie | | | | | | Porto-Novo |
Nous louons des chaises et des bâches pour vos cérémonies à Bohicon. | location de chaises et de bâches | | | | | | Bohicon |
Taxi-moto disponible jour et nuit à Ouidah. | taxi-moto | | | | | | Ouidah |
Je garde les enfants à Abomey-Calavi, 1 000 F par jour. | garde d'enfants | | 1 000 F | | | | Abomey-Calavi |
L'Atelier Sadé coud vos tenues de mariage à Lagos. | tenues de mariage | Atelier Sadé | | | | | Lagos |
Impression et reliure de mémoires à Abomey, 50 F la page. | impression et reliure de mémoires | | 50 F | | | | Abomey |
Je creuse des puits à Kandi et dans les villages autour. | creusement de puits | | | | | | Kandi |
Vente de poulets et d'œufs tous les jours à la ferme, à Djougou. | poulets et œufs | | | | | | Djougou |
Transport de marchandises entre Malanville et Niamey, demandez Issa. | transport de marchandises | | | | | | Malanville |
Je dépanne les frigos et les climatiseurs à Lokossa. | dépannage de frigos et de climatiseurs | | | | | | Lokossa |
Coiffure à domicile à Kano, tresses à 2 000 nairas. | coiffure à domicile | | 2 000 nairas | | | | Kano |
Pressing Étoile à Natitingou, ouvert tous les jours de 8 h à 20 h. | pressing | Pressing Étoile | | | | | Natitingou |
Cours particuliers de mathématiques à Niamey, 2 500 F la séance. | cours particuliers de mathématiques | | 2 500 F | | | | Niamey |
Chez Maman Afi à Savè, on sert le petit déjeuner dès 6 h. | petit déjeuner | Chez Maman Afi | | | | | Savè |
""",
}
FORMULES = ["Mon numéro, {}.", "Appelez le {}.", "{}.", "Contact : {}.", "C'est le {}.", "Pour réserver, {}."]
PAYS = {"Kano": 234, "Lagos": 234, "Kaduna": 234, "Niamey": 227, "Dosso": 227, "Zinder": 227, "Maradi": 227}


def numero(lieu, n):
    if PAYS.get(lieu) == 234:
        return f"0803 700 {n:04d}"
    return f"96 70 {n // 100:02d} {n % 100:02d}" if PAYS.get(lieu) == 227 else f"01 96 70 {n // 100:02d} {n % 100:02d}"


def main():
    annonces, n = [], 0
    for intent, bloc in ANNONCES.items():
        for i, ligne in enumerate(bloc.strip().splitlines()):
            n += 1
            c = [x.strip() or None for x in ligne.split("|")] + [None] * 9
            texte, produit, nom, prix, reduc, debut, fin, lieu, evenement = c[:9]
            tel = numero(lieu, n)
            slots = {"language": "francais", "intent": intent, "business_name": nom, "business_type": None,
                     "product": produit, "event_name": evenement, "promotion": reduc, "price": prix, "currency": None,
                     "start_date": debut, "end_date": fin, "location": lieu, "phone": tel, "tone": None,
                     "requested_media": None}
            annonces.append({"id": n, "langue_cible": None, "transcript": f"{texte} {FORMULES[n % 6].format(tel)}",
                             "slots": slots, "source": "genere_ia", "annotateur": "IA, à relire",
                             "partie": "test" if i % 2 else "reglage"})
    for a in annonces:                    # une valeur annotée doit se lire dans le texte
        for champ in ("product", "business_name"):
            v = a["slots"][champ]
            if v and champ == "business_name" and v.lower() not in a["transcript"].lower():
                raise SystemExit(f"{a['id']} : {v} absent")
    SORTIE.write_text(json.dumps(annonces, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(annonces), "annonces ->", SORTIE.name, "|", sum(bool(a["slots"]["business_name"]) for a in annonces), "avec un nom de commerce")


if __name__ == "__main__":
    main()
