from monde_kit import *
A = "recit-09-pagesjaunes"
HUGO_C = dict(HUGO, cfg=3.0, post="narrative")
pile = [820, 1040]; bq = (-90, 2150); a1, a2 = (1110, 1950), (1110, 2330)
OV = (520, 1540, .7)
monde = {"camera": [{"cx": 540, "cy": 1010, "z": 1.0}, cam("p3:Deux", *OV, 1.2), cam("p6:Pour", 700, 1960, .8)],
 "elements": [
  {"t": "annuaire", "x": 500, "y": 900, "e": .62}, pil(500, 1230, "PAGESJAUNES", "p2:PagesJaunes", taille=36),
  {"t": "flux", "de": [60, 1000], "a": pile, "n": 9, "duree": 1.4, "au": "p2:paient", "r": 26, "reste": True, "pile": True, "jusqu_a": "p5:distribue"},
  pil(820, 1130, "DES RECETTES RÉGULIÈRES", "p3:recettes", fond="vert", taille=28, jusqu_a="p4:France"),
  {"t": "parts", "x": 190, "y": 1600, "cote": 700, "au": "p3:Deux", "zones": [{"de": 0, "a": 53, "couleur": "gris"}, {"de": 0, "a": 53, "couleur": "bleu", "au": "p4:vend", "pas": .02}]},
  pil(540, 1540, "LES ACTIONS DE PAGESJAUNES", "p3:Deux", taille=32),
  {"t": "silhouette", "x": a1[0], "y": a1[1], "e": .62, "couleur": "bleu", "mallette": True, "au": "p3:Deux"}, {"t": "silhouette", "x": a2[0], "y": a2[1], "e": .62, "couleur": "bleu", "mallette": True, "au": "p3:Deux", "delai": .15},
  pil(1110, 1660, "LES DEUX ACHETEURS", "p3:acheteurs", fond="bleu", taille=30),
  pil(540, 2360, "FRANCE TÉLÉCOM VEND 54 %", "p4:France", taille=36, jusqu_a="p5:Un"),
  {"t": "flux", "de": [a1[0], 1750], "a": [-120, 1950], "n": 8, "duree": 1.2, "au": "p4:vend", "r": 24, "arc": 200},
  {"t": "prix", "x": 540, "y": 1420, "v0": 22, "taille": 60, "prefixe": "prix par action : ", "au": "p4:22", "jusqu_a": "p5:Un"},
  {"t": "flux", "de": pile, "vers_grille": G, "n": 100, "duree": 1.6, "vol": .55, "au": "p5:distribue", "r": 20, "reste": True},
  {"t": "prix", "x": 540, "y": 1420, "v0": 9, "signe": True, "taille": 60, "prefixe": "dividende : ", "au": "p5:9", "jusqu_a": "p6:Pour"},
  {"t": "immeuble", "x": bq[0], "y": bq[1], "e": .45, "enseigne": "LES BANQUES", "au": "p5:emprunte"},
  {"t": "flux", "de": [bq[0], 1850], "a": pile, "n": 10, "duree": 1.4, "au": "p5:emprunte", "r": 26, "arc": 260},
  {"t": "document", "x": 640, "y": 800, "l": 560, "h": 300, "titre": "DETTE DE PAGESJAUNES", "lignes": ["*2,35 milliards €"], "au": "p5:2,35", "delai": -.2},
  {"t": "prix", "x": 1000, "y": 1500, "v0": 22, "taille": 56, "prefixe": "coût : ", "au": "p6:22", "valeurs": [{"au": "p6:récupérés", "v": 13}]},
  {"t": "gros", "x": 560, "y": 2480, "txt": "LBO", "taille": 190, "couleur": "bleu", "au": "p6:LBO"},
 ]}
o = json.loads((SB / f"{A}.json").read_text())
plans = [plan(i + 1, p["texte"]) for i, p in enumerate(o["plans"][:6])] + [o["plans"][6]]
ecrire(A, A, plans, monde, HUGO_C)
