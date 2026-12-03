"""Rendu dans le cloud : prend les vidéos « Vérifiée » dans Airtable, produit le MP4, le publie en
asset de release GitHub (URL publique stable), extrait 4 images clés pour la revue DA, met à jour Airtable.

Usage (GitHub Actions) : python -m distribution.rendu [--video SLUG]
"""
import time, argparse, json, os, pathlib, re, subprocess, sys
from .etat import Airtable, T_VIDEOS

RACINE = pathlib.Path(__file__).resolve().parent.parent
DEPOT = os.environ.get("GITHUB_REPOSITORY", "stanislas-beep/aktior-studio")
AVANT_V2 = {"bases-s1-e1-action", "bases-s1-e2-bourse", "bases-s1-e3-dividende", "bases-s1-e4-cours", "bases-s1-e5-vente-a-decouvert",
            "bases-s1-e6-capitalisation", "opa-ep1", "gm-pagesjaunes-1", "curio-volkswagen-2008"}      # kit de lancement, déjà produit avec l'ancienne chaîne voix
DEJA_RENDUE = re.compile(r"recit-(0\d|10)-")
FILTRE = "AND({Statut}='Vérifiée',{Vérification}='OK',NOT({Suspendre}))"

def gh_release(slug, fichiers):
    tag = f"video-{slug}"
    subprocess.run(["gh", "release", "create", tag, "--title", f"Vidéo {slug}", "--notes", "Rendu automatique Aktior Studio"], capture_output=True)
    subprocess.run(["gh", "release", "upload", tag, *map(str, fichiers), "--clobber"], check=True)
    return {f.name: f"https://github.com/{DEPOT}/releases/download/{tag}/{f.name}" for f in fichiers}

def alternance_ok(at, f):
    """Parité : le protagoniste doit alterner au sein d'une collection (« Aucun » n'interrompt pas l'alternance)."""
    p = f.get("Protagoniste")
    if p not in ("Léa", "Hugo"): return True, ""
    col = f.get("Collection")
    prec = [v["fields"] for v in at.lister(T_VIDEOS, f"AND({{Collection}}='{col}',{{Date de publication}}!='',OR({{Protagoniste}}='Léa',{{Protagoniste}}='Hugo'))")
            if v["fields"].get("Slug") != f.get("Slug") and v["fields"].get("Date de publication", "") < f.get("Date de publication", "9")]
    if not prec: return True, ""
    dernier = max(prec, key=lambda x: x["Date de publication"])["Protagoniste"]
    return (dernier != p), f"alternance rompue : l'épisode précédent de « {col} » a déjà {p} comme protagoniste"

def main(argv=None):
    a = argparse.ArgumentParser(); a.add_argument("--video"); a.add_argument("--a-faire", action="store_true"); o = a.parse_args(argv)
    at = Airtable()
    if o.a_faire:        # combien de vidéos attendent un rendu ? (le workflow s'arrête là s'il n'y en a aucune)
        print(len([v for v in at.lister(T_VIDEOS, FILTRE) if (o.video and v["fields"].get("Slug") == o.video) or (not o.video and not DEJA_RENDUE.match(v["fields"].get("Slug", "")))])); return 0
    sortie = pathlib.Path(os.environ.get("STUDIO_SORTIE", "/tmp/productions")); sortie.mkdir(parents=True, exist_ok=True)
    os.environ["STUDIO_SORTIE"] = str(sortie); echecs = 0
    attente = sorted(at.lister(T_VIDEOS, FILTRE), key=lambda v: v["fields"].get("Date de publication") or "9")   # la plus proche d'abord
    if o.video: attente = [v for v in attente if v["fields"].get("Slug") == o.video]
    else: attente = [v for v in attente if not DEJA_RENDUE.match(v["fields"].get("Slug", ""))]      # les 10 récits validés par Stanislas ne sont jamais re-rendus automatiquement
    maxi = int(os.environ.get("STUDIO_MAX_RENDUS", 3))      # au plus 3 vidéos par nuit : les autres passent la nuit suivante
    for v in attente[:maxi]:
        f = v["fields"]; slug = f["Slug"]
        ok, motif = alternance_ok(at, f)
        if not ok: at.maj(T_VIDEOS, v["id"], {"Statut": "Bloquée QC", "Erreurs": motif}); echecs += 1; continue
        at.maj(T_VIDEOS, v["id"], {"Statut": "En production"})
        sbf = RACINE / "studio" / "storyboards" / f"{slug}.json"
        if f.get("Storyboard JSON") and not ("allégée" in f["Storyboard JSON"] and sbf.exists()): sbf.write_text(f["Storyboard JSON"])    # version allégée dans Airtable : le storyboard complet est dans le dépôt
        elif not sbf.exists():
            at.maj(T_VIDEOS, v["id"], {"Statut": "Bloquée QC", "Erreurs": "storyboard introuvable (ni dans Airtable ni dans le dépôt)"}); echecs += 1; continue
        env = dict(os.environ, **({"STUDIO_CHAINE": "1"} if slug in AVANT_V2 else {}))      # kit de lancement : ancienne chaîne voix. Les 10 récits, refaits le 01/12/2026 (pédagogie visuelle), passent sur la chaîne v2
        r = subprocess.run([sys.executable, "studio.py", str(sbf)], cwd=RACINE / "studio", capture_output=True, text=True, env=env)
        dossier = sortie / slug; mp4 = dossier / f"aktior-{slug}.mp4"
        if r.returncode or not mp4.exists():
            at.maj(T_VIDEOS, v["id"], {"Statut": "Bloquée QC", "Erreurs": (r.stderr or r.stdout)[-5000:]}); echecs += 1; continue
        rapport = json.loads((dossier / "rapport.json").read_text())
        dur = rapport["duree_s"]; images = []
        for i, t in enumerate([1.5, dur * .3, dur * .6, dur - 1.5]):
            im = dossier / f"{slug}-cle-{i + 1}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-q:v", "3", str(im)], check=True)
            images.append(im)
        couv = dossier / f"aktior-{slug}-couverture.jpg"            # vignette titrée publiée avec la vidéo (cover_url Instagram, miniature YouTube)
        if (dossier / "couverture.png").exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dossier / "couverture.png"), "-q:v", "2", str(couv)], check=True)
        urls = gh_release(slug, [mp4, *images, *([couv] if couv.exists() else [])])
        bon = all(rapport.get(k) for k in ("duree_ok", "format_ok", "lufs_ok", "crete_ok"))
        at.maj(T_VIDEOS, v["id"], {"Statut": "Finalisée" if bon else "Bloquée QC", "Fichier vidéo": urls[mp4.name],
                                   "Images clés": [{"url": f"{urls[i.name]}?v={int(time.time())}"} for i in images], "DA": "À faire",
                                   **({} if "allégée" in (f.get("Storyboard JSON") or "") else {"Storyboard JSON": sbf.read_text()}),      # version allégée : on la laisse, le dépôt fait foi au prochain rendu
                                   "Rapport technique": json.dumps(rapport, ensure_ascii=False, indent=1)[:90000], "Durée (s)": dur,
                                   "Coût (€)": 0, "Erreurs": "" if bon else "contrôle technique du rendu en échec (voir rapport)"})
        print(f"✓ {slug} : {urls[mp4.name]}"); echecs += 0 if bon else 1
    return 1 if echecs else 0

if __name__ == "__main__": sys.exit(main())
