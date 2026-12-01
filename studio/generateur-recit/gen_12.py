from monde_kit import *
A = "recit-12-augmentation-de-capital"
nouveau(A, 12, "La boulangerie crée 25 actions : ta part rétrécit", ["ELLE CRÉE 25 ACTIONS", "TA PART RÉTRÉCIT ?"], "LA DILUTION, EN VRAI",
        "Ta boulangerie crée 25 nouvelles actions. Ta part passe de 1 % à 0,8 %. As-tu perdu de l'argent ? Pas forcément : voilà ce qu'est une augmentation de capital.",
        ["augmentation de capital", "dilution", "action", "actionnaire", "Bourse"])
BX, BY = 990, 1635                                   # bloc des 25 nouvelles actions (5 × 5), à droite de la grille
def nv(i): r, c = divmod(i, 5); return BX + c * 70, BY + r * 70
LARGE = (760, 1720, .6)
monde = {"camera": [{"cx": 900, "cy": 1090, "z": .68}, cam("p2:Aujourd'hui", 600, 1440, .68, 1.1), cam("p3:Elle", *LARGE), cam("p5:Tu", 760, 1380, .62), cam("p6:Tout", 900, 1090, .68, 1.1)],
 "elements": [
  {"t": "boutique", "x": 540, "y": 1000, "e": 1.15},
  {"t": "boutique", "x": 1330, "y": 1000, "e": .8, "enseigne": "BOUTIQUE N° 2", "opacite": .3, "au": "p1:deuxième", "jusqu_a": "p6:deuxième"}, {"t": "pin", "x": 1330, "y": 520, "au": "p1:deuxième", "jusqu_a": "p2:Aujourd'hui"},
  {"t": "boutique", "x": 1330, "y": 1000, "e": .8, "enseigne": "BOUTIQUE N° 2", "au": "p6:deuxième"}, {"t": "pin", "x": 1330, "y": 520, "au": "p6:rapportera"},
  pil(1330, 1090, "IL FAUT 25 000 €", "p1:faut", fond="bleu", taille=40, jusqu_a="p2:Aujourd'hui"),
  {"t": "caisse", "x": 250, "y": 1520, "v0": 8000, "valeurs": [{"au": "p3:entrent", "v": 33000, "duree": 1.6}]},
  {"t": "parts", "x": 190, "y": 1600, "cote": 700, "au": "p2:découpée", "tienne": MOI, "tienne_au": "p2:Une"},
  {"t": "prix", "x": 540, "y": 1095, "v0": 100000, "taille": 84, "au": "p2:Aujourd'hui", "valeurs": [{"au": "p3:entrent", "delai": 1.2, "v": 125000}]},
  pil(540, 2370, "100 ACTIONS", "p2:100", taille=70, jusqu_a="p4:Maintenant"), pil(540, 2490, "TA PART : 1 %", "p2:possèdes", fond="bleu", taille=64, jusqu_a="p4:passée"),
  *[{"t": "jeton", "x": nv(i)[0], "y": nv(i)[1], "taille": 60, "au": "p3:crée", "delai": i * .04} for i in range(25)],
  pil(BX + 140, 2030, "25 NOUVELLES ACTIONS", "p3:crée", fond="bleu", taille=44, jusqu_a="p4:Maintenant"),
  *[{"t": "silhouette", "x": 1480, "y": 1700 + i * 190, "e": .42, "couleur": "pale", "au": "p3:nouveaux", "delai": i * .1} for i in range(3)],
  {"t": "flux", "de": [1480, 1750], "a": [250, 1330], "n": 25, "duree": 1.6, "vol": .7, "arc": 260, "r": 22, "au": "p3:entrent"},
  pil(250, 1570, "+ 25 000 €", "p3:entrent", fond="vert", taille=40, delai=1.2, jusqu_a="p4:Maintenant"),
  pil(700, 2370, "125 ACTIONS", "p4:Maintenant", taille=70), pil(700, 2490, "TA PART : 0,8 %", "p4:passée", fond="rouge", taille=64, jusqu_a="p5:Tu"),
  pil(1160, 1560, "LA DILUTION", "p4:dilution", fond="encre", taille=60, jusqu_a="p5:Tu"),
  pil(700, 2490, "TON ACTION : TOUJOURS 1 000 €", "p5:toujours", fond="bleu", taille=54),
  pil(900, 1330, "AUGMENTATION DE CAPITAL", "p6:augmentation", fond="bleu", taille=56),
 ]}
T = ["La boulangerie veut ouvrir une deuxième boutique. Il lui faut 25 000 euros. Elle ne va pas à la banque : elle crée de nouvelles actions.",
 "Aujourd'hui, elle est découpée en 100 actions. Une est à toi : tu possèdes 1 % de la boulangerie.",
 "Elle en crée 25 de plus, et les vend 1 000 euros chacune à de nouveaux actionnaires. 25 000 euros entrent dans la caisse.",
 "Maintenant, il y a 125 actions. Tu en as toujours une. Mais ta part est passée de 1 % à 0,8 %. C'est la dilution.",
 "Tu as perdu de l'argent ? Pas forcément. La boulangerie vaut 25 000 euros de plus : ton action vaut toujours 1 000 euros.",
 "Tout dépend de ce que rapportera la deuxième boutique. Et du prix auquel les nouvelles actions sont vendues. C'est ça, une augmentation de capital."]
plans = [plan(i + 1, t) for i, t in enumerate(T)] + [dernier(7, "Envoie cette vidéo à celui qui a peur du mot dilution. Et abonne-toi pour la suite.", "peur", ["Une part plus petite", "d’un gâteau", "plus gros."], "0,8 %", "À SUIVRE : EMPRUNTER À LA BANQUE")]
src = ["Exemple fictif (boulangerie de 100 000 €, 100 actions de 1 000 € ; 25 actions nouvelles vendues 1 000 € ; 8 000 € en caisse) : aucun chiffre réel. Calculs : 100 000 + 25 000 = 125 000 € ; 125 000 / 125 = 1 000 € ; 1 / 125 = 0,8 %.",
       "AMF, Épargne Info Service, « Les augmentations de capital » : émission d'actions nouvelles pour lever des fonds ; l'actionnaire qui ne participe pas voit sa part du capital diminuer (dilution).",
       "Code de commerce, art. L. 225-129 (décision de l'assemblée générale extraordinaire) et L. 225-132 (droit préférentiel de souscription). Simplification assumée : le droit préférentiel de souscription des actionnaires existants n'est pas évoqué ; l'effet sur la valeur dépend du prix d'émission (dit au plan 6)."]
ecrire(A, A, plans, monde, ESTELLE, src)
