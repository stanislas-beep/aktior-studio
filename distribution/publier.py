"""Moteur de publication Aktior Studio.

Passe 1 — préparation : pour chaque vidéo « Finalisée » et autorisée (mode validation : case « Validé par
Stanislas » ; mode autonome : Vérification = OK et DA = OK), contrôle technique, métadonnées par
plateforme, couverture, puis une ligne « Planifiée » par plateforme active.
Passe 2 — exécution : chaque publication dont l'heure est venue est envoyée par l'API officielle,
avec relance automatique (transitoire, quota) et arrêt net (authentification, fichier refusé).
Passe 3 — confirmation : une publication n'est « Publiée » qu'après confirmation par l'API.
Rien ne part si la « Pause générale » est cochée, si la vidéo est suspendue ou si un contrôle échoue.

Usage : python -m distribution.publier [--simulation] [--video SLUG] [--maintenant ISO]
Code de sortie 1 si une intervention humaine est nécessaire (GitHub prévient alors par e-mail).
"""
import argparse, datetime as dt, json, pathlib, subprocess, sys, tempfile, urllib.request
from zoneinfo import ZoneInfo
from . import qc, metadonnees
from .etat import Airtable, T_VIDEOS, T_PUBLIS
from .plateformes import ADAPTATEURS
from .http import ErreurPlateforme

PARIS = ZoneInfo("Europe/Paris")
MAX_ESSAIS = 5
DELAIS = [10, 30, 90, 240, 720]      # minutes avant le prochain essai

def iso(d): return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
def lire_date(s): return dt.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None

RACINE = pathlib.Path(__file__).resolve().parent.parent

def lire_sb(f):
    """Storyboard de la vidéo : celui d'Airtable, sauf version allégée ou incomplète, auquel cas celui du dépôt."""
    sb = json.loads(f["Storyboard JSON"])
    if "titre" not in sb or "allégée" in f["Storyboard JSON"]:
        d = RACINE / "studio" / "storyboards" / f"{f['Slug']}.json"
        if d.exists(): sb = json.loads(d.read_text())
    return sb

def telecharger(url, dossier):
    f = pathlib.Path(dossier) / url.rsplit("/", 1)[-1].split("?")[0]
    if not f.exists():
        if url.startswith("file://") or url.startswith("/"): f.write_bytes(pathlib.Path(url.replace("file://", "")).read_bytes())
        else: urllib.request.urlretrieve(url, f)
    return f

DEPOT = "stanislas-beep/aktior-studio"

def url_couverture(slug):
    """URL publique de la vignette titrée : asset de la release de la vidéo, sinon fichier couvertures/<slug>.jpg du dépôt."""
    for url in (f"https://github.com/{DEPOT}/releases/download/video-{slug}/aktior-{slug}-couverture.jpg",
                f"https://raw.githubusercontent.com/{DEPOT}/main/couvertures/{slug}.jpg"):
        try:
            if urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30).status == 200: return url
        except Exception: pass
    return None

def couverture(video, t, dossier, slug=None):
    """Vignette titrée si elle existe (même image sur tous les réseaux), sinon une image tirée de la vidéo."""
    out = pathlib.Path(dossier) / (pathlib.Path(video).stem + "-couverture.jpg")
    url = url_couverture(slug) if slug else None
    if url:
        try: urllib.request.urlretrieve(url, out); return out, url
        except Exception: pass
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(video), "-frames:v", "1", "-q:v", "2", str(out)], check=True)
    return out, None

def autorisee(f, mode):
    if f.get("Suspendre"): return False, "suspendue"
    if f.get("Vérification") == "Veto": return False, "veto du vérificateur"
    if mode == "Autonome":
        if f.get("Vérification") != "OK" or f.get("DA") != "OK": return False, "vérification ou DA non validée"
        return True, ""
    return (True, "") if f.get("Validé par Stanislas") else (False, "en attente de validation de Stanislas")

