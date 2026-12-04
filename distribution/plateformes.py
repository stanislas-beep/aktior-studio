"""Adaptateurs de publication — uniquement les API officielles.

Chaque adaptateur expose :
  publier(video, couverture, meta, quand) -> {"statut", "id", "url", "detail"}
  verifier(id) -> {"confirme": bool, "url": str|None, "statut": str}
  statistiques(id) -> dict (ce que l'API permet ; {} sinon)

Statuts possibles : « Publiée », « Programmée » (la plateforme publiera à l'heure dite),
« Privée — audit en attente » (YouTube/TikTok tant que l'application n'est pas auditée),
« Brouillon dans l'app » (TikTok, mode Upload : un geste dans l'application TikTok finit la publication).
Aucun secret n'est écrit ici : tout vient de variables d'environnement ou du coffre chiffré.
"""
import os, time, json, pathlib, urllib.parse
from .http import requete, ErreurPlateforme
from . import coffre

def _env(nom):
    v = os.environ.get(nom)
    if not v: raise ErreurPlateforme("auth", f"secret {nom} absent")
    return v

# ------------------------------------------------------------------ YouTube (Data API v3)
class YouTube:
    nom = "youtube"
    def __init__(self, cfg): self.cfg = cfg; self._jeton = None
    def jeton(self):
        if self._jeton: return self._jeton
        corps = urllib.parse.urlencode({"client_id": _env("YT_CLIENT_ID"), "client_secret": _env("YT_CLIENT_SECRET"),
                                        "refresh_token": _env("YT_REFRESH_TOKEN"), "grant_type": "refresh_token"}).encode()
        _, d, _ = requete("POST", "https://oauth2.googleapis.com/token", data=corps,
                          headers={"Content-Type": "application/x-www-form-urlencoded"})
        self._jeton = d["access_token"]; return self._jeton
    def publier(self, video, couverture, meta, quand):
        m = meta["youtube"]; audite = self.cfg.get("youtube_audite", False)
        statut = {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "embeddable": True}
        if audite and quand: statut["publishAt"] = quand          # publication programmée côté YouTube
        elif audite: statut["privacyStatus"] = "public"
        corps = {"snippet": {"title": m["titre"], "description": m["description"], "tags": m["tags"],
                             "categoryId": m["categorie"], "defaultLanguage": "fr", "defaultAudioLanguage": "fr"}, "status": statut}
        taille = pathlib.Path(video).stat().st_size
        _, _, h = requete("POST", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                          json_body=corps, headers={"Authorization": f"Bearer {self.jeton()}", "X-Upload-Content-Type": "video/mp4",
                                                    "X-Upload-Content-Length": str(taille)})
        loc = h.get("Location") or h.get("location")
        _, d, _ = requete("PUT", loc, data=pathlib.Path(video).read_bytes(), headers={"Content-Type": "video/mp4"}, timeout=900)
        vid = d["id"]
        s = "Privée — audit en attente" if not audite else ("Programmée" if quand else "Publiée")
        return {"statut": s, "id": vid, "url": f"https://www.youtube.com/shorts/{vid}", "detail": statut}
    def verifier(self, vid):
        _, d, _ = requete("GET", f"https://www.googleapis.com/youtube/v3/videos?part=status,processingDetails&id={vid}",
                          headers={"Authorization": f"Bearer {self.jeton()}"})
        if not d.get("items"): return {"confirme": False, "url": None, "statut": "introuvable"}
        st = d["items"][0]["status"]
        ok = st.get("uploadStatus") == "processed"
        return {"confirme": ok, "url": f"https://www.youtube.com/shorts/{vid}", "statut": f'{st.get("uploadStatus")}/{st.get("privacyStatus")}'}
    def statistiques(self, vid):
        _, d, _ = requete("GET", f"https://www.googleapis.com/youtube/v3/videos?part=statistics&id={vid}",
                          headers={"Authorization": f"Bearer {self.jeton()}"})
        s = (d.get("items") or [{}])[0].get("statistics", {})
        return {"vues": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)), "commentaires": int(s.get("commentCount", 0))}

