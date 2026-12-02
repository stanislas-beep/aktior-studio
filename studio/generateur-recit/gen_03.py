from monde_kit import *
A = "recit-03-retrait-obligatoire"
ach = (1080, 2150); poche = (300, 2500)
monde = {"camera": [{"cx": 640, "cy": 1940, "z": .8}, cam("p5:Il", -960, 1040, 1.0, 1.0)],
 "elements": [
  {"t": "parts", "x": 190, "y": 1600, "cote": 700,
   "zones": [{"de": 0, "a": 91, "couleur": "pale"}, {"de": MOI, "a": MOI, "couleur": "bleu"}, {"de": MOI, "a": MOI, "couleur": "pale", "au": "p1:disparu"}, {"de": 92, "a": 99, "couleur": "pale", "au": "p3:racheter", "pas": .1}]},
  pil(540, 1400, "LES 100 ACTIONS DE L’ENTREPRISE", taille=32),
  {"t": "prix", "x": 540, "y": 1500, "v0": 26, "taille": 54, "prefixe": "offre : ", "fond": "bleu", "jusqu_a": "p4:quitte"},
  pil(CXM, CYM - 80, "LA TIENNE", fond="bleu", taille=26, jusqu_a="p1:disparu"),
  {"t": "silhouette", "x": ach[0], "y": ach[1], "e": .8, "couleur": "bleu", "mallette": True}, pil(ach[0], ach[1] + 80, "L’ACHETEUR", fond="bleu", taille=34),
  {"t": "portefeuille", "x": poche[0], "y": poche[1], "e": .55}, pil(poche[0], poche[1] + 130, "TA POCHE", taille=30),
  {"t": "pin", "x": CXM + 60, "y": CYM - 60, "au": "p1:disparu", "jusqu_a": "p2:À"},
  {"t": "billet", "x": ach[0], "y": 1850, "e": .6, "valeur": "26", "au": "p2:l'argent", "vol": {"a": [poche[0], poche[1] - 70], "au": "p2:l'argent", "duree": 1.0, "arc": 160}},
  pil(720, 2470, "FORCÉ À VENDRE", "p2:forcé", fond="rouge", taille=40, jusqu_a="p3:La"), pil(720, 2570, "ET C’EST LÉGAL", "p2:légal", taille=36, jusqu_a="p3:La"),
  pil(720, 2470, "IL RESTE 10 % OU MOINS", "p3:10", fond="bleu", taille=34, jusqu_a="p4:Ça"), pil(720, 2570, "RACHETÉES D’OFFICE", "p3:racheter", fond="rouge", taille=34, jusqu_a="p4:Ça"),
  {"t": "flux", "de": [ach[0], 1850], "a": [poche[0], poche[1] - 70], "n": 5, "duree": .8, "au": "p3:racheter", "r": 22},
  pil(720, 2470, "RETRAIT OBLIGATOIRE", "p4:retrait", fond="bleu", taille=40), pil(540, 1500, "ELLE QUITTE LA BOURSE", "p4:quitte", fond="rouge", taille=40),
  {"t": "silhouette", "x": -1230, "y": 1300, "e": .7, "couleur": "doux", "au": "p5:expert", "jusqu_a": "p6:Et"}, pil(-1230, 1375, "L’EXPERT INDÉPENDANT", "p5:expert", taille=30, jusqu_a="p6:Et"),
  {"t": "document", "x": -1340, "y": 600, "l": 620, "h": 300, "titre": "LE PRIX", "lignes": ["*26 € par action"], "au": "p5:Il", "delai": .5},
  {"t": "immeuble", "x": -700, "y": 1300, "e": .5, "enseigne": "LE GENDARME DE LA BOURSE", "au": "p5:gendarme", "jusqu_a": "p6:Et"},
  *[{"t": "votant", "x": x, "y": 1360, "e": .6, "couleur": c, "au": "p6:Et", "leve_au": "p6:font", "leve_delai": i * .12} for i, (x, c) in enumerate([(-1200, "bleu"), (-960, "blanc"), (-720, "pale")])],
  pil(-960, 1440, "TU PEUX CONTESTER LE PRIX", "p6:contester", fond="bleu", taille=40),
 ]}
o = json.loads((SB / f"{A}.json").read_text())
plans = [plan(i + 1, p["texte"]) for i, p in enumerate(o["plans"][:6])] + [appel(A)]
plans[-1]["id"] = "p7"
ecrire(A, A, plans, monde, HUGO)
