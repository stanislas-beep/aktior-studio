"""Bibliothèque graphique Aktior Media Studio — personnages récurrents et décor (v3, revue DA du 28/11/2026).

Style « illustration éditoriale » : contour encre #0E1116 régulier, aplats dans la palette du design system
(encre, bleu #2447E6, bleu doux #EEF1FE, gris #525A67 / #8A929F) + exceptions documentées : peaux, costume #262C36.
Proportions réalistes, têtes de trois quarts tournées vers l'interlocuteur, mains en moufle avec pouce,
pieds orientés, visages minimaux mais lisibles sur téléphone (yeux 10×13 px, sourcils et bouche 4,5 px).
Origine (0, 0) = milieu des pieds ; on place un personnage avec translate. Rôles fixes : Léa (minoritaire) en bleu.
"""
import math

ENCRE, BLEU, BLEU_D, GRIS, GRIS3 = "#0E1116", "#2447E6", "#EEF1FE", "#525A67", "#8A929F"
PEAU_L, PEAU_M, COSTUME = "#F2D9C7", "#D9A88A", "#262C36"
EP = 3.2                                   # contour (≈ 4 px à l'écran au cadrage standard)
T = f'stroke="{ENCRE}" stroke-width="{EP}" stroke-linejoin="round" stroke-linecap="round"'
TD = f'stroke="{ENCRE}" stroke-width="{EP / 1.65:.2f}" stroke-linejoin="round" stroke-linecap="round"'   # décor agrandi ×1,65 : même épaisseur rendue
SOL = 1090


def membre(points, couleur, ep=20):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    return (f'<path d="{d}" fill="none" stroke="{ENCRE}" stroke-width="{ep + 2 * EP}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{couleur}" stroke-width="{ep}" stroke-linecap="round" stroke-linejoin="round"/>')


def main(x, y, rot, peau, ech=0.8):
    """Main en moufle, pouce détaché (jamais un cercle)."""
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({ech})">'
            f'<path d="M-11 -6 C-11 -16 -5 -19 0 -19 C6 -19 11 -16 11 -6 V7 C11 14 6 17 0 17 C-6 17 -11 14 -11 7 Z" fill="{peau}" {T}/>'
            f'<path d="M-10 -1 C-19 -3 -21 -11 -16 -14 C-12 -16 -9 -12 -8 -7" fill="{peau}" {T}/></g>')


def chaussure(x, vers_gauche=True):
    s = -1 if vers_gauche else 1
    return (f'<path d="M{x - 14 * s} -10 H{x + 14 * s} Q{x + 20 * s} -10 {x + 26 * s} -2 L{x + 26 * s} 2 H{x - 16 * s} Z" '
            f'fill="{ENCRE}" {T}/>')


def _yeux(expr, cligne, dx):
    if cligne:
        return f'<path d="M{-19 + dx} -2 h12 M{7 + dx} -2 h12" stroke="{ENCRE}" stroke-width="4.5" stroke-linecap="round"/>'
    oy, r = {"surprise": (-1, 7.5), "hesite": (-3, 6.5)}.get(expr, (0, 6.5))
    ox = dx + (-4 if expr == "hesite" else 0)
    return (f'<ellipse cx="{-13 + ox}" cy="{-2 + oy}" rx="{r * .77:.1f}" ry="{r}" fill="{ENCRE}"/>'
            f'<ellipse cx="{13 + ox}" cy="{-2 + oy}" rx="{r * .77:.1f}" ry="{r}" fill="{ENCRE}"/>')


