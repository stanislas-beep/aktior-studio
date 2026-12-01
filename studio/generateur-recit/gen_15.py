from monde_kit import *
A = "recit-15-cher-ou-pas-cher"
nouveau(A, 15, "Une action à 1 000 € est-elle chère ? Compte en années", ["1 000 € L’ACTION", "C’EST CHER ?"], "COMPTE EN ANNÉES DE BÉNÉFICES",
        "Une action à 10 € n'est pas « donnée », une action à 1 000 € n'est pas « chère ». Ce qui compte : combien d'années de bénéfices tu paies.",
        ["valorisation", "bénéfices", "prix d'une action", "cher ou pas cher", "Bourse"])
Z = 2040                                             # zone d'ouverture, à droite ; zone finale à gauche (−960)
def annees(y, au, n0=0):
    return [e for i in range(5) for e in ({"t": "pieces", "x": 140 + i * 200, "y": y, "n": 5, "e": .8, "au": au, "delai": i * .12},
                                           pil(140 + i * 200, y + 78, f"AN {n0 + i + 1}", au, fond="blanc", coul="encre", taille=28, delai=i * .12))]
monde = {"camera": [{"cx": Z, "cy": 1040, "z": 1.0}, cam("p2:Reprends", 540, 1060, .95, 1.1), cam("p3:Divise", 540, 1260, .8), cam("p6:Un", -960, 1040, 1.0, 1.1)],
 "elements": [
  {"t": "jeton", "x": Z - 260, "y": 820, "taille": 170}, {"t": "prix", "x": Z - 260, "y": 1010, "v0": 10, "taille": 60, "au": "p1:10"}, pil(Z - 260, 1120, "DONNÉ ?", "p1:donné", fond="vert", taille=44, jusqu_a="p1:Faux"),
  {"t": "jeton", "x": Z + 260, "y": 820, "taille": 170}, {"t": "prix", "x": Z + 260, "y": 1010, "v0": 1000, "taille": 60, "au": "p1:action~2", "delai": .3}, pil(Z + 260, 1120, "CHER ?", "p1:cher", fond="rouge", taille=44, jusqu_a="p1:Faux"),
  {"t": "gros", "x": Z, "y": 1330, "txt": "FAUX", "taille": 170, "couleur": "blanc", "bloc": "bleu", "au": "p1:Faux"},
  {"t": "boutique", "x": 540, "y": 1000, "e": 1.15},
  {"t": "prix", "x": 540, "y": 1095, "v0": 100000, "taille": 84, "au": "p2:vaut", "valeurs": [{"au": "p4:double", "v": 200000}]},
  pil(540, 1240, "ELLE GAGNE 20 000 € PAR AN", "p2:gagne", fond="vert", taille=40),
  *annees(1500, "p3:années"), pil(540, 1335, "100 000 ÷ 20 000 = 5", "p3:Divise", fond="bleu", taille=44, jusqu_a="p4:Maintenant"),
  *annees(1730, "p4:désormais", 5), pil(540, 1335, "200 000 ÷ 20 000 = 10", "p4:désormais", fond="bleu", taille=44),
  pil(540, 1900, "5 ANNÉES DE BÉNÉFICES", "p3:années", taille=44, jusqu_a="p4:désormais"), pil(540, 1900, "10 ANNÉES DE BÉNÉFICES", "p4:désormais", fond="rouge", taille=44, jusqu_a="p5:Ce"),
  pil(540, 1900, "LE PRIX ÷ LES BÉNÉFICES", "p5:prix", fond="bleu", taille=48),
  {"t": "courbe", "x": -1400, "y": 640, "l": 880, "h": 460, "sens": "hausse", "titre": "LES BÉNÉFICES ATTENDUS", "au": "p6:attend", "duree": 1.6},
  pil(-960, 1250, "UN CHIFFRE ÉLEVÉ = UN PARI SUR LA SUITE", "p6:attend", taille=34), {"t": "pin", "x": -640, "y": 760, "au": "p6:Reste"},
  {"t": "gros", "x": -960, "y": 1430, "txt": "VIENDRONT-ILS ?", "taille": 110, "couleur": "blanc", "bloc": "bleu", "au": "p6:Reste"},
 ]}
T = ["Une action à 10 euros, c'est donné. Une action à 1 000 euros, c'est cher. Faux. Le prix d'une action, tout seul, ne dit rien.",
 "Reprends la boulangerie. En Bourse, elle vaut 100 000 euros. Et elle gagne 20 000 euros par an.",
 "Divise l'un par l'autre : ça fait cinq. Si tu achetais toute la boulangerie, il faudrait cinq années de bénéfices pour retrouver ta mise.",
 "Maintenant, tout le monde la veut. Son prix double : 200 000 euros. Ses bénéfices, eux, n'ont pas bougé. Tu paies désormais dix années de bénéfices.",
 "Même boutique, même pain. Mais deux fois plus chère. Ce chiffre, les investisseurs le regardent tout le temps : le prix, divisé par les bénéfices.",
 "Un chiffre élevé n'est pas forcément mauvais : il dit que l'on attend des bénéfices qui grandissent. Reste à savoir s'ils viendront."]
plans = [plan(i + 1, t) for i, t in enumerate(T)] + [dernier(7, "Envoie cette vidéo à celui qui trouve une action chère à cause de son prix. Et abonne-toi pour la suite.", "trouve", ["Cher ou pas cher ?", "Compte en années", "de bénéfices."], "÷", "LA SUITE ARRIVE")]
src = ["Exemple fictif (boulangerie valant 100 000 € puis 200 000 € en Bourse, bénéfice annuel de 20 000 € ; actions à 10 € et 1 000 € de l'accroche) : aucun chiffre réel. Calculs : 100 000 / 20 000 = 5 ; 200 000 / 20 000 = 10.",
       "Rapport cours / bénéfice (capitalisation divisée par le bénéfice net, ou cours divisé par le bénéfice par action) : il s'exprime en nombre d'années de bénéfices (La finance pour tous, « Le PER » ; Vernimmen, lexique, « PER »). Le sigle n'est volontairement pas prononcé.",
       "Un rapport élevé traduit en général des anticipations de croissance des bénéfices, sans garantie (mêmes sources). « Retrouver ta mise » suppose des bénéfices constants : simplification assumée. Aucun conseil d'investissement."]
ecrire(A, A, plans, monde, ESTELLE, src)
