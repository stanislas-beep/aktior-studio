"""Kit d'écriture des récits « pédagogie visuelle » (01/12/2026) : décor commun et aides. Usage : voir gen_*.py à côté.
Le décor de référence : la boulangerie (540,1000), sa caisse (800,1450), ses 100 actions (grille 190,1600, côté 700), TOI (centre 2040,1040)."""
import json, pathlib, sys
ICI = pathlib.Path(__file__).resolve().parent; SB = ICI.parent / "storyboards"
ESTELLE = {"moteur": "kyutai", "locuteur": "unmute-prod-website/developpeuse-3.wav", "temperature": 0.75, "cfg": 2.0, "post": "claire", "genre": "f", "chaine": 2, "tempo": 1.08}
HUGO = {"moteur": "kyutai", "locuteur": "cml-tts/fr/928_486_000075-0001_enhanced.wav", "temperature": 0.75, "cfg": 1.5, "post": "chaleureuse", "chaine": 2, "tempo": 1.10, "pauses": 0.8}
G = {"x": 190, "y": 1600, "cote": 700}
def cell(i): r, c = divmod(i, 10); return G["x"] + c * 70 + 35, G["y"] + r * 70 + 35
MOI = 36; CXM, CYM = cell(MOI)
M = {"vue": "monde", "fond": "clair"}
def pil(x, y, txt, au=None, fond="encre", coul="blanc", taille=34, **k): return dict({"t": "pilule", "x": x, "y": y, "txt": txt, "fond": fond, "couleur": coul, "taille": taille}, **({"au": au} if au else {}), **k)
def cam(au, cx, cy, z=1.0, duree=1.0, **k): return dict({"au": au, "cx": cx, "cy": cy, "z": z, "duree": duree}, **k)
def plan(i, texte, *vues, **k): return dict({"id": f"p{i}", "gabarit": "recit", "texte": texte, "vues": list(vues) or [dict(M)]}, **k)
def ecrire(slug, base_slug, plans, monde, voix, sources=None, **maj):
    """Reprend titre, couverture, publication et appel final de l'ancienne version ; remplace plans et monde."""
    o = json.loads((SB / f"{base_slug}.json").read_text())
    fin = [p for p in o["plans"] if p["gabarit"] == "fin"]
    o.update(plans=plans + fin, monde=monde, voix=voix, **maj)
    if sources: o["sources"] = sources
    (SB / f"{slug}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1))
    sys.path.insert(0, str(ICI.parent)); import studio as S
    S.repetition(json.loads((SB / f"{slug}.json").read_text()))
    print(slug, "ok —", sum(len(p.get("texte", "").split()) for p in plans), "mots")
def appel(o_slug):
    o = json.loads((SB / f"{o_slug}.json").read_text()); return [p for p in o["plans"] if any(v["vue"] in ("envoie", "abonne") for v in p.get("vues", []))][-1]

# ---- nouveaux récits (à partir du 11) : pas d'ancienne version à reprendre, on crée la base ici
FIN = {"id": "fin", "gabarit": "fin", "duree": 1.0, "titre": "", "sous_titre": ""}
def nouveau(slug, episode, titre, couv, promesse, accroche, mots_cles):
    """Crée la base d'un nouveau récit (titre, couverture, publication) ; ecrire(slug, slug, …) la complète ensuite."""
    base = {"format": "recit", "respiration": 0.45, "serie": "RÉCIT", "episode": episode, "collection": "recit", "titre": titre, "voix": ESTELLE,
            "couverture": {"titre": couv, "promesse": promesse, "au": "debut", "delai": 0.9}, "sources": [],
            "publication": {"accroche": accroche, "lien": "https://www.aktior.com/apprendre", "mots_cles": mots_cles, "couverture_t": 1.2}, "plans": [FIN]}
    (SB / f"{slug}.json").write_text(json.dumps(base, ensure_ascii=False, indent=1))
def dernier(i, texte, envoi_au, lignes, vignette, suite):
    """Plan d'appel final : « Envoie cette vidéo à … Et abonne-toi … »."""
    return {"id": f"p{i}", "gabarit": "recit", "texte": texte, "vues": [{"vue": "envoie", "fond": "clair", "envoi_au": envoi_au, "lignes": lignes, "vignette": vignette},
                                                                          {"vue": "abonne", "fond": "nuit", "suite": suite, "bascule": 0.55, "au": "Et"}]}