def _visage(expr, cligne, dx):
    sourcils = {"neutre": "M-23 -17 q8 -4 15 -1 M8 -18 q8 -3 15 1",
                "surprise": "M-23 -24 q8 -7 15 -3 M8 -27 q8 -4 15 3",
                "hesite": "M-23 -15 q8 -1 15 1 M8 -24 q8 -6 15 0",
                "sourire": "M-23 -19 q8 -4 15 -1 M8 -20 q8 -3 15 1",
                "serieux": "M-23 -17 q8 2 15 2 M8 -15 q8 0 15 -2"}[expr]
    bouche = {"neutre": "M-10 22 q10 6 20 0", "sourire": "M-11 21 q11 10 22 0", "serieux": "M-9 24 h18",
              "hesite": "M-11 24 q5 -4 11 0 q5 4 11 0"}.get(expr)
    b = (f'<ellipse cx="{dx}" cy="25" rx="6.5" ry="8" fill="{ENCRE}"/>' if expr == "surprise" else
         f'<path d="{bouche}" transform="translate({dx} 0)" fill="none" stroke="{ENCRE}" stroke-width="4.5" stroke-linecap="round"/>')
    return (_yeux(expr, cligne, dx) +
            f'<path d="{sourcils}" transform="translate({dx} 0)" fill="none" stroke="{ENCRE}" stroke-width="5" stroke-linecap="round"/>' + b)


# ---------------------------------------------------------------- Léa, la petite actionnaire (regarde vers la gauche)
def lea(x, expr="neutre", t=0.0, tilt=0.0, echelle=1.15):
    souffle = math.sin(t * math.pi) * 2.2
    cligne = (t % 3.3) < 0.12
    tete = f'''<g transform="translate(0 {souffle:.2f}) rotate({tilt:.2f} 0 -318)">
        <path d="M-11 -336 h22 v20 h-22 z" fill="{PEAU_L}" {T}/>
        <path d="M-43 -384 C-48 -434 -24 -454 -2 -454 C22 -454 45 -436 40 -386 L42 -344 C36 -350 34 -364 32 -376 Z" fill="{ENCRE}"/>
        <ellipse cx="0" cy="-374" rx="36" ry="41" fill="{PEAU_L}" {T}/>
        <path d="M-41 -390 C-44 -426 -24 -446 0 -444 C22 -442 40 -426 34 -394 C24 -406 12 -416 -12 -420 C-24 -412 -34 -402 -41 -390 Z" fill="{ENCRE}"/>
        <path d="M32 -392 C50 -372 50 -344 40 -328 L30 -336 C38 -352 38 -370 28 -384 Z" fill="{ENCRE}"/>
        <g transform="translate(0 -374)">{_visage(expr, cligne, -6)}</g>
      </g>'''
    corps = f'''
      {membre([(-14, -150), (-20, -12)], GRIS, 26)}{membre([(20, -150), (20, -12)], GRIS, 26)}
      {chaussure(-20)}{chaussure(20)}
      {membre([(42, -282), (54, -216), (52, -156)], BLEU, 20)}
      {main(52, -150, 8, PEAU_L)}
      <path d="M-40 -288 Q-42 -306 -22 -310 L-6 -314 L10 -314 L28 -310 Q48 -306 46 -288 L44 -150 L-36 -150 Z" fill="{BLEU}" {T}/>
      <path d="M-8 -312 q10 9 20 0" fill="none" stroke="{ENCRE}" stroke-width="3" stroke-linecap="round"/>
      {membre([(-34, -284), (-58, -232), (-36, -200)], BLEU, 20)}
      <g transform="rotate(-8 -56 -210)">
        <rect x="-100" y="-238" width="88" height="62" rx="5" fill="#FFFFFF" {T}/>
        <path d="M-88 -222 h40 M-88 -208 h56" stroke="{GRIS3}" stroke-width="4" stroke-linecap="round"/>
        <path d="M-88 -190 h46" stroke="{BLEU}" stroke-width="5" stroke-linecap="round"/>
      </g>
      {main(-34, -204, -70, PEAU_L)}'''
    return f'<g transform="translate({x} {SOL}) scale({echelle})">{corps}{tete}</g>'


