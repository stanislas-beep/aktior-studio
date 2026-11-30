"""Titres, descriptions et hashtags adaptés à chaque plateforme, à partir du storyboard.

Tout est déterministe (gabarits) : aucun appel IA. Les textes de base (accroche, lien, mots-clés)
sont écrits par l'agent Producteur dans le bloc « publication » du storyboard ; ce module les met
au format de chaque réseau et vérifie les limites.
"""
import re, unicodedata

AVERTISSEMENT = "Contenu pédagogique, pas un conseil en investissement."
HASHTAGS_COLLECTION = {
    "les-bases": ["Bourse", "Investir", "ApprendreLaBourse"],
    "grandes-manoeuvres": ["HistoireDeLaBourse", "Bourse", "Finance"],
    "recit": ["Bourse", "Argent", "Finance", "Aktior"],
}

def credit_voix(sb):
    """Mention de licence des voix de synthèse (CC BY 4.0 exige l'attribution)."""
    v = sb.get("voix", {})
    if v.get("moteur") == "pocket": return "Voix de synthèse : Kyutai Pocket TTS (CC BY 4.0)."
    if v.get("moteur") == "kyutai":
        if "cml-tts" in v.get("locuteur", ""):
            return "Voix de synthèse : Kyutai TTS 1.6B (CC BY 4.0), timbre issu du corpus CML-TTS (CC BY 4.0)."
        return "Voix de synthèse : Kyutai TTS 1.6B (CC BY 4.0)."
    if v.get("moteur") == "piper": return "Voix de synthèse : Piper (Rhasspy)."
    return "Voix de synthèse : Kokoro."

def _hashtag(mot):
    s = unicodedata.normalize("NFD", mot); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return "#" + "".join(w[:1].upper() + w[1:] for w in re.split(r"[^A-Za-z0-9]+", s) if w)

def _tags(sb, n):
    pub = sb.get("publication", {})
    base = HASHTAGS_COLLECTION.get(sb.get("collection"), ["Bourse"])
    vus, out = set(), []
    for m in list(pub.get("mots_cles", [])) + base:
        h = _hashtag(m)
        if h.lower() not in vus and len(h) > 2: vus.add(h.lower()); out.append(h)
    return out[:n]

def _utm(lien, plateforme, slug):
    if not lien: return "https://www.aktior.com/?utm_source=" + plateforme + "&utm_medium=video&utm_campaign=studio&utm_content=" + slug
    sep = "&" if "?" in lien else "?"
    return f"{lien}{sep}utm_source={plateforme}&utm_medium=video&utm_campaign=studio&utm_content={slug}"

def generer(sb, slug):
    pub = sb.get("publication", {}); titre = sb["titre"].strip()
    acc = pub.get("accroche", titre).strip()
    serie = sb.get("etiquette_serie") or f'{sb.get("serie", "")} · ép. {sb.get("episode", "")}'
    lien = pub.get("lien")
    m = {}
    # YouTube Shorts : titre ≤ 100 caractères, #Shorts aide le classement, description longue avec lien.
    yt_titre = titre if len(titre) <= 88 else titre[:85].rstrip() + "…"
    m["youtube"] = {"titre": f"{yt_titre} #Shorts",
                    "description": f"{acc}\n\n{serie.title() if serie.isupper() else serie}\n\nL'histoire complète et les sources : {_utm(lien, 'youtube', slug)}\n\n"
                                   f"Sources : " + " ; ".join(sb.get("sources", []))[:3000] + f"\n\n{AVERTISSEMENT}\n\n{credit_voix(sb)}\n\n" + " ".join(_tags(sb, 5)),
                    "tags": [t.lstrip("#") for t in _tags(sb, 12)], "categorie": "27"}  # 27 = Éducation
    # Instagram Reels : légende ≤ 2 200 caractères, 3 à 5 hashtags, pas de lien cliquable (renvoi « lien en bio »).
    m["instagram"] = {"legende": f"{acc}\n\n{titre}.\n\nL'histoire complète sur aktior.com (lien en bio).\n\n{AVERTISSEMENT}\n\n" + " ".join(_tags(sb, 5))}
    if sb.get("format") == "recit":
        # Format récit : accroche, trois gestes (enregistrer, envoyer, s'abonner), mention de synthèse ; sources en premier commentaire.
        pub_suite = next((v.get("suite") for p in sb["plans"] for v in p.get("vues", []) if v.get("vue") == "abonne"), "")
        m["instagram"] = {"legende": f"{acc}\n\n💾 Enregistre-la pour t'en souvenir.\n📤 Envoie-la à quelqu'un que ça concerne.\n➕ Abonne-toi pour la suite"
                                     + (f" — {pub_suite[:1] + pub_suite[1:].lower()}".rstrip(".") + ("" if pub_suite.endswith("?") else ".") if pub_suite else ".")
                                     + f"\n\n🌐 Les sources et l'explication complète sur aktior.com (lien en bio).\n\n{AVERTISSEMENT}\nAnimation et voix de synthèse.\n\n" + " ".join(_tags(sb, 5)),
                          "premier_commentaire": ("📚 Les sources 👇\n" + "\n".join("• " + x for x in sb.get("sources", []) if "À VÉRIFIER" not in x))[:2200]}
    # TikTok : légende courte, hashtags, pas de lien cliquable.
    m["tiktok"] = {"legende": f"{acc} {' '.join(_tags(sb, 4))}"[:2200]}
    # X : ≤ 280 caractères avec le lien (compté 23), accroche + lien.
    lien_x = _utm(lien, "x", slug)
    texte_x = acc
    while len(texte_x) + 2 + 23 > 280: texte_x = texte_x[:-10].rstrip() + "…"
    m["x"] = {"texte": f"{texte_x}\n\n👉 {lien_x}"}
    m["linkedin"] = {"texte": f"{acc}\n\n{titre}, en une minute.\n\nL'histoire complète, sources à l'appui : {_utm(lien, 'linkedin', slug)}"}
    verifier(m)
    return m

def verifier(m):
    assert len(m["youtube"]["titre"]) <= 100, "titre YouTube > 100"
    assert len(m["youtube"]["description"]) <= 5000, "description YouTube > 5000"
    assert len(m["instagram"]["legende"]) <= 2200, "légende Instagram > 2200"
    assert m["instagram"]["legende"].count("#") <= 30, "plus de 30 hashtags Instagram"
    assert len(m["tiktok"]["legende"]) <= 2200
    n = len(re.sub(r"https?://\S+", "x" * 23, m["x"]["texte"]))
    assert n <= 280, f"post X de {n} caractères"
    for k, v in m.items():
        txt = " ".join(str(x) for x in v.values())
        for interdit in ("acheter maintenant", "à acheter", "recommandation d'achat", "objectif de cours"):
            assert interdit not in txt.lower(), f"{k} : formule interdite « {interdit} »"