def preparer(at, pil, maintenant, dossier, seule=None):
    besoin_humain = []
    videos = at.lister(T_VIDEOS, "{Statut}='Finalisée'")
    for v in videos:
        f = v["fields"]; slug = f.get("Slug")
        if seule and slug != seule: continue
        if not f.get("Fichier vidéo") or not f.get("Storyboard JSON"): print(f"· {slug} : fichier ou storyboard manquant"); continue
        ok, motif = autorisee(f, pil["mode"])
        if not ok: print(f"· {slug} : {motif}"); continue
        sb = lire_sb(f); rapport = json.loads(f.get("Rapport technique") or "{}")
        video = telecharger(f["Fichier vidéo"], dossier)
        plats = [p for p in pil["plateformes"] if p in ADAPTATEURS]
        bon, erreurs, fiche = qc.controler(video, plats, rapport)
        if not bon:
            at.maj(T_VIDEOS, v["id"], {"Statut": "Bloquée QC", "Erreurs": "\n".join(erreurs)})
            besoin_humain.append(f"{slug} bloquée au contrôle : {erreurs}"); continue
        meta = metadonnees.generer(sb, slug)
        base = lire_date(f.get("Date de publication")) or maintenant
        for p in plats:
            quand = base + dt.timedelta(minutes=pil["creneaux"].get(p, 0))
            texte = {"youtube": meta["youtube"]["titre"] + "\n\n" + meta["youtube"]["description"], "instagram": meta["instagram"]["legende"],
                     "tiktok": meta["tiktok"]["legende"], "x": meta["x"]["texte"] + "\n\n--- LinkedIn ---\n" + meta["linkedin"]["texte"]}[p]
            at.creer(T_PUBLIS, {"Clé": f"{slug}|{p}", "Vidéo": [v["id"]], "Plateforme": p, "Statut": "Planifiée",
                                "Prévue le": iso(quand), "Essais": 0, "Texte publié": texte})
        at.maj(T_VIDEOS, v["id"], {"Statut": "Programmée", "Durée (s)": fiche["duree_s"]})
    return besoin_humain

class Simule:
    """Adaptateur de simulation : vérifie entrées et métadonnées, n'envoie rien."""
    def __init__(self, nom): self.nom = nom
    def publier(self, video, couverture, meta, quand):
        assert pathlib.Path(video).exists() and pathlib.Path(couverture).exists()
        return {"statut": "Programmée" if quand else "Publiée", "id": f"SIMU-{self.nom}-{meta['slug']}", "url": None, "detail": "simulation"}
    def verifier(self, i): return {"confirme": False, "url": None, "statut": "simulation"}

