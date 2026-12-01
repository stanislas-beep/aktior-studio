from monde_kit import *
A = "recit-13-la-dette"
nouveau(A, 13, "La boulangerie emprunte : le banquier passe avant toi", ["ELLE EMPRUNTE 30 000 €", "ET TOI, L’ACTIONNAIRE ?"], "LE BANQUIER PASSE AVANT",
        "La boulangerie emprunte 30 000 € pour une camionnette. Bonne ou mauvaise année, le banquier touche ses intérêts. L'actionnaire, lui, prend ce qui reste.",
        ["dette", "intérêts", "actionnaire", "risque", "Bourse"])
BQ, AC = (250, 2140), (830, 2140)                    # le banquier à gauche, les actionnaires à droite, sous la caisse
BAS = (540, 1740, .8)
monde = {"camera": [{"cx": 540, "cy": 1180, "z": .85}, cam("p2:Le", *BAS), cam("p6:Voilà", 540, 1180, .85, 1.1)],
 "elements": [
  {"t": "boutique", "x": 540, "y": 1000, "e": 1.15},
  {"t": "voiture", "x": 270, "y": 1450, "e": .8, "au": "p1:camionnette"}, pil(270, 1510, "CAMIONNETTE : 30 000 €", "p1:camionnette", fond="bleu", taille=40, delai=.4, jusqu_a="p2:Le"),
  {"t": "document", "x": 560, "y": 1130, "l": 480, "h": 300, "titre": "EMPRUNT", "lignes": ["À la banque :", "*30 000 €"], "au": "p1:emprunte", "jusqu_a": "p2:Le"},
  {"t": "pin", "x": 900, "y": 700, "au": "p1:quoi", "jusqu_a": "p2:Le"},
  {"t": "caisse", "x": 800, "y": 1450, "v0": 0, "au": "p2:Le", "valeurs": [{"au": "p3:gagné", "v": 21500}, {"au": "p3:prend", "v": 20000}, {"au": "p3:revient", "v": 0, "duree": 1.2}, {"au": "p4:gagné", "v": 1500}, {"au": "p4:prend", "v": 0}]},
  pil(800, 1510, "GAGNÉ CETTE ANNÉE", "p3:Bonne", taille=34, jusqu_a="p5:C'est"),
  {"t": "silhouette", "x": BQ[0], "y": BQ[1], "e": .8, "couleur": "blanc", "mallette": True, "au": "p2:banquier"}, pil(BQ[0], BQ[1] + 70, "LE BANQUIER", "p2:banquier", taille=44),
  pil(BQ[0], 1735, "PAS PROPRIÉTAIRE", "p2:propriétaire", fond="blanc", coul="encre", taille=36, jusqu_a="p3:Bonne"),
  {"t": "prix", "x": BQ[0], "y": 1640, "v0": 1500, "signe": True, "taille": 50, "au": "p2:intérêts", "valeurs": [{"au": "p3:prend", "v": 1500.001}, {"au": "p4:prend", "v": 1500.002}], "jusqu_a": "p6:Voilà"},
  pil(BQ[0], 1550, "CHAQUE ANNÉE", "p2:chaque", fond="bleu", taille=38, jusqu_a="p3:Bonne"),
  *[{"t": "silhouette", "x": AC[0] + dx, "y": AC[1], "e": .62, "couleur": c, "au": "p3:Bonne"} for dx, c in ((-150, "pale"), (0, "bleu"), (150, "pale"))], pil(AC[0], AC[1] + 70, "LES ACTIONNAIRES", "p3:Bonne", fond="bleu", taille=44),
  {"t": "prix", "x": AC[0], "y": 1640, "v0": 0, "signe": True, "taille": 50, "au": "p3:revient", "valeurs": [{"au": "p3:revient", "delai": .3, "v": 20000, "duree": 1.0}, {"au": "p4:Mauvaise", "v": 0}], "jusqu_a": "p6:Voilà"},
  {"t": "coche", "x": AC[0] + 200, "y": 1640, "ok": False, "r": 40, "au": "p4:zéro", "jusqu_a": "p5:C'est"},
  {"t": "flux", "de": [800, 1260], "a": [BQ[0], 1700], "n": 3, "duree": .5, "vol": .7, "arc": 160, "au": "p3:prend"},
  {"t": "flux", "de": [800, 1260], "a": [AC[0], 1700], "n": 14, "duree": 1.1, "vol": .7, "arc": -160, "au": "p3:revient"},
  {"t": "flux", "de": [800, 1260], "a": [BQ[0], 1700], "n": 3, "duree": .5, "vol": .7, "arc": 160, "au": "p4:prend"},
  pil(540, 2310, "BONNE ANNÉE", "p3:Bonne", fond="vert", taille=50, jusqu_a="p4:Mauvaise"), pil(540, 2310, "MAUVAISE ANNÉE", "p4:Mauvaise", fond="rouge", taille=50, jusqu_a="p5:C'est"),
  pil(BQ[0], 1550, "PAYÉ EN PREMIER", "p5:premier", fond="bleu", taille=38, jusqu_a="p6:Voilà"), pil(AC[0], 1550, "PAYÉ EN DERNIER", "p5:dernier", fond="encre", taille=38, jusqu_a="p6:Voilà"),
  pil(BQ[0], 2310, "SES INTÉRÊTS, PAS PLUS", "p5:jamais", fond="blanc", coul="encre", taille=34, jusqu_a="p6:Voilà"), pil(AC[0], 2310, "PAS DE PLAFOND", "p5:Toi", fond="vert", taille=38, jusqu_a="p6:Voilà"),
  {"t": "document", "x": 560, "y": 1130, "l": 480, "h": 300, "titre": "DETTE", "lignes": ["À rembourser :", "*30 000 €"], "au": "p6:endettée"},
  pil(540, 1570, "PLUS DE DETTE = PLUS DE RISQUE", "p6:risquée", fond="rouge", taille=44),
 ]}
