"""Génère les 10 storyboards « récit » (textes dans textes.py, vues ici)."""
import json, pathlib, sys, re
sys.path.insert(0, '/home/claude/studio/aktior-studio/studio'); sys.path.insert(0, '.')
from textes import T
SB = pathlib.Path('/home/claude/studio/aktior-studio/studio/storyboards')

def E(t, x=540, y=1000, **k): return dict(t=t, x=x, y=y, **k)
def PI(x, y, txt, fond="encre", coul="blanc", taille=34, **k): return dict(t="pilule", x=x, y=y, txt=txt, fond=fond, couleur=coul, taille=taille, **k)
def GR(x, y, txt, taille=200, coul="encre", **k): return dict(t="gros", x=x, y=y, txt=txt, taille=taille, couleur=coul, **k)
def TI(y, lignes, taille=78, coul="encre", accent=-1, x=540, **k): return dict(t="titre", x=x, y=y, lignes=lignes, taille=taille, couleur=coul, accent=accent, **k)
def CA(y, etiquette, texte, x=100, **k): return dict(t="carte", x=x, y=y, etiquette=etiquette, texte=texte, **k)
def SI(x, y=1300, e=.9, coul="blanc", **k): return dict(t="silhouette", x=x, y=y, e=e, couleur=coul, **k)
def PIN(x, y, **k): return dict(t="pin", x=x, y=y, **k)
def C(fond, *els, au=None, **k):
    d = dict(vue="compo", fond=fond, elements=list(els), **k)
    if au: d["au"] = au
    return d
def V(vue, fond, au=None, **k):
    d = dict(vue=vue, fond=fond, **k)
    if au: d["au"] = au
    return d
def ENV(au_envoi, lignes, au=None, vig="0 €"): return V("envoie", "clair", au, envoi_au=au_envoi, lignes=lignes, vignette=vig)
def ABO(suite, au="Et", fond="nuit", bascule=.55): return V("abonne", fond, au, suite=suite, bascule=bascule)
W = "blanc"

VID = {}
# ------------------------------------------------------------------ 01
VID["recit-01-action-zero-euro"] = dict(
 titre="Tu achètes une action : l'entreprise touche 0 €", couv=["TU ACHÈTES UNE ACTION ?", "L'ENTREPRISE TOUCHE 0 €", "ALORS QUI PREND TON ARGENT ?"],
 accroche="Tu achètes une action : l'entreprise ne touche rien. Ton argent va ailleurs. Et pourtant, les patrons surveillent le cours chaque matin.",
 mots=["action", "Bourse", "marché secondaire", "OPA", "investir", "débuter en Bourse"],
 sources=["AMF, « Qu'est-ce qu'un marché financier ? » (amf-france.org, espace épargnants) : émission des titres sur le marché primaire (introduction en Bourse, augmentation de capital), puis négociation entre acheteurs et vendeurs sur le marché secondaire.",
          "Ministère de l'Économie, « Comment acheter des actions ? » (economie.gouv.fr) : le marché secondaire, « marché d'occasion ».",
          "À VÉRIFIER par l'agent Contrôle : part de la rémunération des dirigeants versée en actions (rapports AFEP-MEDEF / HCGE) — formulé « souvent » dans le script.",
          "Exemple fictif : action à 50 €, aucune société nommée."],
 vues=[
  [V("achat", "nuit", appui_au="achètes", appui_delai=.1), V("combien", "nuit", "L'entreprise", zero_au="Zéro", impacts=["Zéro"])],
  [V("inconnu", "clair", revele_au="celui"), V("occasion", "doux", "C'est", oui_au="Tu", non_au="pas")],
  [C("clair", E("immeuble", 540, 1420), GR(540, 1240, "1 fois", 190, W, bloc="bleu", au="une"), PI(540, 640, "ELLE A ÉTÉ PAYÉE…", au="payée")),
   V("neuve", "doux", "jour", fabrique_au="fabriqué", vendue_au="vendue"),
   C("nuit", E("document", 160, 640, titre="ENTRÉE EN BOURSE", lignes=["Actions toutes neuves", "*Argent pour l’entreprise"], tampon="JOUR 1", l=760, h=460), PI(540, 1260, "SOUVENT, C’EST CE JOUR-LÀ", W, "encre"), au="Souvent")],
  [V("mains", "doux"),
   C("bleu", TI(820, ["La Bourse =", "un immense marché", "de l’occasion"], 92, W), E("jeton", 540, 1300, taille=190, au="marché"), au="Bourse", delai=-.3)],
  [V("cours", "nuit", question_au="pourquoi"),
   V("raison", "clair", "Parce", numero=1, icone="jetons", lignes=["Cours haut =", "actions neuves", "vendues plus cher"], accent=2, texte_au="permet", delai=-.1),
   V("raison", "doux", "Et", numero=2, icone="paie", lignes=["Une partie de la paie", "en actions"], accent=1, texte_au="partie")],
  [V("predateur", "nuit", acheteur_au="attirer", entier_au="toute"), V("opa", "bleu", "Ça", sigle_au="OPA", partie_au="partie", impacts=["OPA"])],
  [ENV("financer", ["Tu crois financer", "l’entreprise", "en achetant", "son action ?"]), ABO("PARTIE 2 : L’OPA")]])