# ---------------------------------------------------------------- l'acheteur, l'initiateur de l'offre (regarde vers la droite)
def acheteur(x, t=0.0, bras=0.0, marche=0.0, expr="sourire", echelle=1.15):
    souffle = math.sin(t * math.pi + 1) * 2.2
    j = math.sin(marche * 2 * math.pi) * 9 if marche else 0
    tete = f'''<g transform="translate(0 {souffle:.2f})">
        <path d="M-11 -356 h22 v22 h-22 z" fill="{PEAU_M}" {T}/>
        <ellipse cx="0" cy="-394" rx="37" ry="43" fill="{PEAU_M}" {T}/>
        <path d="M-38 -398 C-42 -438 -16 -448 6 -446 C30 -444 43 -428 38 -402 C34 -414 26 -420 16 -422 C0 -426 -22 -420 -32 -406 Z" fill="{GRIS3}" {T}/>
        <g transform="translate(6 -394)">
          <circle cx="-13" cy="-2" r="12" fill="none" stroke="{ENCRE}" stroke-width="3.2"/>
          <circle cx="13" cy="-2" r="12" fill="none" stroke="{ENCRE}" stroke-width="3.2"/>
          <path d="M-1 -4 h2" stroke="{ENCRE}" stroke-width="3.2"/>
          {_visage(expr, (t % 3.7) < 0.12, 0)}
        </g></g>'''
    corps = f'''
      {membre([(-20, -160), (-22 + j * .3, -12)], COSTUME, 28)}{membre([(20, -160), (22 - j * .3, -12)], COSTUME, 28)}
      {chaussure(-22 + j * .3, False)}{chaussure(22 - j * .3, False)}
      {membre([(-48, -296), (-62, -224), (-58, -158)], COSTUME, 22)}
      <rect x="-102" y="-142" width="88" height="66" rx="7" fill="{GRIS}" {T}/>
      <path d="M-74 -142 v-12 h32 v12" fill="none" {T}/>
      {main(-58, -150, 0, PEAU_M)}
      <path d="M-52 -306 Q-54 -324 -34 -328 L-14 -334 L14 -334 L34 -328 Q54 -324 52 -306 L48 -150 L-48 -150 Z" fill="{COSTUME}" {T}/>
      <path d="M-14 -334 L0 -286 L14 -334 Z" fill="#FFFFFF" {T}/>
      <path d="M0 -322 l-6 8 6 40 6 -40 z" fill="{BLEU}" stroke="{ENCRE}" stroke-width="2.5" stroke-linejoin="round"/>
      <path d="M-14 -334 L-24 -288 L0 -252 M14 -334 L24 -288 L0 -252" fill="none" stroke="{ENCRE}" stroke-width="3" stroke-linejoin="round"/>
      <g transform="rotate({bras:.1f} 46 -300)">
        {membre([(46, -300), (104, -270), (124, -322)], COSTUME, 22)}
        {main(126, -330, 20, PEAU_M)}
      </g>'''
    return f'<g transform="translate({x} {SOL - abs(j) * .35:.1f}) scale({echelle})">{corps}{tete}</g>'


# ---------------------------------------------------------------- décor au trait : plan rapproché « pas de porte » (×1,65)
DECOR_ECH = 1.65
PORTE_X = 800 + (750 - 800) * DECOR_ECH            # centre de la porte une fois le décor agrandi (≈ 717)


def decor():
    inner = f'''
      <path d="M596 {SOL} V650 H1004 V{SOL}" fill="#FFFFFF" {TD}/>
      <rect x="672" y="742" width="156" height="{SOL - 742}" fill="{BLEU_D}" {TD}/>
      <path d="M672 742 L628 768 V{SOL - 8} L672 {SOL}" fill="#FFFFFF" {TD}/>
      <circle cx="640" cy="930" r="4" fill="{ENCRE}"/>'''
    return (f'<g transform="translate(800 {SOL}) scale({DECOR_ECH}) translate(-800 {-SOL})">{inner}</g>'
            f'<path d="M-600 {SOL} H1680" stroke="{ENCRE}" stroke-width="{EP}"/>')


