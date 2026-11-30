"""Lexique des sigles boursiers + contrôle des scripts + réécriture phonétique pour la synthèse vocale.

Règles (contrôle bloquant avant toute génération de voix) :
  1. Tout sigle (2 lettres capitales ou plus) doit figurer dans LEXIQUE, sinon la vidéo est bloquée.
  2. À sa 1re occurrence, un sigle doit être développé dans la même phrase ou la suivante
     (sauf sigles « grand public » : CAC 40, PIB, TVA…), car le spectateur ne connaît pas forcément le sigle.
  3. Un sigle ambigu (PER, CA, AG…) doit être développé à CHAQUE occurrence.
  4. Pour la voix, chaque sigle est réécrit selon sa prononciation (épelé « o-pé-a » ou lu « kak »),
     puis la transcription de contrôle doit retrouver le sigle (contrôle qualité audio).

Usage : python3 sigles.py "texte du script"   ->  rapport + texte pour la voix
"""
import re, sys, json, unicodedata

EPEL = dict(A="a", B="bé", C="cé", D="dé", E="eu", F="èf", G="jé", H="ache", I="i", J="ji", K="ka", L="èl", M="èm",
            N="ène", O="o", P="pé", Q="ku", R="èr", S="èss", T="té", U="u", V="vé", W="double vé", X="iks", Y="i grec", Z="zèd")

# sigle : (forme développée, prononciation (None = épelé), grand_public, ambigu)
LEXIQUE = {
    # offres publiques
    "OPA": ("offre publique d'achat", None, False, False),
    "OPAS": ("offre publique d'achat simplifiée", None, False, False),
    "OPE": ("offre publique d'échange", None, False, False),
    "OPR": ("offre publique de retrait", None, False, False),
    "OPRA": ("offre publique de rachat d'actions", None, False, False),
    "RO": ("retrait obligatoire", None, False, False),
    "OPR-RO": ("offre publique de retrait suivie d'un retrait obligatoire", "o-pé-èr, èr-o", False, False),
    # institutions et marchés
    "AMF": ("Autorité des marchés financiers", None, False, False),
    "BCE": ("Banque centrale européenne", None, False, False),
    "FED": ("Réserve fédérale américaine", "fède", False, False),
    "INSEE": ("Institut national de la statistique et des études économiques", "insé", True, False),
    "CAC": ("indice CAC 40", "kak", True, False),
    "SBF": ("indice SBF 120", None, False, False),
    "PIB": ("produit intérieur brut", None, True, False),
    "TVA": ("taxe sur la valeur ajoutée", None, True, False),
    "PME": ("petites et moyennes entreprises", None, True, False),
    "ETI": ("entreprise de taille intermédiaire", None, False, False),
    # épargne et produits
    "PEA": ("plan d'épargne en actions", None, False, False),
    "ETF": ("fonds indiciel coté", None, False, False),
    "SICAV": ("société d'investissement à capital variable", "sikav", False, False),
    "OPCVM": ("organisme de placement collectif", None, False, False),
    "SCPI": ("société civile de placement immobilier", None, False, False),
    "PER": ("ratio cours sur bénéfices OU plan d'épargne retraite", "pèr", False, True),
    # opérations et analyse financière
    "IPO": ("introduction en Bourse", None, False, False),
    "LBO": ("rachat avec effet de levier", None, False, False),
    "M&A": ("fusions-acquisitions", "fusions-acquisitions", False, False),
    "BPA": ("bénéfice par action", None, False, False),
    "EBITDA": ("excédent brut d'exploitation (indicateur anglo-saxon)", "ébitda", False, False),
    "EBE": ("excédent brut d'exploitation", None, False, False),
    "ANR": ("actif net réévalué", None, False, False),
    "ANC": ("actif net comptable", None, False, False),
    "DCF": ("actualisation des flux de trésorerie", None, False, False),
    "TRI": ("taux de rendement interne", "tri", False, False),
    "DPS": ("droit préférentiel de souscription", None, False, False),
    "BSA": ("bon de souscription d'actions", None, False, False),
    "VAD": ("vente à découvert", None, False, False),
    "SPAC": ("société d'acquisition cotée sans activité", "spak", False, False),
    "ESG": ("critères environnementaux, sociaux et de gouvernance", None, False, False),
    "ISIN": ("code international d'identification d'un titre", "izine", False, False),
    "MAR": ("règlement européen sur les abus de marché", None, False, False),
    # ambigus
    "CA": ("chiffre d'affaires OU conseil d'administration OU Crédit Agricole", None, False, True),
    "AG": ("assemblée générale", None, False, True),
    "AGE": ("assemblée générale extraordinaire", None, False, False),
}