# ------------------------------------------------------------------ 02
VID["recit-02-opa"] = dict(
 titre="On te propose 26 € pour ton action à 20 € : c'est une OPA", couv=["TON ACTION VAUT 20 € ?", "ON T'EN PROPOSE 26", "POURQUOI CE CADEAU ?"],
 accroche="Ton action vaut 20 €. Quelqu'un en propose 26, à toi et à tous les autres. Ce n'est pas un cadeau : c'est une OPA.",
 mots=["OPA", "offre publique d'achat", "prime", "AMF", "actionnaire", "Bourse"],
 sources=["Exemple fictif : action à 20 €, offre à 26 € (prime de 30 %).", "Règlement général AMF, livre II, titre III « Offres publiques d'acquisition » (art. 231-8 et suivants) : dépôt du projet d'offre auprès de l'AMF, décision de conformité, ouverture de l'offre.",
          "Règlement général AMF, titre VI « Expertise indépendante », art. 261-1 : cas de désignation d'un expert indépendant (d'où « souvent »)."],
 vues=[
  [C("nuit", E("telephone", 540, 1040, lignes=["20 €", "ton action"])),
   C("nuit", SI(300, 1420, 1.1, "bleu", mallette=True), GR(690, 1000, "26 €", 190, W, bloc="bleu", au="26"), PI(690, 1130, "SON OFFRE", W, "encre", au="26", delai=.3), au="Un", impacts=["26"]),
   C("clair", *[SI(170 + i * 247, 1250, .72, ["blanc", "doux", "pale", "blanc"][i]) for i in range(4)], *[PI(170 + i * 247, 880, "26 €", "bleu", W, 40, delai=.25 + i * .22) for i in range(4)], PI(540, 1400, "LA MÊME OFFRE POUR TOUS", taille=38, au="tous"), au="toi")],
  [V("opa", "bleu", sigle_au="d'achat", impacts=["d'achat"]),
   C("nuit", E("jeton", 540, 760, taille=200), E("coche", 660, 660, ok=False, au="pas", r=60), E("immeuble", 540, 1500, e=.72, au="Il~2"), PI(540, 940, "IL VEUT TOUT", W, "encre", 44, au="toute"), au="Il")],
  [C("clair", CA(640, "EN BOURSE", "20 €", taille=80, h=200), CA(880, "SON OFFRE", "26 €", taille=80, h=200, couleur="bleu", au="6"), GR(540, 1340, "+ 6 €", 190, "bleu", au="plus")),
   C("doux", SI(540, 1150, 1.0), E("billet", 540, 1330, valeur="26", e=1.1), TI(640, ["Il faut te donner", "envie de vendre"], 80, accent=1), au="Parce"),
   C("nuit", GR(540, 880, "LA PRIME", 150, W), GR(540, 1260, "+ 30 %", 260, W, bloc="bleu", au="30"), au="Ce", impacts=["30"])],
  [C("clair", E("document", 160, 620, titre="PROJET D’OFFRE", lignes=["Prix : 26 € par action", "Pour toutes les actions"], l=760, h=440, jusqu_a="gendarme"),
     E("document", 160, 620, titre="PROJET D’OFFRE", lignes=["Prix : 26 € par action", "Pour toutes les actions"], l=760, h=440, tampon="DÉPOSÉ", au="gendarme", pop=False),
     PI(540, 1200, "LE GENDARME DE LA BOURSE", taille=40, au="gendarme"), PI(540, 1300, "AUTORITÉ DES MARCHÉS FINANCIERS", "bleu", W, 32, au="l'Autorité")),
   C("doux", SI(540, 1100, 1.0, "pale"), PI(540, 640, "L’EXPERT INDÉPENDANT"), CA(1200, "SA QUESTION", "Le prix est-il équitable ?", au="prix"), PIN(800, 800, au="prix"), au="Souvent")],
  [C("nuit", PI(540, 700, "L’OFFRE EST OUVERTE", W, "encre", 44), E("barre", 140, 900, l=800, h=110, part=1.0, txt="QUELQUES SEMAINES")),
   C("clair", PI(540, 640, "C’EST TOI QUI DÉCIDES", "bleu", W, 44), CA(800, "CHOIX 1", "Vendre à 26 €", au="vendre", h=200, taille=70), CA(1060, "CHOIX 2", "Garder tes actions", au="garder", h=200, taille=70), au="toi")],
  [C("nuit", PI(540, 680, "SAUF DANS UN CAS…", W, "encre", 44), E("barre", 140, 900, l=800, h=110, part=.93, txt="PRESQUE TOUS ONT VENDU", au="quand"), PIN(950, 800, au="quand"), PI(540, 1260, "PARTIE 3", "bleu", W, 64, au="partie"))],
  [ENV("quelqu'un", ["On te propose", "26 € pour", "une action", "à 20 € ?"], vig="26 €"), ABO("PARTIE 3 : PEUX-TU DIRE NON ?")]])
# ------------------------------------------------------------------ 03
VID["recit-03-retrait-obligatoire"] = dict(
 titre="Tu refuses de vendre tes actions : on peut t'y obliger", couv=["TU REFUSES DE VENDRE ?", "ON PEUT T'Y OBLIGER", "LA RÈGLE DES 10 %"],
 accroche="Tu as dit non à l'offre, tu gardes tes actions… et un matin elles ne sont plus sur ton compte. C'est légal : voici la règle des 10 %.",
 mots=["retrait obligatoire", "OPA", "actionnaire minoritaire", "AMF", "Bourse"],
 sources=["Code monétaire et financier, art. L. 433-4 II, modifié par la loi Pacte du 22 mai 2019 : retrait obligatoire si les minoritaires ne détiennent pas plus de 10 % du capital et des droits de vote.",
          "Règlement général AMF, art. 237-1 et suivants (retrait obligatoire) et art. 261-1 (expertise indépendante) — À VÉRIFIER par l'agent Contrôle : cas exacts où l'expert est requis (formulé « dans ces opérations »).",
          "Contestation du prix : observations auprès de l'AMF et recours devant la cour d'appel de Paris — voir aktior.com/apprendre/contester-offre-publique."],
 vues=[
  [C("nuit", CA(700, "L’OFFRE", "26 € par action", h=200, taille=70), E("coche", 540, 1120, ok=False, r=110, au="non"), impacts=["non"]),
   C("clair", E("telephone", 540, 1040, lignes=["3 actions", "à toi"]), au="Tu~2"),
   C("nuit", E("telephone", 540, 1040, lignes=["0", "action"], jeton=False), PIN(820, 640, delai=.3), au="Et")],
  [C("clair", E("billet", 540, 1000, valeur="26", e=2.2), PI(540, 660, "À LA PLACE", taille=44)),
   C("nuit", GR(540, 900, "VENTE", 200, W), GR(540, 1140, "FORCÉE", 200, W, bloc="rouge", delai=.25), PI(440, 1380, "LÉGAL", "vert", W, 56, au="légal"), E("coche", 700, 1380, au="légal", r=50), au="On", impacts=["On"])],
  [C("nuit", PI(540, 660, "LA RÈGLE", W, "encre", 44), GR(540, 1140, "10 %", 380, W, au="chiffre", delai=.4), impacts=["10"]),
   C("clair", PI(540, 640, "APRÈS L’OFFRE"), E("barre", 140, 800, l=800, h=120, part=.9, txt="L’ACHETEUR"), PI(600, 1010, "LES AUTRES : 10 % OU MOINS", "rouge", W, 36, au="restants"),
     TI(1180, ["du capital", "et des droits de vote"], 70, accent=-1, au="capital"), au="Si"),
   C("doux", SI(270, 1380, 1.1, "bleu", mallette=True), *[dict(t="jeton", x=820, y=820 + i * 170, taille=130, vol=dict(a=[300, 980], au="racheter", delai=i * .15, duree=.8)) for i in range(3)], PI(540, 640, "D’OFFICE", "encre", W, 56, au="d'office"), au="l'acheteur")],
  [C("bleu", TI(940, ["le retrait", "obligatoire"], 130, W)),
   C("clair", E("jeton", 300, 900, taille=180, vol=dict(a=[1300, 700], au="partent", duree=.7)), PI(300, 1080, "TES ACTIONS PARTENT"), E("billet", 760, 900, valeur="26", e=1.2, au="l'argent"), PI(760, 1080, "L’ARGENT ARRIVE", "vert", W, au="l'argent"), au="Tes"),
   C("nuit", E("immeuble", 540, 1460, terne=True), PI(540, 660, "ELLE QUITTE LA BOURSE", "rouge", W, 44, delai=.3), au="l'entreprise")],
  [C("nuit", PIN(540, 700), GR(540, 1140, "LE PRIX", 210, W, bloc="bleu", au="prix"), impacts=["prix"]),
   C("clair", CA(700, "UN EXPERT INDÉPENDANT", "donne son avis sur le prix", h=200, taille=54), CA(980, "LE GENDARME DE LA BOURSE", "examine le dossier", au="gendarme", h=200, taille=54), au="Dans")],
  [C("doux", E("document", 160, 640, titre="LE PRIX PROPOSÉ", lignes=["Est-il vraiment juste ?"], l=760, h=420, jusqu_a="contester"),
     E("document", 160, 640, titre="LE PRIX PROPOSÉ", lignes=["Est-il vraiment juste ?"], l=760, h=420, tampon="CONTESTÉ", couleur_tampon="rouge", au="contester", pop=False)),
   C("clair", *[SI(250 + i * 290, 1250, .85, ["blanc", "pale", "blanc"][i]) for i in range(3)], PI(540, 700, "DES ACTIONNAIRES LE FONT", taille=40), PI(540, 1400, "À SUIVRE", "bleu", W, 56, au="autre"), au="Des")],
  [ENV("forcer", ["On ne peut pas", "te forcer", "à vendre ?", "Si."], vig="10 %"), ABO("À SUIVRE : CONTESTER LE PRIX")]])