# ---------------------------------------------------------------- Hugo, second protagoniste (parité avec Léa ; regarde vers la droite)
PEAU_F = "#8D5A3B"
def hugo(x, expr="neutre", t=0.0, tilt=0.0, geste=0.0, echelle=1.15):
    """geste : 0 = bras le long du corps, 1 = main levée (explique / montre)."""
    souffle = math.sin(t * math.pi + .5) * 2.2
    cligne = (t % 3.1) < 0.12
    tete = f'''<g transform="translate(0 {souffle:.2f}) rotate({tilt:.2f} 0 -330)">
        <path d="M-12 -350 h24 v22 h-24 z" fill="{PEAU_F}" {T}/>
        <ellipse cx="2" cy="-388" rx="37" ry="42" fill="{PEAU_F}" {T}/>
        <path d="M-37 -392 C-40 -432 -16 -446 6 -444 C30 -442 44 -428 40 -400 C36 -410 30 -416 22 -418 C8 -424 -14 -420 -26 -404 C-30 -398 -34 -394 -37 -392 Z" fill="{ENCRE}"/>
        <path d="M-37 -392 C-40 -404 -36 -414 -30 -420 L-30 -380 Z" fill="{ENCRE}"/>
        <g transform="translate(8 -386)">{_visage(expr, cligne, 0)}</g>
      </g>'''
    ag = geste
    bras_d = membre([(44, -292), (44 + 34 * ag + 10 * (1 - ag), -236 - 40 * ag), (52 + 40 * ag, -170 - 120 * ag)], GRIS3, 21)
    main_d = main(52 + 40 * ag, -164 - 124 * ag, 10 - 30 * ag, PEAU_F)
    corps = f'''
      {membre([(-16, -156), (-20, -12)], COSTUME, 27)}{membre([(20, -156), (22, -12)], COSTUME, 27)}
      <path d="M-30 -22 h20 M12 -22 h20" stroke="{BLEU}" stroke-width="8"/>
      {chaussure(-20, False)}{chaussure(22, False)}
      {membre([(-40, -290), (-58, -230), (-40, -196)], GRIS3, 21)}
      <path d="M-46 -298 Q-48 -318 -26 -322 L-8 -326 L12 -326 L32 -322 Q52 -318 50 -298 L46 -152 L-42 -152 Z" fill="{GRIS3}" {T}/>
      <path d="M-14 -325 Q2 -308 18 -325" fill="none" stroke="{BLEU}" stroke-width="7" stroke-linecap="round"/>
      <path d="M-42 -166 H46" stroke="{ENCRE}" stroke-width="3" stroke-opacity=".35"/>
      <g transform="rotate(10 -50 -200)">
        <rect x="-92" y="-232" width="54" height="72" rx="5" fill="{ENCRE}" {T}/>
        <path d="M-84 -214 h36 M-84 -200 h30 M-84 -186 h36" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round" stroke-opacity=".8"/>
      </g>
      {main(-40, -200, -60, PEAU_F)}
      {bras_d}{main_d}'''
    return f'<g transform="translate({x} {SOL}) scale({echelle})">{corps}{tete}</g>'


