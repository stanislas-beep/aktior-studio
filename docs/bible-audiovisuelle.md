# Bible audiovisuelle Aktior Studio (v3, 04/12/2026, retouche typographique ; v2 du 29/11/2026 — référence : « C'est quoi, une action ? »)

Extension vidéo du design system du site (claude/design-system.md v1.1 §9 et §11). Aucune identité parallèle.

## Couleurs
Fond blanc uni, sans quadrillage (retouche « encre, papier, un bleu », 04/12/2026). Encre #0E1116, bleu Aktior #2447E6 (un seul accent par écran),
bleu doux #EEF1FE (encadrés), gris #525A67 / #8A929F / #D5DAE2. Exceptions illustrations : peaux #F2D9C7 #D9A88A #8D5A3B,
costume #262C36. Vert/rouge réservés à achat/cession, jamais décoratifs.

## Typographie
Atkinson Hyperlegible Next partout (titres 700-800, corps 400-600, étiquettes 600-700), comme le site. Casse normale à l'écran : les storyboards peuvent écrire en capitales, `casse_ecran()` convertit au rendu en gardant sigles et noms propres ; enseignes et tampons restent en capitales (objets du décor). Pas de crochets autour des étiquettes. Rien sous 30 px à l'écran.
Titres 64-110 px, chiffres clés 220-250 px, sous-titres 54 px.

## Logo et en-tête
Logo [•] aktior en haut à gauche (y 250, hauteur 54) ; étiquette de série dessous, en casse normale et sans crochets :
« Les bases · S1 ép. 3 », « Les grandes manœuvres · PagesJaunes 1/3 ».
Étiquette d'époque ou de rubrique au-dessus du titre : « Francfort · octobre 2008 ». Carton final : logo centré, titre de l'épisode suivant, bouton bleu « aktior.com ».

## Zones (1080 × 1920)
Haut 0-200 et bas > 1480 : réservés à l'interface des applications. Scène 560-1300. Sous-titres : bandeau encre 85 %,
x 130-950, y 1340-1452, point bleu, mot prononcé en blanc, mots à venir à 42 %. Rien d'informatif à x > 950.

## Gabarits
scène (personnages, décor), chiffre (calcul + chiffre clé qui défile), frise (étapes), titre (phrase forte, encadré
« Ce que le minoritaire doit retenir »), courbe (cours qui se dessine point par poi## Animation et transitions (v2 — composants dans studio/studio.py)
Toute apparition est ancrée sur un mot prononcé. Pas d'écran vide plus d'une seconde. Jamais de rebond.
- `masque()` : titres révélés par un cache, ligne par ligne (0,6 s, décalage 0,12-0,14 s). Signature des titres.
- `monte()` : textes et lignes de données, glissement court (24-34 px) + fondu, 0,55 s. Libellé depuis la gauche, valeur depuis la droite.
- `pop()` : blocs (cartes, encadrés, bulles), échelle 0,95 → 1 sans rebond, 0,45 s.
- `trace()` : courbes et traits dessinés à vitesse constante. Chiffres clés : défilement 0,7-0,8 s puis soulignement dessiné.
- Courbes d'accélération : `ease_expo` pour les entrées, `ease_io` pour les mouvements continus (gestes, découpe, caméra).
- Entre deux plans : le contenu sort (0,26 s, après la fin de la voix) puis le suivant entre (0,42 s) ; l'habillage (logo, étiquette, barre de chapitres) ne bouge pas.
- Barre de chapitres (y 400) : un segment par plan, le segment courant se remplit en bleu.
- Un élément qui n'est plus commenté disparaît (ex. titre d'accroche à `jusqu_a`).
- Poussée de caméra lente (≤ 4 %) sur les scènes ; aucun mouvement permanent ailleurs.

## Compositions de référence
- Scène large (`personnage`, cadrage "large") : sol y 1310, protagoniste à gauche (échelle 1,3), décor à l'échelle à droite qui sort du cadre, second rôle dans l'embrasure, bulle dans la zone du titre une fois celui-ci sorti.
- Portrait + données (`personnage`, cadrage "rapproche") : cartouche bleu doux 480 × 700 à gauche (plan taille), colonne de droite = étiquette, phrase en titre masqué, chiffre clé 210 px.
- Bloc qui se découpe (`grille` avec "bloc") : l'entreprise entière en carré encre avec sa valeur, découpe en vague, une part agrandie en bleu avec son prix.
- Calcul (`chiffre`) : carte ajustée au nombre de lignes, résultat 230 px souligné.
- Phrase forte + illustration (`titre` avec "illustration") : "assemblee" (15 pictogrammes, cartons de vote, le protagoniste en bleu), "baisse" (repère pointillé, tracé encre puis rouge). Encadré « à retenir » en bleu doux à cadre plein (jamais de barre sur un seul côté), calé en bas (y ≤ 1300).

## Objet récurrent
La part = le carré bleu `jeton()` : case de la grille, objet dans la main du protagoniste, repère des graphiques. À reprendre dans toute la série « Les bases ».

## Personnages (v4)
Léa et Hugo alternent (parité). `hugo2` : oreille, nez, tête qui accompagne le geste, objet tenu. Rôles secondaires en #262C36 (`patronne` : tablier blanc).
Le narrateur parle des personnages à la troisième personne : pas de synchronisation labiale ; la vie vient du regard, du clignement, de la respiration et des gestes ancrés sur les mots.
Décor à l'échelle (`devanture`) : une porte dépasse la tête. Jamais de personne réelle reconnaissable.

econnaissable : rôle dessiné + nom écrit.

## Son
Voix Estelle (Léa) et voix d'homme 928 réglages B / C (Hugo, récits), −16 LUFS (−17 à −12), crête ≤ −1 dBFS, nappe discrète,
« pop » sur les apparitions. Prononciation des sigles et noms propres contrôlée (sigles.py, NOMS_PROPRES).

## Couverture
Image extraite au moment `couverture_t` du storyboard (titre lisible, sans sous-titre), 1080 × 1920.