# ------------------------------------------------------------------ 04
def camp(x0, n, coul, dx=150, y=980, e=.5): return [SI(x0 + i * dx, y, e, coul) for i in range(n)]
VID["recit-04-qui-fixe-le-prix"] = dict(
 titre="Ton action a pris 3 € cette nuit : qui a changé le prix ?", couv=["TON ACTION : + 3 € CETTE NUIT ?", "L'ENTREPRISE DORMAIT", "ALORS QUI FIXE LE PRIX ?"],
 accroche="Hier 50 €, ce matin 53 €. L'entreprise n'a rien fait de la nuit. Alors qui a changé le prix de ton action ?",
 mots=["cours de Bourse", "offre et demande", "action", "Bourse", "investir"],
 sources=["Exemple fictif (50 €, 53 €) : aucun chiffre réel.", "AMF, Épargne info service, « Comment fonctionne la Bourse » : le cours résulte de la confrontation de l'offre et de la demande ; il varie selon les résultats, les annonces et le contexte économique.",
          "Banque de France / La finance pour tous, « Qu'est-ce qui fait varier le cours d'une action ? » : résultats, perspectives, taux d'intérêt, psychologie des marchés."],
 vues=[
  [C("nuit", E("telephone", 540, 1040, lignes=["50 €", "hier soir"])),
   C("nuit", E("telephone", 540, 1040, lignes=["53 €", "ce matin"]), GR(830, 720, "+ 3 €", 110, W, bloc="bleu", au="53"), au="Ce", impacts=["53"]),
   C("nuit", E("immeuble", 540, 1460, terne=True), PI(540, 640, "ELLE A DORMI TOUTE LA NUIT", W, "encre", 36, delai=.3), PIN(800, 800, delai=.5), au="L'entreprise")],
  [C("clair", GR(540, 1000, "QUI ?", 300), PIN(830, 720, delai=.2), jusqu=None),
   C("doux", CA(700, "PAS", "l’entreprise", coche=False, au="Ni", h=190, taille=64), CA(950, "PAS", "la Bourse", coche=False, au="ni~2", h=190, taille=64), PI(540, 620, "PERSONNE NE LE FIXE"), au="Personne"),
   C("clair", *camp(170, 5, "blanc", 185, 1250, .62), PI(540, 700, "UNE FILE D’ATTENTE", "bleu", W, 50), au="Il")],
  [C("clair", *camp(160, 2, "bleu", 190, 1150, .7), PI(255, 1250, "ACHETEURS", "bleu", W), *[dict(s, au="De") for s in camp(730, 2, "blanc", 190, 1150, .7)], PI(825, 1250, "VENDEURS", au="De"), GR(540, 1000, "↔", 120, au="De")),
   C("doux", *camp(110, 4, "bleu", 125, 900, .42), *camp(900, 1, "blanc", 125, 900, .42), PI(300, 960, "4 ACHETEURS", "bleu", W, 30), PI(900, 960, "1 VENDEUR", taille=30),
     E("courbe", 100, 1030, l=880, h=360, sens="hausse", couleur="vert", titre="LE PRIX"), GR(540, 1500, "LE PRIX MONTE", 84, "vert", au="prix", delai=-.1), au="Plus")],
  [C("clair", *camp(180, 1, "bleu", 125, 900, .42), *camp(560, 4, "blanc", 125, 900, .42), PI(180, 960, "1 ACHETEUR", "bleu", W, 30), PI(750, 960, "4 VENDEURS", taille=30),
     E("courbe", 100, 1030, l=880, h=360, sens="baisse", couleur="rouge", titre="LE PRIX"), GR(540, 1500, "LE PRIX BAISSE", 84, "rouge", au="prix", delai=-.1)),
   C("doux", E("boutique", 540, 1300, e=1.2, enseigne="MARCHÉ"), PI(540, 640, "COMME PARTOUT", taille=44), au="Comme")],
  [C("nuit", GR(540, 1000, "POURQUOI ?", 150, W), PIN(540, 740, delai=.2)),
   C("clair", CA(620, "1", "Les résultats", h=170, taille=64), CA(820, "2", "Une annonce", au="Une", h=170, taille=64), CA(1020, "3", "Les taux d’intérêt", au="taux", h=170, taille=64), au="Les"),
   C("nuit", TI(900, ["Et parfois…", "l’humeur", "du jour"], 110, W, accent=1), au="Et~2")],
  [C("clair", E("courbe", 100, 640, sens="zigzag", titre="SUR UN JOUR"), PI(540, 1260, "UN AVIS, RIEN DE PLUS", taille=40, au="avis")),
   C("doux", E("courbe", 100, 640, sens="hausse", titre="SUR DES ANNÉES"), PI(540, 1260, "LE PRIX SUIT LES BÉNÉFICES", "bleu", W, 38, au="bénéfices"), au="Sur~2"),
   C("nuit", TI(820, ["ce prix ×", "toutes les actions"], 90, W), GR(540, 1260, "= ?", 240, W, bloc="bleu", au="chiffre"), PI(540, 1440, "PARTIE 2", W, "bleu", 56, au="partie"), au="Mais")],
  [ENV("dix", ["Tu regardes", "ton action", "10 fois", "par jour ?"], vig="+ 3 €"), ABO("PARTIE 2 : LE CHIFFRE ÉNORME")]])
