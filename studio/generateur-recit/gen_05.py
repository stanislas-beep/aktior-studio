from monde_kit import *
A = "recit-05-capitalisation"
ach = (1080, 2150)
monde = {"camera": [{"cx": 2040, "cy": 1040, "z": 1.0},
  cam("p2:Pour", 600, 1440, .68, 1.2), cam("p3:Hier", 700, 1880, .8), cam("p3:Alors", 600, 1440, .68), cam("p4:Demain", 700, 1880, .8), cam("p4:D'un", 600, 1440, .68),
  cam("p4:Et", 700, 1880, .8), cam("p4:boulangerie~2", 600, 1440, .68), cam("p5:Ce", 540, 960, 1.0), cam("p5:caisse", 250, 1400, 1.3), cam("p5:Et", 540, 1350, 1.0),
  cam("p6:C'est", 540, 960, 1.0)],
 "elements": [
  {"t": "document", "x": 1660, "y": 640, "l": 760, "h": 480, "titre": "LE JOURNAL", "lignes": ["Cette entreprise vaut", "*2 milliards d’euros", "en Bourse."]},
  {"t": "pieces", "x": 1800, "y": 1420, "n": 5, "e": 1.2, "au": "p1:qui"}, {"t": "pieces", "x": 2040, "y": 1420, "n": 8, "e": 1.2, "au": "p1:qui", "delai": .12}, {"t": "pieces", "x": 2280, "y": 1420, "n": 6, "e": 1.2, "au": "p1:qui", "delai": .24},
  {"t": "pin", "x": 2040, "y": 1190, "au": "p1:compté"}, {"t": "gros", "x": 2040, "y": 1640, "txt": "PERSONNE", "taille": 150, "couleur": "blanc", "bloc": "bleu", "au": "p1:Personne"},
  {"t": "boutique", "x": 540, "y": 1000, "e": 1.15},
  {"t": "caisse", "x": 250, "y": 1520, "e": 1.0, "v0": 8000},
  {"t": "parts", "x": 190, "y": 1600, "cote": 700, "au": "p2:découpée"},
  pil(540, 2370, "100 ACTIONS", "p2:100", taille=70, jusqu_a="p3:Hier"),
  {"t": "silhouette", "x": ach[0], "y": ach[1], "e": .8, "couleur": "doux", "au": "p3:Hier"}, pil(ach[0], ach[1] + 80, "UN ACHETEUR", "p3:Hier", taille=34),
  {"t": "jeton", "x": cell(36)[0], "y": cell(36)[1], "taille": 64, "au": "p3:vendue", "vol": {"a": [ach[0], 1830], "au": "p3:vendue", "duree": .9, "arc": 160}, "jusqu_a": "p4:Demain"},
  {"t": "billet", "x": ach[0], "y": 1900, "e": .6, "valeur": "1000", "au": "p3:vendue", "delai": .5, "vol": {"a": [cell(36)[0], cell(36)[1]], "au": "p3:vendue", "delai": .5, "duree": .9, "arc": -120, "disparait": True}},
  {"t": "jeton", "x": cell(37)[0], "y": cell(37)[1], "taille": 64, "au": "p4:se", "vol": {"a": [ach[0], 1830], "au": "p4:se", "duree": .9, "arc": 160}, "jusqu_a": "p4:Et"},
  {"t": "jeton", "x": cell(38)[0], "y": cell(38)[1], "taille": 64, "au": "p4:part", "vol": {"a": [ach[0], 1830], "au": "p4:part", "duree": .9, "arc": 160}},
  {"t": "prix", "x": ach[0], "y": 1640, "v0": 1000, "taille": 60, "au": "p3:1", "valeurs": [{"au": "p4:1", "v": 1100}, {"au": "p4:900", "v": 900}]},
  pil(740, 1400, "100 × 1 000 €", "p3:multiplication", fond="bleu", taille=56, jusqu_a="p4:Demain"),
  {"t": "prix", "x": 540, "y": 1095, "v0": 100000, "taille": 84, "au": "p3:vaut", "valeurs": [{"au": "p4:110", "v": 110000}, {"au": "p4:90", "v": 90000}]},
  pil(760, 1260, "CAPITALISATION BOURSIÈRE", "p5:capitalisation", fond="bleu", taille=30, jusqu_a="p5:caisse"),
  {"t": "coche", "x": 440, "y": 1260, "ok": False, "au": "p5:caisse", "delai": .5, "jusqu_a": "p6:C'est"},
  {"t": "document", "x": 520, "y": 1220, "l": 520, "h": 320, "titre": "EMPRUNT", "lignes": ["À rembourser :", "*30 000 €"], "au": "p5:dettes", "delai": -.3, "jusqu_a": "p6:C'est"}, {"t": "coche", "x": 1030, "y": 1230, "ok": False, "au": "p5:dettes", "delai": .3, "jusqu_a": "p6:C'est"},
  pil(780, 1250, "UN PRIX", "p6:prix", taille=44), pil(780, 1350, "SA VRAIE VALEUR ?", "p6:valeur", fond="bleu", taille=36),
  pil(660, 1455, "PLUS ?", "p6:plus", fond="vert", taille=40), pil(900, 1455, "MOINS ?", "p6:moins", fond="rouge", taille=40),
 ]}
plans = [
 plan(1, "Dans le journal, tu lis : cette entreprise vaut 2 milliards d'euros en Bourse. Mais qui a compté ces milliards ? Personne."),
 plan(2, "Pour comprendre, reprends la boulangerie. Elle est découpée en 100 actions."),
 plan(3, "Hier, une de ces actions s'est vendue 1 000 euros. Alors on fait une multiplication : 1 000 euros, multipliés par les 100 actions. La boulangerie vaut 100 000 euros."),
 plan(4, "Demain, une seule action se vend 1 100 euros. D'un coup, toute la boulangerie vaut 110 000 euros. Sans un pain vendu en plus. Et si la suivante part à 900 euros, la boulangerie ne vaut plus que 90 000 euros. En une seule vente."),
 plan(5, "Ce chiffre a un nom : la capitalisation boursière. Ce n'est pas l'argent dans la caisse. Et il oublie les dettes."),
 plan(6, "C'est un prix. Pas forcément une valeur. Certaines entreprises valent plus que leur prix en Bourse. D'autres, beaucoup moins. Les investisseurs passent leur vie à chercher la différence."),
 appel(A)]
plans[-1]["id"] = "p7"
src = ["Exemple fictif (boulangerie découpée en 100 actions ; dernières ventes à 1 000, 1 100 puis 900 € ; 8 000 € en caisse ; emprunt de 30 000 €) : aucun chiffre réel. Même boulangerie que dans les autres vidéos.",
       "AMF, lexique, « Capitalisation boursière » : nombre d'actions multiplié par le cours de Bourse.",
       "La capitalisation ne tient compte ni de la trésorerie ni des dettes : c'est la valeur d'entreprise qui les intègre (Vernimmen, lexique : valeur d'entreprise = capitalisation + endettement net)."]
ecrire(A, A, plans, monde, ESTELLE, src)