# ------------------------------------------------------------------ Instagram (Instagram API with Instagram Login)
class Instagram:
    """Deux modes d'accès. 1) Connexion unifiée (Meta Business, depuis le 03/12/2026) : jeton d'utilisateur système
    sans expiration dans le secret IG_ACCESS_TOKEN, API graph.facebook.com. 2) Ancien mode Instagram Login : jeton
    long dans le coffre chiffré, prolongé automatiquement, API graph.instagram.com."""
    nom = "instagram"
    def __init__(self, cfg):
        self.cfg = cfg; self.unifie = bool(os.environ.get("IG_ACCESS_TOKEN"))
        self.BASE = "https://graph.facebook.com/v25.0" if self.unifie else "https://graph.instagram.com/v25.0"
    def jeton(self):
        if self.unifie: return os.environ["IG_ACCESS_TOKEN"]
        j = coffre.lire().get("instagram", {})
        if not j.get("access_token"): raise ErreurPlateforme("auth", "jeton Instagram absent du coffre")
        # le jeton long dure 60 jours : on le prolonge s'il a plus de 7 jours
        if time.time() - j.get("rafraichi_le", 0) > 7 * 86400:
            _, d, _ = requete("GET", f"https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token={j['access_token']}")
            j = {"access_token": d["access_token"], "rafraichi_le": time.time(), "expire_dans": d.get("expires_in")}
            c = coffre.lire(); c["instagram"] = j; coffre.ecrire(c)
        return j["access_token"]
    def publier(self, video, couverture, meta, quand):
        ig, tok = _env("IG_USER_ID"), self.jeton()
        params = {"media_type": "REELS", "caption": meta["instagram"]["legende"], "share_to_feed": "true"}
        par_url = self.unifie and meta.get("video_url")       # connexion unifiée : Meta va chercher la vidéo à son URL publique (release GitHub)
        if par_url: params["video_url"] = meta["video_url"]
        else: params["upload_type"] = "resumable"
        if meta.get("cover_url"): params["cover_url"] = meta["cover_url"]          # vignette titrée (image publique)
        else: params["thumb_offset"] = str(int(meta.get("couverture_t", 2.0) * 1000))
        q = urllib.parse.urlencode(params)
        _, d, _ = requete("POST", f"{self.BASE}/{ig}/media?{q}", headers={"Authorization": f"Bearer {tok}"})
        cont = d["id"]
        if not par_url:
            octets = pathlib.Path(video).read_bytes()
            requete("POST", f"https://rupload.facebook.com/ig-api-upload/v25.0/{cont}", data=octets,
                    headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(len(octets))}, timeout=900)
        for _ in range(60):                                       # traitement côté Meta : jusqu'à ~10 min
            _, s, _ = requete("GET", f"{self.BASE}/{cont}?fields=status_code,status", headers={"Authorization": f"Bearer {tok}"})
            if s.get("status_code") == "FINISHED": break
            if s.get("status_code") in ("ERROR", "EXPIRED"): raise ErreurPlateforme("fichier", f"conteneur Instagram : {s}")
            time.sleep(10)
        else: raise ErreurPlateforme("transitoire", "conteneur Instagram non prêt après 10 min")
        _, p, _ = requete("POST", f"{self.BASE}/{ig}/media_publish?creation_id={cont}", headers={"Authorization": f"Bearer {tok}"})
        mid = p["id"]; v = self.verifier(mid)
        return {"statut": "Publiée", "id": mid, "url": v["url"], "detail": {"conteneur": cont}}
    def verifier(self, mid):
        _, d, _ = requete("GET", f"{self.BASE}/{mid}?fields=permalink,media_product_type", headers={"Authorization": f"Bearer {self.jeton()}"})
        return {"confirme": bool(d.get("permalink")), "url": d.get("permalink"), "statut": d.get("media_product_type", "")}
    def statistiques(self, mid):
        metr = self.cfg.get("instagram_metriques", "views,reach,saved,shares,comments,likes,total_interactions,ig_reels_avg_watch_time")
        _, d, _ = requete("GET", f"{self.BASE}/{mid}/insights?metric={metr}", headers={"Authorization": f"Bearer {self.jeton()}"})
        return {x["name"]: (x.get("values") or [{}])[0].get("value") for x in d.get("data", [])}

