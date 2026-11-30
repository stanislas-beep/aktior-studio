"""Récupère chaque jour les statistiques des publications confirmées (ce que chaque API permet)."""
import datetime as dt, json, sys
from .etat import Airtable, T_PUBLIS
from .plateformes import ADAPTATEURS
from .http import ErreurPlateforme

CORRESP = {"vues": "Vues", "views": "Vues", "likes": "Likes", "commentaires": "Commentaires", "comments": "Commentaires",
           "shares": "Partages", "saved": "Enregistrements"}

def main():
    at = Airtable(); pil = at.pilotage(); n = 0
    for pb in at.lister(T_PUBLIS, "AND({Confirmée}=1,{ID plateforme}!='')"):
        f = pb["fields"]; p = f["Plateforme"]
        try: s = ADAPTATEURS[p](pil).statistiques(f["ID plateforme"])
        except ErreurPlateforme as e: print(f"! {f['Clé']} : {e}"); continue
        if not s: continue
        champs = {CORRESP[k]: v for k, v in s.items() if k in CORRESP and isinstance(v, (int, float))}
        if "ig_reels_avg_watch_time" in s and s["ig_reels_avg_watch_time"]: champs["Durée moyenne vue (s)"] = s["ig_reels_avg_watch_time"] / 1000
        champs.update({"Stats brutes": json.dumps(s, ensure_ascii=False), "Stats au": dt.datetime.now(dt.timezone.utc).isoformat()})
        at.maj(T_PUBLIS, pb["id"], champs); n += 1
    print(f"{n} publications mises à jour"); return 0

if __name__ == "__main__": sys.exit(main())
