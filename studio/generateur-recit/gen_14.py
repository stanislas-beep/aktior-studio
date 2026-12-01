from monde_kit import *
A = "recit-14-ventes-ou-benefice"
nouveau(A, 14, "200 000 € de ventes : combien reste-t-il à la fin ?", ["200 000 € DE VENTES", "ELLE EST RICHE ?"], "CE QUI RESTE À LA FIN",
        "La boulangerie vend pour 200 000 € de pain. Une fois tout payé, il lui en reste 20 000. Chiffre d'affaires, bénéfice, marge : la différence en une minute.",
        ["chiffre d'affaires", "bénéfice", "marge", "comptes", "Bourse"])
D = [(185, "FARINE, BEURRE", 70000, "p3:farine"), (540, "SALAIRES", 80000, "p3:salaires"), (895, "LOYER, ÉLEC., IMPÔTS", 30000, "p3:loyer")]
BAS = (540, 1740, .8); Z2 = 2600                     # zone « deux entreprises » à droite
monde = {"camera": [{"cx": 540, "cy": 1180, "z": .85}, cam("p3:La", *BAS), cam("p5:Deux", Z2, 1040, 1.0, 1.1)],
 "elements": [
  {"t": "boutique", "x": 540, "y": 1000, "e": 1.15},
  *[{"t": "silhouette", "x": 150 + i * 130, "y": 1500, "e": .5, "couleur": "pale", "au": "p1:vendu", "delai": i * .1, "jusqu_a": "p3:La"} for i in range(3)], pil(280, 1560, "LES CLIENTS", "p1:vendu", taille=34, jusqu_a="p3:La"),
  {"t": "flux", "de": [280, 1300], "a": [800, 1260], "n": 12, "duree": 1.4, "vol": .6, "arc": 150, "au": "p1:vendu"},
  {"t": "caisse", "x": 800, "y": 1450, "v0": 0, "valeurs": [{"au": "p1:vendu", "v": 200000, "duree": 1.6}, {"au": "p3:farine", "v": 130000}, {"au": "p3:salaires", "v": 50000}, {"au": "p3:loyer", "v": 20000}]},
  {"t": "pin", "x": 980, "y": 1100, "au": "p1:riche", "jusqu_a": "p2:200"},
  pil(800, 1510, "CHIFFRE D’AFFAIRES", "p2:chiffre", fond="bleu", taille=40, jusqu_a="p3:La"),
  *[e for x, nom, v, au in D for e in (
      {"t": "flux", "de": [800, 1260], "a": [x, 1830], "n": max(3, v // 10000), "duree": .7, "vol": .6, "arc": 120, "au": au},
      {"t": "prix", "x": x, "y": 1790, "v0": v, "taille": 40, "au": au, "delai": .5, "prefixe": "− "},
      pil(x, 1880, nom, au, fond="blanc", coul="encre", taille=32, delai=.5))],
  pil(800, 1510, "LE BÉNÉFICE", "p4:bénéfice", fond="vert", taille=44),
  {"t": "barre", "x": 140, "y": 2060, "l": 800, "h": 110, "part": .1, "txt": "10 c", "au": "p4:baguette"},
  pil(540, 2000, "1 BAGUETTE = 1 €", "p4:baguette", taille=36), pil(540, 2240, "10 CENTIMES GARDÉS", "p4:garde", fond="bleu", taille=40),
  pil(540, 2330, "LA MARGE : 10 %", "p5:marge", fond="bleu", taille=56),
  # deux entreprises : mêmes ventes, pas le même bénéfice
  {"t": "boutique", "x": Z2 - 270, "y": 1150, "e": .68, "enseigne": "BOUTIQUE A"}, {"t": "boutique", "x": Z2 + 270, "y": 1150, "e": .68, "enseigne": "BOUTIQUE B"},
  pil(Z2, 760, "MÊMES VENTES : 200 000 €", "p5:autant", taille=40),
  pil(Z2 - 270, 1250, "MARGE 10 %", "p5:gagner", fond="vert", taille=38), {"t": "prix", "x": Z2 - 270, "y": 1350, "v0": 20000, "taille": 48, "au": "p5:gagner"},
  pil(Z2 + 270, 1250, "MARGE 1 %", "p5:gagner", fond="rouge", taille=38, delai=.3), {"t": "prix", "x": Z2 + 270, "y": 1350, "v0": 2000, "taille": 48, "au": "p5:gagner", "delai": .3},
  {"t": "gros", "x": Z2, "y": 1530, "txt": "ET À LA FIN ?", "taille": 100, "couleur": "blanc", "bloc": "bleu", "au": "p6:combien"},
 ]}
T = ["La boulangerie a vendu pour 200 000 euros de pain cette année. Elle est riche ? Pas si vite.",
 "200 000 euros, c'est le total de ses ventes, hors TVA. Ça s'appelle le chiffre d'affaires. Mais avant de garder un euro, la boulangère doit tout payer.",
 "La farine et le beurre : 70 000 euros. Les salaires : 80 000 euros. Le loyer, l'électricité, les impôts : 30 000 euros.",
 "Ce qui reste à la fin : 20 000 euros. Ça, c'est le bénéfice. Sur une baguette vendue un euro, la boulangerie garde dix centimes.",
 "Ce rapport a un nom : la marge. Ici, 10 %. Deux entreprises peuvent vendre autant, et ne pas gagner du tout la même chose.",
 "Alors quand on te dit qu'une entreprise fait des milliards de ventes, pose la vraie question : combien il en reste à la fin ?"]
plans = [plan(i + 1, t) for i, t in enumerate(T)] + [dernier(7, "Envoie cette vidéo à celui qui confond ventes et bénéfice. Et abonne-toi pour la suite.", "confond", ["Vendre beaucoup,", "ce n’est pas", "gagner beaucoup."], "10 %", "À SUIVRE : CHER OU PAS CHER ?")]
src = ["Exemple fictif (boulangerie : 200 000 € de ventes ; 70 000 € de matières, 80 000 € de salaires, 30 000 € de loyer, énergie et impôts ; bénéfice 20 000 € ; mêmes chiffres que la vidéo ent-s1-e1) : aucun chiffre réel. Calculs : 70 000 + 80 000 + 30 000 = 180 000 ; 200 000 − 180 000 = 20 000 ; 20 000 / 200 000 = 10 %. À l'image, la « boutique B » (mêmes ventes, marge de 1 %, soit 2 000 €) est également fictive.",
       "Insee, définitions : « Chiffre d'affaires » (montant hors taxes des ventes de biens et services sur la période ; insee.fr/fr/metadonnees/definition/c1703).",
       "Marge nette = résultat net / chiffre d'affaires (Vernimmen, lexique ; La finance pour tous, « Lire un compte de résultat »). Le bénéfice de l'exemple est un résultat net (impôts déduits)."]
ecrire(A, A, plans, monde, ESTELLE, src)
