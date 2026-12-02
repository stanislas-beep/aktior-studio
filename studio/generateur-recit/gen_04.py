from monde_kit import *
A = "recit-04-qui-fixe-le-prix"
XA, XV = [110, 250, 390], [690, 830, 970]
def gens(xs, n0, coul, au, depart=None, y0=1700):
    out = []
    for i in range(n0):
        e = {"t": "silhouette", "x": xs[i % 3], "y": y0 + (i // 3) * 230, "e": .5, "couleur": coul, "au": au, "delai": i * .08}
        if depart and i >= depart[1]: e["jusqu_a"] = depart[0]
        out.append(e)
    return out
monde = {"camera": [{"cx": 540, "cy": 1440, "z": .92}, cam("p6:Sur", 2040, 1040, 1.0, 1.1)],
 "elements": [
  {"t": "immeuble", "x": 540, "y": 1030, "e": .3}, pil(540, 1075, "ELLE DORT", "p1:dormi", taille=30, jusqu_a="p2:Alors"),
  {"t": "coche", "x": 680, "y": 920, "ok": False, "au": "p2:Ni", "jusqu_a": "p3:D'un"},
  {"t": "jeton", "x": 540, "y": 1215, "taille": 150},
  {"t": "prix", "x": 540, "y": 1400, "v0": 50, "taille": 90, "valeurs": [{"au": "p1:53", "v": 53}, {"au": "p3:monte", "v": 56}, {"au": "p4:baisse", "v": 49}, {"au": "p5:Et", "v": 50}, {"au": "p5:résultats", "v": 52}, {"au": "p5:annonce", "v": 47}, {"au": "p5:taux", "v": 50}, {"au": "p5:l'humeur", "v": 54}]},
  {"t": "pin", "x": 760, "y": 1300, "au": "p2:qui", "jusqu_a": "p3:D'un"},
  pil(540, 1700, "UNE FILE D’ATTENTE", "p2:file", fond="bleu", taille=44, jusqu_a="p3:D'un"),
  *gens(XA, 5, "bleu", "p3:D'un", ("p4:Plus", 2)),
  *[dict(e, au="p5:Et", jusqu_a="p5:annonce") for e in gens(XA, 5, "bleu", "x")[2:]], *[dict(e, au="p5:taux") for e in gens(XA, 5, "bleu", "x")[2:]],      # p5 : les acheteurs reviennent (le prix remonte), repartent à l'annonce (il baisse), reviennent avec les taux pil(250, 2005, "ACHETEURS", "p3:acheter", fond="bleu", taille=40),
  *gens(XV, 2, "blanc", "p3:De"), *[dict(e, au="p4:vendeurs") for e in gens(XV, 5, "blanc", "x")[2:]], pil(830, 2005, "VENDEURS", "p3:vendre", taille=40),
  pil(220, 900, "LES RÉSULTATS", "p5:résultats", fond="blanc", coul="encre", taille=30), pil(860, 900, "UNE ANNONCE", "p5:annonce", fond="blanc", coul="encre", taille=30),
  pil(220, 985, "LES TAUX", "p5:taux", fond="blanc", coul="encre", taille=30), pil(860, 985, "L’HUMEUR DU JOUR", "p5:l'humeur", fond="blanc", coul="encre", taille=30),
  {"t": "courbe", "x": 1600, "y": 600, "l": 880, "h": 400, "sens": "zigzag", "titre": "SUR UN JOUR : UN AVIS", "au": "p6:Sur", "duree": 1.2},
  {"t": "courbe", "x": 1600, "y": 1050, "l": 880, "h": 400, "sens": "hausse", "titre": "SUR DES ANNÉES : LES BÉNÉFICES", "au": "p6:années", "duree": 1.5},
  {"t": "gros", "x": 2040, "y": 1640, "txt": "PARTIE 2", "taille": 150, "couleur": "blanc", "bloc": "bleu", "au": "p6:partie"},
 ]}
T = ["Hier soir, ton action coûtait 50 euros. Ce matin, 53. L'entreprise, elle, a dormi toute la nuit.",
 "Alors qui a changé le prix ? Personne ne le fixe. Ni l'entreprise, ni la Bourse. Il sort d'une file d'attente.",
 "D'un côté, ceux qui veulent acheter. De l'autre, ceux qui veulent vendre. Plus d'acheteurs que de vendeurs : le prix monte.",
 "Plus de vendeurs que d'acheteurs : le prix baisse. Comme sur n'importe quel marché.",
 "Et pourquoi veulent-ils acheter ou vendre ? Les résultats de l'entreprise. Une annonce. Les taux d'intérêt. Et parfois, juste l'humeur du jour.",
 "Sur un jour, le prix n'est donc qu'un avis. Sur des années, il a tendance à suivre les bénéfices. Mais quand on multiplie ce prix par toutes les actions, on obtient un chiffre énorme. C'est la partie deux."]
plans = [plan(i + 1, t) for i, t in enumerate(T)] + [appel(A)]
plans[-1]["id"] = "p7"
ecrire(A, A, plans, monde, ESTELLE)