# ------------------------------------------------------------------ 05
VID["recit-05-capitalisation"] = dict(
 titre="« Cette entreprise vaut 2 milliards » : personne ne les a comptés", couv=["« ELLE VAUT 2 MILLIARDS » ?", "PERSONNE N'A COMPTÉ", "C'EST UNE MULTIPLICATION"],
 accroche="« Cette entreprise vaut 2 milliards en Bourse. » Personne n'a compté ces milliards : c'est une multiplication. Et elle change à chaque vente.",
 mots=["capitalisation boursière", "valeur", "prix", "Bourse", "action"],
 sources=["Exemple fictif (boulangerie de 100 actions à 1 000 €, 2 milliards) : aucun chiffre réel.", "AMF, lexique, « Capitalisation boursière » : valeur de marché d'une société, égale au nombre d'actions multiplié par le cours."],
 vues=[
  [C("nuit", E("document", 160, 660, titre="LE JOURNAL", lignes=["Cette entreprise vaut", "*2 milliards d’euros", "en Bourse."], l=760, h=480)),
   C("nuit", E("pieces", 280, 1150, n=5, e=1.3), E("pieces", 540, 1150, n=8, e=1.3), E("pieces", 800, 1150, n=6, e=1.3), PIN(540, 700, delai=.2), GR(540, 1420, "PERSONNE", 150, W, bloc="bleu", au="Personne"), au="Mais", impacts=["Personne"])],
  [C("clair", *[E("jeton", 340 + i * 200, 760, taille=150) for i in range(3)], PI(540, 900, "LE NOMBRE D’ACTIONS", au="nombre"), GR(540, 1090, "×", 170, "bleu", au="multiplié"), E("billet", 540, 1230, e=1.2, au="prix"), PI(540, 1380, "LE PRIX D’UNE SEULE", au="prix"))],
  [C("doux", E("boutique", 540, 1250, e=1.2)),
   C("clair", E("grille100", 190, 620, cote=700), PI(540, 1410, "100 ACTIONS", taille=50, delai=.5), au="découpée"),
   C("clair", E("grille100", 190, 620, cote=700, surligne=1, anime=False), PI(540, 1410, "LA DERNIÈRE VENDUE : 1 000 €", "bleu", W, 38), au="La"),
   C("nuit", TI(780, ["100 × 1 000 €"], 110, W), GR(540, 1180, "100 000 €", 190, W, bloc="bleu", au="vaut"), PI(540, 1340, "LA BOULANGERIE ENTIÈRE", W, "encre", au="vaut", delai=.3), au="Donc", impacts=["vaut"])],
  [C("clair", E("jeton", 540, 820, taille=220), GR(540, 1230, "1 100 €", 200, "bleu", au="1"), PI(540, 1360, "UNE SEULE ACTION VENDUE", au="1", delai=.3)),
   C("nuit", E("boutique", 540, 1480, e=.8), GR(540, 860, "110 000 €", 180, W, bloc="bleu", au="vaut"), PI(540, 1000, "SANS UN PAIN DE PLUS", W, "encre", 40, au="Sans"), au="D'un", impacts=["vaut"]),
   C("doux", E("jeton", 540, 820, taille=220), GR(540, 1230, "900 €", 200, "rouge", au="900"), au="Et"),
   C("nuit", E("boutique", 540, 1480, e=.8), GR(540, 860, "90 000 €", 180, W, bloc="rouge", au="90"), PI(540, 1000, "EN UNE SEULE VENTE", W, "encre", 40, au="vente"), au="ne", impacts=["90"])],
  [C("bleu", TI(900, ["la capitalisation", "boursière"], 110, W, au="nom", delai=.15), PI(540, 700, "CE CHIFFRE A UN NOM", W, "bleu", 40)),
   C("clair", CA(640, "CE N’EST PAS", "l’argent en caisse", coche=False, h=190, taille=60), CA(880, "IL OUBLIE", "les dettes", au="oublie", h=190, taille=60), CA(1120, "IL CHANGE", "à chaque échange", au="change", h=190, taille=60), au="Ce~2")],
  [C("nuit", GR(540, 860, "UN PRIX", 180, W), GR(540, 1160, "≠ UNE VALEUR", 130, W, bloc="bleu", au="Pas"), impacts=["Pas"]),
   C("clair", PI(250, 640, "PRIX"), E("barre", 140, 700, l=800, h=90, part=.5, couleur="encre"), PI(250, 850, "VALEUR", "bleu", W), E("barre", 140, 910, l=800, h=90, part=.85),
     PI(250, 1100, "PRIX", au="D'autres"), E("barre", 140, 1160, l=800, h=90, part=.85, couleur="encre", au="D'autres"), PI(250, 1310, "VALEUR", "bleu", W, au="D'autres"), E("barre", 140, 1370, l=800, h=90, part=.4, au="D'autres"), au="Certaines"),
   C("doux", SI(540, 1380, 1.0, "pale"), PIN(760, 1000, delai=.3), TI(700, ["Chercher", "la différence"], 110, accent=1), au="Les")],
  [ENV("confond", ["Un prix,", "ce n’est pas", "une valeur."], vig="prix"), ABO("À SUIVRE : LE DIVIDENDE")]])