# ------------------------------------------------------------------ TikTok (Content Posting API)
class TikTok:
    nom = "tiktok"; BASE = "https://open.tiktokapis.com/v2"
    def __init__(self, cfg): self.cfg = cfg
    def jeton(self):
        c = coffre.lire(); j = c.get("tiktok", {})
        if not j.get("refresh_token"): raise ErreurPlateforme("auth", "jeton TikTok absent du coffre")
        if time.time() < j.get("expire_le", 0) - 600: return j["access_token"]
        corps = urllib.parse.urlencode({"client_key": _env("TT_CLIENT_KEY"), "client_secret": _env("TT_CLIENT_SECRET"),
                                        "grant_type": "refresh_token", "refresh_token": j["refresh_token"]}).encode()
        _, d, _ = requete("POST", f"{self.BASE}/oauth/token/", data=corps, headers={"Content-Type": "application/x-www-form-urlencoded"})
        c["tiktok"] = {"access_token": d["access_token"], "refresh_token": d.get("refresh_token", j["refresh_token"]),
                       "expire_le": time.time() + int(d.get("expires_in", 86400))}
        coffre.ecrire(c); return d["access_token"]
    def publier(self, video, couverture, meta, quand):
        tok = self.jeton(); octets = pathlib.Path(video).read_bytes(); n = len(octets)
        src = {"source": "FILE_UPLOAD", "video_size": n, "chunk_size": n, "total_chunk_count": 1}
        direct = self.cfg.get("tiktok_audite", False)
        if direct:   # Direct Post : réservé aux applications auditées (sinon visibilité privée forcée)
            corps = {"post_info": {"title": meta["tiktok"]["legende"], "privacy_level": "PUBLIC_TO_EVERYONE",
                                   "disable_comment": False, "video_cover_timestamp_ms": int(meta.get("couverture_t", 2.0) * 1000),
                                   "is_aigc": True}, "source_info": src}
            url = f"{self.BASE}/post/publish/video/init/"
        else:        # Upload : la vidéo arrive dans la boîte de réception TikTok, on finit la publication dans l'app
            corps, url = {"source_info": src}, f"{self.BASE}/post/publish/inbox/video/init/"
        _, d, _ = requete("POST", url, json_body=corps, headers={"Authorization": f"Bearer {tok}"})
        pid, up = d["data"]["publish_id"], d["data"]["upload_url"]
        requete("PUT", up, data=octets, headers={"Content-Type": "video/mp4", "Content-Range": f"bytes 0-{n - 1}/{n}"}, timeout=900)
        v = self.verifier(pid)
        return {"statut": "Publiée" if direct else "Brouillon dans l'app", "id": pid, "url": v["url"], "detail": v["statut"]}
    def verifier(self, pid):
        _, d, _ = requete("POST", f"{self.BASE}/post/publish/status/fetch/", json_body={"publish_id": pid},
                          headers={"Authorization": f"Bearer {self.jeton()}"})
        s = d.get("data", {}); st = s.get("status", "")
        ids = s.get("publicaly_available_post_id") or []
        url = f"https://www.tiktok.com/@{self.cfg.get('tiktok_compte', 'aktior')}/video/{ids[0]}" if ids else None
        return {"confirme": st in ("PUBLISH_COMPLETE", "SEND_TO_USER_INBOX"), "url": url, "statut": st}
    def statistiques(self, pid):
        return {}   # nécessite le scope video.list (à ajouter après l'audit)

# ------------------------------------------------------------------ X et LinkedIn via Typefully (abonnement déjà payé)
class Typefully:
    nom = "x"; BASE = "https://api.typefully.com/v2"
    def __init__(self, cfg): self.cfg = cfg; self.ss = cfg.get("typefully_social_set", 361101)
    def _h(self): return {"Authorization": f"Bearer {_env('TYPEFULLY_API_KEY')}"}
    def publier(self, video, couverture, meta, quand):
        if not quand: raise ErreurPlateforme("refus", "publication immédiate interdite : une heure future est obligatoire")
        nomf = pathlib.Path(video).name
        _, d, _ = requete("POST", f"{self.BASE}/social-sets/{self.ss}/media/upload", json_body={"file_name": nomf, "alt_text": meta.get("alt", "")}, headers=self._h())
        requete("PUT", d["upload_url"], data=pathlib.Path(video).read_bytes(), timeout=900)
        for _ in range(60):
            _, s, _ = requete("GET", f"{self.BASE}/social-sets/{self.ss}/media/{d['media_id']}", headers=self._h())
            if s.get("status") == "ready": break
            if s.get("status") == "failed": raise ErreurPlateforme("fichier", f"Typefully refuse la vidéo : {s}")
            time.sleep(5)
        plat = {"x": {"enabled": True, "posts": [{"text": meta["x"]["texte"], "media_ids": [d["media_id"]], "made_with_ai": True}]}}
        if self.cfg.get("linkedin", True):
            plat["linkedin"] = {"enabled": True, "posts": [{"text": meta["linkedin"]["texte"], "media_ids": [d["media_id"]]}]}
        _, dr, _ = requete("POST", f"{self.BASE}/social-sets/{self.ss}/drafts",
                           json_body={"platforms": plat, "publish_at": quand, "draft_title": f"[portée] Vidéo studio — {meta.get('slug', '')}"}, headers=self._h())
        return {"statut": "Programmée", "id": str(dr["id"]), "url": None, "detail": {"publish_at": quand}}
    def verifier(self, did):
        _, d, _ = requete("GET", f"{self.BASE}/social-sets/{self.ss}/drafts/{did}", headers=self._h())
        url = next((v for k, v in _plat(d) if "url" in k and v), None)
        return {"confirme": d.get("status") == "published" and bool(url), "url": url, "statut": d.get("status", "")}
    def statistiques(self, did): return {}

def _plat(d, pre=""):
    for k, v in (d.items() if isinstance(d, dict) else []):
        if isinstance(v, dict): yield from _plat(v, pre + k + ".")
        else: yield pre + k, v

ADAPTATEURS = {"youtube": YouTube, "instagram": Instagram, "tiktok": TikTok, "x": Typefully}
