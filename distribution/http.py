"""Appels HTTP (bibliothèque standard), avec classement des erreurs pour décider des relances."""
import json, time, urllib.request, urllib.error

class ErreurPlateforme(Exception):
    """categorie : auth (pas de relance, notifier), quota (relance plus tard), transitoire (relance), fichier, refus."""
    def __init__(self, categorie, message, code=None):
        super().__init__(f"[{categorie}] {message}"); self.categorie, self.code = categorie, code

def classer(code):
    if code in (401, 403): return "auth"
    if code == 429: return "quota"
    if code and code >= 500: return "transitoire"
    if code in (400, 413, 415, 422): return "refus"
    return "transitoire"

def requete(methode, url, *, json_body=None, data=None, headers=None, timeout=120, essais=3):
    h = dict(headers or {})
    if json_body is not None: data = json.dumps(json_body).encode(); h.setdefault("Content-Type", "application/json")
    derniere = None
    for i in range(essais):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h, method=methode), timeout=timeout)
            corps = r.read()
            try: return r.status, json.loads(corps or b"{}"), dict(r.headers)
            except ValueError: return r.status, {"_brut": corps[:500].decode(errors="replace")}, dict(r.headers)
        except urllib.error.HTTPError as e:
            corps = e.read()[:2000].decode(errors="replace"); cat = classer(e.code)
            derniere = ErreurPlateforme(cat, f"{methode} {url.split('?')[0]} → {e.code} {corps}", e.code)
            if cat not in ("transitoire", "quota") or i == essais - 1: raise derniere
            time.sleep(min(60, 5 * 3 ** i))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            derniere = ErreurPlateforme("transitoire", f"{methode} {url.split('?')[0]} : {e}")
            if i == essais - 1: raise derniere
            time.sleep(5 * 3 ** i)
    raise derniere
