"""Contrôle technique d'un fichier vidéo avant publication (ffprobe), par plateforme.

Limites retenues (les plus strictes des documentations officielles, novembre 2026) :
- Reels Instagram : 9:16, 5 à 90 s pour l'onglet Reels, H.264/HEVC, AAC ;
- TikTok : MP4/H.264, ≤ 10 min (on reste ≤ 90 s) ;
- YouTube Shorts : vertical ou carré, ≤ 3 min ;
- X via Typefully : MP4 ≤ 100 Mo, ≤ 140 s hors abonnement Premium.
"""
import json, subprocess, pathlib

LIMITES = {
    "instagram": {"duree_max": 90, "taille_max_mo": 300},
    "tiktok": {"duree_max": 600, "taille_max_mo": 500},
    "youtube": {"duree_max": 180, "taille_max_mo": 2000},
    "x": {"duree_max": 140, "taille_max_mo": 100},
    "linkedin": {"duree_max": 600, "taille_max_mo": 100},
}

def sonder(chemin):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate:format=duration,size",
                          "-of", "json", str(chemin)], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    num, den = (int(x) for x in v["r_frame_rate"].split("/"))
    return {"largeur": v["width"], "hauteur": v["height"], "codec_video": v["codec_name"], "fps": round(num / den, 2),
            "codec_audio": a["codec_name"] if a else None, "duree_s": round(float(d["format"]["duration"]), 2),
            "taille_mo": round(int(d["format"]["size"]) / 1e6, 2)}

def controler(chemin, plateformes, rapport_production=None):
    """Retourne (ok, liste d'erreurs bloquantes, fiche technique)."""
    f = sonder(chemin); err = []
    if (f["largeur"], f["hauteur"]) != (1080, 1920): err.append(f"format {f['largeur']}x{f['hauteur']} au lieu de 1080x1920")
    if f["codec_video"] != "h264": err.append(f"codec vidéo {f['codec_video']} (h264 attendu)")
    if f["codec_audio"] != "aac": err.append(f"audio {f['codec_audio']} (aac attendu)")
    if not 24 <= f["fps"] <= 60: err.append(f"{f['fps']} images/s")
    if f["duree_s"] < 5: err.append("vidéo de moins de 5 s")
    for p in plateformes:
        lim = LIMITES[p]
        if f["duree_s"] > lim["duree_max"]: err.append(f"{p} : {f['duree_s']} s > {lim['duree_max']} s")
        if f["taille_mo"] > lim["taille_max_mo"]: err.append(f"{p} : {f['taille_mo']} Mo > {lim['taille_max_mo']} Mo")
    if rapport_production:
        r = rapport_production
        for cle in ("duree_ok", "format_ok", "lufs_ok", "crete_ok", "cadre_ok"):
            if r.get(cle) is False: err.append(f"rapport de production : {cle} = faux")
        if r.get("sigles", {}).get("erreurs"): err.append("sigles non conformes")
        for pid, c in (r.get("voix") or {}).items():
            if c and c.get("ecart", 0) > .12: err.append(f"voix du plan {pid} : écart de transcription {c['ecart']}")
        if not r.get("sources"): err.append("aucune source déclarée dans le storyboard")
    return not err, err, f
