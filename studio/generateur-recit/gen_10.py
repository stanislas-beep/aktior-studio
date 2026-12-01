from monde_kit import *
A = "recit-10-une-action"
toi = (1080, 2150)
monde = {"camera": [{"cx": 540, "cy": 1010, "z": 1.0}, cam("p2:Imagine", 600, 1440, .68), cam("p3:Une", 700, 1880, .8), cam("p4:Premier", 540, 1749, .95), cam("p5:Deuxième", -960, 1040, 1.0, 1.1), cam("p6:Mais", 540, 1010, 1.0, 1.1)],
 "elements": [
  {"t": "boutique", "x": 540, "y": 1000, "e": 1.15},
  {"t": "billet", "x": 800, "y": 1290, "e": 1.1, "valeur": "1000", "au": "p1:1", "jusqu_a": "p2:Imagine"}, {"t": "pin", "x": 880, "y": 700, "au": "p1:quoi", "jusqu_a": "p2:Imagine"},
  {"t": "caisse", "x": 250, "y": 1520, "v0": 8000, "valeurs": [{"au": "p4:distribue", "v": 3000, "duree": 1.6}]},
  {"t": "parts", "x": 190, "y": 1600, "cote": 700, "au": "p2:découpée", "tienne": MOI, "tienne_au": "p3:achètes"},
  {"t": "prix", "x": 540, "y": 1095, "v0": 100000, "taille": 84, "au": "p2:vaut", "valeurs": [{"au": "p6:perdre", "v": 80000}]},
  pil(540, 2370, "CHAQUE PART : 1 000 €", "p2:Chaque", fond="bleu", taille=50, jusqu_a="p3:Une"),
  {"t": "silhouette", "x": toi[0], "y": toi[1], "e": .8, "couleur": "bleu", "au": "p3:Tu"}, pil(toi[0], toi[1] + 80, "TOI", "p3:Tu", taille=38),
  {"t": "billet", "x": toi[0], "y": 1900, "e": .6, "valeur": "1000", "au": "p3:achètes", "vol": {"a": list(cell(MOI)), "au": "p3:achètes", "duree": .9, "arc": -120, "disparait": True}},
  {"t": "jeton", "x": CXM, "y": CYM, "taille": 64, "au": "p3:achètes", "delai": .5, "vol": {"a": [toi[0], 1810], "au": "p3:achètes", "delai": .5, "duree": .9, "arc": 160}, "jusqu_a": "p4:Premier"},
  pil(540, 2370, "1 % DE LA BOULANGERIE", "p3:centième", fond="bleu", taille=46, jusqu_a="p4:Premier"),
  pil(toi[0] - 60, 1650, "TITRE DE PROPRIÉTÉ", "p3:titre", taille=30, jusqu_a="p4:Premier"),
  {"t": "flux", "de": [250, 1330], "vers_grille": G, "n": 100, "duree": 1.7, "vol": .55, "au": "p4:distribue", "r": 20, "reste": True, "jusqu_a": "p5:Deuxième"},
  {"t": "prix", "x": CXM + 150, "y": CYM - 70, "v0": 50, "signe": True, "taille": 40, "au": "p4:50", "jusqu_a": "p5:Deuxième"},
  pil(CXM, CYM + 90, "LE DIVIDENDE", "p4:dividende", fond="bleu", taille=30, jusqu_a="p5:Deuxième"),
  {"t": "votant", "x": -1330, "y": 1420, "e": .72, "couleur": "blanc", "leve_au": "p5:votent"}, {"t": "votant", "x": -1083, "y": 1420, "e": .72, "couleur": "bleu", "leve_au": "p5:votent", "leve_delai": .12},
  {"t": "votant", "x": -837, "y": 1420, "e": .72, "couleur": "pale", "leve_au": "p5:votent", "leve_delai": .24}, {"t": "votant", "x": -590, "y": 1420, "e": .72, "couleur": "blanc", "leve_au": "p5:votent", "leve_delai": .36},
  pil(-1083, 1500, "TOI", taille=36),
  {"t": "document", "x": -1340, "y": 580, "l": 760, "h": 330, "titre": "ASSEMBLÉE GÉNÉRALE", "lignes": ["Une fois par an"], "au": "p5:assemblée", "delai": -.3},
  pil(-960, 1610, "1 ACTION = 1 VOIX", "p5:voix~2", fond="bleu", taille=54),
  pil(770, 1260, "TA PART : 800 €", "p6:valeur", fond="rouge", taille=50), {"t": "coche", "x": 770, "y": 1400, "ok": False, "r": 60, "au": "p6:remboursera"},
 ]}
T = ["La boulangère de ton quartier te propose un marché : 1 000 euros, et un morceau de sa boutique est à toi. Tu achètes quoi, exactement ?",
 "Imagine la boutique découpée en 100 parts égales. Elle vaut 100 000 euros. Chaque part : 1 000 euros.",
 "Une de ces parts, c'est une action. Tu en achètes une. Tu deviens actionnaire : propriétaire d'un centième de la boulangerie. Ce n'est pas un prêt, ni un ticket de loterie : c'est un vrai titre de propriété.",
 "Premier droit : une part des bénéfices. Si la boutique distribue 5 000 euros, tu touches 50 euros. C'est le dividende.",
 "Deuxième droit : une voix. Une fois par an, les actionnaires votent en assemblée générale. En général, une action, une voix.",
 "Mais rien n'est garanti. Si la boulangerie va mal, ta part peut perdre de la valeur. Et personne ne te la remboursera."]
plans = [plan(i + 1, t) for i, t in enumerate(T)] + [appel(A)]
plans[-1]["id"] = "p7"
import json
src = json.loads((SB / f"{A}.json").read_text())["sources"] + ["Exemple fictif complété : 8 000 € en caisse ; baisse de valeur illustrée par 100 000 → 80 000 € (part de 1 000 → 800 €), chiffres d'illustration."]
ecrire(A, A, plans, monde, ESTELLE, src)