def boutique(enseigne="BOULANGERIE"):
    """Devanture au trait (décor « rue avec commerces ») : vitrine, porte, store bleu. Placée à droite du cadre."""
    x0, x1, h = 540, 1040, 440
    y0 = SOL - h
    stries = "".join(f'<path d="M{x} {y0 - 10} l-20 70" stroke="{ENCRE}" stroke-width="2" stroke-opacity=".5"/>' for x in range(x0 + 40, x1, 44))
    return f'''
      <rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{h}" fill="#FFFFFF" {T}/>
      <rect x="{x0 + 28}" y="{y0 + 38}" width="{x1 - x0 - 56}" height="56" rx="6" fill="{ENCRE}"/>
      <text x="{(x0 + x1) / 2}" y="{y0 + 77}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="34" fill="#FFFFFF" letter-spacing="6">{enseigne}</text>
      <path d="M{x0 - 20} {y0 + 110} H{x1 + 20} L{x1} {y0 + 170} H{x0} Z" fill="{BLEU}" {T}/>
      {stries.replace(str(y0 - 10), str(y0 + 110))}
      <rect x="{x0 + 40}" y="{y0 + 200}" width="250" height="230" rx="6" fill="{BLEU_D}" {T}/>
      <circle cx="{x0 + 110}" cy="{y0 + 380}" r="34" fill="#E9C99A" {T}/><circle cx="{x0 + 200}" cy="{y0 + 384}" r="30" fill="#E9C99A" {T}/>
      <path d="M{x0 + 60} {y0 + 330} q60 -40 120 0 q60 -40 90 0" fill="#E9C99A" {T}/>
      <rect x="{x0 + 330}" y="{y0 + 200}" width="130" height="{h - 200}" fill="{BLEU_D}" {T}/>
      <circle cx="{x0 + 345}" cy="{y0 + 370}" r="5" fill="{ENCRE}"/>
      <path d="M-600 {SOL} H1680" stroke="{ENCRE}" stroke-width="{EP}"/>'''


# ================================================================== v4 (29/11/2026) : cadrages rapprochés, décor à l'échelle, objet récurrent
def _place(x, sol, echelle, contenu):
    return f'<g transform="translate({x} {sol}) scale({echelle})">{contenu}</g>'


def hugo2(x, expr="neutre", t=0.0, geste=0.0, sol=SOL, echelle=1.3, objet=""):
    """Hugo v4 : oreille et nez, tête qui accompagne le geste ; `objet` (SVG local) est tenu dans la main levée."""
    souffle = math.sin(t * math.pi * .8 + .5) * 1.8
    cligne = (t % 3.1) < 0.12
    tilt = 3.5 * geste
    tete = f'''<g transform="translate(0 {souffle:.2f}) rotate({tilt:.2f} 0 -330)">
        <path d="M-12 -350 h24 v22 h-24 z" fill="{PEAU_F}" {T}/>
        <ellipse cx="-33" cy="-384" rx="8" ry="12" fill="{PEAU_F}" {T}/>
        <ellipse cx="2" cy="-388" rx="37" ry="42" fill="{PEAU_F}" {T}/>
        <path d="M-37 -392 C-42 -436 -16 -450 6 -448 C32 -446 46 -428 40 -400 C36 -410 30 -416 22 -418 C8 -424 -14 -420 -26 -404 C-30 -398 -34 -394 -37 -392 Z" fill="{ENCRE}"/>
        <path d="M-37 -392 C-40 -404 -36 -414 -30 -420 L-30 -384 Z" fill="{ENCRE}"/>
        <g transform="translate(8 -386)">{_visage(expr, cligne, 0)}<path d="M4 2 q7 8 -1 12" fill="none" stroke="{ENCRE}" stroke-width="3.6" stroke-linecap="round"/></g>
      </g>'''
    ag = geste
    hx, hy = 52 + 44 * ag, -164 - 130 * ag
    bras_d = membre([(44, -292), (54 + 30 * ag, -236 - 34 * ag), (hx, hy + 6)], GRIS3, 21)
    tenu = f'<g transform="translate({hx:.1f} {hy - 44:.1f})">{objet}</g>' if objet else ""
    corps = f'''
      {membre([(-16, -156), (-20, -12)], COSTUME, 27)}{membre([(20, -156), (22, -12)], COSTUME, 27)}
      <path d="M-30 -22 h20 M12 -22 h20" stroke="{BLEU}" stroke-width="8"/>
      {chaussure(-20, False)}{chaussure(22, False)}
      {membre([(-40, -290), (-58, -230), (-40, -196)], GRIS3, 21)}
      <path d="M-46 -298 Q-48 -318 -26 -322 L-8 -326 L12 -326 L32 -322 Q52 -318 50 -298 L46 -152 L-42 -152 Z" fill="{GRIS3}" {T}/>
      <path d="M-14 -325 Q2 -308 18 -325" fill="none" stroke="{BLEU}" stroke-width="7" stroke-linecap="round"/>
      <path d="M-42 -166 H46" stroke="{ENCRE}" stroke-width="3" stroke-opacity=".35"/>
      <g transform="rotate(10 -50 -200)">
        <rect x="-92" y="-232" width="54" height="72" rx="5" fill="{ENCRE}" {T}/>
        <path d="M-84 -214 h36 M-84 -200 h30 M-84 -186 h36" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round" stroke-opacity=".8"/>
      </g>
      {main(-40, -200, -60, PEAU_F)}
      {bras_d}{tenu}{main(hx, hy, 10 - 30 * ag, PEAU_F)}'''
    return _place(x, sol, echelle, corps + tete)