# ------------------------------------------------------------------ 06
VID["recit-06-dividende"] = dict(
 titre="Tu touches un dividende : ton action baisse le même jour", couv=["TU TOUCHES 50 € ?", "TON ACTION PERD 50 €", "ALORS TU AS GAGNÉ QUOI ?"],
 accroche="Ton action te verse 50 €. Le même jour, elle perd 50 € en Bourse. Le dividende n'est pas un cadeau : voilà pourquoi.",
 mots=["dividende", "action", "détachement", "assemblée générale", "Bourse"],
 sources=["Exemple fictif (action à 1 000 €, dividende de 50 €) : aucun chiffre réel.", "AMF, Épargne info service, « Les actions » : le dividende est la part du bénéfice distribuée aux actionnaires ; il n'est pas garanti.",
          "Code de commerce, art. L. 232-12 : l'assemblée générale détermine la part des bénéfices attribuée sous forme de dividendes, après approbation des comptes.",
          "Détachement du dividende : le cours est ajusté du montant du dividende le jour du détachement (Euronext, règles de marché ; AMF, lexique) — d'où « environ »."],
 vues=[
  [C("nuit", E("telephone", 540, 1040, lignes=["+ 50 €", "dividende reçu"], jeton=False), E("billet", 540, 760, e=1.3)),
   C("nuit", E("courbe", 100, 640, pts=[.2, .22, .18, .2, .2, .75, .74, .77, .75, .76], couleur="rouge", titre="TON ACTION, LE MÊME JOUR", duree=1.0), GR(540, 1340, "− 50 €", 220, W, bloc="rouge", au="perd"), au="Le", impacts=["perd"]),
   C("clair", GR(540, 900, "+ 50 − 50", 170), GR(540, 1200, "= ?", 260, "bleu", delai=.3), PIN(820, 1000, delai=.5), au="Tu")],
  [C("clair", E("immeuble", 540, 1440, e=.9), E("pieces", 900, 1000, n=5, vol=dict(a=[540, 1300], au="gagne", duree=.8, disparait=True), au="gagne", delai=-.3), PI(540, 640, "ELLE GAGNE DE L’ARGENT", au="gagne")),
   C("doux", E("pieces", 290, 1050, n=6, e=1.2), PI(290, 1180, "POUR INVESTIR"), E("pieces", 790, 1050, n=3, e=1.2, au="reste"), PI(790, 1180, "AUX ACTIONNAIRES", "bleu", W, 30, au="reste"), GR(540, 1000, "+", 120, au="reste"), au="Elle"),
   C("bleu", TI(1000, ["le dividende"], 140, W), au="C'est", impacts=["C'est"])],
  [C("nuit", GR(540, 1000, "QUI DÉCIDE ?", 130, W), PIN(540, 740, delai=.2)),
   C("clair", *[SI(170 + i * 247, 1250, .72, ["blanc", "doux", "pale", "blanc"][i]) for i in range(4)], PI(540, 760, "LES ACTIONNAIRES", "bleu", W, 54), au="Les"),
   C("doux", E("document", 160, 640, titre="ASSEMBLÉE GÉNÉRALE", lignes=["Dividende proposé :", "*50 € par action"], l=760, h=460, jusqu_a="votent"),
     E("document", 160, 640, titre="ASSEMBLÉE GÉNÉRALE", lignes=["Dividende proposé :", "*50 € par action"], l=760, h=460, tampon="VOTÉ", au="votent", pop=False), PI(540, 1240, "CHAQUE ANNÉE", au="chaque"), au="Ils")],
  [C("clair", E("immeuble", 380, 1440, e=.9), E("pieces", 380, 1300, n=4, vol=dict(a=[860, 1050], au="sort", duree=.8)), PI(540, 640, "L’ARGENT SORT DE LA CAISSE", taille=38), PI(600, 1500, "ELLE VAUT UN PEU MOINS", "rouge", W, 34, au="Elle")),
   C("nuit", GR(540, 800, "1 000 €", 170, W), GR(540, 1020, "− 50 €", 170, W, bloc="rouge", au="50"), GR(540, 1340, "≈ 950 €", 220, W, bloc="bleu", au="950"), au="Une", impacts=["950"])],
  [C("doux", TI(900, ["Pas plus riche", "ce jour-là"], 110, accent=0)),
   C("clair", E("jeton", 290, 880, taille=200), PI(290, 1070, "ACTION : − 50 €", "rouge", W, 36, au="moins"), E("billet", 780, 880, e=1.2), PI(780, 1070, "ARGENT : + 50 €", "vert", W, 36, au="plus~2"),
     E("fleche", de=[430, 880], a=[620, 880], au="changé"), PI(540, 1300, "TU AS CHANGÉ DE POCHE", taille=44, au="poche"), au="Tu~2")],
  [C("nuit", TI(900, ["Rien n’est", "promis"], 150, W, accent=1)),
   C("clair", E("billet", 230, 950, valeur="50", e=1.05), PI(230, 1090, "UNE BONNE ANNÉE", taille=26), E("billet", 540, 950, valeur="20", e=1.05, au="baisse"), PI(540, 1090, "IL BAISSE", taille=26, au="baisse"),
     E("billet", 850, 950, valeur="0", e=1.05, au="disparaît"), E("coche", 850, 1100, ok=False, au="disparaît"), au="Une")],
  [ENV("cadeau", ["Le dividende,", "un cadeau ?", "Pas vraiment."], vig="50 €"), ABO("À SUIVRE : GAGNER QUAND ÇA BAISSE")]])
# ------------------------------------------------------------------ 07
def duo(etape, txt, coul_d="pale", lab_d="LE PRÊTEUR"):
    return [PI(540, 640, f"{etape} · {txt}", "bleu", W, 46), SI(250, 1400, 1.0), PI(250, 1490, "TOI", taille=30), SI(830, 1400, 1.0, coul_d), PI(830, 1490, lab_d, taille=30)]
VID["recit-07-vente-a-decouvert"] = dict(
 titre="Vendre une action que tu n'as pas : la vente à découvert", couv=["GAGNER QUAND ÇA BAISSE ?", "EN VENDANT CE QUE TU N'AS PAS", "LE PIÈGE EST À LA FIN"],
 accroche="Tu penses qu'une action va baisser ? Tu peux gagner quand même, en vendant une action que tu n'as pas. Mais le piège est sérieux.",
 mots=["vente à découvert", "short", "action", "Bourse", "risque"],
 sources=["Exemple fictif (100 €, 70 €, 150 €) : aucun chiffre réel ; frais d'emprunt mentionnés sans les chiffrer.", "AMF, « La vente à découvert » (amf-france.org) : vendre un titre que l'on ne détient pas, emprunté, en vue de le racheter plus tard ; le vendeur gagne si le cours baisse, la perte potentielle est illimitée si le cours monte.",
          "Volkswagen, octobre 2008 : voir les sources de la partie 2 (recit-08)."],
 vues=[
  [C("nuit", E("courbe", 100, 660, sens="baisse", couleur="rouge"), PIN(880, 1000, delai=1.0)),
   C("nuit", E("billet", 540, 960, e=2.0), PI(540, 1260, "GAGNER QUAND ÇA BAISSE", W, "encre", 42, delai=.2), au="Tu~2"),
   C("clair", E("jeton", 540, 940, taille=300, opacite=.3), PIN(700, 780, delai=.2), PI(540, 1260, "UNE ACTION QUE TU N’AS PAS", taille=40, delai=.3), au="En")],
  [C("bleu", TI(940, ["la vente", "à découvert"], 130, W)),
   C("clair", *duo(1, "TU EMPRUNTES"), E("jeton", 830, 960, taille=150, vol=dict(a=[250, 960], au="empruntes", duree=.8)), au="Quatre"),
   C("doux", *duo(2, "TU VENDS", "bleu", "UN ACHETEUR"), E("jeton", 250, 960, taille=150, vol=dict(a=[830, 960], au="vends", duree=.8)), E("billet", 830, 960, valeur="100", vol=dict(a=[250, 960], au="vends", delai=.5, duree=.8, arc=-120), au="vends", delai=.45), au="vends", delai=-.5),
   C("clair", *duo(3, "TU RACHÈTES", "bleu", "UN VENDEUR"), E("jeton", 830, 960, taille=150, vol=dict(a=[250, 960], au="rachètes", duree=.8)), E("billet", 250, 960, valeur="70", vol=dict(a=[830, 960], au="rachètes", delai=.1, duree=.8, arc=-120, disparait=False), jusqu_a=None), au="Plus"),
   C("doux", *duo(4, "TU RENDS"), E("jeton", 250, 960, taille=150, vol=dict(a=[830, 960], au="rends", duree=.8)), E("coche", 830, 780, au="rends", delai=.9), au="Et")],
  [C("clair", PI(540, 640, "SI LE PRIX BAISSE", "vert", W, 46), E("courbe", 100, 720, l=880, h=440, sens="baisse", couleur="vert", titre="LE PRIX", duree=.9, jusqu_a="Prix"), CA(760, "PRIX DE VENTE", "100 €", au="vente", h=190, taille=76), CA(1000, "PRIX DE RACHAT", "70 €", au="rachat", h=190, taille=76), GR(540, 1440, "+ 30 €", 200, W, bloc="vert", au="30"), impacts=["30"])],
  [C("nuit", PI(540, 640, "SI LE PRIX MONTE", "rouge", W, 46), E("courbe", 100, 720, l=880, h=440, sens="hausse", couleur="rouge", titre="LE PRIX", duree=.9, jusqu_a="Prix"), CA(760, "PRIX DE VENTE", "100 €", au="vente", h=190, taille=76), CA(1000, "PRIX DE RACHAT", "150 €", au="rachat", h=190, taille=76), GR(540, 1440, "− 50 €", 200, W, bloc="rouge", au="perds"), impacts=["perds"])],
  [C("nuit", GR(540, 1000, "LE PIÈGE", 200, W, bloc="rouge"), impacts=["piège"]),
   C("clair", E("courbe", 100, 640, pts=[.2, .3, .28, .45, .5, .65, .7, .85, .92, 1.0], couleur="encre", titre="ELLE NE DESCEND PAS SOUS 0 €"), PI(540, 1240, "PLANCHER : 0 €", taille=44, au="zéro"), PI(540, 1360, "TON GAIN EST LIMITÉ", "vert", W, 44, au="gain"), au="Une"),
   C("nuit", E("courbe", 100, 640, pts=[.95, .9, .85, .75, .7, .55, .45, .3, .15, 0], couleur="rouge", titre="ELLE PEUT MONTER SANS LIMITE"), PI(540, 1240, "PAS DE PLAFOND", W, "encre", 44, au="sans"), GR(540, 1440, "TA PERTE AUSSI", 100, W, bloc="rouge", au="perte"), au="Mais", impacts=["perte"])],
  [C("nuit", GR(540, 1080, "2008", 340, W)),
   C("bleu", E("voiture", 540, 1150, e=1.3), PI(540, 660, "UNE SEULE ACTION", W, "bleu", 44), GR(540, 1400, "Volkswagen", 130, W, au="Volkswagen"), PI(540, 1500, "PARTIE 2", W, "bleu", 50, au="partie"), au="sur")],
  [ENV("gagne", ["On ne gagne", "que quand", "ça monte ?", "Non."], vig="− 50 €"), ABO("PARTIE 2 : VOLKSWAGEN 2008")]])
