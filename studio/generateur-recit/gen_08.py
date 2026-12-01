from monde_kit import *
A = "recit-08-volkswagen-2008"
libres = [cell(i) for i in range(94, 100)]
monde = {"camera": [{"cx": 540, "cy": 1090, "z": 1.0}, cam("p3:Le", 540, 2000, .9), cam("p4:Problème", 540, 2130, .78), cam("p6:Le", 540, 2000, .9)],
 "elements": [
  {"t": "voiture", "x": 540, "y": 1100, "e": 1.0}, pil(540, 660, "OCTOBRE 2008", taille=46),
  pil(540, 1470, "LA PLUS CHÈRE DU MONDE", "p1:chère", fond="bleu", taille=40, jusqu_a="p2:Le"),
  {"t": "prix", "x": 540, "y": 1290, "v0": 210, "taille": 96, "au": "p2:Le", "valeurs": [{"au": "p2:520", "v": 520}, {"au": "p2:dépasse", "v": 1005, "duree": 1.0}, {"au": "p6:512", "v": 512}]},
  pil(540, 1470, "VENDREDI", "p2:vendredi", taille=44, jusqu_a="p2:lundi"), pil(540, 1470, "LUNDI", "p2:lundi", taille=44, jusqu_a="p2:mardi"), pil(540, 1470, "MARDI MATIN", "p2:mardi", taille=44, jusqu_a="p3:Le"),
  {"t": "parts", "x": 190, "y": 1600, "cote": 700, "au": "p3:Le", "zones": [{"de": 0, "a": 73, "couleur": "encre", "au": "p3:74"}, {"de": 74, "a": 93, "couleur": "gris", "au": "p3:Sur"}, {"de": 69, "a": 73, "couleur": "blanc", "au": "p6:céder", "pas": .12}]},
  pil(540, 1540, "LES ACTIONS VOLKSWAGEN", "p3:Le", taille=36, delai=.4),
  pil(400, 1850, "PORSCHE : 74,1 %", "p3:74", fond="bleu", taille=54, jusqu_a="p4:Problème"),
  pil(540, 2360, "MOINS DE 6 % À VENDRE", "p3:moins", fond="vert", taille=44, jusqu_a="p4:Problème"),
  {"t": "silhouette", "x": 250, "y": 2640, "e": .62, "couleur": "doux", "au": "p4:fonds"}, {"t": "silhouette", "x": 540, "y": 2640, "e": .62, "couleur": "pale", "au": "p4:fonds", "delai": .1}, {"t": "silhouette", "x": 830, "y": 2640, "e": .62, "couleur": "doux", "au": "p4:fonds", "delai": .2},
  pil(540, 2710, "LES VENDEURS À DÉCOUVERT", "p4:découvert", taille=38),
  pil(540, 2400, "ILS DOIVENT RENDRE DES ACTIONS", "p4:rendre", fond="rouge", taille=34, jusqu_a="p5:Alors"),
  {"t": "flux", "de": [250, 2440], "a": list(libres[1]), "n": 6, "duree": 1.6, "au": "p5:racheter", "r": 24}, {"t": "flux", "de": [540, 2440], "a": list(libres[3]), "n": 6, "duree": 1.6, "au": "p5:Tous", "r": 24}, {"t": "flux", "de": [830, 2440], "a": list(libres[5]), "n": 6, "duree": 1.6, "au": "p5:Tous", "delai": .3, "r": 24},
  {"t": "prix", "x": 540, "y": 2400, "v0": 520, "taille": 90, "au": "p5:Alors", "valeurs": [{"au": "p5:prix", "v": 1005, "duree": 1.2}, {"au": "p6:512", "v": 512}]},
  pil(540, 1465, "PORSCHE CÈDE 5 %", "p6:céder", fond="bleu", taille=44),
 ]}
T = ["Octobre 2008. Pendant quelques heures, un constructeur automobile devient l'entreprise la plus chère du monde, devant le pétrolier Exxon. C'est Volkswagen.",
 "Le vendredi, l'action vaut 210 euros. Le lundi, elle termine à 520. Le mardi matin, elle dépasse les 1 000 euros.",
 "Que s'est-il passé ? Le dimanche, Porsche annonce contrôler 74,1 % de Volkswagen, en actions et en options. Sur le marché, il reste moins de 6 % des actions.",
 "Problème : beaucoup de fonds avaient vendu Volkswagen à découvert. Ils avaient emprunté des actions, et ils doivent les rendre.",
 "Pour les rendre, il faut les racheter. Tous en même temps. Et il n'y en a presque plus. Alors le prix s'envole.",
 "Le mercredi, Porsche annonce céder jusqu'à 5 % des actions. Le cours retombe à 512 euros."]
plans = [plan(i + 1, t) for i, t in enumerate(T)] + [appel(A)]
plans[-1]["id"] = "p7"
import json
src = json.loads((SB / f"{A}.json").read_text())["sources"]
src = [s for s in src if "Basse-Saxe" not in s] + ["AFP, 27/10/2008 : le Land de Basse-Saxe détient environ 20 % de Volkswagen ; avec les 74,1 % de Porsche, moins de 6 % du capital reste en circulation (Risk.net : 5,8 %)."]
ecrire(A, A, plans, monde, ESTELLE, src)
