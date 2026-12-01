from monde_kit import *
A = "recit-01-action-zero-euro"
T_, V, E = 200, 540, 860
ch = [170, 417, 663, 910]
def hop(i, au): return {"t": "jeton", "x": ch[i], "y": 1560, "taille": 90, "au": au, "vol": {"a": [ch[i + 1], 1560], "au": au, "duree": .6, "arc": 120}, "jusqu_a": None}
monde = {"camera": [{"cx": 540, "cy": 1330, "z": .9}, cam("p5:Alors", 2040, 1040, 1.0, 1.1), cam("p6:Mais", 3540, 1040, 1.0, 1.1)],
 "elements": [
  {"t": "immeuble", "x": E, "y": 1300, "e": .5}, {"t": "pin", "x": E + 130, "y": 960, "au": "p1:combien", "jusqu_a": "p1:Zéro"},
  {"t": "prix", "x": E - 30, "y": 880, "v0": 0, "taille": 56, "prefixe": "reçu : ", "au": "p1:Zéro", "valeurs": [{"au": "p3:vendue", "v": 50, "delai": .6}, {"au": "p4:Depuis", "v": 0, "duree": .3}]},
  {"t": "silhouette", "x": T_, "y": 1300, "e": .7, "couleur": "bleu"}, pil(T_, 1370, "TOI", taille=38),
  {"t": "billet", "x": T_, "y": 1010, "e": .62, "au": "p1:achètes", "jusqu_a": "p2:part"},
  {"t": "silhouette", "x": V, "y": 1300, "e": .7, "couleur": "gris", "inconnu": True, "au": "p2:Ton", "jusqu_a": "p2:celui"},
  {"t": "silhouette", "x": V, "y": 1300, "e": .7, "couleur": "pale", "pop": False, "au": "p2:celui"}, pil(V, 1370, "LE VENDEUR", "p2:celui", taille=32),
  {"t": "billet", "x": T_, "y": 1010, "e": .62, "au": "p2:part", "vol": {"a": [V, 1010], "au": "p2:part", "duree": .9, "arc": 150}, "jusqu_a": "p3:L'entreprise"},
  {"t": "jeton", "x": V, "y": 1180, "taille": 110, "au": "p2:vend", "vol": {"a": [T_, 1180], "au": "p2:vend", "duree": .9, "arc": -120}, "jusqu_a": "p3:L'entreprise"},
  {"t": "voiture", "x": 370, "y": 860, "e": .5, "au": "p2:voiture", "jusqu_a": "p3:L'entreprise"}, pil(370, 900, "COMME UNE OCCASION", "p2:voiture", fond="blanc", coul="encre", taille=28, jusqu_a="p3:L'entreprise"),
  pil(E, 760, "LE PREMIER JOUR", "p3:jour", fond="bleu", taille=34, jusqu_a="p4:Depuis"),
  {"t": "jeton", "x": E, "y": 1090, "taille": 110, "au": "p3:fabriqué", "vol": {"a": [V, 1180], "au": "p3:vendue", "duree": .9, "arc": 150}, "jusqu_a": "p4:Depuis"},
  {"t": "billet", "x": V, "y": 1010, "e": .62, "au": "p3:vendue", "delai": .4, "vol": {"a": [E, 1090], "au": "p3:vendue", "delai": .4, "duree": .9, "arc": 150, "disparait": True}},
  pil(540, 1470, "SON ENTRÉE EN BOURSE", "p3:entrée", taille=36, jusqu_a="p4:Depuis"),
  *[{"t": "silhouette", "x": x, "y": 1830, "e": .5, "couleur": c, "au": "p4:Depuis", "delai": i * .08} for i, (x, c) in enumerate(zip(ch, ["blanc", "doux", "pale", "blanc"]))],
  dict(hop(0, "p4:passe"), jusqu_a="p4:main"), dict(hop(1, "p4:main"), jusqu_a="p4:main~2"), dict(hop(2, "p4:main~2"), jusqu_a="p5:Alors"),
  pil(540, 1910, "LE MARCHÉ DE L’OCCASION", "p4:marché", fond="bleu", taille=44),
  {"t": "courbe", "x": 1600, "y": 600, "l": 880, "h": 400, "sens": "hausse", "titre": "LE COURS", "au": "p5:cours", "duree": 1.3},
  *[{"t": "jeton", "x": 1760 + i * 140, "y": 1150, "taille": 110, "texte": "+", "au": "p5:nouvelles", "delai": i * .12} for i in range(3)],
  {"t": "billet", "x": 2280, "y": 1150, "e": .7, "valeur": "60", "au": "p5:cher"}, pil(2040, 1270, "VENDUES PLUS CHER", "p5:cher", fond="vert", taille=36),
  {"t": "document", "x": 1740, "y": 1340, "l": 600, "h": 260, "titre": "FICHE DE PAIE", "lignes": ["*+ des actions"], "au": "p5:paie", "delai": -.2},
  {"t": "courbe", "x": 3100, "y": 600, "l": 880, "h": 380, "sens": "baisse", "couleur": "rouge", "titre": "UN COURS TROP BAS", "au": "p6:cours", "duree": 1.2},
  {"t": "immeuble", "x": 3380, "y": 1620, "e": .5}, {"t": "silhouette", "x": 3800, "y": 1560, "e": .8, "couleur": "bleu", "mallette": True, "au": "p6:acheteur"}, pil(3800, 1640, "UN ACHETEUR", "p6:acheteur", fond="bleu", taille=34),
  {"t": "gros", "x": 3540, "y": 1180, "txt": "OPA", "taille": 200, "couleur": "bleu", "au": "p6:OPA"},
 ]}
o = json.loads((SB / f"{A}.json").read_text())
plans = [plan(i + 1, p["texte"]) for i, p in enumerate(o["plans"][:6])] + [appel(A)]
plans[-1]["id"] = "p7"
ecrire(A, A, plans, monde, HUGO)
