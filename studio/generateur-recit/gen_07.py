from monde_kit import *
A = "recit-07-vente-a-decouvert"
P, T, B = 200, 540, 880      # prêteur, toi, la Bourse
def jet(x, y, au, a=None, jusqu=None, delai=0, **k):
    e = {"t": "jeton", "x": x, "y": y, "taille": 130, "au": au, "delai": delai}
    if a: e["vol"] = dict({"a": a, "au": au, "delai": delai, "duree": .9, "arc": 170}, **k)
    if jusqu: e["jusqu_a"] = jusqu
    return e
def bil(x, y, val, au, a=None, jusqu=None, delai=0, **k):
    e = {"t": "billet", "x": x, "y": y, "e": .62, "valeur": val, "au": au, "delai": delai}
    if a: e["vol"] = dict({"a": a, "au": au, "delai": delai, "duree": .9, "arc": -150}, **k)
    if jusqu: e["jusqu_a"] = jusqu
    return e
monde = {"camera": [{"cx": 540, "cy": 1200, "z": 1.02}, cam("p6:En", 2040, 1010, 1.0, 1.1)],
 "elements": [
  {"t": "immeuble", "x": B, "y": 1300, "e": .45, "enseigne": "LA BOURSE"},
  {"t": "prix", "x": B - 40, "y": 900, "v0": 100, "taille": 70, "valeurs": [{"au": "p3:baissé", "v": 70}, {"au": "p4:Mais", "v": 100, "duree": .3}, {"au": "p4:monte", "v": 150}, {"au": "p5:zéro", "v": 0, "duree": 1.2}, {"au": "p5:monter", "v": 1000, "duree": 2.6}]},
  {"t": "silhouette", "x": T, "y": 1300, "e": .75, "couleur": "bleu"}, pil(T, 1375, "TOI", taille=40),
  pil(T, 1480, "TU N’AS PAS L’ACTION", "p1:n'as", fond="blanc", coul="encre", taille=32, jusqu_a="p2:Ça"),
  {"t": "silhouette", "x": P, "y": 1300, "e": .75, "couleur": "doux", "au": "p2:empruntes", "delai": -.5}, pil(P, 1375, "IL TE PRÊTE", "p2:empruntes", taille=30, delai=-.5),
  jet(P, 920, "p2:empruntes", [T, 920], "p2:vends", delai=-.5),
  jet(T, 920, "p2:vends", [B, 1040], disparait=True),
  bil(B, 1040, "100", "p2:vends", [T, 1215], "p3:rachètes", delai=.4),
  bil(T, 1215, "70", "p3:rachètes", [B, 1040], disparait=True), bil(T, 1215, "30", "p3:rachètes", jusqu="p4:Mais", delai=.5),
  jet(B, 1040, "p3:rachètes", [T, 920], "p3:rends", delai=.3),
  jet(T, 920, "p3:rends", [P, 920], "p4:Mais"),
  pil(T, 1480, "TU GARDES 30 €", "p3:30", fond="vert", taille=44, jusqu_a="p4:Mais"),
  bil(T, 1215, "100", "p4:Mais", jusqu="p4:rachètes"),
  bil(T, 1215, "150", "p4:rachètes", [B, 1040], disparait=True), jet(B, 1040, "p4:rachètes", [T, 920], "p5:Et", delai=.3),
  pil(T, 1480, "TU PERDS 50 €", "p4:perds", fond="rouge", taille=44, jusqu_a="p5:Et"),
  pil(T, 1480, "TON GAIN : 100 € AU PLUS", "p5:gain", fond="vert", taille=34), pil(T, 1570, "TA PERTE : SANS LIMITE", "p5:perte", fond="rouge", taille=34),
  {"t": "voiture", "x": 2040, "y": 1180, "e": 1.1}, pil(2040, 700, "OCTOBRE 2008", taille=50), {"t": "gros", "x": 2040, "y": 1420, "txt": "PARTIE 2", "taille": 150, "couleur": "blanc", "bloc": "bleu", "au": "p6:partie"},
 ]}
plans = [
 plan(1, "Tu penses qu'une action va baisser. Tu peux gagner de l'argent quand même. Comment ? En vendant une action que tu n'as pas."),
 plan(2, "Ça s'appelle la vente à découvert. Tu empruntes une action à un autre investisseur. Tu la vends tout de suite, 100 euros."),
 plan(3, "Plus tard, le prix a baissé. Tu rachètes la même action, 70 euros. Tu la rends à son propriétaire. Et tu gardes la différence : 30 euros, moins les frais d'emprunt."),
 plan(4, "Mais si le prix monte, tu dois racheter quand même. Tu avais vendu 100 euros. Tu rachètes 150. Tu perds 50 euros."),
 plan(5, "Et voilà le piège. Une action ne peut pas tomber sous zéro : ton gain est limité. Mais elle peut monter sans limite. Ta perte aussi."),
 plan(6, "En octobre 2008, des fonds d'investissement l'ont appris en deux jours, sur une seule action : Volkswagen. C'est la partie deux."),
 appel(A)]
plans[-1]["id"] = "p7"
ecrire(A, A, plans, monde, ESTELLE)
