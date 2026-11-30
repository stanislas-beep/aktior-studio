"""Coffre des jetons qui tournent (Instagram, TikTok) : chiffré au repos, jamais dans un prompt.

Les secrets fixes (clés d'application, jeton de rafraîchissement YouTube, clé Typefully, clé Airtable)
sont des secrets GitHub Actions passés en variables d'environnement. Les jetons qui changent à chaque
rafraîchissement (TikTok renvoie un nouveau refresh_token ; le jeton long Instagram se prolonge) sont
gardés dans `etat/jetons.enc`, chiffré en AES-256 (openssl, PBKDF2) avec la clé STUDIO_COFFRE_CLE.
"""
import json, os, pathlib, subprocess

FICHIER = pathlib.Path(__file__).resolve().parent.parent / "etat" / "jetons.enc"

def _cle():
    k = os.environ.get("STUDIO_COFFRE_CLE")
    if not k: raise RuntimeError("STUDIO_COFFRE_CLE absente (secret GitHub)")
    return k

def lire():
    if not FICHIER.exists(): return {}
    out = subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-pass", "env:STUDIO_COFFRE_CLE", "-in", str(FICHIER)],
                         capture_output=True, check=True, env={**os.environ, "STUDIO_COFFRE_CLE": _cle()}).stdout
    return json.loads(out)

def ecrire(d):
    FICHIER.parent.mkdir(exist_ok=True)
    subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-salt", "-pass", "env:STUDIO_COFFRE_CLE", "-out", str(FICHIER)],
                   input=json.dumps(d).encode(), check=True, env={**os.environ, "STUDIO_COFFRE_CLE": _cle()})