# ------------------------------------------------------------------ 08
VID["recit-08-volkswagen-2008"] = dict(
 titre="2008 : le jour où Volkswagen a valu plus cher que tout le monde", couv=["210 € LE VENDREDI", "1 005 € LE MARDI", "VOLKSWAGEN, OCTOBRE 2008"],
 accroche="Octobre 2008 : en trois séances, l'action Volkswagen passe de 210 € à 1 005 €. Pendant quelques heures, c'est l'entreprise la plus chère du monde.",
 mots=["Volkswagen", "Porsche", "vente à découvert", "short squeeze", "histoire de la Bourse", "2008"],
 sources=["Porsche SE, communiqué du 26/10/2008 : 42,6 % des actions ordinaires Volkswagen + 31,5 % via des options réglées en numéraire, soit 74,1 % (repris par Risk.net).",
          "Risk.net : cours de 210,52 € fin de semaine précédente, plus haut à 1 005,01 € le 28/10/2008, clôture à 512 € le 29/10/2008 après l'annonce par Porsche de la cession de jusqu'à 5 % des actions.",
          "Reuters, 30/10/2008 : moins de 6 % des actions restaient sur le marché ; NBC/Reuters, 28/10/2008 : capitalisation de 296 Md€ au plus haut, plus que celle d'Exxon Mobil.",
          "The Times et Forbes, 30/10/2008 : clôture à 471 € le lundi 27/10/2008.", "AMF, « La vente à découvert » : perte potentiellement illimitée."],
 vues=[
  [C("nuit", GR(540, 860, "OCTOBRE 2008", 120, W), E("voiture", 540, 1300, e=1.2, delai=.2)),
   C("nuit", TI(760, ["L’entreprise", "la plus chère", "du monde"], 110, W, accent=1), GR(540, 1360, "N° 1", 200, W, bloc="bleu", au="monde"), au="devient", impacts=["monde"]),
   C("bleu", E("voiture", 540, 1100, e=1.3), GR(540, 1380, "Volkswagen", 140, W, delai=.15), au="C'est")],
  [C("clair", CA(640, "VENDREDI", "210 €", h=200, taille=84), CA(880, "LUNDI", "471 €", au="lundi", h=200, taille=84), CA(1120, "MARDI MATIN", "1 005 €", au="mardi", h=200, taille=84, couleur="bleu")),
   C("nuit", E("courbe", 100, 640, pts=[.95, .94, .95, .93, .94, .92, .93, .6, .58, .02], titre="L’ACTION VOLKSWAGEN", duree=1.0), GR(540, 1340, "1 005 €", 220, W, bloc="bleu", au="1"), au="elle~2", impacts=["1"])],
  [C("nuit", GR(540, 1000, "POURQUOI ?", 150, W), PIN(540, 740, delai=.2)),
   C("clair", PI(540, 640, "LE DIMANCHE", taille=44), E("barre", 140, 800, l=800, h=120, part=.741, txt="PORSCHE : 74,1 %", au="74"), PI(540, 1020, "EN ACTIONS ET EN OPTIONS", taille=36, au="actions"), E("voiture", 540, 1420, e=.9, opacite=.9), au="Le"),
   C("doux", PI(540, 640, "CE QUI RESTE SUR LE MARCHÉ", taille=38), E("barre", 140, 800, l=800, h=120, part=.06, couleur="encre"), GR(540, 1260, "< 6 %", 320, "bleu", au="6"), au="Sur", impacts=["6"])],
  [C("nuit", GR(540, 1000, "PROBLÈME", 170, W, bloc="rouge"), impacts=["Problème"]),
   C("clair", *[SI(250 + i * 290, 1250, .85, ["blanc", "pale", "blanc"][i]) for i in range(3)], PI(540, 700, "DES FONDS", taille=44), PI(540, 1400, "ONT VENDU À DÉCOUVERT", "rouge", W, 44, au="vendu"), au="beaucoup"),
   C("doux", *[E("jeton", 300 + i * 240, 860, taille=170, opacite=.35) for i in range(3)], PI(540, 1050, "ACTIONS EMPRUNTÉES", taille=44), PI(540, 1250, "À RENDRE", "rouge", W, 70, au="rendre"), au="Ils")],
  [C("clair", *[SI(150 + i * 150, 1250, .6, "blanc", vol=dict(a=[330 + i * 110, 1250], au="Tous", duree=.6, arc=0), pop=False) for i in range(4)], E("jeton", 880, 980, taille=170), PI(540, 640, "IL FAUT LES RACHETER", taille=40), PI(400, 1400, "TOUS EN MÊME TEMPS", "bleu", W, 40, au="Tous"), PI(820, 820, "PRESQUE PLUS RIEN", "rouge", W, 30, au="presque")),
   C("nuit", E("courbe", 100, 640, pts=[.95, .93, .9, .85, .75, .6, .42, .25, .1, 0], couleur="bleu", titre="LE PRIX", duree=1.0), GR(540, 1340, "IL S’ENVOLE", 150, W, delai=.5), au="Alors")],
  [C("clair", E("document", 160, 640, titre="PORSCHE · LE MERCREDI", lignes=["Annonce céder jusqu’à", "*5 % des actions"], l=760, h=440)),
   C("nuit", E("courbe", 100, 640, pts=[.05, .02, .08, .5, .56, .52, .55, .53, .54, .54], couleur="rouge", titre="LE COURS RETOMBE", duree=1.0), GR(540, 1340, "512 €", 240, W, au="512"), au="Le~2")],
  [C("nuit", PI(540, 640, "LA LEÇON", W, "encre", 44), TI(840, ["À découvert,", "la perte n’a pas", "de plafond"], 100, W, accent=2)),
   ENV("ami", ["210 € vendredi.", "1 005 € mardi.", "Volkswagen,", "2008."], au="Envoie", vig="2008"), ABO("D’AUTRES HISTOIRES DE BOURSE")]])