# Noms de sociétés, d'institutions ou de marques écrits en capitales : pas des sigles à développer.
# Valeur = prononciation (None = épelé lettre par lettre).
NOMS = {
    "KKR": None, "LVMH": None, "PSA": None, "BNP": None, "EDF": None, "SFR": None, "IBM": None,
    "SNCF": None, "RATP": None, "TF1": "té-èf-un", "AXA": "aksa", "SEB": "sèbe", "ENGIE": "enji",
    "VW": None, "NYSE": None, "DAX": "daks", "S&P": "èss-and-pi", "FMI": None, "OCDE": None, "BCE": None,
}

SIGLE_RE = re.compile(r"(?<![\w-])([A-Z][A-Z0-9&]*(?:-[A-Z]{2,})?)(?![\w-])")
ROMAINS = re.compile(r"^(?=[MDCLXVI]+$)M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$")

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"\s+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn"))

def phrases(texte):
    return [p for p in re.split(r"(?<=[.!?])\s+", texte) if p.strip()]

def sigles_du_texte(texte):
    out = []
    for m in SIGLE_RE.finditer(texte):
        s = m.group(1)
        if len(s.replace("&", "")) < 2 or ROMAINS.match(s): continue
        out.append((s, m.start()))
    return out

def controler(texte):
    """Retourne (erreurs bloquantes, avertissements)."""
    erreurs, avis, vus = [], [], set()
    ph = phrases(texte)
    for i, p in enumerate(ph):
        contexte = norm(" ".join(ph[i:i + 2]))
        for s, _ in sigles_du_texte(p):
            if s in NOMS: continue
            if s not in LEXIQUE:
                erreurs.append(f"Sigle inconnu « {s} » : l'ajouter au lexique (forme développée + prononciation) avant production.")
                continue
            dev, _, grand_public, ambigu = LEXIQUE[s]
            formes = [norm(f.strip()) for f in dev.split(" OU ")]
            developpe = any(f.split(" (")[0] in contexte for f in formes)
            if ambigu and not developpe:
                erreurs.append(f"Sigle ambigu « {s} » ({dev}) : préciser le sens à chaque occurrence.")
            elif s not in vus and not developpe:
                (avis if grand_public else erreurs).append(
                    f"« {s} » n'est pas développé à sa première occurrence (attendu : « {dev} »).")
            vus.add(s)
    return erreurs, avis

def pour_la_voix(texte):
    """Réécrit les sigles selon leur prononciation française (épelés ou lus)."""
    def rep(m):
        s = m.group(1)
        if s in NOMS and s not in LEXIQUE:
            return NOMS[s] or "-".join(EPEL.get(c, c) for c in s if c.isalpha())
        if s not in LEXIQUE: return s
        pron = LEXIQUE[s][1]
        return pron if pron else "-".join(EPEL.get(c, c) for c in s if c.isalpha())
    return SIGLE_RE.sub(rep, texte)

if __name__ == "__main__":
    t = sys.argv[1] if len(sys.argv) > 1 else "Ça s'appelle une OPA : une offre publique d'achat. L'AMF vérifie. Le PER est bas."
    e, a = controler(t)
    print(json.dumps({"erreurs": e, "avertissements": a, "texte_voix": pour_la_voix(t)}, ensure_ascii=False, indent=1))