def executer(at, pil, maintenant, dossier):
    besoin_humain = []
    publis = at.lister(T_PUBLIS, "OR({Statut}='Planifiée',{Statut}='Erreur — relance prévue',"
                                 "AND({Confirmée}=0,OR({Statut}='Programmée',{Statut}=\"Brouillon dans l'app\",{Statut}='Publiée')))")
    videos = {v["id"]: v for v in at.lister(T_VIDEOS, "OR({Statut}='Programmée',{Statut}='Publiée')")}
    for pb in publis:
        f = pb["fields"]; p = f["Plateforme"]; vid = (f.get("Vidéo") or [None])[0]; v = videos.get(vid)
        if not v: continue
        vf = v["fields"]
        adapt = Simule(p) if at.simulation else ADAPTATEURS[p]({**pil, "linkedin": True})
        if vf.get("Suspendre"):
            at.maj(T_PUBLIS, pb["id"], {"Statut": "Suspendue"}); continue
        # confirmation d'une publication déjà envoyée
        if f.get("ID plateforme") and f["Statut"] in ("Programmée", "Brouillon dans l'app", "Publiée"):
            try:
                c = adapt.verifier(f["ID plateforme"])
                champs = {"URL": c["url"]} if c.get("url") else {}
                if c["confirme"] and (p != "x" or c.get("url")): champs.update({"Confirmée": True})
                if c["confirme"] and p == "x": champs["Statut"] = "Publiée"
                if champs: at.maj(T_PUBLIS, pb["id"], champs)
            except ErreurPlateforme as e: print(f"! vérification {f['Clé']} : {e}")
            continue
        prevue = lire_date(f.get("Prévue le")); prochain = lire_date(f.get("Prochain essai"))
        # X/Typefully : on envoie la veille, Typefully publie à l'heure. Ailleurs : on publie à l'heure.
        avance = dt.timedelta(hours=24) if p == "x" else dt.timedelta(0)
        if prevue and prevue - avance > maintenant: continue
        if prochain and prochain > maintenant: continue
        sb = lire_sb(vf); meta = metadonnees.generer(sb, vf["Slug"])
        meta.update({"slug": vf["Slug"], "video_url": vf["Fichier vidéo"], "couverture_t": sb.get("publication", {}).get("couverture_t", 2.0),
                     "alt": f"Vidéo Aktior : {sb['titre']}"})
        video = telecharger(vf["Fichier vidéo"], dossier); cov, meta["cover_url"] = couverture(video, meta["couverture_t"], dossier, vf["Slug"])
        quand = iso(prevue) if prevue and prevue > maintenant + dt.timedelta(minutes=3) else None
        if p == "x" and not quand: quand = iso(maintenant + dt.timedelta(minutes=10))   # jamais « maintenant »
        at.maj(T_PUBLIS, pb["id"], {"Statut": "En cours"})
        essais = int(f.get("Essais") or 0) + 1
        try:
            r = adapt.publier(video, cov, meta, quand)
            at.maj(T_PUBLIS, pb["id"], {"Statut": r["statut"], "ID plateforme": r["id"], "URL": r.get("url"), "Essais": essais,
                                        "Dernière erreur": "", "Confirmée": r["statut"] == "Publiée" and bool(r.get("url"))})
            print(f"✓ {f['Clé']} : {r['statut']} {r.get('url') or ''}")
        except ErreurPlateforme as e:
            if e.categorie == "auth":
                at.maj(T_PUBLIS, pb["id"], {"Statut": "Erreur auth", "Dernière erreur": str(e)[:5000], "Essais": essais})
                besoin_humain.append(f"{f['Clé']} : authentification — {e}")
            elif e.categorie in ("refus", "fichier") or essais >= MAX_ESSAIS:
                at.maj(T_PUBLIS, pb["id"], {"Statut": "Échec définitif", "Dernière erreur": str(e)[:5000], "Essais": essais})
                besoin_humain.append(f"{f['Clé']} : échec — {e}")
            else:
                at.maj(T_PUBLIS, pb["id"], {"Statut": "Erreur — relance prévue", "Dernière erreur": str(e)[:5000], "Essais": essais,
                                            "Prochain essai": iso(maintenant + dt.timedelta(minutes=DELAIS[min(essais, len(DELAIS)) - 1]))})
    return besoin_humain

def main(argv=None):
    a = argparse.ArgumentParser(); a.add_argument("--simulation", action="store_true"); a.add_argument("--video"); a.add_argument("--maintenant")
    o = a.parse_args(argv)
    at = Airtable(simulation=o.simulation)
    pil = at.pilotage()
    if pil["pause"]: print("Pause générale : rien n'est publié."); return 0
    maintenant = lire_date(o.maintenant) if o.maintenant else dt.datetime.now(dt.timezone.utc)
    with tempfile.TemporaryDirectory() as d:
        alertes = preparer(at, pil, maintenant, d, o.video) + executer(at, pil, maintenant, d)
    if alertes:
        print("INTERVENTION NÉCESSAIRE :\n- " + "\n- ".join(alertes)); return 1
    return 0

if __name__ == "__main__": sys.exit(main())
