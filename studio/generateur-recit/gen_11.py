from monde_kit import *
A = "recit-11-carnet-d-ordres"
nouveau(A, 11, "Ton ordre d'achat ne passe pas : voilà pourquoi", ["TON ORDRE D’ACHAT", "NE PASSE PAS ?"], "DEUX LISTES, UN PRIX",
        "Tu proposes 990 € pour une action. Il ne se passe rien. En Bourse, il n'y a pas de vendeur officiel : juste deux listes, et un prix quand elles se croisent.",
        ["carnet d'ordres", "cours de Bourse", "ordre d'achat", "action", "débuter en Bourse"])
Y = [1040, 1220, 1400]
def rang(x_sil, x_prix, y, v, coul, au, delai=0, **k):
    return [dict({"t": "silhouette", "x": x_sil, "y": y + 62, "e": .32, "couleur": coul, "au": au, "delai": delai}, **k),
            dict({"t": "prix", "x": x_prix, "y": y, "v0": v, "taille": 46, "au": au, "delai": delai}, **k)]
monde = {"camera": [{"cx": 540, "cy": 1040, "z": 1.0}],
 "elements": [
  {"t": "jeton", "x": 540, "y": 615, "taille": 110}, pil(540, 715, "1 ACTION DE LA BOULANGERIE", taille=28, jusqu_a="p5:Et"),
  # ta ligne : 990 €, puis 1 000 €
  {"t": "silhouette", "x": 110, "y": Y[0] + 62, "e": .32, "couleur": "bleu", "au": "p1:Tu"}, pil(110, Y[0] - 112, "TOI", "p1:Tu", taille=26),
  {"t": "prix", "x": 330, "y": Y[0], "v0": 990, "taille": 46, "au": "p1:proposes", "fond": "bleu", "valeurs": [{"au": "p4:montes", "v": 1000}]},
  {"t": "pin", "x": 760, "y": Y[0], "au": "p1:rien", "jusqu_a": "p2:Parce"},
  pil(270, 925, "ACHETEURS", "p2:acheteurs", fond="bleu", taille=40), *rang(110, 330, Y[1], 980, "pale", "p2:acheteurs", .15), *rang(110, 330, Y[2], 970, "pale", "p2:acheteurs", .3),
  pil(270, 850, "LE PRIX QU’ILS OFFRENT", "p2:prêts", fond="blanc", coul="encre", taille=26, jusqu_a="p4:Deux"),
  pil(810, 925, "VENDEURS", "p3:vendeurs", taille=40), *rang(970, 750, Y[0], 1000, "blanc", "p3:vendeurs", .1, jusqu_a="p5:Et"), *rang(970, 750, Y[1], 1010, "blanc", "p3:vendeurs", .25), *rang(970, 750, Y[2], 1020, "blanc", "p3:vendeurs", .4),
  pil(810, 850, "LE PRIX QU’ILS DEMANDENT", "p3:demandent", fond="blanc", coul="encre", taille=26, jusqu_a="p4:Deux"),
  {"t": "coche", "x": 540, "y": Y[0], "ok": False, "r": 44, "au": "p3:croisent", "jusqu_a": "p4:Deux"}, pil(540, Y[0] + 86, "PAS D’ÉCHANGE", "p3:pas~2", fond="rouge", taille=30, jusqu_a="p4:Deux"),
  pil(540, 1540, "1. ATTENDRE", "p4:attends", fond="blanc", coul="encre", taille=34, jusqu_a="p5:Et"), pil(540, 1540, "2. MONTER À 1 000 €", "p4:montes", fond="bleu", taille=34, jusqu_a="p5:Et"),
  {"t": "coche", "x": 540, "y": Y[0], "ok": True, "r": 44, "au": "p4:l'échange", "jusqu_a": "p5:Et"},
  {"t": "jeton", "x": 900, "y": Y[0] - 90, "taille": 60, "au": "p4:l'échange", "vol": {"a": [180, Y[0] - 90], "au": "p4:l'échange", "duree": .9, "arc": 140}, "jusqu_a": "p5:Et"},
  {"t": "billet", "x": 250, "y": Y[0] + 90, "e": .5, "valeur": "1000", "au": "p4:l'échange", "vol": {"a": [860, Y[0] + 90], "au": "p4:l'échange", "duree": .9, "arc": -120, "disparait": True}},
  pil(540, 1540, "DERNIER ÉCHANGE", "p5:Et", fond="vert", taille=34, jusqu_a="p6:Ces"),
  {"t": "prix", "x": 540, "y": 755, "v0": 1000, "taille": 60, "au": "p5:prix~2", "fond": "bleu"}, pil(540, 838, "PRIX AFFICHÉ", "p5:affiché", taille=28),
  pil(540, 1540, "LE CARNET D’ORDRES", "p6:carnet", fond="bleu", taille=50),
 ]}
T = ["Tu veux acheter une action de la boulangerie. Tu proposes 990 euros. Et il ne se passe rien. Pourquoi ?",
 "Parce qu'en Bourse, il n'y a pas de vendeur officiel. Juste deux listes. D'un côté, les acheteurs, avec le prix qu'ils sont prêts à payer.",
 "De l'autre, les vendeurs, avec le prix qu'ils demandent. Le moins cher veut 1 000 euros. Toi, tu offres 990 euros. Vos prix ne se croisent pas : pas d'échange.",
 "Deux solutions. Tu attends qu'un vendeur accepte ton prix. Ou tu montes à 1 000 euros. Là, l'échange se fait tout de suite.",
 "Et ce prix, 1 000 euros, devient le prix affiché de l'action. Celui que tout le monde voit.",
 "Ces deux listes ont un nom : le carnet d'ordres. Le cours de Bourse, c'est simplement le prix du dernier échange."]
plans = [plan(i + 1, t) for i, t in enumerate(T)] + [dernier(7, "Envoie cette vidéo à celui qui croit que la Bourse fixe les prix. Et abonne-toi pour la suite.", "croit", ["Personne ne fixe", "le prix. Il sort", "du carnet d’ordres."], "1 000 €", "À SUIVRE : CRÉER DES ACTIONS")]
src = ["Exemple fictif (action de la boulangerie ; acheteurs à 990, 980, 970 € ; vendeurs à 1 000, 1 010, 1 020 €) : aucun chiffre réel.",
       "AMF, Épargne Info Service, « Passer un ordre de Bourse » : un ordre à cours limité n'est exécuté que si le marché atteint le prix fixé ; le carnet d'ordres recense les ordres d'achat et de vente en attente, classés par prix.",
       "Euronext, règles de marché (livre I) : en continu, une transaction a lieu quand un ordre d'achat et un ordre de vente sont à des prix compatibles ; le cours affiché est celui de la dernière transaction."]
ecrire(A, A, plans, monde, ESTELLE, src)