# ------------------------------------------------------------------ 09
VID["recit-09-pagesjaunes"] = dict(
 titre="Ils ont racheté PagesJaunes. C'est PagesJaunes qui a payé.", couv=["ILS RACHÈTENT L'ENTREPRISE", "ET C'EST ELLE QUI PAIE", "PAGESJAUNES, 2006"],
 accroche="2006 : deux acheteurs prennent le contrôle de PagesJaunes. Un mois plus tard, l'entreprise s'endette de 2,35 milliards pour verser un dividende. Voici le montage.",
 mots=["PagesJaunes", "LBO", "KKR", "Goldman Sachs", "histoire de la Bourse", "dette"],
 sources=["Aktior, Les grandes manœuvres — PagesJaunes ép. 1 (faits vérifiés le 11/09/2026) : https://www.aktior.com/decryptages/grandes-manoeuvres-pagesjaunes-1-le-montage",
          "Cession du 11/10/2006 par France Télécom de 150 546 830 actions PagesJaunes (54 %) à 22 € à Médiannuaire (KKR et Goldman Sachs), environ 3,3 Md€.",
          "Dividende exceptionnel de 9 € par action payé le 24/11/2006, financé par un emprunt de 2,35 Md€ de PagesJaunes.",
          "Modèle économique (annuaires financés par les annonceurs professionnels ; « recettes régulières, peu d'investissements ») : document de référence 2006 de PagesJaunes Groupe — À VÉRIFIER par l'agent Contrôle sur le document."],
 vues=[
  [C("nuit", SI(230, 1420, .95, "bleu", mallette=True), E("immeuble", 700, 1440, e=.85), PI(540, 640, "ILS RACHÈTENT", W, "encre", 44)),
   C("nuit", E("document", 160, 660, titre="LA NOTE", lignes=["Rachat de l’entreprise", "*Payé en partie par…", "*l’entreprise"], l=760, h=500), PIN(880, 700, delai=.4), au="Et")],
  [C("clair", PI(540, 720, "OCTOBRE", taille=50), GR(540, 1120, "2006", 340)),
   C("doux", E("annuaire", 540, 1000, e=1.5), PI(540, 1440, "PAGESJAUNES", taille=56, delai=.2), au="PagesJaunes"),
   C("clair", E("boutique", 320, 1300, e=.8, enseigne="PLOMBIER"), E("annuaire", 830, 1100, e=.7), E("pieces", 320, 1050, n=3, vol=dict(a=[830, 1000], au="paient", duree=.8)), PI(540, 640, "LES ARTISANS PAIENT", "bleu", W, 44, au="paient"), au="Les")],
  [C("clair", CA(700, "RECETTES", "régulières", coche=True, h=200, taille=70), CA(960, "INVESTISSEMENTS", "faibles", coche=True, au="peu", h=200, taille=70)),
   C("nuit", SI(290, 1380, 1.0, "bleu", mallette=True), SI(760, 1380, 1.0, "pale", mallette=True), PI(290, 860, "KKR", W, "encre", 60, au="KKR"), PI(770, 860, "GOLDMAN SACHS", W, "encre", 40, au="Goldman"), PI(540, 640, "DEUX ACHETEURS", "bleu", W, 44), au="Deux")],
  [C("clair", PI(540, 640, "VENDEUR : FRANCE TÉLÉCOM", taille=38), E("barre", 140, 800, l=800, h=120, part=.54, txt="54 % DU CAPITAL"), GR(540, 1260, "22 €", 300, "bleu", au="22"), PI(540, 1400, "PAR ACTION", au="22", delai=.3)),
   C("nuit", PI(540, 720, "ENVIRON", W, "encre", 44), GR(540, 1120, "3,3 Md€", 230, W, bloc="bleu", delai=.2), au="Environ", impacts=["Environ"])],
  [C("doux", PI(540, 640, "UN MOIS PLUS TARD", taille=44), E("annuaire", 540, 1000, e=1.0), E("pieces", 540, 1350, n=4, vol=dict(a=[1300, 1000], au="distribue", duree=.9), au="distribue", delai=-.3)),
   C("nuit", PI(540, 700, "DIVIDENDE EXCEPTIONNEL", "bleu", W, 44), GR(540, 1160, "9 €", 380, W, au="9"), PI(540, 1320, "PAR ACTION", W, "encre", 40, au="9", delai=.3), au="dividende", impacts=["9"]),
   C("nuit", E("document", 160, 660, titre="EMPRUNT", lignes=["Emprunteur : PagesJaunes", "*2,35 milliards d’euros"], l=760, h=440, jusqu_a="emprunte"),
     E("document", 160, 660, titre="EMPRUNT", lignes=["Emprunteur : PagesJaunes", "*2,35 milliards d’euros"], l=760, h=440, tampon="DETTE", couleur_tampon="rouge", au="emprunte", pop=False), au="Pour", impacts=["emprunte"])],
  [C("clair", PI(540, 640, "POUR LES ACHETEURS"), CA(760, "PAYÉS", "22 € par action", au="22", h=200, taille=70), CA(1020, "RÉCUPÉRÉS AUSSITÔT", "9 € par action", au="9", h=200, taille=70, couleur="bleu"), PI(540, 1340, "RESTE : 13 €", "encre", W, 60, au="récupérés", delai=.7)),
   C("bleu", TI(800, ["rachat avec", "effet de levier"], 100, W, au="rachat"), GR(540, 1340, "LBO", 340, W, au="levier", delai=.25), au="Ce", impacts=["LBO"])],
  [C("nuit", PI(540, 640, "RESTE À REMBOURSER", W, "encre", 44), GR(540, 960, "2,35 Md€", 210, W, bloc="rouge", au="dette"), E("annuaire", 540, 1300, e=.7, au="annuaire")),
   ABO("PARTIE 2 : LA DETTE", au="La", bascule=1.6)]])