def jeton(taille=64, texte="1"):
    """La part de l'entreprise : carré bleu, objet récurrent de la série « Les bases » (grille, main de Hugo, calculs)."""
    d = taille / 2
    return (f'<rect x="{-d}" y="{-d}" width="{taille}" height="{taille}" rx="{taille * .16:.1f}" fill="{BLEU}" {T}/>'
            f'<rect x="{-d + 8}" y="{-d + 8}" width="{taille - 16}" height="{taille - 16}" rx="{taille * .09:.1f}" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-opacity=".55"/>'
            f'<text x="0" y="{taille * .2:.1f}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="{taille * .56:.0f}" fill="#FFFFFF">{texte}</text>')


def patronne(x, t=0.0, bras=0.0, sol=SOL, echelle=1.26, expr="sourire"):
    """La commerçante (dirigeante : tenue #262C36, tablier blanc), tournée vers la gauche. bras : 0 baissé, 1 main tendue."""
    souffle = math.sin(t * math.pi * .8 + 2) * 1.8
    cligne = (t % 3.6) < 0.12
    tete = f'''<g transform="translate(0 {souffle:.2f})">
        <path d="M-11 -338 h22 v22 h-22 z" fill="{PEAU_M}" {T}/>
        <circle cx="20" cy="-436" r="19" fill="{ENCRE}"/>
        <ellipse cx="32" cy="-372" rx="8" ry="12" fill="{PEAU_M}" {T}/>
        <ellipse cx="0" cy="-376" rx="36" ry="41" fill="{PEAU_M}" {T}/>
        <path d="M-36 -384 C-40 -426 -18 -444 4 -442 C28 -440 42 -420 38 -388 C30 -402 16 -414 -8 -416 C-20 -410 -30 -398 -36 -384 Z" fill="{ENCRE}"/>
        <g transform="translate(-7 -374)">{_visage(expr, cligne, 0)}<path d="M-4 2 q-7 8 1 12" fill="none" stroke="{ENCRE}" stroke-width="3.6" stroke-linecap="round"/></g>
      </g>'''
    b = bras
    hx, hy = -52 - 46 * b, -160 - 96 * b
    corps = f'''
      {membre([(-16, -150), (-18, -12)], COSTUME, 26)}{membre([(18, -150), (20, -12)], COSTUME, 26)}
      {chaussure(-18)}{chaussure(20)}
      {membre([(40, -284), (54, -222), (48, -160)], COSTUME, 20)}{main(48, -154, 0, PEAU_M)}
      <path d="M-42 -290 Q-44 -308 -24 -312 L-8 -316 L10 -316 L26 -312 Q46 -308 44 -290 L42 -150 L-38 -150 Z" fill="{COSTUME}" {T}/>
      <path d="M-22 -268 H24 L30 -96 H-28 Z" fill="#FFFFFF" {T}/>
      <path d="M-22 -268 L-10 -314 M24 -268 L12 -314" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/>
      <path d="M-14 -200 h30 v26 h-30 z" fill="none" stroke="{ENCRE}" stroke-width="2.5" stroke-linejoin="round"/>
      {membre([(-38, -286), (-54 - 20 * b, -226 - 30 * b), (hx, hy + 6)], COSTUME, 20)}{main(hx, hy, -20 - 50 * b, PEAU_M)}'''
    return _place(x, sol, echelle, corps + tete)


