from monde_kit import *
A = "recit-02-opa"
ach = (1080, 2150)
monde = {"camera": [{"cx": 520, "cy": 1760, "z": 1.15}, cam("p1:quelqu'un", 640, 1900, .8), cam("p4:Mais", -960, 1040, 1.0, 1.1), cam("p5:Ensuite", 640, 1900, .8, 1.1)],
 "elements": [
  {"t": "parts", "x": 190, "y": 1600, "cote": 700, "tienne": MOI, "tienne_au": "p1:debut",
   "zones": [{"de": 0, "a": 29, "couleur": "pale", "au": "p5:vendre", "pas": .03}, {"de": 30, "a": 93, "couleur": "pale", "au": "p6:presque", "pas": .012}]},
  pil(540, 1400, "LES 100 ACTIONS DE L’ENTREPRISE", taille=32),
  {"t": "prix", "x": 330, "y": 1500, "v0": 20, "taille": 54, "prefixe": "Bourse : "},
  {"t": "silhouette", "x": ach[0], "y": ach[1], "e": .8, "couleur": "bleu", "mallette": True, "au": "p1:quelqu'un"}, pil(ach[0], ach[1] + 80, "L’ACHETEUR", "p1:quelqu'un", fond="bleu", taille=34),
  {"t": "prix", "x": 800, "y": 1500, "v0": 26, "taille": 54, "prefixe": "offre : ", "fond": "bleu", "au": "p1:26"},
  pil(540, 2370, "LE MÊME PRIX POUR TOUS", "p1:tous", taille=40, jusqu_a="p2:Ça"),
  pil(540, 2370, "OFFRE PUBLIQUE D’ACHAT", "p2:offre", fond="bleu", taille=44, jusqu_a="p2:Il"),
  pil(540, 2370, "IL VEUT LES 100 ACTIONS", "p2:toute", fond="bleu", taille=44, jusqu_a="p3:Pourquoi"),
  {"t": "prix", "x": 565, "y": 2370, "v0": 6, "signe": True, "taille": 70, "prefixe": "prime : ", "au": "p3:prime", "jusqu_a": "p4:Mais"},
  pil(565, 2480, "30 % DE PLUS", "p3:30", fond="vert", taille=44, jusqu_a="p4:Mais"),
  {"t": "document", "x": -1340, "y": 600, "l": 620, "h": 330, "titre": "PROJET D’OFFRE", "lignes": ["*26 € par action"], "tampon": "DÉPOSÉ", "au": "p4:dépose"},
  {"t": "immeuble", "x": -700, "y": 1500, "e": .5, "enseigne": "LE GENDARME DE LA BOURSE", "au": "p4:gendarme"},
  {"t": "silhouette", "x": -1230, "y": 1500, "e": .7, "couleur": "doux", "au": "p4:expert"}, pil(-1230, 1575, "L’EXPERT INDÉPENDANT", "p4:expert", taille=30),
  pil(-1230, 1090, "PRIX ÉQUITABLE ?", "p4:prix", fond="blanc", coul="encre", taille=36),
  pil(540, 2370, "L’OFFRE EST OUVERTE", "p5:ouverte", taille=40, jusqu_a="p5:Tu"),
  {"t": "flux", "de": [ach[0], 1850], "vers_grille": G, "n": 30, "duree": 1.0, "au": "p5:vendre", "r": 20, "jusqu_a": "p6:Sauf"},
  pil(360, 2370, "VENDRE : 26 €", "p5:vendre", fond="vert", taille=40, jusqu_a="p6:Sauf"), pil(760, 2370, "OU GARDER", "p5:garder", taille=40, jusqu_a="p6:Sauf"),
  {"t": "pin", "x": CXM + 60, "y": CYM - 60, "au": "p6:garder"},
  pil(540, 2370, "PRESQUE TOUT LE MONDE A VENDU", "p6:presque", fond="rouge", taille=36),
 ]}
o = json.loads((SB / f"{A}.json").read_text())
plans = [plan(i + 1, p["texte"]) for i, p in enumerate(o["plans"][:6])] + [appel(A)]
plans[-1]["id"] = "p7"
ecrire(A, A, plans, monde, HUGO)
