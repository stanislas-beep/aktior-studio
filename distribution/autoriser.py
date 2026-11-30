"""Autorisations initiales (à lancer UNE fois sur le Mac par Stanislas, jamais par un agent).

  python3 -m distribution.autoriser youtube     → affiche le jeton de rafraîchissement à coller en secret GitHub YT_REFRESH_TOKEN
  python3 -m distribution.autoriser tiktok      → écrit les jetons TikTok dans le coffre chiffré etat/jetons.enc
  python3 -m distribution.autoriser instagram   → échange le jeton court contre un jeton long et l'écrit dans le coffre

Variables nécessaires dans le terminal : YT_CLIENT_ID / YT_CLIENT_SECRET, TT_CLIENT_KEY / TT_CLIENT_SECRET,
IG_APP_SECRET, et STUDIO_COFFRE_CLE (la même valeur que le secret GitHub).
Le navigateur s'ouvre sur la page officielle de la plateforme ; on se connecte et on accepte ; c'est tout.
"""
import http.server, os, sys, time, urllib.parse, webbrowser, secrets
from .http import requete
from . import coffre

PORT = 8765; REDIRECT = f"http://localhost:{PORT}/"

def _attendre_code():
    recu = {}
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            recu.update(urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query))
            self.send_response(200); self.end_headers(); self.wfile.write("Autorisation reçue, vous pouvez fermer cet onglet.".encode())
        def log_message(self, *a): pass
    s = http.server.HTTPServer(("localhost", PORT), H)
    while "code" not in recu and "error" not in recu: s.handle_request()
    if "error" in recu: sys.exit(f"Refusé : {recu}")
    return recu["code"][0]

def youtube():
    q = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "redirect_uri": REDIRECT, "response_type": "code",
                                "scope": "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly",
                                "access_type": "offline", "prompt": "consent"})
    webbrowser.open(f"https://accounts.google.com/o/oauth2/v2/auth?{q}"); code = _attendre_code()
    _, d, _ = requete("POST", "https://oauth2.googleapis.com/token", data=urllib.parse.urlencode({
        "code": code, "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "redirect_uri": REDIRECT, "grant_type": "authorization_code"}).encode(), headers={"Content-Type": "application/x-www-form-urlencoded"})
    print("\nÀ coller dans le secret GitHub YT_REFRESH_TOKEN :\n" + d["refresh_token"])

def tiktok():
    etat = secrets.token_urlsafe(16)
    q = urllib.parse.urlencode({"client_key": os.environ["TT_CLIENT_KEY"], "scope": "user.info.basic,video.upload,video.publish",
                                "response_type": "code", "redirect_uri": REDIRECT, "state": etat})
    webbrowser.open(f"https://www.tiktok.com/v2/auth/authorize/?{q}"); code = _attendre_code()
    _, d, _ = requete("POST", "https://open.tiktokapis.com/v2/oauth/token/", data=urllib.parse.urlencode({
        "client_key": os.environ["TT_CLIENT_KEY"], "client_secret": os.environ["TT_CLIENT_SECRET"], "code": code,
        "grant_type": "authorization_code", "redirect_uri": REDIRECT}).encode(), headers={"Content-Type": "application/x-www-form-urlencoded"})
    c = coffre.lire(); c["tiktok"] = {"access_token": d["access_token"], "refresh_token": d["refresh_token"],
                                      "expire_le": time.time() + int(d.get("expires_in", 86400))}
    coffre.ecrire(c); print("Jetons TikTok enregistrés dans etat/jetons.enc (à committer).")

def instagram():
    court = input("Jeton d'accès Instagram (généré dans le tableau de bord de l'app Meta, onglet Instagram) : ").strip()
    _, d, _ = requete("GET", "https://graph.instagram.com/access_token?" + urllib.parse.urlencode({
        "grant_type": "ig_exchange_token", "client_secret": os.environ["IG_APP_SECRET"], "access_token": court}))
    c = coffre.lire(); c["instagram"] = {"access_token": d["access_token"], "rafraichi_le": time.time(), "expire_dans": d.get("expires_in")}
    coffre.ecrire(c); print("Jeton Instagram long (60 jours, prolongé automatiquement) enregistré dans etat/jetons.enc (à committer).")

if __name__ == "__main__":
    {"youtube": youtube, "tiktok": tiktok, "instagram": instagram}[sys.argv[1]]()