T = ["La boulangerie veut une camionnette pour livrer ses clients : 30 000 euros. Pour la payer, elle emprunte à la banque. Pour toi, l'actionnaire, ça change quoi ?",
 "Le banquier ne devient pas propriétaire. Il prête, et chaque année il touche des intérêts : ici, 1 500 euros. Que la boulangerie gagne beaucoup, ou presque rien.",
 "Bonne année : avant de payer la banque, la boulangerie a gagné 21 500 euros. Le banquier prend ses intérêts. Le reste, 20 000 euros, revient aux actionnaires.",
 "Mauvaise année : elle n'a gagné que 1 500 euros. Le banquier les prend quand même. Pour les actionnaires : zéro.",
 "C'est la règle : le prêteur est payé en premier, l'actionnaire en dernier. En échange, le banquier ne gagnera jamais plus que ses intérêts. Toi, si.",
 "Voilà pourquoi une entreprise très endettée est plus risquée pour ses actionnaires. Et pourquoi les investisseurs regardent toujours la dette."]
plans = [plan(i + 1, t) for i, t in enumerate(T)] + [dernier(7, "Envoie cette vidéo à celui qui ne regarde que les bénéfices. Et abonne-toi pour la suite.", "regarde", ["Le banquier", "est payé", "avant toi."], "30 000 €", "À SUIVRE : VENTES OU BÉNÉFICES ?")]
src = ["Exemple fictif (emprunt de 30 000 € au taux de 5 %, soit 1 500 € d'intérêts par an ; résultat avant intérêts de 21 500 € puis de 1 500 €) : aucun chiffre réel. Calcul : 21 500 − 1 500 = 20 000 €, le bénéfice habituel de la boulangerie dans les autres vidéos. L'emprunt finance une camionnette de livraison (le four de la vidéo sur le dividende est payé sur le bénéfice : ce sont deux achats différents). Simplifications assumées : remboursement du capital et impôt non évoqués ; « revient aux actionnaires » = bénéfice qui leur appartient, qu'il soit distribué ou non.",
       "Les intérêts d'un emprunt sont dus quel que soit le résultat de l'entreprise ; le prêteur ne reçoit que les intérêts et le remboursement prévus au contrat (Code civil, art. 1892 et 1905 ; Banque de France, ABC de l'économie, « Le financement des entreprises »).",
       "AMF, « Les actions » : l'actionnaire n'a droit qu'à ce qui reste après paiement des créanciers ; en cas de liquidation il est remboursé en dernier. D'où un risque plus élevé pour les actionnaires d'une entreprise endettée (effet de levier : Vernimmen, lexique)."]
ecrire(A, A, plans, monde, ESTELLE, src)