PAIN = "#E9C99A"
def devanture(sol=1290, x0=380, enseigne="BOULANGERIE", porte_ouverte=1.0):
    """Devanture à l'échelle des personnages (la porte dépasse la tête), en coordonnées écran ; se prolonge hors cadre à droite."""
    haut = sol - 730
    stries = "".join(f'<path d="M{x} {sol - 630} l-14 70" stroke="{ENCRE}" stroke-width="2.4" stroke-opacity=".45"/>' for x in range(x0 + 30, 1110, 56))
    baguettes = "".join(f'<rect x="{x0 + 70 + 34 * i}" y="{sol - 500}" width="22" height="170" rx="11" fill="{PAIN}" {T} transform="rotate({-7 + 3 * i} {x0 + 81 + 34 * i} {sol - 330})"/>' for i in range(4))
    pains = "".join(f'<path d="M{x} {sol - 150} a44 34 0 0 1 88 0 z" fill="{PAIN}" {T}/><path d="M{x + 26} {sol - 172} l10 -8 M{x + 44} {sol - 176} l10 -8" stroke="{ENCRE}" stroke-width="2.6" stroke-linecap="round"/>' for x in (x0 + 60, x0 + 160, x0 + 250))
    return f'''
      <rect x="{x0}" y="{haut}" width="{1140 - x0}" height="730" fill="#FFFFFF" {T}/>
      <rect x="{x0 + 34}" y="{haut + 22}" width="{1020 - x0}" height="64" rx="6" fill="{ENCRE}"/>
      <text x="{(x0 + 34 + 1054) / 2:.0f}" y="{haut + 68}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="38" fill="#FFFFFF" letter-spacing="7">{enseigne}</text>
      <rect x="{x0 + 410}" y="{sol - 600}" width="200" height="600" fill="{BLEU_D}" {T}/>
      <rect x="{x0 + 40}" y="{sol - 530}" width="320" height="410" rx="6" fill="{BLEU_D}" {T}/>
      <path d="M{x0 + 40} {sol - 320} h320" stroke="{ENCRE}" stroke-width="{EP}"/>
      {baguettes}{pains}
      <path d="M{x0 - 18} {sol - 640} H1120 L1100 {sol - 560} H{x0} Z" fill="{BLEU}" {T}/>{stries}
      <path d="M-200 {sol} H1300" stroke="{ENCRE}" stroke-width="{EP}" stroke-linecap="round"/>'''


def participant(x, y, couleur="none", carte=0.0, accent=False):
    """Pictogramme d'actionnaire en assemblée : tête, épaules, carton de vote qui se lève (carte 0 → 1)."""
    c = BLEU if accent else ENCRE
    rempl = BLEU if accent else "#FFFFFF"
    out = (f'<path d="M{x - 44} {y + 64} C{x - 44} {y + 24} {x - 22} {y + 14} {x} {y + 14} C{x + 22} {y + 14} {x + 44} {y + 24} {x + 44} {y + 64} Z" fill="{rempl}" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>'
           f'<circle cx="{x}" cy="{y - 16}" r="24" fill="{rempl}" stroke="{c}" stroke-width="4"/>')
    if carte > 0:
        dy = 26 * (1 - carte)
        out += (f'<g opacity="{min(1, carte * 2):.2f}" transform="translate(0 {dy:.1f})">'
                f'<path d="M{x + 40} {y + 30} L{x + 52} {y - 22}" stroke="{c}" stroke-width="4" stroke-linecap="round"/>'
                f'<rect x="{x + 34}" y="{y - 66}" width="40" height="48" rx="6" fill="{BLEU if accent else "#FFFFFF"}" stroke="{c}" stroke-width="4"/>'
                f'<path d="M{x + 44} {y - 42} l7 8 l13 -16" fill="none" stroke="{"#FFFFFF" if accent else ENCRE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return out