# ------------------------------------------------------------------ 10
VID["recit-10-une-action"] = dict(
 titre="1 000 € pour un morceau de boulangerie : tu achètes quoi ?", couv=["1 000 € POUR UN MORCEAU", "DE TA BOULANGERIE ?", "CE QUE TU ACHÈTES VRAIMENT"],
 accroche="Ta boulangère te propose un morceau de sa boutique pour 1 000 €. Ce que tu achètes vraiment : une action, deux droits, zéro garantie.",
 mots=["action", "actionnaire", "dividende", "assemblée générale", "débuter en Bourse"],
 sources=["Exemple fictif (boulangerie de 100 000 €, 100 parts) : aucun chiffre réel.", "AMF, « Les actions » (amf-france.org) : une action est un titre de propriété d'une part du capital ; droits au dividende et de vote en assemblée générale ; aucune garantie de capital.",
          "Code de commerce, art. L. 225-122 et L. 22-10-46 : en principe une action = une voix ; droits de vote double possibles (d'où « en général »)."],
 vues=[
  [C("doux", E("boutique", 540, 1300, e=1.2), E("billet", 540, 650, valeur="1 000", e=1.4, au="1")),
   C("nuit", E("boutique", 540, 1480, e=.85), TI(700, ["Tu achètes", "quoi ?"], 140, W, accent=1), PIN(860, 900, delai=.3), au="Tu")],
  [C("clair", E("grille100", 190, 620, cote=700), PI(540, 1410, "100 PARTS ÉGALES", taille=50, au="100")),
   C("nuit", PI(540, 720, "LA BOUTIQUE ENTIÈRE", W, "encre", 44), GR(540, 1120, "100 000 €", 190, W, bloc="bleu", delai=.2), au="Elle"),
   C("clair", E("grille100", 190, 620, cote=700, surligne=1, anime=False), PI(540, 1410, "1 PART = 1 000 €", "bleu", W, 50), au="Chaque")],
  [C("bleu", E("jeton", 540, 820, taille=320), TI(1200, ["1 part =", "1 action"], 120, W)),
   C("clair", SI(540, 1400, 1.1), E("jeton", 900, 760, taille=170, vol=dict(a=[540, 1010], au="achètes", duree=.8)), PI(540, 640, "ACTIONNAIRE", "bleu", W, 60, au="actionnaire"), GR(820, 1250, "1 %", 190, "bleu", au="centième"), au="Tu"),
   C("doux", CA(640, "CE N’EST PAS", "un prêt", coche=False, h=190, taille=64), CA(880, "NI", "un ticket de loterie", coche=False, au="ni", h=190, taille=60), CA(1120, "C’EST", "un titre de propriété", coche=True, au="vrai", h=190, taille=60, couleur="bleu"), au="n'est")],
  [C("nuit", PI(540, 700, "PREMIER DROIT", "bleu", W, 50), TI(960, ["Une part", "des bénéfices"], 120, W, accent=1, delai=.2)),
   C("clair", E("boutique", 300, 1400, e=.7), GR(300, 900, "5 000 €", 110, au="5"), SI(820, 1400, .9), E("billet", 300, 1050, valeur="50", vol=dict(a=[820, 1000], au="touches", duree=.8), au="touches", delai=-.2), PI(820, 880, "TOI : 50 €", "vert", W, 40, au="50"), au="Si"),
   C("bleu", TI(1000, ["le dividende"], 140, W), au="C'est", impacts=["C'est"])],
  [C("nuit", PI(540, 700, "DEUXIÈME DROIT", "bleu", W, 50), TI(1000, ["Une voix"], 190, W, delai=.2)),
   C("clair", *[SI(170 + i * 247, 1250, .72, ["blanc", "doux", "pale", "blanc"][i]) for i in range(4)], PI(540, 700, "UNE FOIS PAR AN", taille=40), PI(540, 1400, "ASSEMBLÉE GÉNÉRALE", "bleu", W, 46, au="assemblée"), au="fois"),
   C("doux", E("jeton", 540, 800, taille=220), TI(1160, ["1 action", "= 1 voix"], 130, accent=1), PI(540, 1460, "EN GÉNÉRAL", taille=36), au="En~2")],
  [C("nuit", TI(900, ["Rien n’est", "garanti"], 150, W, accent=1)),
   C("clair", E("boutique", 540, 1480, e=.75), E("courbe", 100, 620, l=880, h=420, sens="baisse", couleur="rouge", titre="LA VALEUR DE TA PART"), au="Si"),
   C("nuit", E("jeton", 540, 880, taille=260, opacite=.45), PI(540, 1240, "PERSONNE NE REMBOURSE", "rouge", W, 44, delai=.2), au="Et")],
  [C("clair", SI(250, 1380, 1.0), E("jeton", 250, 960, taille=150), SI(830, 1380, 1.0, "gris", inconnu=True, au="acheteur"), PI(830, 1470, "UN ACHETEUR ?", taille=32, au="acheteur")),
   C("bleu", TI(960, ["La Bourse"], 180, W), PI(540, 1180, "LÀ OÙ L’ON TROUVE UN ACHETEUR", W, "bleu", 34, delai=.3), au="C'est"),
   ABO("À SUIVRE : QUI FIXE LE PRIX ?", au="Abonne", bascule=.45)]])

def norm(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9']", "", s).replace("'", "")
def ancres(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("au", "jusqu_a") or k.endswith("_au"):
                if isinstance(v, str): yield v
            elif k == "impacts": yield from v
            else: yield from ancres(v)
    elif isinstance(o, list):
        for x in o: yield from ancres(x)
ok = True
for i, (nom, d) in enumerate(VID.items(), 1):
    voix, textes = T[nom]; assert len(textes) == len(d["vues"]), nom
    plans = []
    for j, (tx, vs) in enumerate(zip(textes, d["vues"])):
        mots = [norm(w) for w in re.sub(r"(\d)\s+(%|€)", r"\1 \2", tx).split(" ")]
        for a in ancres(vs):
            if a in ("debut", "fin"): continue
            b, n = (a.rsplit("~", 1) + ["1"])[:2] if "~" in a else (a, "1")
            if sum(1 for m in mots if m.startswith(norm(b))) < int(n): print("ANCRE INTROUVABLE", nom, f"p{j+1}", a); ok = False
        plans.append({"id": f"p{j+1}", "gabarit": "recit", "texte": tx, "vues": vs})
    plans.append({"id": "fin", "gabarit": "fin", "duree": 1.0, "titre": "", "sous_titre": ""})
    sb = {"format": "recit", "respiration": 0.45, "serie": "RÉCIT", "episode": i, "collection": "recit", "titre": d["titre"], "voix": voix,
          "couverture": {"titre": d["couv"][:2], "promesse": d["couv"][2], "au": "debut", "delai": 0.9}, "sources": d["sources"],
          "publication": {"accroche": d["accroche"], "lien": "https://www.aktior.com/apprendre", "mots_cles": d["mots"], "couverture_t": 1.2}, "plans": plans}
    (SB / f"{nom}.json").write_text(json.dumps(sb, ensure_ascii=False, indent=1))
print("storyboards écrits" if ok else "ERREURS")
