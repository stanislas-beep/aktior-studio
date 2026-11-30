"""État du studio dans Airtable (base Aktior) — tableau de bord et file de travail.

Tables : Studio — Vidéos (tblLqA1MixLS0FSOT), Studio — Publications (tblM55SNbtfttmw9X),
Studio — Pilotage (tblNwWUavO76MBkg4, une seule ligne de réglages).
"""
import os, json, urllib.parse
from .http import requete

BASE = "appubWOAh0CJszvtQ"
T_VIDEOS, T_PUBLIS, T_PILOTAGE = "tblLqA1MixLS0FSOT", "tblM55SNbtfttmw9X", "tblNwWUavO76MBkg4"

class Airtable:
    def __init__(self, cle=None, simulation=False):
        self.cle = cle or os.environ.get("AIRTABLE_API_KEY"); self.simulation = simulation; self.journal = []
    def _h(self): return {"Authorization": f"Bearer {self.cle}"}
    def lister(self, table, formule=None):
        out, offset = [], None
        while True:
            q = {"pageSize": 100}
            if formule: q["filterByFormula"] = formule
            if offset: q["offset"] = offset
            _, d, _ = requete("GET", f"https://api.airtable.com/v0/{BASE}/{table}?{urllib.parse.urlencode(q)}", headers=self._h())
            out += d.get("records", []); offset = d.get("offset")
            if not offset: return out
    def maj(self, table, rid, champs):
        self.journal.append(("maj", table, rid, champs))
        if self.simulation: return {"id": rid, "fields": champs}
        _, d, _ = requete("PATCH", f"https://api.airtable.com/v0/{BASE}/{table}/{rid}", json_body={"fields": champs, "typecast": True}, headers=self._h())
        return d
    def creer(self, table, champs):
        self.journal.append(("creer", table, None, champs))
        if self.simulation: return {"id": f"recSIM{len(self.journal):08d}", "fields": champs}
        _, d, _ = requete("POST", f"https://api.airtable.com/v0/{BASE}/{table}", json_body={"fields": champs, "typecast": True}, headers=self._h())
        return d
    def pilotage(self):
        r = self.lister(T_PILOTAGE)[0]; f = r["fields"]
        return {"id": r["id"], "mode": f.get("Mode", "Validation humaine"), "pause": bool(f.get("Pause générale")),
                "plateformes": f.get("Plateformes actives", []), "youtube_audite": bool(f.get("YouTube audité")),
                "tiktok_audite": bool(f.get("TikTok audité")), "creneaux": json.loads(f.get("Créneaux") or "{}")}
