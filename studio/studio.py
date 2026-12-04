"""Aktior Media Studio — moteur générique : storyboard JSON -> vidéo verticale 1080×1920 (MP4).

Chaîne 100 % gratuite et locale :
  1. contrôle des sigles du script (sigles.py) — bloquant ;
  2. voix off par plan (Kokoro ff_siwis, local) + transcription de contrôle (faster-whisper) — reprise si écart > 12 % ;
  3. animation image par image en SVG (bibliothèque perso.py, gabarits ci-dessous) ancrée sur les mots prononcés ;
  4. rendu rsvg-convert + mixage (voix, bruitages et nappe générés) + encodage FFmpeg ;
  5. contrôle technique (durée 45-90 s, 1080×1920, volume) et rapport JSON.

Gabarits : scene (personnages + décor + éléments), chiffre (calcul et chiffre clé), frise (étapes), fin (carton).
Usage : python3 studio.py storyboards/opa-ep1.json [--still t] [--sans-voix]
"""
import os, sys, json, math, re, sys, subprocess, difflib, unicodedata, pathlib, hashlib, shutil, wave
import numpy as np
from perso import decor, lea, acheteur, hugo, boutique, PORTE_X, SOL, hugo2, jeton, patronne, devanture, participant, T as TRAIT
from sigles import controler, pour_la_voix

W, H, FPS = 1080, 1920, 30
ENCRE, GRIS, GRIS3, BLEU, BLEU_DOUX = "#0E1116", "#525A67", "#8A929F", "#2447E6", "#EEF1FE"
NN = "\u202f"
ICI = pathlib.Path(__file__).parent
VOIX_DIR = pathlib.Path(__import__("os").environ.get("STUDIO_VOIX_DIR", "/home/claude/studio/voix"))
GAP = 0.45

# ================================================================== outils
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def ease_back(x): x = clamp(x); c = 1.4; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def ease_expo(x): x = clamp(x); return 1 if x >= 1 else 1 - 2 ** (-10 * x)
def pop(t, t0, d=0.45):
    """Apparition douce d'un bloc (cartes, encadrés) : échelle 0,95 → 1 sans rebond, fondu."""
    if t0 is None or t < t0: return 0, 0
    k = (t - t0) / d
    return lerp(.95, 1, ease_expo(k)), clamp(k * 3)
def monte(svg, t, t0, d=0.55, dx=0, dy=34):
    """Entrée par glissement court + fondu (textes, lignes de données). dx/dy : décalage de départ."""
    if t0 is None or t < t0: return ""
    k = ease_expo((t - t0) / d)
    return f'<g opacity="{clamp((t - t0) / (d * .45)):.3f}" transform="translate({dx * (1 - k):.1f} {dy * (1 - k):.1f})">{svg}</g>'
_CLIP = [0]
def masque(x, y, texte, taille, couleur, t, t0, d=0.6, anchor="start", graisse=700, espacement=None):
    """Titre révélé par un cache : la ligne monte depuis sa ligne de base (signature des titres Aktior Studio)."""
    if t0 is None or t < t0: return ""
    k = ease_expo((t - t0) / d); _CLIP[0] += 1; i = _CLIP[0]
    ls = espacement if espacement is not None else -taille * .022
    return (f'<clipPath id="cl{i}"><rect x="0" y="{y - taille * 1.02:.0f}" width="{W}" height="{taille * 1.3:.0f}"/></clipPath>'
            f'<g clip-path="url(#cl{i})"><text x="{x}" y="{y + taille * 1.05 * (1 - k):.1f}" text-anchor="{anchor}" font-family="Atkinson Hyperlegible Next" font-weight="{graisse}" '
            f'font-size="{taille}" fill="{couleur}" letter-spacing="{ls:.1f}">{texte}</text></g>')
def trace(points, k):
    """Polyligne dessinée progressivement (k de 0 à 1), à vitesse constante le long du tracé."""
    if k <= 0 or len(points) < 2: return []
    longs = [math.dist(points[i], points[i + 1]) for i in range(len(points) - 1)]; reste = sum(longs) * clamp(k); out = [points[0]]
    for (a, b), l in zip(zip(points, points[1:]), longs):
        if reste >= l: out.append(b); reste -= l
        else:
            out.append((lerp(a[0], b[0], reste / l), lerp(a[1], b[1], reste / l))); break
    return out
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9']", "", s).replace("'", "")
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")
def scale_at(svg, cx, cy, s, op):
    if op <= 0: return ""
    return f'<g opacity="{op:.3f}" transform="translate({cx} {cy}) scale({s:.4f}) translate({-cx} {-cy})">{svg}</g>'
def colle(texte):
    """Espace fine insécable entre un nombre et son unité (« 30 % », « 20 € ») : un seul mot pour les sous-titres."""
    return re.sub(r"(\d)\s+(%|€)", lambda m: m.group(1) + NN + m.group(2), texte)

# ================================================================== voix
# Noms propres : (graphie affichée, ce que la voix doit lire, forme canonique pour le contrôle par transcription)
from prononciation import LEXIQUE
NOMS_PROPRES = [(nom, dit, motif) for nom, (dit, motif) in sorted(LEXIQUE.items(), key=lambda x: -len(x[0]))]
# ================================================================== casse à l'écran (retouche « encre, papier, un bleu », 04/12/2026)
# Les storyboards écrivent les textes d'écran en capitales ; on les affiche en casse normale.
# Restent en capitales : les sigles (sigles.LEXIQUE), les noms propres (prononciation.LEXIQUE),
# les enseignes et les tampons (ce sont des objets du décor). Le texte lu par la voix n'est jamais touché.
import sigles as _sigles
_NOMS = sorted(list(LEXIQUE) + ["France Télécom", "France", "Léa", "Hugo"], key=len, reverse=True)
_SIGLES = sorted(_sigles.LEXIQUE, key=len, reverse=True)
_HORS = {"texte", "words", "enseigne", "tampon", "sigle", "id", "vue", "fond", "t", "au", "gabarit", "couleur", "couleur_accent", "couleur_tampon",
         "moteur", "locuteur", "post", "genre", "lien", "accroche", "mots_cles", "serie", "collection", "format", "voix", "sources", "publication"}
_L = r"A-Za-zÀ-ÖØ-öø-ÿŒœ"
def casse(s):
    """« ON T'EN PROPOSE 26 » -> « On t'en propose 26 » ; « VOLKSWAGEN, OCTOBRE 2008 » -> « Volkswagen, octobre 2008 »."""
    if not isinstance(s, str) or re.search(r"[a-zà-öø-ÿœ]", s) or not re.search(r"[A-ZÀ-ÖØ-ÞŒ]{2}", s): return s
    out = s.lower()
    for forme in _NOMS + _SIGLES:
        out = re.sub(rf"(?<![{_L}]){re.escape(forme.lower())}(?![{_L}])", forme, out)
    # majuscule initiale si la phrase commence par un mot (« 1 % de la boulangerie » reste tel quel), ou après « 1. » dans une liste
    return re.sub(rf"^((?:\d+\.\s+)?[^{_L}0-9]*)([{_L}])", lambda m: m.group(1) + m.group(2).upper(), out, count=1)
def casse_ecran(o):
    """Met en casse normale, sur place, les textes d'écran d'un storyboard (le Timeline et les gabarits partagent les mêmes plans)."""
    items = o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()
    for k, v in list(items):
        if isinstance(o, dict) and k in _HORS: continue
        if isinstance(v, str): o[k] = casse(v)
        else: casse_ecran(v)
    return o
def texte_pour_voix(t):
    from num2words import num2words
    for nom, dit, _ in NOMS_PROPRES: t = t.replace(nom, dit)
    t = pour_la_voix(t)
    t = re.sub(r"(\d)[\u202f\u00a0 ](\d{3})\b", r"\1\2", t)          # 1 005 -> 1005
    t = re.sub(r"(\d+),(\d+)", lambda m: num2words(int(m.group(1)), lang="fr") + " virgule " + num2words(int(m.group(2)), lang="fr"), t)
    t = re.sub(r"(\d+)\s*%", lambda m: num2words(int(m.group(1)), lang="fr") + " pour cent", t)
    t = re.sub(r"(\d+)\s*€", lambda m: num2words(int(m.group(1)), lang="fr") + " euros", t)
    t = re.sub(r"\b(\d+)\b", lambda m: num2words(int(m.group(1)), lang="fr"), t)
    return t

GRAINES = {("recit", 6): 4}     # (format, épisode) -> graine du tirage de voix ; changer le nombre pour retirer toutes les prises d'une vidéo

def voix_v2(v):
    """Chaîne voix v2 (validée le 30/11/2026) : tout storyboard rendu à partir de cette date passe sur les réglages validés,
    même s'il a été écrit avant. Les vidéos déjà produites ne sont pas re-rendues. STUDIO_CHAINE=1 force l'ancienne chaîne."""
    if v.get("chaine") == 2 or os.environ.get("STUDIO_CHAINE") == "1": return v
    if v.get("moteur") == "pocket" and v.get("locuteur") == "estelle":
        return {"moteur": "kyutai", "locuteur": "unmute-prod-website/developpeuse-3.wav", "temperature": 0.75, "cfg": 2.0, "post": "claire", "genre": "f", "chaine": 2, "tempo": 1.08}
    if v.get("moteur") == "kyutai" and "928_486" in v.get("locuteur", ""):
        return {"moteur": "kyutai", "locuteur": v["locuteur"], "temperature": 0.75, "cfg": v.get("cfg", 1.5), "post": v.get("post", "chaleureuse"), "chaine": 2, "tempo": 1.10, "pauses": 0.8}
    return v

def produire_voix(sb, dossier):
    """Voix par plan avec cache (hash du texte) et transcription de contrôle."""
    from kokoro_onnx import Kokoro
    from faster_whisper import WhisperModel
    import soundfile as sf
    k = asr = None
    rapport = []
    v = sb["voix"] = voix_v2(sb.get("voix", {}))
    v.setdefault("graine", GRAINES.get((sb.get("format"), sb.get("episode")), 3))      # nouveau tirage de voix pour une vidéo donnée
    for p in sb["plans"]:
        if p["gabarit"] == "fin": continue
        tv = texte_pour_voix(p["texte"])
        h = hashlib.sha1((f'{tv}|{v}' + (f'|{p.get("diction")}' if v.get("chaine") == 2 else '')).encode()).hexdigest()[:12]
        wav, meta = dossier / f"{p['id']}-{h}.wav", dossier / f"{p['id']}-{h}.json"
        if wav.exists() and meta.exists():
            p.update(json.loads(meta.read_text())); p["wav"] = str(wav); continue
        asr = asr or WhisperModel("small", device="cpu", compute_type="int8")
        import os
        seuil = float(os.environ.get("STUDIO_ECART_VISE", .12)); meilleur = None
        for essai in range(1 if v.get("chaine") == 2 else int(os.environ.get("STUDIO_ESSAIS", 3))):
            if v.get("chaine") == 2:            # chaîne voix n° 2 : phrase par phrase, plusieurs prises triées, traitement radio (voix2.py)
                import voix2
                a, sr, p["voix_detail"] = voix2.plan(sys.modules[__name__], p, v, journal=lambda m: print(m, flush=True))
            elif v.get("moteur") == "kyutai":     # Kyutai TTS 1.6B (CC BY 4.0) + voix française (ex. fabieng, CC0) : la plus naturelle, plus lente
                a, sr = _kyutai(tv, v.get("locuteur", "unmute-prod-website/fabieng-enhanced-v2.wav"), v.get("temperature", 0.6), v.get("cfg", 2.0))
                a = a * (10 ** (-19.8 / 20) / max(float(np.sqrt((a ** 2).mean())), 1e-6))
                a = np.clip(a, -0.7, 0.7)
            elif v.get("moteur") == "pocket":     # Kyutai Pocket TTS (CC BY 4.0) : prosodie naturelle, processeur seul
                a, sr = _pocket(tv, v.get("locuteur", "estelle"), v.get("temperature", 0.7))
                a = a * (10 ** (-19.8 / 20) / max(float(np.sqrt((a ** 2).mean())), 1e-6))
                a = np.clip(a, -0.7, 0.7)
            elif v.get("moteur") == "piper":      # voix masculine : Piper (modèle local, gratuit)
                brut = wav.with_suffix(".brut.wav")
                subprocess.run([sys.executable, "-m", "piper", "-m", str(VOIX_DIR / f'{v.get("modele", "fr_FR-gilles-low")}.onnx'),
                                "--length-scale", str(round(1 / v.get("vitesse", 0.95), 3)), "-f", str(brut)],
                               input=tv.encode(), check=True, capture_output=True)
                a, sr = sf.read(str(brut), dtype="float32")
                a = a * (10 ** (-19.8 / 20) / max(float(np.sqrt((a ** 2).mean())), 1e-6))   # même niveau que Kokoro (−19,8 dB RMS)
                a = np.clip(a, -0.7, 0.7)
            else:
                k = k or Kokoro(str(VOIX_DIR / "kokoro-v1.0.onnx"), str(VOIX_DIR / "voices-v1.0.bin"))
                a, sr = k.create(tv, voice=v.get("locuteur", "ff_siwis"), speed=v.get("vitesse", 0.9), lang="fr-fr")
            style = None if v.get("chaine") == 2 else (v.get("post") or ("dynamique" if v.get("dynamiser") else None))
            if style: a, sr = _post_voix(a, sr, wav, style, p.get("tempo") or v.get("tempo"))
            a = np.concatenate([a, np.zeros(int(sr * .12))])
            sf.write(str(wav), a, sr)
            x = _pcm16k(wav)
            segs = list(asr.transcribe(x, language="fr", beam_size=1, word_timestamps=True)[0])
            hyp = " ".join(s.text for s in segs)
            ecart = 1 - difflib.SequenceMatcher(None, _mots(p["texte"]), _mots(hyp)).ratio()
            if not nombres_ok(p["texte"], hyp): ecart = max(ecart, 0.5)       # un chiffre faux est toujours bloquant
            if _hesitation(p["texte"], hyp): ecart = max(ecart, 0.5)          # un « euh » ajouté par la voix est bloquant
            if meilleur is None or ecart < meilleur[0]: meilleur = (ecart, a.copy(), sr, x, segs, hyp, essai)
            if ecart <= seuil: break
        ecart, a, sr, x, segs, hyp, _ = meilleur; sf.write(str(wav), a, sr)      # on garde le meilleur essai
        info = {"dur": len(x) / 16000, "tts": tv,
                "words": [{"w": w.word.strip(), "s": round(w.start, 2)} for s in segs for w in s.words],
                "controle": {"transcription": hyp.strip(), "ecart": round(ecart, 3), "essais": essai + 1}}
        if p.get("voix_detail"): info["voix_detail"] = p["voix_detail"]
        meta.write_text(json.dumps(info, ensure_ascii=False)); p.update(info); p["wav"] = str(wav)
        rapport.append((p["id"], info["controle"]))
        if ecart > .12:
            wav.unlink(missing_ok=True); meta.unlink(missing_ok=True)      # une prise refusée ne doit jamais être reprise du cache au rendu suivant
            raise SystemExit(f"Voix du plan {p['id']} non conforme après 3 essais : {hyp}")
    return rapport

_PAUSES = "silenceremove=stop_periods=-1:stop_duration=0.6:stop_silence=0.45:stop_threshold=-42dB"   # ne raccourcit que les blancs > 0,6 s
POST_VOIX = {
    # ancien réglage (29/11) : pauses toutes ramenées à ~0,2 s (écart 0,04 s, très mécanique) et aigus durs : abandonné
    "dynamique":   "silenceremove=stop_periods=-1:stop_duration=0.28:stop_threshold=-42dB,atempo=1.08,highpass=f=70,"
                   "equalizer=f=180:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3.5,acompressor=threshold=-22dB:ratio=3:attack=4:release=80:makeup=2",
    "naturelle":   _PAUSES + ",atempo=1.03,highpass=f=70,equalizer=f=2500:t=q:w=1.5:g=1,"
                   "acompressor=threshold=-24dB:ratio=2:attack=15:release=150:makeup=1.5",
    "chaleureuse": _PAUSES + ",atempo=1.02,highpass=f=60,equalizer=f=250:t=q:w=1.2:g=2,equalizer=f=4500:t=q:w=1.5:g=-2,"
                   "deesser=i=0.4,acompressor=threshold=-24dB:ratio=2.5:attack=20:release=180:makeup=1.5",
    "narrative":   _PAUSES + ",highpass=f=65,equalizer=f=250:t=q:w=1.2:g=1.5,equalizer=f=4000:t=q:w=1.5:g=-2.5,"
                   "deesser=i=0.3,acompressor=threshold=-24dB:ratio=2:attack=15:release=160:makeup=1.5",
}
def _post_voix(a, sr, wav, style="naturelle", tempo=None):
    """Traitement après synthèse (avant le contrôle ASR) : pauses, débit, timbre, compression douce."""
    import soundfile as sf
    filtre = POST_VOIX[style]
    if tempo: filtre = re.sub(r"atempo=[\d.]+", f"atempo={tempo}", filtre) if "atempo" in filtre else filtre + f",atempo={tempo}"
    brut, sortie = wav.with_suffix(".brut.wav"), wav.with_suffix(".post.wav")
    sf.write(str(brut), a, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(brut), "-af", filtre, str(sortie)], check=True)
    b, sr = sf.read(str(sortie), dtype="float32")
    brut.unlink(missing_ok=True); sortie.unlink(missing_ok=True)
    b = b * (10 ** (-19.8 / 20) / max(float(np.sqrt((b ** 2).mean())), 1e-6))
    return np.clip(b, -0.7, 0.7), sr

_KYUTAI = {}
def _kyutai(texte, voix, temperature=0.6, cfg=2.0):
    import torch
    from moshi.models.loaders import CheckpointInfo
    from moshi.models.tts import DEFAULT_DSM_TTS_REPO, TTSModel
    if "m" not in _KYUTAI:
        torch.set_num_threads(max(1, (__import__("os").cpu_count() or 2)))
        _KYUTAI["m"] = TTSModel.from_checkpoint_info(CheckpointInfo.from_hf_repo(DEFAULT_DSM_TTS_REPO), n_q=32, temp=0.6,
                                                     device=torch.device("cpu"), dtype=torch.bfloat16)
    m = _KYUTAI["m"]; m.temp = temperature
    ca = m.make_condition_attributes([m.get_voice_path(voix)], cfg_coef=cfg)
    pcms = []
    def surtrame(trame):
        if (trame != -1).all():
            pcms.append(np.clip(m.mimi.decode(trame[:, 1:, :]).cpu().float().numpy()[0, 0], -1, 1))
    with m.mimi.streaming(1):
        m.generate([m.prepare_script([texte], padding_between=1)], [ca], on_frame=surtrame)
    return np.concatenate(pcms, -1).astype("float32"), m.mimi.sample_rate

_POCKET = {}
def _pocket(texte, voix, temperature=0.7):
    from pocket_tts import TTSModel
    import torch
    cle = ("modele", temperature)
    if cle not in _POCKET: _POCKET[cle] = TTSModel.load_model(language="french", temp=temperature)
    m = _POCKET[cle]
    if voix not in _POCKET: _POCKET[voix] = m.get_state_for_audio_prompt(voix)
    morceaux = [c.detach().cpu().numpy().reshape(-1) if hasattr(c, "detach") else np.asarray(c).reshape(-1)
                for c in m.generate_audio_stream(model_state=_POCKET[voix], text_to_generate=texte)]
    return np.concatenate(morceaux).astype("float32"), m.config.mimi.sample_rate

def _pcm16k(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)
def _nombres(s):
    s = re.sub(r"(\d)[\u202f\u00a0 .](?=\d{3}\b)", r"\1", s)      # « 1 100 », « 1.100 » (la transcription écrit parfois le point des milliers)
    return sorted(int(x) for x in re.findall(r"(?<![\d,])\d{3,}(?![\d,])", s))

def _hesitation(ref, hyp):
    """Vrai si la transcription contient une hésitation (« euh », « hum »…) absente du texte."""
    h = {"euh", "heu", "hum", "hmm", "ben", "bah"}
    r = set(_mots(ref))
    return any(m in h and m not in r for m in _mots(hyp))

def nombres_ok(ref, hyp):
    """Les grands nombres écrits en chiffres dans le texte doivent être entendus à l'identique (180 000 ≠ 280 000)."""
    r = _nombres(ref); h = _nombres(hyp)
    if not r or r == h: return True
    # la transcription écrit parfois un nombre en lettres (« cent actions » pour « 100 actions », cas du 01/12/2026) : on l'accepte
    # s'il est entendu en toutes lettres, isolé (ni précédé ni suivi d'un autre mot de nombre), et si aucun autre nombre en chiffres ne s'ajoute.
    if any(x not in r for x in h): return False
    mh = _mots(re.sub(r"\d+", " ", hyp)); reste = list(r)
    for x in h: reste.remove(x)
    for n in reste:
        t = _mots(str(n)); ok = False
        for i in range(len(mh) - len(t) + 1):
            if mh[i:i + len(t)] == t and (i == 0 or mh[i - 1] not in _MOTS_NOMBRE) and (i + len(t) == len(mh) or mh[i + len(t)] not in _MOTS_NOMBRE): ok = True; break
        if not ok: return False
    return True
_MOTS_NOMBRE = {"un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze", "douze", "treize", "quatorze", "quinze", "seize", "vingt", "trente", "quarante",
                "cinquante", "soixante", "cent", "mille", "million", "milliard"}

def _mots(s):
    from num2words import num2words
    for i, (nom, _, motif) in enumerate(NOMS_PROPRES):
        s = s.replace(nom, f" np{i} ")
        s = re.sub(motif, f" np{i} ", s, flags=re.I)
    s = s.replace("€", " euros ").replace("%", " pour cent ")
    s = re.sub(r"(\d)[\u202f\u00a0 .](\d{3})\b", r"\1\2", s)
    s = re.sub(r"(\d+),(\d+)", lambda m: m.group(1) + " virgule " + m.group(2), s)
    s = re.sub(r"\b(\d+)\b", lambda m: num2words(int(m.group(1)), lang="fr"), s)
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    # homophones du français : l'élision est recollée (« l'une » = « lune ») et le pluriel muet retiré (« elles » = « elle »),
    # sinon une transcription correcte à l'oreille bloque le rendu (cas du 01/12/2026). Les nombres restent contrôlés à part (nombres_ok).
    mots = re.sub(r"[^a-z0-9 ]", " ", s.replace("'", "").replace("’", "").replace("-", " ")).split()
    return [re.sub(r"(s|x)$", "", m) if len(m) > 3 else m for m in mots]

# ================================================================== timeline
class Timeline:
    def __init__(self, sb):
        self.sb = casse_ecran(sb); t = 0.3
        for p in sb["plans"]:
            p["t0"] = t
            p["duree_plan"] = p["dur"] + sb.get("respiration", GAP) if p["gabarit"] != "fin" else p.get("duree", 3.0)
            t += p["duree_plan"]
            if p["gabarit"] != "fin": p["mots"] = self._aligner(p)
        self.duree = t
        self.chunks = self._chunks()

    def _aligner(self, p):
        aff = colle(p["texte"]).split(" ")
        asr = []
        for w in p["words"]:
            if w["w"].startswith("'") and asr: asr[-1]["w"] += w["w"]
            else: asr.append(dict(w))
        a_n = [norm(w) for w in aff]; b_n = [norm(w["w"]) for w in asr]
        debut = [None] * len(aff)
        for blk in difflib.SequenceMatcher(None, a_n, b_n).get_matching_blocks():
            for k in range(blk.size): debut[blk.a + k] = asr[blk.b + k]["s"]
        debut[0] = debut[0] if debut[0] is not None else 0.0
        for i in range(len(aff)):
            if debut[i] is None:
                j = next((k for k in range(i, len(aff)) if debut[k] is not None), None)
                fin = debut[j] if j is not None else p["dur"]; n = (j if j is not None else len(aff)) - i + 1
                debut[i] = debut[i - 1] + (fin - debut[i - 1]) / n
        return [(w, p["t0"] + s) for w, s in zip(aff, debut)]

    def quand(self, p, ancre, delai=0.0):
        """Instant absolu d'une ancre : 'debut', 'fin' ou début du 1er mot qui commence par l'ancre."""
        if ancre in (None, "debut"): return p["t0"] + delai
        if ancre == "fin": return p["t0"] + p["duree_plan"] + delai
        n = 1
        if "~" in ancre: ancre, n = ancre.rsplit("~", 1); n = int(n)      # « mot~2 » : deuxième occurrence
        for w, s in p.get("mots", []):
            if norm(w).startswith(norm(ancre)):
                n -= 1
                if n == 0: return s + delai
        raise KeyError(f"Ancre « {ancre} » introuvable dans le plan {p['id']}")

    def _chunks(self):
        out = []; lim = 15 if self.sb.get("format") == "recit" else 23
        for p in self.sb["plans"]:
            cur = []
            mots = p.get("mots", [])
            for j, (w, s) in enumerate(mots):
                lg = lambda extra: len(" ".join(x for x, _ in cur + extra))
                suiv = mots[j + 1] if j + 1 < len(mots) else None
                unite = suiv is not None and norm(suiv[0]) in ("euros", "euro")
                ponct = re.fullmatch(r"[:;!?»«,.…]+", w.strip()) is not None
                suite_nombre = bool(cur) and re.fullmatch(r"\d{3}[.,;:!?…]*", w.strip()) is not None and re.search(r"\d$", cur[-1][0]) is not None   # « 95 000 » ne se coupe jamais
                if cur and not ponct and not suite_nombre and norm(w) not in ("euros", "euro") and (lg([(w, s)]) > lim or (unite and lg([(w, s), suiv]) > lim + 1)):
                    out.append(cur); cur = []
                cur.append((w, s))
                if w[-1] in ".?!:": out.append(cur); cur = []
            if cur: out.append(cur)
        return out

    def plan_a(self, t):
        cur = self.sb["plans"][0]
        for p in self.sb["plans"]:
            if t >= p["t0"]: cur = p
        return cur

# ================================================================== habillage commun
_LOGO_F = ICI / "assets" / "logo-aktior.svg"
_logo = re.sub(r"<metadata>.*?</metadata>", "", (_LOGO_F if _LOGO_F.exists() else pathlib.Path("/home/claude/10keuros-site/public/logo-aktior.svg")).read_text(), flags=re.S)
LOGO = re.search(r"<svg[^>]*>(.*)</svg>", _logo, re.S).group(1)
def logo(x, y, h): s = h / 780; return f'<g transform="translate({x} {y + 740 * s}) scale({s})">{LOGO}</g>'
_f = [f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>']                     # papier blanc, sans quadrillage (retouche 04/12/2026)
FOND = "".join(_f)
DEFS = (f'<defs><linearGradient id="gv" gradientUnits="userSpaceOnUse" x1="0" y1="560" x2="0" y2="1300">'
        f'<stop offset="0" stop-color="#000"/><stop offset=".06" stop-color="#fff"/><stop offset=".95" stop-color="#fff"/>'
        f'<stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="mk"><rect x="0" y="560" width="{W}" height="740" fill="url(#gv)"/></mask></defs>')
def etiquette(txt, y=366, x=64, taille=30, anchor="start"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="{taille}" fill="{ENCRE}">'
            f'<tspan fill="{BLEU}">{esc(txt)}</tspan></text>')

def sous_titre(tl, t, fin_t):
    if t >= fin_t - 0.05: return ""
    actif = None
    for c in tl.chunks:
        if c[0][1] - 0.05 <= t: actif = c
    if not actif or t > actif[-1][1] + 1.6: return ""
    spans = []
    for w, s0 in actif:
        dit = t >= s0 - 0.03
        spans.append(f'<tspan fill="#FFFFFF" fill-opacity="{1 if dit else .42}">{esc(w)}</tspan>')
    return (f'<rect x="130" y="1340" width="820" height="112" rx="16" fill="{ENCRE}" fill-opacity=".85"/>'
            f'<circle cx="172" cy="1396" r="9" fill="{BLEU}"/>'
            f'<text x="206" y="1415" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="54">{" ".join(spans)}</text>')

# ================================================================== gabarit SCÈNE
VISAGE_LEA = SOL - 374 * 1.15
CADRAGES = {"large": (540, 1270, 1.12, 560, SOL), "large_plus": (540, 1270, 1.16, 560, SOL),
            "gros_plan_lea": (540, 930, 1.85, PORTE_X, VISAGE_LEA + 30), "decision": (540, 900, 1.6, PORTE_X, VISAGE_LEA + 60)}

def _camera(tl, p, t):
    etat = CADRAGES[p["camera"][0]["cadrage"]]
    for c in p["camera"]:
        a = tl.quand(p, c["au"], c.get("delai", 0))
        vers = CADRAGES[c.get("vers", c["cadrage"])] if "vers" in c else CADRAGES[c["cadrage"]]
        de = etat if "vers" not in c else CADRAGES[c["cadrage"]]
        d = p["duree_plan"] if c.get("duree") == "plan" else c.get("duree", 0.6)
        if t < a: break
        k = ease_io((t - a) / d) if d > 0 else 1
        etat = tuple(lerp(x, y, k) for x, y in zip(de, vers))
    ax, ay, s, fx, fy = etat
    return f'translate({ax:.1f} {ay:.1f}) scale({s:.4f}) translate({-fx:.1f} {-fy:.1f})'

def _cartes(el, y=420):
    v = esc(el.get("valeur", ""))
    if el["type"] == "carte_cours":
        return (f'<rect x="64" y="{y}" width="300" height="104" rx="16" fill="#FFFFFF" stroke="{ENCRE}" stroke-opacity=".2" stroke-width="2"/>'
                f'<text x="92" y="{y + 40}" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="30" fill="{GRIS}">Cours</text>'
                f'<text x="92" y="{y + 90}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="48" fill="{ENCRE}">{v}</text>'), (214, y + 52)
    if el["type"] == "carte_offre":
        return (f'<path d="M382 {y + 52} h70" stroke="{ENCRE}" stroke-width="4" stroke-linecap="round"/>'
                f'<path d="M440 {y + 38} l16 14 -16 14" fill="none" stroke="{ENCRE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<rect x="476" y="{y + 2}" width="296" height="100" rx="16" fill="#FFFFFF" stroke="{BLEU}" stroke-width="4"/>'
                f'<text x="502" y="{y + 40}" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="30" fill="{BLEU}">Offre</text>'
                f'<text x="502" y="{y + 90}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="48" fill="{BLEU}">{v}</text>'), (624, y + 52)
    return (f'<rect x="794" y="{y + 24}" width="146" height="56" rx="8" fill="{BLEU_DOUX}"/>'
            f'<text x="867" y="{y + 63}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="32" fill="{BLEU}">{colle(v)}</text>'), (867, y + 52)

def scene(tl, p, t):
    tl_ = lambda a, d=0: tl.quand(p, a, d)
    # Léa : dernière expression déclenchée
    expr = "neutre"
    for e in p.get("lea", []):
        if t >= tl_(e["au"], e.get("delai", 0)): expr = e["expr"]
    tilt = math.sin((t - p["t0"]) * 2.4) * 6 if expr == "hesite" else 0
    monde = decor()
    mode = p.get("acheteur", "absent")
    if mode != "absent":
        x, marche, bras = 330, 0, 35
        if mode == "entre":
            k = clamp((t - p["t0"]) / 1.0); x = lerp(-300, 330, ease_out(k))
            marche = (t - p["t0"]) * 1.6 if k < 1 else 0
            bras = 45 if k < .85 else 0
            toc = next((e for e in p.get("elements", []) if e["type"] == "toc"), None)
            if toc:
                kn = t - tl_(toc["au"])
                if 0 <= kn < .9 and k >= .85: bras = -12 * abs(math.sin(kn * math.pi / .22))
                elif kn >= .9: bras = lerp(0, 80, ease_io((kn - .9) / .6))
        elif mode == "present": bras = 80
        elif mode == "sort": x = lerp(330, 40, ease_io((t - p["t0"]) / .9)); bras = 80
        monde += acheteur(x, t, bras, marche)
    monde += lea(PORTE_X, expr, t, tilt)

    hud = ""
    for el in p.get("elements", []):
        typ = el["type"]
        t0 = tl_(el.get("au"), el.get("delai", 0)) if el.get("au") else p["t0"]
        sc, op = (1, 1) if el.get("pop", True) is False else pop(t, t0)
        if "sortie" in el: op *= clamp((p["t0"] + el["sortie"] - t) / .3)
        if "jusqu_a" in el and typ != "accroche":
            op *= clamp((tl_(el["jusqu_a"], el.get("jusqu_delai", 0)) - t) / .25)
        if op <= 0: continue
        if typ == "toc":
            k = clamp((t - t0) / .12) * clamp((t0 + 1.5 - t) / .3)
            if 0 < k:
                monde += (f'<g opacity="{k:.2f}"><g stroke="{ENCRE}" stroke-width="3.5" stroke-linecap="round"><path d="M494 688 l16 -10 M498 710 h20 M494 732 l16 10"/></g>'
                          f'<text x="404" y="640" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="28" fill="{ENCRE}" transform="rotate(-8 404 640)">TOC</text>'
                          f'<text x="462" y="610" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="28" fill="{ENCRE}" transform="rotate(6 462 610)">TOC</text></g>')
        elif typ == "accroche":
            fin = tl_(el["jusqu_a"]) - .1
            k = clamp((t - p["t0"] + .3) / .35) * clamp((fin - t) / .25)
            l1, l2 = el["lignes"]
            hud += (f'<g opacity="{k:.2f}"><text x="64" y="468" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="64" fill="{ENCRE}" letter-spacing="-1.3">{esc(l1)}</text>'
                    f'<text x="64" y="540" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="64" fill="{BLEU}" letter-spacing="-1.3">{esc(l2)}</text></g>')
        elif typ in ("carte_cours", "carte_offre", "prime"):
            svg, (cx, cy) = _cartes(el); hud += scale_at(svg, cx, cy, sc, op)
        elif typ == "bulle":
            l = el["lignes"]
            hud += scale_at(f'<path d="M356 566 h380 a16 16 0 0 1 16 16 v76 a16 16 0 0 1 -16 16 h-330 l-40 32 l6 -32 h-16 a16 16 0 0 1 -16 -16 v-76 a16 16 0 0 1 16 -16 z" '
                            f'fill="#FFFFFF" stroke="{ENCRE}" stroke-width="4" stroke-linejoin="round"/>'
                            f'<text x="380" y="610" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="38" fill="{ENCRE}">{esc(l[0])}</text>'
                            f'<text x="380" y="656" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="38" fill="{ENCRE}">{esc(l[1])}</text>', 400, 700, sc, op)
        elif typ == "sigle":
            k = clamp((t - t0) / .6)
            hud += (f'<g opacity="{clamp(k * 3):.2f}" transform="translate(0 {lerp(-60, 0, ease_out(k)):.1f})">'
                    f'<text x="540" y="520" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="120" fill="{ENCRE}">'
                    f'<tspan fill="{BLEU}">{esc(el["sigle"])}</tspan></text></g>')
            mots = el["definition"].split(" ")
            ini = " ".join(f'<tspan fill="{BLEU}">{esc(m[0])}</tspan>{esc(m[1:])}' if m[0].isupper() else esc(m) for m in mots)
            sc2, op2 = pop(t, tl_("offre") if "offre" in p["texte"] else t0 + .8)
            hud += scale_at(f'<text x="540" y="596" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="44" fill="{ENCRE}">{ini}</text>', 540, 580, sc2, op2)
        elif typ == "choix":
            for x, lab, au in ((130, el["a"], el["au_a"]), (570, el["b"], el["au_b"])):
                s2, o2 = pop(t, tl_(au))
                hud += scale_at(f'<rect x="{x}" y="1170" width="380" height="110" rx="16" fill="#FFFFFF" stroke="{ENCRE}" stroke-width="4"/>'
                                f'<text x="{x + 190}" y="1243" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="50" fill="{ENCRE}" letter-spacing="1">{esc(lab)}</text>',
                                x + 190, 1225, s2, o2)
        elif typ == "question":
            hud += scale_at(f'<text x="820" y="790" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="140" fill="{BLEU}">?</text>', 860, 740, sc, op)
        elif typ == "titre":
            l = el["lignes"]; acc = el.get("accent", 1)
            hud += scale_at("".join(f'<text x="64" y="{468 + 72 * i}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="60" fill="{BLEU if i == acc else ENCRE}" letter-spacing="-1.2">{esc(x)}</text>'
                                    for i, x in enumerate(l)), 300, 500, sc, op)
    return f'<g mask="url(#mk)"><g transform="{_camera(tl, p, t)}">{monde}</g></g>' + hud

# ================================================================== gabarit CHIFFRE (la donnée est le décor)
def _compte(valeur, k):
    """Chiffre qui défile (design system §9) : interpole la partie numérique."""
    m = re.search(r"(\d+(?:,\d+)?)", valeur)
    if not m or k >= 1: return valeur
    n = float(m.group(1).replace(",", ".")) * ease_out(k)
    txt = f"{n:.0f}" if "," not in m.group(1) else f"{n:.1f}".replace(".", ",")
    return valeur[:m.start()] + txt + valeur[m.end():]

def chiffre(tl, p, t):
    tl_ = lambda a, d=0: tl.quand(p, a, d)
    out = monte(etiquette(p["etiquette"], y=490, taille=30), t, p["t0"], dy=0, dx=-24)
    out += masque(64, 580, esc(p["titre"]), 68, ENCRE, t, p["t0"] + .08)
    y_res = 1130
    if p.get("lignes"):
        n = len(p["lignes"]) + (1 if p.get("total") else 0); hc = 56 + 84 * n
        k = ease_expo((t - p["t0"] - .15) / .5)
        out += (f'<g opacity="{clamp((t - p["t0"] - .15) / .25):.2f}"><rect x="64" y="{640 + 20 * (1 - k):.1f}" width="952" height="{hc}" rx="16" fill="#FFFFFF" stroke="{ENCRE}" stroke-opacity=".2" stroke-width="2"/></g>')
        for i, l in enumerate(p["lignes"]):
            y = 724 + 84 * i; t0 = tl_(l["au"], l.get("delai", 0))
            acc = l.get("accent")
            out += monte(f'<text x="108" y="{y}" font-family="Atkinson Hyperlegible Next" font-weight="{600 if acc else 400}" font-size="44" fill="{ENCRE if acc else GRIS}">{esc(l["libelle"])}</text>', t, t0, dx=-30, dy=0)
            out += monte(f'<text x="972" y="{y}" text-anchor="end" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="{52 if acc else 46}" fill="{BLEU if acc else ENCRE}">{colle(esc(l["valeur"]))}</text>', t, t0 + .12, dx=30, dy=0)
            if i:
                kf = ease_expo((t - t0) / .5)
                if t >= t0: out += f'<line x1="108" y1="{y - 54}" x2="{108 + 864 * kf:.0f}" y2="{y - 54}" stroke="{ENCRE}" stroke-opacity=".12" stroke-width="2"/>'
        if p.get("total"):
            tt = p["total"]; y = 724 + 84 * len(p["lignes"]); t0 = tl_(tt["au"])
            out += monte(f'<line x1="108" y1="{y - 54}" x2="972" y2="{y - 54}" stroke="{ENCRE}" stroke-width="2.5"/>'
                         f'<text x="108" y="{y + 6}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="50" fill="{ENCRE}">{esc(tt["libelle"])}</text>'
                         f'<text x="972" y="{y + 6}" text-anchor="end" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="52" fill="{ENCRE}">{colle(esc(tt["valeur"]))}</text>', t, t0, dy=20)
        y_res = min(640 + hc + 290, 1180)
    else:
        y_res = 920
    r = p.get("resultat") or {"valeur": "", "au": "debut"}; t0 = tl_(r["au"])
    if p.get("resultat") and t >= t0 - .05:
        k = clamp((t - t0) / .8); ke = ease_expo(k)
        val = colle(r.get("prefixe", "") + _compte(r["valeur"], k))
        taille = min(230 if p.get("lignes") else 250, int(1500 / max(1, len(r.get("prefixe", "") + r["valeur"]))))
        out += (f'<g opacity="{clamp(k * 5):.2f}" transform="translate(540 {y_res - 80}) scale({lerp(.9, 1, ke):.4f}) translate(-540 {-(y_res - 80)})">'
                f'<text x="540" y="{y_res}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="{taille}" fill="{BLEU}" letter-spacing="-7">{esc(val)}</text></g>')
        ku = ease_expo((t - t0 - .45) / .6)
        if ku > 0: out += f'<line x1="{540 - 150 * ku:.0f}" y1="{y_res + 34}" x2="{540 + 150 * ku:.0f}" y2="{y_res + 34}" stroke="{ENCRE}" stroke-width="5" stroke-linecap="round"/>'
        for i, lg in enumerate(r.get("legende", [])):
            out += monte(f'<text x="540" y="{y_res + 104 + 50 * i}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="500" font-size="40" fill="{GRIS}">{esc(lg)}</text>', t, t0 + .6 + .15 * i, dy=18)
    if p.get("note"):
        nt = p["note"] if isinstance(p["note"], dict) else {"texte": str(p["note"]), "au": "debut"}; sc, op = pop(t, tl_(nt.get("au", "debut")))
        out += scale_at(f'<rect x="190" y="1150" width="700" height="96" rx="16" fill="{BLEU_DOUX}"/>'
                        f'<text x="540" y="1212" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="42" fill="{BLEU}">{esc(nt["texte"])}</text>', 540, 1198, sc, op)
    return out

# ================================================================== gabarit FRISE
def frise(tl, p, t):
    tl_ = lambda a, d=0: tl.quand(p, a, d)
    et = p["etapes"]; n = len(et); y0 = 650; pas = min(150, 560 // max(1, n - 1))
    out = etiquette(p["etiquette"], y=470, taille=28)
    out += f'<text x="64" y="556" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="64" fill="{ENCRE}" letter-spacing="-1.3">{esc(p["titre"])}</text>'
    temps = [tl_(e["au"]) for e in et]
    actif = max([i for i, s in enumerate(temps) if t >= s], default=-1)
    if actif >= 1:  # trait de progression
        k = clamp((t - temps[actif]) / .4)
        y_fin = y0 + pas * (actif - 1) + pas * ease_out(k)
        out += f'<line x1="124" y1="{y0}" x2="124" y2="{y_fin:.0f}" stroke="{ENCRE}" stroke-width="4"/>'
    out += f'<line x1="124" y1="{y0}" x2="124" y2="{y0 + pas * (n - 1)}" stroke="{ENCRE}" stroke-opacity=".15" stroke-width="4"/>'
    for i, e in enumerate(et):
        sc, op = pop(t, temps[i]); y = y0 + i * pas; a = i == actif
        out += scale_at(f'<circle cx="124" cy="{y}" r="36" fill="{BLEU if a else "#FFFFFF"}" stroke="{BLEU if a else ENCRE}" stroke-width="4"/>'
                        f'<text x="124" y="{y + 14}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="38" fill="{"#FFFFFF" if a else ENCRE}">{i + 1}</text>'
                        f'<text x="196" y="{y + 2}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="46" fill="{BLEU if a else ENCRE}">{esc(e["titre"])}</text>'
                        f'<text x="196" y="{y + 50}" font-family="Atkinson Hyperlegible Next" font-weight="400" font-size="32" fill="{GRIS}">{esc(e["desc"])}</text>', 300, y, sc, op)
    return out

# ================================================================== gabarit FIN
def _deux_lignes(txt, maxi=30):
    """Coupe un titre trop long en deux lignes équilibrées (aucun texte ne doit sortir du cadre)."""
    if len(txt) <= maxi: return [txt]
    mots = txt.split(" "); best = None
    for i in range(1, len(mots)):
        a, b = " ".join(mots[:i]), " ".join(mots[i:])
        if b in ("?", "!", ":"): continue
        sc = max(len(a), len(b))
        if best is None or sc < best[0]: best = (sc, [a, b])
    return best[1] if best else [txt]

def fin(tl, p, t):
    t0 = p["t0"]; u = t - t0; sc, op = pop(t, t0 + .75)
    serie = tl.sb.get("etiquette_serie") or f'{tl.sb["serie"]} · ÉP. {tl.sb["episode"]}'
    k = ease_expo(u / .7)
    return (f'<g opacity="{clamp(u / .3):.2f}" transform="translate(540 655) scale({lerp(.9, 1, k):.4f}) translate(-540 -655)">{logo(320, 600, 110)}</g>'
            + monte(etiquette(serie, y=820, x=540, anchor="middle"), t, t0 + .2, dy=14)
            + "".join(masque(540, 960 + 70 * i - (35 if len(_deux_lignes(p["titre"])) > 1 else 0), esc(l), 58, ENCRE, t, t0 + .35 + .12 * i, anchor="middle") for i, l in enumerate(_deux_lignes(p["titre"])))
            + monte(f'<text x="540" y="{1032 + (35 if len(_deux_lignes(p["titre"])) > 1 else 0)}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="400" font-size="40" fill="{GRIS}">{esc(p["sous_titre"])}</text>', t, t0 + .55, dy=14)
            + scale_at(f'<rect x="290" y="1120" width="500" height="110" rx="16" fill="{BLEU}"/>'
                       f'<text x="540" y="1192" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="48" fill="#FFFFFF">{esc(p["cta"])}</text>', 540, 1175, sc, op))


# ================================================================== gabarit TITRE (une phrase forte, sans personnage)
def _illu_assemblee(tl, p, il, t):
    """Les actionnaires réunis : 3 rangs de pictogrammes, cartons de vote levés ; le protagoniste est en bleu."""
    t0 = tl.quand(p, il["au"], il.get("delai", 0)); t1 = tl.quand(p, il["vote_au"], il.get("vote_delai", 0)) if il.get("vote_au") else None
    out = ""; xs = (190, 365, 540, 715, 890); ys = (900, 1040, 1180); moi = il.get("moi", 7)
    for i in range(15):
        x, y = xs[i % 5], ys[i // 5]; ti = t0 + .05 * ((i % 5) + 2 * (i // 5))
        if t < ti: continue
        carte = 0.0
        if t1 is not None:
            tc = t1 + (.0 if i == moi else .12 + .035 * abs(i - moi)); carte = ease_expo((t - tc) / .45) if t >= tc else 0
        out += monte(participant(x, y, carte=carte, accent=i == moi), t, ti, d=.5, dy=22)
    return out

def _illu_baisse(tl, p, il, t):
    """La valeur d'une part : repère pointillé au prix de départ, tracé qui décroche (rouge = baisse)."""
    ROUGE = "#CC3B2C"
    t0 = tl.quand(p, il["au"], il.get("delai", 0)); t1 = tl.quand(p, il["chute_au"], il.get("chute_delai", 0))
    if t < t0: return ""
    h = il.get("sens") == "hausse"
    if h: ROUGE = "#12875A"
    X0, X1, Y = 100, 980, (1060 if h else 880) + il.get("dy", 0)
    sg = -1 if h else 1
    plat = [(X0, Y), (230, Y - 14), (350, Y + 6), (470, Y - 10), (560, Y)]
    chute = [(560, Y), (660, Y + 60 * sg), (740, Y + 44 * sg), (850, Y + 140 * sg), (X1 - 20, Y + 190 * sg)]
    k0 = ease_io((t - t0) / .9)
    out = f'<g opacity="{clamp((t - t0) / .3):.2f}"><path d="M{X0} {Y} H{X1}" stroke="{ENCRE}" stroke-opacity=".3" stroke-width="2.5" stroke-dasharray="4 12" stroke-linecap="round"/></g>'
    out += monte(f'<g transform="translate({X0 + 30} {Y - 96})">{jeton(60)}</g>'
                 f'<text x="{X0 + 80}" y="{Y - 78}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="44" fill="{ENCRE}">{colle(esc(il.get("depart", "")))}</text>', t, t0 + .1, dy=16)
    def chemin(pts, coul):
        return f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}" fill="none" stroke="{coul}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>' if len(pts) > 1 else ""
    out += chemin(trace(plat, k0), ENCRE)
    if t >= t1:
        k1 = ease_io((t - t1) / 1.1); pts = trace(chute, k1); out += chemin(pts, ROUGE)
        if pts:
            x, y = pts[-1]; out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="{ROUGE}" stroke="#FFFFFF" stroke-width="4"/>'
        if il.get("arrivee"):
            out += monte(f'<text x="{X1 - 20}" y="{Y + 60 if h else Y - 40}" text-anchor="end" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="30" fill="{ROUGE}">{esc(il["arrivee"])}</text>', t, t1 + .9, dy=12)
    return out

def _illu_echange(tl, p, il, t):
    """Deux parties face à face : la part (carré bleu) passe de gauche à droite, le prix dans l'autre sens."""
    t0 = tl.quand(p, il["au"], il.get("delai", 0)); t1 = tl.quand(p, il["echange_au"], il.get("echange_delai", 0)) if il.get("echange_au") else None
    Y = 900 + il.get("dy", 0); xg, xd = 230, 850; out = ""
    for i, (x, lab, acc) in enumerate(((xg, il.get("gauche", "VENDEUR"), False), (xd, il.get("droite", "ACHETEUR"), True))):
        out += monte(participant(x, Y, accent=acc) + f'<text x="{x}" y="{Y + 116}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="30" fill="{BLEU if acc else ENCRE}">{esc(lab)}</text>', t, t0 + .15 * i, dy=20)
    if t >= t0 + .3:
        out += f'<g opacity="{clamp((t - t0 - .3) / .3):.2f}"><path d="M{xg + 90} {Y + 6} H{xd - 90}" stroke="{ENCRE}" stroke-opacity=".3" stroke-width="2.5" stroke-dasharray="4 12" stroke-linecap="round"/></g>'
    k = ease_io((t - t1) / .9) if t1 is not None and t >= t1 else 0
    xj = lerp(xg + 120, xd - 120, k)
    out += monte(f'<g transform="translate({xj:.1f} {Y - 40})">{jeton(72)}</g>', t, t0 + .35, dy=14)
    if il.get("prix") and t1 is not None and t >= t1:
        xp = lerp(xd - 150, xg + 150, k)
        out += (f'<g opacity="{clamp((t - t1) / .25):.2f}"><rect x="{xp - 92:.1f}" y="{Y + 30}" width="184" height="60" rx="30" fill="#FFFFFF" stroke="{ENCRE}" stroke-width="4"/>'
                f'<text x="{xp:.1f}" y="{Y + 72}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="36" fill="{ENCRE}">{colle(esc(il["prix"]))}</text></g>')
    return out

def _illu_ordres(tl, p, il, t):
    """Acheteurs à gauche, vendeurs à droite ; la flèche du prix monte (vert) ou baisse (rouge) selon le déséquilibre."""
    t0 = tl.quand(p, il["au"], il.get("delai", 0)); t1 = tl.quand(p, il["prix_au"], il.get("prix_delai", 0))
    Y = 910 + il.get("dy", 0); out = ""
    for g, (cx, lab, n) in enumerate(((270, "ACHETEURS", il.get("acheteurs", 6)), (810, "VENDEURS", il.get("vendeurs", 2)))):
        out += monte(f'<text x="{cx}" y="{Y - 90}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="30" fill="{ENCRE}"><tspan fill="{BLEU}">{lab}</tspan></text>', t, t0 + .1 * g, dy=12)
        for i in range(n):
            cols = min(n, 3); x = cx + ((i % 3) - (cols - 1) / 2) * 110; y = Y + (i // 3) * 130
            out += monte(participant(x, y, accent=(g == 0)), t, t0 + .2 + .1 * g + .06 * i, d=.5, dy=20)
    if t >= t1:
        hausse = il.get("sens", "hausse") == "hausse"; coul = "#12875A" if hausse else "#CC3B2C"; k = ease_expo((t - t1) / .7)
        L = 150 * k; yb, yh = (Y + 130, Y + 130 - L) if hausse else (Y - 20, Y - 20 + L); d = -1 if hausse else 1
        out += (f'<g opacity="{clamp((t - t1) / .2):.2f}"><path d="M540 {yb} V{yh:.1f}" stroke="{coul}" stroke-width="12" stroke-linecap="round"/>'
                f'<path d="M{540 - 30} {yh - 30 * d:.1f} L540 {yh:.1f} L{540 + 30} {yh - 30 * d:.1f}" fill="none" stroke="{coul}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/></g>')
        out += monte(f'<text x="540" y="{Y + 268}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="30" fill="{coul}">{"Le prix monte" if hausse else "Le prix baisse"}</text>', t, t1 + .3, dy=10)
    return out

ILLUSTRATIONS = {"assemblee": _illu_assemblee, "baisse": _illu_baisse, "echange": _illu_echange, "ordres": _illu_ordres}

def titre(tl, p, t):
    tl_ = lambda a, d=0: tl.quand(p, a, d)
    il = p.get("illustration")
    out = monte(etiquette(p["epoque"], y=490, taille=30), t, p["t0"], dy=0, dx=-24) if p.get("epoque") else ""
    lignes = p["lignes"]; n = len(lignes); taille = p.get("taille", 84 if max(len(l) for l in lignes) <= 20 else 70)
    y0 = (500 + taille * 1.1) if il else 880 - (n - 1) * taille * .59
    ta = tl_(p.get("au", "debut"), p.get("delai", 0))
    for i, l in enumerate(lignes):
        acc = i == p.get("accent", -1)
        out += masque(64, y0 + i * taille * 1.14, colle(esc(l)), taille, BLEU if acc else ENCRE, t, ta + .14 * i)
    if il: out += ILLUSTRATIONS[il["type"]](tl, p, il, t)
    if p.get("encadre"):
        e = p["encadre"]; t0 = tl_(e["au"], e.get("delai", 0)); sc, op = pop(t, t0)
        lig = e["lignes"]; h = 76 + 56 * len(lig)
        y = e.get("y", (1300 - h) if il else y0 + n * taille * 1.14 + 60)
        corps = "".join(f'<text x="118" y="{y + 104 + 56 * j:.0f}" font-family="Atkinson Hyperlegible Next" font-weight="{700 if j == 0 else 400}" font-size="40" fill="{ENCRE}">{esc(x)}</text>' for j, x in enumerate(lig))
        kb = ease_expo((t - t0 - .1) / .5)
        out += scale_at(f'<rect x="64" y="{y:.0f}" width="952" height="{h}" rx="16" fill="{BLEU_DOUX}" stroke="{BLEU}" stroke-opacity="{.35 * kb:.2f}" stroke-width="3"/>'
                        f'<text x="118" y="{y + 50:.0f}" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="30" fill="{BLEU}">{esc(e["etiquette"])}</text>{corps}', 540, y + h / 2, sc, op)
    return out

# ================================================================== gabarit COURBE (cours qui se dessine)
def courbe(tl, p, t):
    tl_ = lambda a, d=0: tl.quand(p, a, d)
    out = etiquette(p["etiquette"], y=470, taille=28)
    out += f'<text x="64" y="556" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="64" fill="{ENCRE}" letter-spacing="-1.3">{esc(p["titre"])}</text>'
    pts = p["points"]; vmax = max(q["valeur"] for q in pts) * 1.12; X0, X1, Y0, Y1 = 190, 890, 1190, 690
    xs = [X0 + (X1 - X0) * i / (len(pts) - 1) for i in range(len(pts))]
    ys = [Y0 - (Y0 - Y1) * q["valeur"] / vmax for q in pts]
    k0 = clamp((t - p["t0"]) / .3)
    out += f'<line x1="{X0 - 40}" y1="{Y0}" x2="{X1 + 40}" y2="{Y0}" stroke="{ENCRE}" stroke-opacity="{.25 * k0:.2f}" stroke-width="2"/>'
    temps = [tl_(q["au"], q.get("delai", 0)) for q in pts]
    chemin = []
    for i in range(len(pts)):
        if t < temps[i]: break
        if i == 0: chemin.append((xs[0], ys[0])); continue
        k = ease_out((t - temps[i]) / .5)
        chemin.append((lerp(xs[i - 1], xs[i], k), lerp(ys[i - 1], ys[i], k)))
    if len(chemin) > 1:
        d = " ".join(("M" if j == 0 else "L") + f"{x:.1f} {y:.1f}" for j, (x, y) in enumerate(chemin))
        out += f'<path d="{d}" fill="none" stroke="{BLEU}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>'
    for i, q in enumerate(pts):
        sc, op = pop(t, temps[i] + (.45 if i else 0))
        acc = q.get("accent")
        lab = colle(esc(q["libelle_valeur"]))
        out += scale_at(f'<circle cx="{xs[i]:.0f}" cy="{ys[i]:.0f}" r="{16 if acc else 12}" fill="{BLEU if acc else "#FFFFFF"}" stroke="{BLEU}" stroke-width="6"/>'
                        f'<text x="{xs[i]:.0f}" y="{ys[i] - 36:.0f}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="{50 if acc else 42}" fill="{BLEU if acc else ENCRE}">{lab}</text>'
                        f'<text x="{xs[i]:.0f}" y="{Y0 + 54}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="400" font-size="32" fill="{GRIS}">{esc(q["x"])}</text>'
                        + (f'<text x="{xs[i]:.0f}" y="{ys[i] - 92:.0f}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="30" fill="{BLEU}">{esc(q["note"])}</text>' if q.get("note") else ""),
                        xs[i], ys[i], sc, op)
    return out

# ================================================================== gabarit RÉPARTITION (qui détient quoi)
TEINTES = {"bleu": BLEU, "encre": ENCRE, "gris": GRIS3, "clair": "#D5DAE2"}
def repartition(tl, p, t):
    tl_ = lambda a, d=0: tl.quand(p, a, d)
    out = etiquette(p["etiquette"], y=470, taille=28)
    out += f'<text x="64" y="556" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="64" fill="{ENCRE}" letter-spacing="-1.3">{esc(p["titre"])}</text>'
    segs = p["segments"]; tot = sum(s_["part"] for s_ in segs); X0, LW, Y = 64, 952, 640
    out += f'<rect x="{X0}" y="{Y}" width="{LW}" height="130" rx="16" fill="#FFFFFF" stroke="{ENCRE}" stroke-opacity=".2" stroke-width="2"/>'
    x = X0; clip = f'<clipPath id="cb"><rect x="{X0}" y="{Y}" width="{LW}" height="130" rx="16"/></clipPath>'
    barres = ""
    for i, sg in enumerate(segs):
        w = LW * sg["part"] / tot; t0 = tl_(sg["au"], sg.get("delai", 0))
        k = ease_out((t - t0) / .6) if t >= t0 else 0
        if k > 0: barres += f'<rect x="{x:.1f}" y="{Y}" width="{w * k:.1f}" height="130" fill="{TEINTES[sg.get("teinte", "gris")]}"/>'
        sc, op = pop(t, t0 + .2)
        yl = 880 + 84 * i
        out += scale_at(f'<rect x="{X0}" y="{yl - 34}" width="40" height="40" rx="8" fill="{TEINTES[sg.get("teinte", "gris")]}"/>'
                        f'<text x="{X0 + 64}" y="{yl}" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="42" fill="{ENCRE}">{esc(sg["libelle"])}</text>'
                        f'<text x="{X0 + LW}" y="{yl}" text-anchor="end" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="44" fill="{BLEU if sg.get("teinte") == "bleu" else ENCRE}">{colle(esc(sg["valeur"]))}</text>', 540, yl - 14, sc, op)
        x += w
    out += f'<defs>{clip}</defs><g clip-path="url(#cb)">{barres}</g>'
    if p.get("note"):
        n = p["note"] if isinstance(p["note"], dict) else {"texte": str(p["note"]), "au": "debut"}; sc, op = pop(t, tl_(n.get("au", "debut"), n.get("delai", 0)))
        out += scale_at(f'<rect x="64" y="1170" width="952" height="96" rx="16" fill="{BLEU_DOUX}"/>'
                        f'<text x="540" y="1232" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="40" fill="{BLEU}">{colle(esc(n["texte"]))}</text>', 540, 1218, sc, op)
    return out

# ================================================================== gabarit PERSONNAGE (Léa ou Hugo dans un décor, sans l'acheteur)
def _cle(tl, p, liste, defaut, t):
    """Valeur courante d'une suite d'images clés [{au, delai?, valeur}] ancrées sur les mots."""
    v = defaut
    for k in liste or []:
        if t >= tl.quand(p, k["au"], k.get("delai", 0)): v = k["valeur"]
    return v

def _bulle(x, y, l, lignes, queue_x, taille=40):
    h = 40 + 50 * len(lignes)
    corps = "".join(f'<text x="{x + 32}" y="{y + 54 + 50 * j}" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="{taille}" fill="{ENCRE}">{colle(esc(v))}</text>' for j, v in enumerate(lignes))
    return (f'<path d="M{x + 18} {y} H{x + l - 18} a18 18 0 0 1 18 18 V{y + h - 18} a18 18 0 0 1 -18 18 H{queue_x + 30} L{queue_x + 6} {y + h + 34} L{queue_x - 14} {y + h} H{x + 18} a18 18 0 0 1 -18 -18 V{y + 18} a18 18 0 0 1 18 -18 Z" '
            f'fill="#FFFFFF" stroke="{ENCRE}" stroke-width="4" stroke-linejoin="round"/>{corps}')

def personnage(tl, p, t):
    tl_ = lambda a, d=0: tl.quand(p, a, d)
    if not p.get("cadrage") or (p["cadrage"] == "large" and p.get("qui", "hugo") != "hugo"): return _personnage_v1(tl, p, t)
    expr = _cle(tl, p, p.get("expressions"), "neutre", t)
    geste = 0.0
    for g in p.get("gestes", []):
        t1 = tl_(g["au"], g.get("delai", 0))
        if t >= t1: geste = lerp(geste, g["valeur"], ease_io((t - t1) / .55))
    out = ""
    if p["cadrage"] == "large":
        S = 1310
        if p.get("titre"):
            ti = p["titre"]; ta = tl_(ti.get("au", "debut"), ti.get("delai", 0))
            fin_ti = tl_(ti["jusqu_a"], ti.get("jusqu_delai", 0)) if ti.get("jusqu_a") else None
            op = 1 if fin_ti is None else clamp((fin_ti - t) / .3)
            if op > 0:
                lg = "".join(masque(64, 484 + 62 * i, colle(esc(l)), 56, BLEU if i == ti.get("accent", -1) else ENCRE, t, ta + .12 * i) for i, l in enumerate(ti["lignes"]))
                out += f'<g opacity="{op:.2f}" transform="translate(0 {-16 * (1 - op):.1f})">{lg}</g>'
        ke = ease_expo((t - p["t0"]) / .9)
        zoom = 1 + .035 * ease_io(clamp((t - p["t0"]) / max(p["dur"], 1)))
        monde = devanture(S, 380, p.get("enseigne", "BOULANGERIE"))
        pa = p.get("patronne")
        if pa:
            tp = tl_(pa["au"], pa.get("delai", 0))
            if t >= tp:
                kp = ease_expo((t - tp) / .6); bras = 0.0
                if pa.get("geste_au"):
                    tg = tl_(pa["geste_au"], pa.get("geste_delai", 0)); bras = ease_io((t - tg) / .5) if t >= tg else 0
                monde += f'<g opacity="{clamp((t - tp) / .25):.2f}" transform="translate({26 * (1 - kp):.1f} 0)">{patronne(890, t, bras, S)}</g>'
        hx = lerp(150, 200, ke)
        monde += hugo2(hx, expr, t, geste, S, 1.3)
        out = (f'<g opacity="{clamp((t - p["t0"]) / .3):.3f}" transform="translate(540 {S}) scale({zoom:.4f}) translate(-540 {-S})">{monde}</g>') + out
        if p.get("bulle"):
            b = p["bulle"]; sc, op = pop(t, tl_(b["au"], b.get("delai", 0)))
            out += scale_at(_bulle(452, 424, 540, b["lignes"], 850, 38), 850, 600, sc, op)
        return out
    # --- cadrage rapproché : portrait dans un cartouche à gauche, données à droite
    X, Y, L, HT = 64, 600, 480, 700
    _CLIP[0] += 1; cid = _CLIP[0]
    kc = ease_expo((t - p["t0"]) / .7)
    obj = ""
    if p.get("jeton"):
        tj = tl_(p["jeton"]["au"], p["jeton"].get("delai", 0))
        if t >= tj:
            kj = ease_expo((t - tj) / .5); obj = f'<g opacity="{clamp((t - tj) / .15):.2f}" transform="scale({lerp(.4, 1, kj):.3f})">{jeton(62)}</g>'
    if p.get("qui", "hugo") == "lea":
        perso = f'<g transform="translate(0 {Y + HT + 215 - SOL})">{lea(X + 250, expr, t, 0, 1.95)}</g>'
    else:
        perso = hugo2(X + 195, expr, t, geste, Y + HT + 215, 1.95, obj)
    out += (f'<clipPath id="cl{cid}"><rect x="{X}" y="{Y}" width="{L}" height="{HT}" rx="24"/></clipPath>'
            f'<g opacity="{clamp((t - p["t0"]) / .3):.2f}"><rect x="{X}" y="{Y}" width="{L}" height="{HT}" rx="24" fill="{BLEU_DOUX}"/>'
            f'<g clip-path="url(#cl{cid})"><g transform="translate(0 {40 * (1 - kc):.1f})">{perso}</g></g>'
            f'<rect x="{X}" y="{Y}" width="{L}" height="{HT}" rx="24" fill="none" stroke="{ENCRE}" stroke-width="4"/></g>')
    xd = X + L + 44; cartes = p.get("cartes", [])
    if cartes:
        c = cartes[0]
        out += monte(f'<text x="{xd}" y="{Y + 44}" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="30" fill="{ENCRE}"><tspan fill="{BLEU}">{colle(esc(casse(c["texte"])))}</tspan></text>', t, tl_(c["au"], c.get("delai", 0)), dx=24, dy=0)
    for i, ph in enumerate(p.get("phrase", {}).get("lignes", [])):
        ph0 = p["phrase"]; tph = min(62, int(425 / (.53 * max(len(x) for x in ph0["lignes"])))); out += masque(xd, Y + 190 + 76 * i, colle(esc(ph)), tph, BLEU if i == ph0.get("accent", -1) else ENCRE, t, tl_(ph0["au"], ph0.get("delai", 0)) + .12 * i)
    if p.get("chiffre_cote"):
        cc = p["chiffre_cote"]; t0 = tl_(cc["au"], cc.get("delai", 0))
        if t >= t0:
            k = clamp((t - t0) / .7)
            out += (f'<g opacity="{clamp(k * 5):.2f}"><line x1="{xd}" y1="{Y + 360}" x2="{xd + 472 * ease_expo(k):.0f}" y2="{Y + 360}" stroke="{ENCRE}" stroke-opacity=".15" stroke-width="2"/>'
                    f'<text x="{xd - 8}" y="{Y + 570}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="{min(210, int(690 / max(1, len(cc["valeur"]))))}" fill="{BLEU}" letter-spacing="-5">{colle(esc(_compte(cc["valeur"], k)))}</text></g>')
            for i, lg in enumerate(cc.get("legende", [])):
                out += monte(f'<text x="{xd}" y="{Y + 640 + 50 * i}" font-family="Atkinson Hyperlegible Next" font-weight="500" font-size="40" fill="{GRIS}">{esc(lg)}</text>', t, t0 + .5 + .12 * i, dy=16)
    return out

def _personnage_v1(tl, p, t):
    tl_ = lambda a, d=0: tl.quand(p, a, d)
    out = ""
    if p.get("titre"):
        ti = p["titre"]; sc, op = pop(t, tl_(ti.get("au", "debut"), ti.get("delai", 0)))
        for i, l in enumerate(ti["lignes"]):
            out += scale_at(f'<text x="64" y="{462 + 62 * i}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="54" fill="{BLEU if i == ti.get("accent", -1) else ENCRE}" letter-spacing="-1">{colle(esc(l))}</text>', 300, 480, sc, op)
    k0 = clamp((t - p["t0"]) / .35)
    zoom = 1 + .04 * ease_io(clamp((t - p["t0"]) / max(p["dur"], 1)))
    scene_svg = boutique(p.get("enseigne", "BOULANGERIE")) if p.get("decor") == "boutique" else f'<path d="M-600 {SOL} H1680" stroke="{ENCRE}" stroke-width="3.2"/>'
    expr = _cle(tl, p, p.get("expressions"), "neutre", t)
    geste = 0.0
    for g in p.get("gestes", []):
        t1 = tl_(g["au"], g.get("delai", 0))
        if t >= t1: geste = lerp(geste, g["valeur"], ease_out((t - t1) / .4))
    qui = {"hugo": lambda: hugo(p.get("x", 300), expr, t, 0, geste), "lea": lambda: lea(p.get("x", 300), expr, t, 0)}[p.get("qui", "hugo")]()
    out += (f'<g opacity="{k0:.3f}" transform="translate(540 {SOL}) scale({zoom:.4f}) translate(-540 {-SOL})">{scene_svg}{qui}</g>')
    if p.get("bulle"):
        b = p["bulle"]; sc, op = pop(t, tl_(b["au"], b.get("delai", 0)))
        if t < tl_(b.get("jusqu_a", "__fin__"), 0) if b.get("jusqu_a") else True:
            lig = b["lignes"]; h = 34 + 52 * len(lig)
            corps = "".join(f'<text x="470" y="{604 + 52 * j}" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="42" fill="{ENCRE}">{colle(esc(x))}</text>' for j, x in enumerate(lig))
            out += scale_at(f'<rect x="440" y="560" width="560" height="{h}" rx="16" fill="#FFFFFF" stroke="{ENCRE}" stroke-width="3"/>'
                            f'<path d="M470 {560 + h} l-40 26 l70 -26" fill="#FFFFFF" stroke="{ENCRE}" stroke-width="3" stroke-linejoin="round"/>'
                            f'<path d="M472 {558 + h} h66" stroke="#FFFFFF" stroke-width="6"/>{corps}', 460, 600, sc, op)
    for i, c in enumerate(p.get("cartes", [])):
        sc, op = pop(t, tl_(c["au"], c.get("delai", 0)))
        y = 1124 + 96 * i
        out += scale_at(f'<rect x="64" y="{y}" width="952" height="84" rx="16" fill="{BLEU if c.get("accent") else BLEU_DOUX}"/>'
                        f'<text x="540" y="{y + 56}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="44" fill="{"#FFFFFF" if c.get("accent") else BLEU}">{colle(esc(c["texte"]))}</text>', 540, y + 42, sc, op)
    return out

# ================================================================== gabarit GRILLE (une entreprise découpée en parts)
def grille(tl, p, t):
    tl_ = lambda a, d=0: tl.quand(p, a, d)
    out = monte(etiquette(p["etiquette"], y=490, taille=30), t, p["t0"], dy=0, dx=-24)
    out += masque(64, 580, esc(p["titre"]), 66, ENCRE, t, p["t0"] + .08)
    cols, lignes = p.get("colonnes", 10), p.get("lignes_grille", 10); n = cols * lignes
    bloc = p.get("bloc")
    X0, Y0, L = (230, 650, 620) if bloc else (280, 640, 520); c = L / cols; g = 6
    t_rempl = tl_(p.get("remplir", "debut"), p.get("delai", 0))
    marques = {}
    for m in p.get("marques", []):
        t1 = tl_(m["au"], m.get("delai", 0))
        for idx in m["cases"]: marques[idx] = (t1, m.get("teinte", "bleu"), m)
    if bloc:
        td = tl_(bloc["decoupe_au"], bloc.get("delai", 0))
        ka = ease_expo((t - t_rempl) / .6)
        if t >= t_rempl:
            # couleur : encre (l'entreprise entière) -> gris clair (les parts)
            kd = ease_io((t - td) / .7) if t >= td else 0
            def mix(a, b, k): return "#" + "".join(f"{round(lerp(int(a[i:i+2], 16), int(b[i:i+2], 16), k)):02X}" for i in (1, 3, 5))
            coul = mix(ENCRE, "#D5DAE2", kd)
            if t < td:
                out += f'<rect x="{X0}" y="{Y0 + 30 * (1 - ka):.1f}" width="{L}" height="{L}" rx="10" fill="{ENCRE}" opacity="{clamp((t - t_rempl) / .25):.2f}"/>'
            for i in range(n if t >= td else 0):
                col, li = i % cols, i // cols
                # l'écart s'ouvre en vague depuis le coin haut gauche
                ki = ease_io((t - td - .035 * (col + li)) / .45) if t >= td else 0
                e = g * ki; x, y = X0 + col * c, Y0 + li * c
                cc_ = coul
                if i in marques and t >= marques[i][0]: cc_ = TEINTES[marques[i][1]]
                out += f'<rect x="{x + e / 2:.1f}" y="{y + e / 2 + 30 * (1 - ka):.1f}" width="{c - e + (.6 if ki < .02 else 0):.1f}" height="{c - e + (.6 if ki < .02 else 0):.1f}" rx="{7 * ki:.1f}" fill="{cc_}" opacity="{clamp((t - t_rempl) / .25):.2f}"/>'
            if kd < 1:
                out += (f'<g opacity="{(1 - kd) * clamp((t - t_rempl - .2) / .3):.2f}"><text x="{X0 + L / 2}" y="{Y0 + L / 2 - 6}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="104" fill="#FFFFFF" letter-spacing="-3">{colle(esc(bloc["valeur"]))}</text>'
                        f'<text x="{X0 + L / 2}" y="{Y0 + L / 2 + 62}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="30" fill="#FFFFFF" fill-opacity=".7">{esc(bloc.get("legende", ""))}</text></g>')
        for idx, (t1, teinte, m) in marques.items():
            if m.get("zoom") and t >= t1:
                kz = ease_expo((t - t1) / .6); d = lerp(c - g, c * 3.4, kz)
                x, y = X0 + (idx % cols) * c + g / 2, Y0 + (idx // cols) * c + g / 2
                out += (f'<rect x="{x - 6 * kz:.1f}" y="{y - 6 * kz:.1f}" width="{d + 12 * kz:.1f}" height="{d + 12 * kz:.1f}" rx="{8 + 14 * kz:.1f}" fill="#FFFFFF"/>'
                        f'<rect x="{x:.1f}" y="{y:.1f}" width="{d:.1f}" height="{d:.1f}" rx="{6 + 12 * kz:.1f}" fill="{TEINTES[teinte]}" stroke="{ENCRE}" stroke-width="{4 * kz:.1f}"/>')
                out += monte(f'<text x="{x + c * 1.7:.0f}" y="{y + c * 1.55:.0f}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="600" font-size="30" fill="#FFFFFF" fill-opacity=".8">1 part</text>'
                             f'<text x="{x + c * 1.7:.0f}" y="{y + c * 2.45:.0f}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="50" fill="#FFFFFF" letter-spacing="-1">{colle(esc(m["zoom"]))}</text>', t, t1 + .25, dy=14)
        if p.get("pied"):
            pd = p["pied"]; out += monte(etiquette(pd["texte"], y=Y0 + L + 44, x=X0 + L, taille=30, anchor="end"), t, tl_(pd["au"], pd.get("delai", 0)), dy=12)
        return out
    for i in range(n):
        x = X0 + (i % cols) * c
        y = Y0 + (i // cols) * c
        ti = t_rempl + .9 * i / n
        if t < ti: continue
        k = ease_out((t - ti) / .25)
        coul = "#D5DAE2"
        if i in marques and t >= marques[i][0]:
            coul = TEINTES[marques[i][1]]
        out += f'<rect x="{x + g / 2 + (1 - k) * c / 2:.1f}" y="{y + g / 2 + (1 - k) * c / 2:.1f}" width="{(c - g) * k:.1f}" height="{(c - g) * k:.1f}" rx="6" fill="{coul}"/>'
    for i, l in enumerate(p.get("legendes", [])):
        y = Y0 + L + 76 + 66 * i
        out += monte(f'<text x="540" y="{y}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="{700 if l.get("accent") else 500}" font-size="{46 if l.get("accent") else 40}" fill="{BLEU if l.get("accent") else ENCRE}">{colle(esc(l["texte"]))}</text>', t, tl_(l["au"], l.get("delai", 0)), dy=16)
    return out

# ================================================================== format RÉCIT (30/11/2026)
# Plans courts plein cadre (une « vue » toutes les 2 à 4 s, ancrée sur un mot), caméra toujours en mouvement,
# sous-titres courts en haut (2-3 mots, mot en cours surligné), objets au centre, appels à l'action dessinés dans la vidéo.
VERT, ROUGE = "#12805C", "#D5392B"
FONDS = {"nuit": ENCRE, "clair": "#F3F5FB", "doux": BLEU_DOUX, "bleu": BLEU}
TR = f'stroke="{ENCRE}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'

def _larg(txt, taille, k=.6): return len(txt) * taille * k
def _pilule(x, y, txt, t, t0, fond=ENCRE, coul="#FFFFFF", taille=34):
    s, op = pop(t, t0, .4)
    if op <= 0: return ""
    l = _larg(txt, taille, .55) + 64; h = taille * 1.9
    return scale_at(f'<rect x="{x - l / 2:.0f}" y="{y - h / 2:.0f}" width="{l:.0f}" height="{h:.0f}" rx="{h / 2:.0f}" fill="{fond}"/>'
                    f'<text x="{x}" y="{y + taille * .35:.0f}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="{taille}" fill="{coul}">{esc(txt)}</text>', x, y, s, op)
def _pin(x, y, t, t0):
    s, op = pop(t, t0, .35)
    if op <= 0: return ""
    b = 1 + .05 * math.sin((t - t0) * 5)
    return scale_at(f'<circle cx="{x}" cy="{y}" r="44" fill="{BLEU}" stroke="#FFFFFF" stroke-width="6"/>'
                    f'<text x="{x}" y="{y + 20}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="56" fill="#FFFFFF">?</text>', x, y, s * b, op)
def _ombre(cx, cy, rx, op=.14): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{rx * .11:.0f}" fill="{ENCRE}" fill-opacity="{op}"/>'
def _billet(x, y, rot=0, ech=1.0, valeur="50"):
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({ech:.3f})"><rect x="-120" y="-66" width="240" height="132" rx="14" fill="#FFFFFF" {TR}/>'
            f'<rect x="-100" y="-46" width="200" height="92" rx="8" fill="{BLEU_DOUX}"/><circle cx="-62" cy="0" r="22" fill="none" stroke="{BLEU}" stroke-width="5"/>'
            f'<text x="26" y="{24 if len(valeur) <= 2 else 18}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="{62 if len(valeur) <= 2 else 46 if len(valeur) == 3 else 30}" fill="{BLEU}">{valeur}{NN}€</text></g>')
def _jet(x, y, taille=120, rot=0, texte="1"):
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})">{jeton(taille, texte)}</g>'
def _vol(a, b, k, arc=140):
    k = ease_io(k); return lerp(a[0], b[0], k), lerp(a[1], b[1], k) - arc * math.sin(math.pi * k)
def _immeuble(cx, sol, ech=1.0, enseigne="L'ENTREPRISE", terne=False):
    mur = "#D9DDE6" if terne else "#FFFFFF"; vit = "#C3C9D6" if terne else BLEU_DOUX
    f = "".join(f'<rect x="{-190 + c * 104}" y="{-520 + r * 112}" width="68" height="74" rx="6" fill="{vit}" {TR}/>' for r in range(3) for c in range(4))
    le = max(300, _larg(enseigne, 38, .62) + 60)
    return (f'<g transform="translate({cx} {sol}) scale({ech})">{_ombre(0, 0, 300)}<rect x="-240" y="-580" width="480" height="580" rx="10" fill="{mur}" {TR}/>{f}'
            f'<rect x="-52" y="-170" width="104" height="170" rx="6" fill="{ENCRE}"/>'
            f'<rect x="{-le / 2:.0f}" y="-676" width="{le:.0f}" height="78" rx="10" fill="{GRIS3 if terne else BLEU}" {TR}/>'
            f'<text x="0" y="-624" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="38" fill="#FFFFFF">{esc(enseigne)}</text></g>')
def _silhouette(cx, sol, ech=1.0, couleur="#FFFFFF", inconnu=False, mallette=False):
    q = f'<text x="0" y="-262" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="92" fill="{ENCRE}">?</text>' if inconnu else ""
    m = (f'<rect x="96" y="-150" width="120" height="92" rx="10" fill="{ENCRE}"/><path d="M130 -150 v-22 h52 v22" fill="none" {TR}/>' if mallette else "")
    return (f'<g transform="translate({cx} {sol}) scale({ech})">{_ombre(0, 0, 170)}'
            f'<path d="M-130 0 C-130 -150 -70 -196 0 -196 C70 -196 130 -150 130 0 Z" fill="{couleur}" {TR}/>'
            f'<circle cx="0" cy="-290" r="82" fill="{couleur}" {TR}/>{q}{m}</g>')
def _voiture(cx, sol, ech=1.0):
    return (f'<g transform="translate({cx} {sol}) scale({ech})">{_ombre(0, 4, 330)}'
            f'<path d="M-300 -60 C-300 -120 -270 -138 -210 -144 L-140 -236 C-128 -252 -110 -258 -90 -258 L80 -258 C104 -258 120 -250 134 -234 L206 -146 C270 -140 300 -118 300 -60 L300 -36 L-300 -36 Z" fill="{BLEU}" {TR}/>'
            f'<path d="M-112 -150 L-66 -218 L-10 -218 L-10 -150 Z M22 -150 L22 -218 L78 -218 L134 -150 Z" fill="#FFFFFF" {TR}/>'
            f'<circle cx="-176" cy="-36" r="60" fill="{ENCRE}"/><circle cx="-176" cy="-36" r="24" fill="#FFFFFF"/><circle cx="176" cy="-36" r="60" fill="{ENCRE}"/><circle cx="176" cy="-36" r="24" fill="#FFFFFF"/></g>')
def _coche(cx, cy, ok, t, t0, r=46):
    s, op = pop(t, t0, .35)
    if op <= 0: return ""
    d = (f'<path d="M{cx - 20} {cy + 2} l14 16 l28 -34" fill="none" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>' if ok else
         f'<path d="M{cx - 17} {cy - 17} l34 34 M{cx + 17} {cy - 17} l-34 34" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round"/>')
    return scale_at(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{VERT if ok else ROUGE}"/>{d}', cx, cy, s, op)
def _gros(x, y, txt, taille, coul, t, t0, anchor="middle", graisse=800):
    """Texte qui claque : échelle 1,25 → 1 en 0,3 s."""
    if t0 is None or t < t0: return ""
    k = ease_expo((t - t0) / .3)
    return scale_at(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Atkinson Hyperlegible Next" font-weight="{graisse}" font-size="{taille}" fill="{coul}" letter-spacing="{-taille * .025:.1f}">{esc(txt)}</text>', x, y - taille * .3, lerp(1.25, 1, k), clamp((t - t0) / .12))
def _carte(x, y, l, h, t, t0, fond="#FFFFFF", contenu="", bord=True):
    s, op = pop(t, t0, .4)
    if op <= 0: return ""
    return scale_at(f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="28" fill="{fond}" {TR if bord else ""}/>{contenu}', x + l / 2, y + h / 2, s, op)

# ---- vues (q(ancre, delai) -> instant absolu dans le plan ; t0 = début de la vue)
def v_achat(tl, p, v, t, t0, q):
    ta = q(v.get("appui_au", "debut"), v.get("appui_delai", .5))
    fait = t >= ta + .25
    onde = ""
    if ta <= t < ta + .6:
        k = (t - ta) / .6; onde = f'<circle cx="540" cy="1330" r="{60 + 150 * k:.0f}" fill="none" stroke="{BLEU}" stroke-width="10" stroke-opacity="{1 - k:.2f}"/>'
    bouton = (f'<rect x="370" y="1284" width="340" height="96" rx="48" fill="{ENCRE if fait else BLEU}"/>'
              f'<text x="540" y="1346" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="44" fill="#FFFFFF">{"ACHETÉ" if fait else "ACHETER"}</text>')
    fl = math.sin((t - t0) * 2.2) * 8
    return (_ombre(540, 1500, 280, .35) + f'<rect x="300" y="600" width="480" height="880" rx="64" fill="#FFFFFF" {TR}/><rect x="328" y="640" width="424" height="800" rx="40" fill="{BLEU_DOUX}"/>'
            f'<rect x="470" y="614" width="140" height="14" rx="7" fill="{ENCRE}"/>'
            f'<text x="540" y="740" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="36" fill="{GRIS}">1 action</text>'
            + _jet(540, 930 + fl, 230) + _gros(540, 1210, f"50{NN}€", 110, ENCRE, t, t0 + .15) + bouton + onde)
def v_combien(tl, p, v, t, t0, q):
    tz = q(v["zero_au"]); z = t >= tz
    out = _immeuble(540, 1420, 1.0, terne=z) + _pin(790, 760, t, t0 + .25)
    if not z: out += _pilule(540, 1520, "ELLE TOUCHE COMBIEN ?", t, t0 + .4, "#FFFFFF", ENCRE)
    if z:
        k = ease_expo((t - tz) / .3)
        out += scale_at(f'<rect x="170" y="930" width="740" height="330" rx="40" fill="{BLEU}"/>'
                        f'<text x="540" y="1196" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="300" fill="#FFFFFF" letter-spacing="-8">0{NN}€</text>', 540, 1095, lerp(1.5, 1, k), clamp((t - tz) / .1))
    return out
def v_inconnu(tl, p, v, t, t0, q):
    tb = t0 + .35; tr = q(v["revele_au"]); rev = t >= tr; tj = tr + .25
    out = _silhouette(250, 1380, 1.05, BLEU_DOUX) + _pilule(250, 1470, "TOI", t, t0 + .1) + _silhouette(830, 1380, 1.05, BLEU if rev else "#C3C9D6", inconnu=not rev)
    if rev: out += _pilule(830, 1470, "LE VENDEUR", t, tr, BLEU)
    kb = clamp((t - tb) / .9)
    if 0 < kb < 1 or (kb >= 1 and t < tr + 9):
        x, y = _vol((300, 1010), (800, 1010), kb, 220); out += _billet(x, y, -8 + 16 * kb, .8)
    if t >= tj:
        x, y = _vol((800, 1180), (290, 1180), clamp((t - tj) / .9), -110); out += _jet(x, y, 120, 360 * ease_io(clamp((t - tj) / .9)))
    elif rev: out += _jet(800, 1180, 120)
    return out
def v_occasion(tl, p, v, t, t0, q):
    t1, t2 = q(v["oui_au"]), q(v["non_au"])
    r1 = (f'<text x="150" y="1226" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="32" fill="{GRIS}">Tu paies</text>'
          f'<text x="150" y="1292" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="56" fill="{ENCRE}">l’ancien propriétaire</text>')
    r2 = (f'<text x="150" y="1446" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="32" fill="{GRIS}">Pas</text>'
          f'<text x="150" y="1512" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="56" fill="{ENCRE}">le constructeur</text>')
    kb = clamp((t - t1) / .7)
    return (_voiture(540, 1040, 1.15 + .0 * t) + _pilule(540, 640, "VOITURE D’OCCASION", t, t0 + .15, ENCRE)
            + _carte(100, 1160, 880, 180, t, t1 - .15, contenu=r1) + _coche(900, 1250, True, t, t1 + .35)
            + _carte(100, 1380, 880, 180, t, t2 - .15, contenu=r2) + _coche(900, 1470, False, t, t2 + .2)
            + (_billet(*_vol((540, 1700), (790, 1180), kb, 60), -12, .55 * (1 - .0 * kb)) if 0 < kb < 1 else ""))
def v_neuve(tl, p, v, t, t0, q):
    tf, tv = q(v["fabrique_au"]), q(v["vendue_au"]); te = q(v["bourse_au"]) if v.get("bourse_au") else 1e9
    out = _immeuble(380, 1420, .92) + _pilule(540, 610, "LE PREMIER JOUR", t, t0 + .1)
    if t >= tf:
        k = clamp((t - tf) / .7); x, y = _vol((380, 1330), (820, 1120), k, 160)
        out += _jet(x, y, 150, 0) + (_pilule(820, 1000, "NEUVE", t, tf + .7, BLEU) if k >= 1 else "")
    kv = clamp((t - tv) / .8)
    if 0 < kv < 1: out += _billet(*_vol((880, 1330), (380, 1340), kv, 120), 6, .7)
    if kv >= 1: out += _pilule(380, 1500, "+ 50 € POUR ELLE", t, tv + .8, VERT)
    return out + _pilule(540, 700, "SOUVENT : L’ENTRÉE EN BOURSE", t, te, "#FFFFFF", ENCRE, 30)
def v_mains(tl, p, v, t, t0, q):
    xs = [170, 417, 663, 910]; cs = ["#FFFFFF", BLEU_DOUX, "#C9D3FB", "#FFFFFF"]
    out = "".join(_silhouette(x, 1300, .78, c) for x, c in zip(xs, cs))
    pas = .85; n = (t - t0 - .3) / pas
    if n < 0: out += _jet(xs[0], 880, 110)
    else:
        i = min(int(n), 2); k = clamp((n - i) / .75) if int(n) <= 2 else 1
        x, y = _vol((xs[i], 880), (xs[i + 1], 880), k, 150); out += _jet(x, y, 110, 180 * ease_io(k))
    tm = q(v["marche_au"]) if v.get("marche_au") else 1e9
    return (f'<g transform="translate(540 700) scale(.42)" opacity=".9">{_immeuble(0, 290, 1, terne=True)}</g>' + _pilule(760, 720, "0 € POUR ELLE", t, t0 + .5, ENCRE, "#FFFFFF", 30)
            + out + _pilule(540, 1450, "MARCHÉ DE L’OCCASION", t, tm, BLEU, "#FFFFFF", 44))
def _courbe_pts(baisse=False):
    ys = [0, -30, 10, -60, -40, -110, -70, -150, -120, -190] if not baisse else [-190, -170, -200, -120, -140, -60, -80, 10, -10, 70]
    return [(190 + i * 78, 1010 + y) for i, y in enumerate(ys)]
def v_cours(tl, p, v, t, t0, q):
    pts = trace(_courbe_pts(), clamp((t - t0 - .2) / 1.6)); bout = pts[-1] if pts else (190, 1010)
    c = (f'<text x="150" y="760" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="34" fill="{GRIS}">Cours de l’action</text>'
         + (f'<polyline points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in pts)}" fill="none" stroke="{BLEU}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{bout[0]:.0f}" cy="{bout[1]:.0f}" r="16" fill="{BLEU}"/>' if len(pts) > 1 else ""))
    return (_carte(100, 680, 880, 480, t, t0, contenu=c, bord=False) + _pin(905, 800, t, t0 + 1.7)
            + _pilule(540, 1290, "POURQUOI LE SURVEILLER ?", t, q(v.get("question_au", "debut"), .2), "#FFFFFF", ENCRE, 38))
def v_raison(tl, p, v, t, t0, q):
    out = scale_at(f'<circle cx="540" cy="690" r="78" fill="{BLEU}"/><text x="540" y="724" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="96" fill="#FFFFFF">{v["numero"]}</text>', 540, 690, *pop(t, t0, .35))
    if v["icone"] == "jetons":
        for i in range(3):
            ti = t0 + .35 + i * .28
            if t >= ti: out += scale_at(_jet(330 + i * 130, 980, 110, texte="+"), 330 + i * 130, 980, *pop(t, ti, .3))
        ta = t0 + 1.2
        out += monte(f'<path d="M700 980 h70 M746 956 l26 24 l-26 24" fill="none" stroke="{ENCRE}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>', t, ta, dy=0, dx=-20)
        if t >= ta + .2: out += scale_at(_billet(880, 960, -8, .62, "60") + _billet(900, 1010, 6, .62, "60"), 890, 985, *pop(t, ta + .2, .3))
    else:
        tp = t0 + .35
        out += _carte(330, 830, 420, 300, t, tp, contenu=f'<text x="370" y="892" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="30" fill="{GRIS}">Fiche de paie</text>'
                      f'<rect x="370" y="924" width="200" height="16" rx="8" fill="{BLEU_DOUX}"/><rect x="370" y="964" width="150" height="16" rx="8" fill="{BLEU_DOUX}"/>'
                      f'<text x="370" y="1076" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="60" fill="{ENCRE}">+</text>' + _jet(480, 1056, 84) + _jet(580, 1056, 84) + _jet(680, 1056, 84))
    for i, l in enumerate(v["lignes"]):
        out += masque(540, 1290 + i * 96, esc(l), 78, BLEU if i == v.get("accent", 1) else ENCRE, t, q(v.get("texte_au", "debut"), .3 + i * .18), anchor="middle", graisse=800)
    return out
def v_predateur(tl, p, v, t, t0, q):
    ta, te = q(v["acheteur_au"]), q(v["entier_au"])
    pts = trace([(x * .62 + 200, (y - 1010) * .8 + 760) for x, y in _courbe_pts(True)], clamp((t - t0 - .1) / 1.3))
    c = (f'<text x="250" y="650" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="30" fill="{GRIS3}">Cours</text>'
         + (f'<polyline points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in pts)}" fill="none" stroke="{ROUGE}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>' if len(pts) > 1 else ""))
    out = c + _immeuble(430, 1500, .8)
    if t >= ta:
        k = ease_expo((t - ta) / .7); out += f'<g transform="translate({420 * (1 - k):.0f} 0)">{_silhouette(860, 1500, .95, BLEU, mallette=True)}</g>' + _pilule(850, 1040, "UN ACHETEUR", t, ta + .4, BLEU, "#FFFFFF", 32)
    if t >= te:
        k = ease_expo((t - te) / .6); L = 2 * (500 + 600)
        out += (f'<rect x="180" y="930" width="500" height="600" rx="24" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-dasharray="{L * k:.0f} {L}" stroke-linecap="round"/>'
                + _pilule(430, 900, "100 % DE L’ENTREPRISE", t, te + .25, "#FFFFFF", ENCRE, 34))
    return out
def v_opa(tl, p, v, t, t0, q):
    ts = q(v["sigle_au"]); tp = q(v["partie_au"]) if v.get("partie_au") else 1e9
    return (masque(540, 900, "offre publique d’achat", 74, "#FFFFFF", t, t0 + .05, anchor="middle", graisse=700)
            + _gros(540, 1230, "OPA", 380, "#FFFFFF", t, ts) + _pilule(540, 1420, "PARTIE 2", t, tp, "#FFFFFF", BLEU, 56))
def v_envoie(tl, p, v, t, t0, q):
    te = q(v["envoi_au"]); k = ease_io(clamp((t - te) / .5))
    _fv = min(70, 170 / max(1, len(v.get("vignette", "0 €")) * .6))
    mini = (f'<rect x="230" y="760" width="250" height="440" rx="24" fill="{ENCRE}"/><rect x="262" y="930" width="186" height="100" rx="16" fill="{BLEU}"/>'
            f'<text x="355" y="{1002 - (70 - _fv) * .3:.0f}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="{_fv:.0f}" fill="#FFFFFF">{esc(v.get("vignette", "0" + NN + "€"))}</text>'
            f'<path d="M335 1090 l46 28 l-46 28 Z" fill="#FFFFFF"/>')
    txt = "".join(f'<text x="520" y="{860 + i * 64}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="50" fill="#FFFFFF">{esc(l)}</text>' for i, l in enumerate(v["lignes"]))
    bulle = f'<g transform="translate(0 {-560 * k:.0f})" opacity="{1 - k:.2f}"><rect x="190" y="720" width="760" height="520" rx="44" fill="{BLEU}"/>{mini}{txt}</g>'
    envoye = _pilule(540, 1000, "ENVOYÉ", t, te + .45, VERT, "#FFFFFF", 56) + _coche(540, 1150, True, t, te + .6, 60) if t >= te + .45 else ""
    bouton = (f'<rect x="330" y="1330" width="420" height="110" rx="55" fill="{ENCRE}"/><text x="500" y="1402" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="48" fill="#FFFFFF">Envoyer</text>'
              f'<path d="M620 1385 h60 M660 1362 l24 23 l-24 23" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>')
    return scale_at(bulle, 540, 980, *pop(t, t0, .4)) + envoye + scale_at(bouton, 540, 1385, 1 - .06 * (1 if te <= t < te + .15 else 0), 1)
def v_abonne(tl, p, v, t, t0, q):
    tb = t0 + v.get("bascule", 1.0); ok = t >= tb
    b = (f'<rect x="300" y="1150" width="480" height="116" rx="58" fill="{"#FFFFFF" if ok else BLEU}" stroke="{BLEU}" stroke-width="6"/>'
         f'<text x="540" y="1226" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="52" fill="{BLEU if ok else "#FFFFFF"}">{"Abonné ✓" if ok else "S’abonner"}</text>')
    c = logo(310, 830, 104) + f'<text x="540" y="1090" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="34" fill="{GRIS}">La finance, racontée</text>' + b
    return _carte(170, 740, 740, 590, t, t0, contenu=c, bord=False) + _pilule(540, 1440, v.get("suite", "PARTIE 2"), t, t0 + .5, BLEU, "#FFFFFF", 40)
VUES = {"achat": v_achat, "combien": v_combien, "inconnu": v_inconnu, "occasion": v_occasion, "neuve": v_neuve, "mains": v_mains, "cours": v_cours,
        "raison": v_raison, "predateur": v_predateur, "opa": v_opa, "envoie": v_envoie, "abonne": v_abonne}

# ---- vue « compo » : éléments déclarés dans le storyboard (bibliothèque réutilisable du format récit)
COUL = {"encre": ENCRE, "bleu": BLEU, "blanc": "#FFFFFF", "doux": BLEU_DOUX, "gris": "#C3C9D6", "vert": VERT, "rouge": ROUGE, "gris3": GRIS3, "pale": "#C9D3FB"}
def _c(n, d="encre"): return COUL.get(n or d, n or COUL[d])
def _telephone(cx, cy, ech=1.0, lignes=(), bouton=None, jet=True):
    tx = "".join(f'<text x="0" y="{-40 + i * 96 + (0 if jet else -170)}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="{90 if i == 0 else 54}" fill="{ENCRE if i == 0 else GRIS}">{esc(l)}</text>' for i, l in enumerate(lignes))
    b = (f'<rect x="-170" y="250" width="340" height="96" rx="48" fill="{BLEU}"/><text x="0" y="312" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="44" fill="#FFFFFF">{esc(bouton)}</text>' if bouton else "")
    return (f'<g transform="translate({cx} {cy}) scale({ech})">{_ombre(0, 460, 280, .3)}<rect x="-240" y="-440" width="480" height="880" rx="64" fill="#FFFFFF" {TR}/><rect x="-212" y="-400" width="424" height="800" rx="40" fill="{BLEU_DOUX}"/>'
            f'<rect x="-70" y="-426" width="140" height="14" rx="7" fill="{ENCRE}"/>{("<g transform=\"translate(0 -210)\">" + jeton(190, "1") + "</g>") if jet else ""}{tx}{b}</g>')
def _boutique_r(cx, sol, ech=1.0, enseigne="BOULANGERIE"):
    ray = "".join(f'<path d="M{-300 + i * 100} -330 h100 l10 70 h-120 Z" fill="{BLEU if i % 2 == 0 else "#FFFFFF"}" {TR}/>' for i in range(6))
    return (f'<g transform="translate({cx} {sol}) scale({ech})">{_ombre(0, 0, 340)}<rect x="-290" y="-330" width="580" height="330" fill="#FFFFFF" {TR}/>'
            f'<rect x="-320" y="-430" width="640" height="100" rx="10" fill="{ENCRE}"/><text x="0" y="-362" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="50" fill="#FFFFFF">{esc(enseigne)}</text>{ray}'
            f'<rect x="-250" y="-220" width="290" height="160" rx="8" fill="{BLEU_DOUX}" {TR}/><ellipse cx="-170" cy="-100" rx="50" ry="26" fill="#E9C99A" {TR}/><ellipse cx="-50" cy="-100" rx="50" ry="26" fill="#E9C99A" {TR}/>'
            f'<rect x="100" y="-230" width="130" height="230" rx="6" fill="{BLEU_DOUX}" {TR}/><circle cx="122" cy="-110" r="7" fill="{ENCRE}"/></g>')
def _document(x, y, l, h, titre, lignes=(), tampon=None, coul_tampon=BLEU):
    out = (f'<rect x="{x + 10}" y="{y + 12}" width="{l}" height="{h}" rx="16" fill="{ENCRE}" fill-opacity=".14"/><rect x="{x}" y="{y}" width="{l}" height="{h}" rx="16" fill="#FFFFFF" {TR}/>'
           f'<rect x="{x}" y="{y}" width="{l}" height="16" rx="6" fill="{BLEU}"/>'
           f'<text x="{x + 44}" y="{y + 92}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="38" fill="{ENCRE}">{esc(titre)}</text>')
    for i, li in enumerate(lignes):
        out += f'<text x="{x + 44}" y="{y + 180 + i * 72}" font-family="Atkinson Hyperlegible Next" font-weight="{700 if li.startswith("*") else 400}" font-size="48" fill="{BLEU if li.startswith("*") else ENCRE}">{esc(li.lstrip("*"))}</text>'
    if tampon:
        tw = _larg(tampon, 44, .62) + 50
        out += (f'<g transform="translate({x + l - tw / 2 - 30} {y + h - 70}) rotate(-8)"><rect x="{-tw / 2:.0f}" y="-44" width="{tw:.0f}" height="88" rx="12" fill="none" stroke="{coul_tampon}" stroke-width="8"/>'
                f'<text x="0" y="16" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="44" fill="{coul_tampon}">{esc(tampon)}</text></g>')
    return out
def _grille100(x, y, cote, surligne=0, k=1.0):
    pas = cote / 10; out = ""
    for i in range(100):
        r, c = divmod(i, 10)
        if i / 100 > k: break
        out += f'<rect x="{x + c * pas + 4:.0f}" y="{y + r * pas + 4:.0f}" width="{pas - 8:.0f}" height="{pas - 8:.0f}" rx="8" fill="{BLEU if i < surligne else "#FFFFFF"}" stroke="{ENCRE}" stroke-width="3"/>'
    return out
def _annuaire(cx, cy, ech=1.0):
    return (f'<g transform="translate({cx} {cy}) scale({ech})">{_ombre(0, 250, 260)}<rect x="-190" y="-240" width="400" height="480" rx="14" fill="#FFFFFF" {TR}/><rect x="-210" y="-250" width="400" height="480" rx="14" fill="#F4C430" {TR}/>'
            f'<rect x="-210" y="-250" width="46" height="480" rx="10" fill="{ENCRE}"/><rect x="-120" y="-150" width="250" height="20" rx="10" fill="{ENCRE}"/><rect x="-120" y="-100" width="170" height="20" rx="10" fill="{ENCRE}"/>'
            f'<circle cx="0" cy="70" r="76" fill="#FFFFFF" {TR}/><path d="M-30 50 c0 -20 16 -34 30 -20 l10 12 c6 8 0 18 -8 20 c6 16 20 30 36 36 c2 -8 12 -14 20 -8 l12 10 c14 14 0 30 -20 30 c-44 0 -80 -36 -80 -80 Z" fill="{ENCRE}" transform="translate(-6 -22) scale(.8)"/></g>')
def _pieces(cx, cy, n=4, ech=1.0):
    return f'<g transform="translate({cx} {cy}) scale({ech})">' + "".join(f'<ellipse cx="0" cy="{-i * 26}" rx="90" ry="30" fill="#F4C430" {TR}/>' for i in range(n)) + f'<text x="0" y="{-(n - 1) * 26 + 14}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="40" fill="{ENCRE}">€</text></g>'
def _courbe_el(el, t, ta):
    x, y, l, h = el["x"], el["y"], el.get("l", 880), el.get("h", 480)
    ys = el.get("pts") or {"hausse": [.8, .7, .78, .55, .62, .4, .5, .3, .36, .15], "baisse": [.15, .22, .12, .4, .32, .58, .5, .78, .7, .9],
                           "zigzag": [.5, .3, .62, .25, .7, .4, .55, .2, .66, .45], "pic": [.85, .84, .82, .8, .6, .05, .5, .52, .5, .5]}[el.get("sens", "hausse")]
    pts = [(x + 60 + i * (l - 120) / (len(ys) - 1), y + 110 + v * (h - 170)) for i, v in enumerate(ys)]
    tr = trace(pts, clamp((t - ta - .25) / el.get("duree", 1.5))); coul = _c(el.get("couleur"), "bleu")
    c = (f'<text x="{x + 50}" y="{y + 76}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="34" fill="{GRIS}">{esc(el.get("titre", "Cours de l’action"))}</text>'
         + (f'<polyline points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in tr)}" fill="none" stroke="{coul}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{tr[-1][0]:.0f}" cy="{tr[-1][1]:.0f}" r="16" fill="{coul}"/>' if len(tr) > 1 else ""))
    return _carte(x, y, l, h, t, ta, contenu=c, bord=False)
def _el(el, t, t0, q):
    ta = t0 + el.get("delai", 0) if el.get("au") in (None, "debut") else q(el["au"], el.get("delai", 0))
    if t < ta: return ""
    if el.get("jusqu_a") and t >= q(el["jusqu_a"], el.get("jusqu_delai", 0)): return ""
    k = el["t"]; x, y = el.get("x", 540), el.get("y", 1000); e = el.get("e", 1.0)
    if el.get("vol"):
        vo = el["vol"]; tv = q(vo["au"], vo.get("delai", 0)); kv = clamp((t - tv) / vo.get("duree", .8))
        if kv > 0: x, y = _vol((x, y), tuple(vo["a"]), kv, vo.get("arc", 140))
        if kv >= 1 and vo.get("disparait"): return ""
    if k == "pilule": return _pilule(x, y, el["txt"], t, ta, _c(el.get("fond")), _c(el.get("couleur"), "blanc"), el.get("taille", 34))
    if k == "pin": return _pin(x, y, t, ta)
    if k == "coche": return _coche(x, y, el.get("ok", True), t, ta, el.get("r", 46))
    if k == "gros":
        txt = el["txt"]; tt = min(el.get("taille", 200), (860 if el.get("bloc") else 940) / max(1, len(txt) * .6)); bloc = ""
        if el.get("bloc"):
            lb = _larg(txt, tt, .6) + 70; kk = ease_expo((t - ta) / .3)
            bloc = scale_at(f'<rect x="{x - lb / 2:.0f}" y="{y - tt * .95:.0f}" width="{lb:.0f}" height="{tt * 1.25:.0f}" rx="{tt * .14:.0f}" fill="{_c(el["bloc"])}"/>', x, y - tt * .3, lerp(1.25, 1, kk), clamp((t - ta) / .12))
        return bloc + _gros(x, y, txt, tt, _c(el.get("couleur"), "encre"), t, ta)
    if k == "titre":
        tt = el.get("taille", 78)
        return "".join(masque(x, y + i * tt * 1.22, esc(l), tt, _c(el.get("couleur_accent"), "bleu") if i == el.get("accent", -1) else _c(el.get("couleur"), "encre"), t, ta + i * .16, anchor="middle", graisse=800) for i, l in enumerate(el["lignes"]))
    if k == "carte":
        l, h = el.get("l", 880), el.get("h", 180)
        c = (f'<text x="{x + 50}" y="{y + 66}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="32" fill="{GRIS}">{esc(el.get("etiquette", ""))}</text>'
             f'<text x="{x + 50}" y="{y + 132}" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="{el.get("taille", 56)}" fill="{_c(el.get("couleur"), "encre")}">{esc(el["texte"])}</text>')
        out = _carte(x, y, l, h, t, ta, contenu=c)
        if "coche" in el: out += _coche(x + l - 80, y + h / 2, el["coche"], t, ta + .35)
        return out
    if k == "courbe": return _courbe_el(el, t, ta)
    if k == "barre":
        l, h = el.get("l", 800), el.get("h", 90); kk = ease_expo((t - ta) / .8); part = el["part"] * kk
        return (f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="{h / 2}" fill="#FFFFFF" {TR}/><rect x="{x}" y="{y}" width="{max(h, l * part):.0f}" height="{h}" rx="{h / 2}" fill="{_c(el.get("couleur"), "bleu")}" {TR}/>'
                + (f'<text x="{x + l * el["part"] / 2:.0f}" y="{y + h * .68:.0f}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="{min(h * .56, l * el["part"] * .88 / max(1, len(el.get("txt", "")) * .6)):.0f}" fill="#FFFFFF" opacity="{clamp(kk * 2 - 1):.2f}">{esc(el.get("txt", ""))}</text>' if el.get("txt") else ""))
    if k == "fleche":
        (x1, y1), (x2, y2) = el["de"], el["a"]; kk = ease_expo((t - ta) / .5); xe, ye = lerp(x1, x2, kk), lerp(y1, y2, kk); a = math.degrees(math.atan2(y2 - y1, x2 - x1))
        return (f'<path d="M{x1} {y1} L{xe:.0f} {ye:.0f}" stroke="{_c(el.get("couleur"), "encre")}" stroke-width="10" stroke-linecap="round"/>'
                f'<path d="M-26 -22 L0 0 L-26 22" fill="none" stroke="{_c(el.get("couleur"), "encre")}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" transform="translate({xe:.0f} {ye:.0f}) rotate({a:.1f})"/>')
    if k == "grille100": return _grille100(x, y, el.get("cote", 700), el.get("surligne", 0), clamp((t - ta) / el.get("duree", .9)) if el.get("anime", True) else 1)
    s, op = pop(t, ta, .38) if el.get("pop", True) else (1, 1)
    if k == "immeuble": d = _immeuble(x, y, e, el.get("enseigne", "L'ENTREPRISE"), el.get("terne", False)); cy = y - 300 * e
    elif k == "silhouette": d = _silhouette(x, y, e, _c(el.get("couleur"), "blanc"), el.get("inconnu", False), el.get("mallette", False)); cy = y - 180 * e
    elif k == "billet": d = _billet(x, y, el.get("rot", -6), e, el.get("valeur", "50")); cy = y
    elif k == "jeton": d = _jet(x, y, el.get("taille", 120), el.get("rot", 0), el.get("texte", "1")); cy = y
    elif k == "voiture": d = _voiture(x, y, e); cy = y - 130 * e
    elif k == "telephone": d = _telephone(x, y, e, el.get("lignes", ()), el.get("bouton"), el.get("jeton", True)); cy = y
    elif k == "boutique": d = _boutique_r(x, y, e, el.get("enseigne", "BOULANGERIE")); cy = y - 200 * e
    elif k == "document": d = _document(x, y, el.get("l", 760), el.get("h", 520), el["titre"], el.get("lignes", ()), el.get("tampon"), _c(el.get("couleur_tampon"), "bleu")); x, cy = x + el.get("l", 760) / 2, y + el.get("h", 520) / 2
    elif k == "annuaire": d = _annuaire(x, y, e); cy = y
    elif k == "pieces": d = _pieces(x, y, el.get("n", 4), e); cy = y
    else: raise KeyError(k)
    if el.get("opacite"): d = f'<g opacity="{el["opacite"]}">{d}</g>'
    return scale_at(d, x, cy, s, op)
def v_compo(tl, p, v, t, t0, q):
    return "".join(_el(el, t, t0, q) for el in v["elements"])
VUES["compo"] = v_compo

# ---- vue « monde » (pédagogie visuelle, 01/12/2026) : UN décor pour toute la vidéo. Les objets y restent, bougent et changent
# d'état au mot près ; la caméra se déplace au lieu de couper. Ancres globales « idplan:mot » (ex. « p3:garde »).
JAUNE = "#F4C430"
def _qg(tl, a, d=0.0):
    if a in (None, "debut"): return d
    pid, mot = a.split(":", 1); p = next(x for x in tl.sb["plans"] if x["id"] == pid); return tl.quand(p, mot, d)
def _euros(v, signe=False): return ("+" + NN if signe and v > 0 else "") + f"{round(v):,}".replace(",", "\u00a0").replace("-", "−" + NN) + "\u00a0€"      # même écriture que les pastilles : « 1 000 € »
def _paliers(tl, el, t):
    """Valeur chiffrée qui change par paliers : renvoie (valeur, instant du dernier palier, sens)."""
    v = el.get("v0", 0); td = None; sens = 0
    for e in el.get("valeurs", []):
        te = _qg(tl, e["au"], e.get("delai", 0))
        if t >= te: k = ease_io(clamp((t - te) / e.get("duree", .7))); sens = (e["v"] > v) - (e["v"] < v); td = te; v = lerp(v, e["v"], k)
    return v, td, sens
def _piece(x, y, r=30):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="{max(2.5, r * .14):.1f}"/>'
            f'<text x="{x:.1f}" y="{y + r * .36:.1f}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="{r * 1.05:.0f}" fill="{ENCRE}">€</text>')
def _caisse(cx, sol, ech, txt, coul="#FFFFFF"):
    return (f'<g transform="translate({cx} {sol}) scale({ech})">{_ombre(0, 0, 200)}<rect x="-170" y="-96" width="340" height="96" rx="12" fill="#FFFFFF" {TR}/>'
            f'<rect x="-60" y="-58" width="120" height="20" rx="10" fill="{ENCRE}"/><path d="M-150 -96 L-118 -196 H118 L150 -96 Z" fill="{BLEU_DOUX}" {TR}/>'
            + "".join(f'<rect x="{-96 + c * 52}" y="{-176 + r * 34}" width="36" height="22" rx="6" fill="#FFFFFF" stroke="{ENCRE}" stroke-width="3"/>' for r in range(2) for c in range(4))
            + f'<rect x="-150" y="-300" width="300" height="92" rx="14" fill="{ENCRE}"/><rect x="-14" y="-212" width="28" height="20" fill="{ENCRE}"/>'
            f'<text x="0" y="-236" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="50" fill="{coul}">{esc(txt)}</text></g>')
def _four(cx, sol, ech):
    return (f'<g transform="translate({cx} {sol}) scale({ech})">{_ombre(0, 0, 180)}<rect x="-150" y="-250" width="300" height="250" rx="16" fill="#FFFFFF" {TR}/>'
            f'<circle cx="-96" cy="-212" r="13" fill="{ENCRE}"/><circle cx="-52" cy="-212" r="13" fill="{ENCRE}"/><rect x="20" y="-222" width="100" height="20" rx="10" fill="{BLEU}"/>'
            f'<rect x="-116" y="-170" width="232" height="132" rx="12" fill="{BLEU_DOUX}" {TR}/><ellipse cx="-50" cy="-84" rx="44" ry="22" fill="#E9C99A" {TR}/><ellipse cx="46" cy="-84" rx="44" ry="22" fill="#E9C99A" {TR}/>'
            f'<rect x="-70" y="-188" width="140" height="12" rx="6" fill="{ENCRE}"/></g>')
def _portefeuille(cx, cy, ech):
    return (f'<g transform="translate({cx} {cy}) scale({ech})">{_ombre(0, 150, 200)}<rect x="-190" y="-120" width="380" height="250" rx="30" fill="{ENCRE}"/>'
            f'<path d="M-190 -60 H190" stroke="#FFFFFF" stroke-opacity=".3" stroke-width="5" stroke-dasharray="16 14"/>'
            f'<rect x="60" y="-30" width="150" height="86" rx="43" fill="#FFFFFF" {TR}/><circle cx="108" cy="13" r="17" fill="{BLEU}"/></g>')
def _certificat(cx, cy, ech):
    return (f'<g transform="translate({cx} {cy}) scale({ech})">{_ombre(0, 250, 200)}<rect x="-170" y="-230" width="340" height="460" rx="20" fill="#FFFFFF" {TR}/><rect x="-170" y="-230" width="340" height="18" rx="8" fill="{BLEU}"/>'
            f'<g transform="translate(0 -40)">{jeton(190, "1")}</g><text x="0" y="150" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="40" fill="{ENCRE}">1 action</text>'
            f'<rect x="-90" y="176" width="180" height="12" rx="6" fill="{BLEU_DOUX}"/></g>')
def _prix(x, y, txt, taille, fond, coul):
    l = _larg(txt, taille, .6) + taille * 1.5; h = taille * 1.75
    return (f'<path d="M{x - l / 2 + h * .45:.0f} {y - h / 2:.0f} H{x + l / 2 - 14:.0f} a14 14 0 0 1 14 14 V{y + h / 2 - 14:.0f} a14 14 0 0 1 -14 14 H{x - l / 2 + h * .45:.0f} L{x - l / 2:.0f} {y:.0f} Z" fill="{fond}" {TR}/>'
            f'<circle cx="{x - l / 2 + h * .42:.0f}" cy="{y:.0f}" r="{h * .1:.0f}" fill="{ENCRE}"/>'
            f'<text x="{x + h * .16:.0f}" y="{y + taille * .35:.0f}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="{taille}" fill="{coul}">{esc(txt)}</text>')
def _cellule(g, i):
    pas = g["cote"] / 10; r, c = divmod(i, 10); return g["x"] + c * pas + pas / 2, g["y"] + r * pas + pas / 2
def _el_monde(tl, el, t):
    q = lambda a, d=0: _qg(tl, a, d)
    ta = q(el.get("au"), el.get("delai", 0))
    if t < ta: return ""
    if el.get("jusqu_a") and t >= q(el["jusqu_a"], el.get("jusqu_delai", 0)): return ""
    k = el["t"]; x, y, e = el.get("x", 540), el.get("y", 1000), el.get("e", 1.0)
    s, op = pop(t, ta, .38) if ta > 0 else (1, 1)
    if k == "caisse":
        v, td, sens = _paliers(tl, el, t)
        return scale_at(_caisse(x, y, e, _euros(v)), x, y - 150 * e, s, op)
    if k == "prix":
        v, td, sens = _paliers(tl, el, t); flash = td is not None and t - td < 1.3 and sens != 0
        fond = (ROUGE if sens < 0 else VERT) if flash else _c(el.get("fond"), "blanc")
        coul = "#FFFFFF" if flash or el.get("fond") in ("bleu", "encre") else ENCRE
        b = 1 + (.16 * math.sin(clamp((t - td) / .5) * math.pi) if td is not None else 0)
        return scale_at(_prix(x, y, (el.get("prefixe", "") + _euros(v, el.get("signe", False))), el.get("taille", 56), fond, coul), x, y, s * b, op)
    if k == "flux":
        n = el.get("n", 8); duree = el.get("duree", 1.0); vol = el.get("vol", .6); r = el.get("r", 26); out = ""; g = el.get("vers_grille")
        for i in range(n):
            ti = ta + duree * i / max(1, n - 1) if n > 1 else ta; kk = clamp((t - ti) / vol)
            if kk <= 0: continue
            if g: b = _cellule(g, i)
            else: b = (el["a"][0] + ((i % 3) - 1) * r * 1.5 * (1 if el.get("pile") else 0), el["a"][1] - (i // 3) * r * .62 * (1 if el.get("pile") else 0))
            if kk >= 1 and not el.get("reste"): continue
            px, py = _vol(tuple(el["de"]), b, kk, el.get("arc", 120)); out += _piece(px, py, r)
        return out
    if k == "parts":                                     # l'entreprise découpée en 100 actions ; « tienne » : la part du spectateur
        pas = el["cote"] / 10; kk = clamp((t - ta) / el.get("duree", .9)); out = ""
        tt = q(el["tienne_au"]) if el.get("tienne_au") else 1e9
        for i in range(100):
            if i / 100 > kk: break
            cx, cy = _cellule(el, i); moi = i == el.get("tienne") and t >= tt; fond = "#FFFFFF"
            for z in el.get("zones", []):                 # qui possède quoi : {"de": 0, "a": 73, "couleur": "encre", "au": "p3:74"} (la dernière zone active l'emporte)
                if z["de"] <= i <= z["a"] and t >= q(z.get("au"), z.get("delai", 0)) + (i - z["de"]) * z.get("pas", .008): fond = _c(z.get("couleur"), "encre")
            out += f'<rect x="{cx - pas / 2 + 4:.0f}" y="{cy - pas / 2 + 4:.0f}" width="{pas - 8:.0f}" height="{pas - 8:.0f}" rx="8" fill="{BLEU if moi else fond}" stroke="{ENCRE}" stroke-width="3"/>'
        if t >= tt:
            cx, cy = _cellule(el, el["tienne"]); kh = (t - tt) % 1.6 / 1.6
            out += f'<rect x="{cx - pas / 2 - 6 - 14 * kh:.1f}" y="{cy - pas / 2 - 6 - 14 * kh:.1f}" width="{pas + 12 + 28 * kh:.1f}" height="{pas + 12 + 28 * kh:.1f}" rx="14" fill="none" stroke="{BLEU}" stroke-width="5" stroke-opacity="{1 - kh:.2f}"/>'
        return out
    if k == "votant":
        tl_ = q(el["leve_au"], el.get("leve_delai", 0)) if el.get("leve_au") else 1e9; kl = ease_back(clamp((t - tl_) / .45))
        carte = (f'<g transform="translate({x + 96 * e:.0f} {y - (250 + 150 * kl) * e:.0f}) rotate({-14 + 8 * kl:.1f}) scale({e})"><rect x="-56" y="-78" width="112" height="156" rx="14" fill="{BLEU}" {TR}/>'
                 f'<path d="M-24 2 l16 18 l32 -40" fill="none" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/></g>' if kl > 0 else "")
        return scale_at(_silhouette(x, y, e, _c(el.get("couleur"), "blanc")) + carte, x, y - 180 * e, s, op)
    if k == "four": return scale_at(_four(x, y, e), x, y - 130 * e, s, op)
    if k == "portefeuille": return scale_at(_portefeuille(x, y, e), x, y, s, op)
    if k == "certificat": return scale_at(_certificat(x, y, e), x, y, s, op)
    if k == "piece": return scale_at(_piece(x, y, el.get("r", 30)), x, y, s, op)
    if k == "patronne": return scale_at(patronne(x, t, el.get("bras", 0), y, e), x, y - 200 * e, s, op)
    return _el(el, t, 0.0, q)
def _camera_monde(tl, t):
    cam = tl.sb["monde"]["camera"]; cx, cy, z = cam[0]["cx"], cam[0]["cy"], cam[0].get("z", 1.0); td = 0.0
    for c in cam[1:]:
        tc = _qg(tl, c["au"], c.get("delai", -.15))
        if t >= tc:
            k = ease_io(clamp((t - tc) / c.get("duree", .9))); cx, cy, z = lerp(cx, c["cx"], k), lerp(cy, c["cy"], k), lerp(z, c.get("z", 1.0), k); td = tc
    return cx, cy, z * (1 + .03 * clamp((t - td) / 5))      # légère poussée continue entre deux mouvements
def v_monde(tl, p, v, t, t0, q):
    cx, cy, z = _camera_monde(tl, t)
    corps = "".join(_el_monde(tl, el, t) for el in tl.sb["monde"]["elements"])
    fd = FONDS[v.get("fond", "clair")]      # le décor s'efface sous l'en-tête (logo, sous-titres) : rien ne passe derrière le texte
    voile = (f'<defs><linearGradient id="vm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{fd}"/><stop offset="1" stop-color="{fd}" stop-opacity="0"/></linearGradient></defs>'
             f'<rect width="{W}" height="452" fill="{fd}"/><rect y="452" width="{W}" height="70" fill="url(#vm)"/>')
    return f'<g transform="translate(540 1040) scale({z:.4f}) translate({-cx:.1f} {-cy:.1f})">{corps}</g>' + voile + "".join(_el(el, t, t0, q) for el in v.get("elements", []))
VUES["monde"] = v_monde

def _vue_a(tl, p, t):
    """Vue active d'un plan récit et ses bornes."""
    vs = p["vues"]; debuts = [p["t0"] if i == 0 else tl.quand(p, v["au"], v.get("delai", -.12)) for i, v in enumerate(vs)]
    i = max(k for k, d in enumerate(debuts) if t >= d or k == 0)
    fin = debuts[i + 1] if i + 1 < len(vs) else p["t0"] + p["duree_plan"]
    return vs[i], debuts[i], fin
def recit(tl, p, t):
    v, t0, fin = _vue_a(tl, p, t)
    corps = VUES[v["vue"]](tl, p, v, t, t0, lambda a, d=0: tl.quand(p, a, d))
    k = clamp((t - t0) / max(fin - t0, .1)); s = (1 + .055 * k) * lerp(1.05, 1, ease_expo((t - t0) / .22))     # poussée continue + coup de zoom à la coupe
    if v["vue"] == "monde": s = 1.0                                                                             # décor continu : c'est la caméra du monde qui bouge
    return f'<rect width="{W}" height="{H}" fill="{FONDS[v.get("fond", "clair")]}"/><g transform="translate(540 1060) scale({s:.4f}) translate(-540 -1060)">{corps}</g>'
def sous_titre_recit(tl, t, fin_t):
    if t >= fin_t - 0.05: return ""
    actif = None
    for c in tl.chunks:
        if c[0][1] - 0.05 <= t: actif = c
    if not actif or t > actif[-1][1] + 1.2: return ""
    T_, esp = 64, 20
    ls = [len(w) * T_ * .56 for w, _ in actif]; total = sum(ls) + esp * (len(actif) - 1); x = 540 - total / 2; y = 400
    out = f'<rect x="{x - 34:.0f}" y="{y - 70}" width="{total + 68:.0f}" height="104" rx="24" fill="{ENCRE}" stroke="#FFFFFF" stroke-opacity=".25" stroke-width="3"/>'
    courant = max((i for i, (_, s0) in enumerate(actif) if t >= s0 - .03), default=0)
    for i, ((w, s0), l) in enumerate(zip(actif, ls)):
        if i == courant: out += f'<rect x="{x - 12:.0f}" y="{y - 58}" width="{l + 24:.0f}" height="80" rx="14" fill="{BLEU}"/>'
        out += f'<text x="{x + l / 2:.0f}" y="{y}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="700" font-size="{T_}" fill="#FFFFFF" fill-opacity="{1 if t >= s0 - .03 else .5}">{esc(w)}</text>'
        x += l + esp
    return out
def _marque():
    return f'<rect x="395" y="150" width="290" height="76" rx="38" fill="#FFFFFF"/>' + logo(432, 164, 48)
def image_recit(tl, t, sous_titres=True):
    _CLIP[0] = 0
    p = tl.plan_a(t); plans = tl.sb["plans"]; fin_t = next(q["t0"] for q in plans if q["gabarit"] == "fin")
    if p["gabarit"] == "fin": corps = recit(tl, plans[0], plans[0]["t0"] + (t - fin_t) * .5)      # boucle : retour à l'image d'ouverture
    else: corps = recit(tl, p, t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{corps}{_marque()}'
            f'{sous_titre_recit(tl, t, fin_t) if sous_titres else ""}</svg>')
def couverture(tl, sortie):
    """Image de couverture : question en casse normale, deuxième ligne dans un bloc bleu, promesse en bas."""
    c = tl.sb["couverture"]; p = tl.sb["plans"][0]
    corps = recit(tl, p, tl.quand(p, c.get("au", "debut"), c.get("delai", .9)))
    l1, l2 = c["titre"]; t1 = min(86, 960 / (len(l1) * .6)); t2 = min(86, 900 / (len(l2) * .6)); lb = len(l2) * t2 * .55 + 80
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{corps}'
           f'<rect width="{W}" height="560" fill="{ENCRE}"/><rect y="1540" width="{W}" height="380" fill="{ENCRE}"/>'
           f'<text x="540" y="330" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="{t1:.0f}" fill="#FFFFFF">{esc(l1)}</text>'
           f'<rect x="{540 - lb / 2:.0f}" y="372" width="{lb:.0f}" height="{t2 * 1.5:.0f}" rx="18" fill="{BLEU}"/>'
           f'<text x="540" y="{372 + t2 * 1.08:.0f}" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="{t2:.0f}" fill="#FFFFFF">{esc(l2)}</text>'
           f'<text x="540" y="1640" text-anchor="middle" font-family="Atkinson Hyperlegible Next" font-weight="800" font-size="{min(64, 960 / (len(c["promesse"]) * .6)):.0f}" fill="#FFFFFF">{esc(c["promesse"])}</text>'
           f'<rect x="395" y="150" width="290" height="76" rx="38" fill="#FFFFFF"/>{logo(432, 164, 48)}</svg>')
    pathlib.Path("/tmp/couv.svg").write_text(svg); subprocess.run(["rsvg-convert", "/tmp/couv.svg", "-o", str(sortie)], check=True)

GABARITS = {"recit": recit, "scene": scene, "chiffre": chiffre, "frise": frise, "fin": fin, "titre": titre, "courbe": courbe, "repartition": repartition, "personnage": personnage, "grille": grille}

SORTIE, ENTREE = 0.26, 0.42
def chapitres(tl, p, t):
    """Barre de chapitres sous l'étiquette de série : un segment par plan, le segment courant se remplit."""
    plans = [q for q in tl.sb["plans"] if q["gabarit"] != "fin"]; n = len(plans); e = 10; l = (952 - e * (n - 1)) / n; out = ""
    for i, q in enumerate(plans):
        x = 64 + i * (l + e); k = clamp((t - q["t0"]) / q["duree_plan"])
        out += f'<rect x="{x:.1f}" y="400" width="{l:.1f}" height="5" rx="2.5" fill="{ENCRE}" fill-opacity=".12"/>'
        if k > 0: out += f'<rect x="{x:.1f}" y="400" width="{l * k:.1f}" height="5" rx="2.5" fill="{BLEU if q is p else ENCRE}"/>'
    return out

def image(tl, t):
    if tl.sb.get("format") == "recit": return image_recit(tl, t)
    _CLIP[0] = 0
    p = tl.plan_a(t); plans = tl.sb["plans"]
    est_fin = p["gabarit"] == "fin"
    entete = "" if est_fin else logo(64, 250, 54) + etiquette(tl.sb.get("etiquette_serie") or f'{tl.sb["serie"]} · ÉP. {tl.sb["episode"]}') + chapitres(tl, p, t)
    corps = GABARITS[p["gabarit"]](tl, p, t)
    # sortie (après la fin de la voix du plan) puis entrée du plan suivant : glissement court + fondu, l'habillage reste en place
    ks = clamp((t - (p["t0"] + p["duree_plan"] - SORTIE)) / SORTIE) if not est_fin and not p.get("enchaine") else 0
    ke = clamp((t - p["t0"]) / ENTREE) if p is not plans[0] and not p.get("enchaine_depuis") else 1
    if ks > 0:
        corps = f'<g opacity="{1 - ease_io(ks):.3f}" transform="translate(0 {-44 * ease_io(ks):.1f})">{corps}</g>'
    elif ke < 1:
        corps = f'<g opacity="{clamp(ke * 1.8):.3f}" transform="translate(0 {40 * (1 - ease_expo(ke)):.1f})">{corps}</g>'
    if est_fin:
        prec = plans[plans.index(p) - 1]
    fin_t = next(q["t0"] for q in plans if q["gabarit"] == "fin")
    ent_op = clamp((fin_t - t) / .25) if not est_fin else 0
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{DEFS}{FOND}'
            f'{corps}<g opacity="{ent_op:.2f}">{entete}</g>{sous_titre(tl, t, fin_t)}</svg>')

# ================================================================== audio
def evenements_sonores(tl):
    pops, tocs = [], []
    for el in tl.sb.get("monde", {}).get("elements", []):
        if el["t"] == "flux": pops += [_qg(tl, el.get("au"), el.get("delai", 0)) + i * el.get("duree", 1.0) / 3 for i in range(3)]
        elif el["t"] == "prix": tocs += [_qg(tl, e["au"], e.get("delai", 0)) for e in el.get("valeurs", [])]
        elif el.get("au") and el["t"] in ("pilule", "gros", "four", "document"): pops.append(_qg(tl, el["au"], el.get("delai", 0)))
    for p in tl.sb["plans"]:
        if p["gabarit"] == "recit":
            for i, v in enumerate(p["vues"]):
                pops.append(p["t0"] if i == 0 else tl.quand(p, v["au"], v.get("delai", -.12)))
                for a in v.get("impacts", []): tocs.append(tl.quand(p, a))
                for el in v.get("elements", []):
                    if el.get("au") not in (None, "debut") and el["t"] in ("gros", "carte", "pilule", "document", "titre"): pops.append(tl.quand(p, el["au"], el.get("delai", 0)))
            continue
        for el in p.get("elements", []):
            if el["type"] == "toc": tocs += [tl.quand(p, el["au"]) + .05, tl.quand(p, el["au"]) + .27]
            elif el.get("pop", True) and el.get("au") and el["type"] not in ("accroche",):
                pops.append(tl.quand(p, el["au"], el.get("delai", 0)))
        for k in ("lignes", "etapes", "points", "segments"):
            for l in p.get(k, []) if p["gabarit"] not in ("scene", "titre", "grille") else []: pops.append(tl.quand(p, l["au"], l.get("delai", 0)))
        if p["gabarit"] == "chiffre" and p.get("resultat"): pops.append(tl.quand(p, p["resultat"]["au"]))
        if p["gabarit"] == "personnage":
            for k in ("bulle",): 
                if p.get(k): pops.append(tl.quand(p, p[k]["au"], p[k].get("delai", 0)))
            for c in p.get("cartes", []): pops.append(tl.quand(p, c["au"], c.get("delai", 0)))
        if p["gabarit"] == "grille":
            for m in p.get("marques", []) + p.get("legendes", []): pops.append(tl.quand(p, m["au"], m.get("delai", 0)))
        if p["gabarit"] == "titre": pops.append(tl.quand(p, p.get("au", "debut"), p.get("delai", 0)))
        if p["gabarit"] == "fin": pops.append(p["t0"] + .35)
    return pops, tocs

def mixer(tl, sortie):
    import soundfile as sf
    SR = 44100; N = int(tl.duree * SR); mix = np.zeros(N)
    def poser(sig, t, g=1.0):
        i = int(t * SR); j = min(N, i + len(sig))
        if i < N: mix[i:j] += sig[:j - i] * g
    for p in tl.sb["plans"]:
        if "wav" not in p: continue
        a, sr = sf.read(p["wav"], dtype="float64")
        a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
        poser(a, p["t0"])
    rng = np.random.default_rng(7); tt = np.arange(int(.12 * SR)) / SR
    toc = (np.sin(2 * np.pi * 95 * tt) * .9 + rng.normal(0, .35, len(tt)) * np.exp(-90 * tt)) * np.exp(-38 * tt)
    tp = np.arange(int(.09 * SR)) / SR
    popsig = np.sin(2 * np.pi * np.cumsum(520 + 900 * tp / .09) / SR) * np.exp(-30 * tp) * .5
    pops, tocs = evenements_sonores(tl)
    for x in tocs: poser(toc, x, .8)
    for x in pops: poser(popsig, x, .22)
    t = np.arange(N) / SR; nappe = np.zeros(N)
    for k, acc in enumerate([[174.6, 220.0, 261.6, 329.6], [146.8, 174.6, 220.0, 261.6]] * 20):
        a, b = int(k * 4 * SR), min(N, int((k + 1) * 4 * SR))
        if a >= N: break
        seg = t[a:b] - t[a]; env = np.minimum(1, seg / 1.2) * np.minimum(1, (4 - seg) / 1.2)
        nappe[a:b] += sum(np.sin(2 * np.pi * f * seg) + .3 * np.sin(4 * np.pi * f * seg) for f in acc) * env
    if tl.sb.get("voix", {}).get("chaine") == 2:      # la musique baisse sous la voix et remonte dans les silences
        import voix2
        mix += voix2.duck(mix.copy(), nappe / np.abs(nappe).max(), SR) * np.clip((tl.duree - t) / 1.5, 0, 1)
    else:
        mix += nappe / np.abs(nappe).max() * .04 * np.clip((tl.duree - t) / 1.5, 0, 1)
    mix /= max(1, np.abs(mix).max() / .95)
    w = wave.open(str(sortie), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()

# ================================================================== production
def repetition(sb):
    """Répétition à blanc avant la voix (30 minutes de calcul) : minutage fictif, toutes les images et tous les sons sont calculés.
    Une ancre introuvable, un champ mal formé ou un gabarit inconnu arrêtent le rendu ici, avec le plan fautif."""
    import copy
    sb = copy.deepcopy(sb)
    for p in sb["plans"]:
        if p["gabarit"] == "fin": continue
        if p["gabarit"] not in GABARITS: raise SystemExit(f"Répétition : gabarit inconnu « {p['gabarit']} » (plan {p.get('id')})")
        mots = colle(p["texte"]).split(" "); p["dur"] = len(mots) / 3.0 + .4; p["words"] = [{"w": m, "s": round(i / 3.0, 2)} for i, m in enumerate(mots)]
    try:
        tl = Timeline(sb); evenements_sonores(tl)
    except Exception as e: raise SystemExit(f"Répétition : storyboard invalide — {type(e).__name__} : {e}")
    t = 0.0
    while t < tl.duree:
        try: image(tl, t)
        except Exception as e: raise SystemExit(f"Répétition : plan {tl.plan_a(t).get('id')} à {t:.1f} s — {type(e).__name__} : {e}")
        t += .2
    if sb.get("couverture"):
        try: recit(tl, sb["plans"][0], tl.quand(sb["plans"][0], sb["couverture"].get("au", "debut"), sb["couverture"].get("delai", .9)))
        except Exception as e: raise SystemExit(f"Répétition : couverture — {type(e).__name__} : {e}")

def produire(chemin, still=None):
    sb = json.loads(pathlib.Path(chemin).read_text())
    nom = pathlib.Path(chemin).stem
    dossier = pathlib.Path(__import__("os").environ.get("STUDIO_SORTIE", ICI / "productions")) / nom; (dossier / "voix").mkdir(parents=True, exist_ok=True)
    script = " ".join(p["texte"] for p in sb["plans"] if "texte" in p)
    err, avis = controler(script)
    if err: raise SystemExit("Contrôle des sigles BLOQUANT :\n- " + "\n- ".join(err))
    repetition(sb)
    rapport_voix = produire_voix(sb, dossier / "voix")
    tl = Timeline(sb)
    if still is not None:
        for t in still:
            pathlib.Path("/tmp/st.svg").write_text(image(tl, t))
            subprocess.run(["rsvg-convert", "/tmp/st.svg", "-o", f"/tmp/st_{t}.png"], check=True)
        return tl
    fr = dossier / "frames"; shutil.rmtree(fr, ignore_errors=True); fr.mkdir()
    n = int(tl.duree * FPS)
    for i in range(n): (fr / f"{i:05d}.svg").write_text(image(tl, i / FPS))
    subprocess.run(f"cd '{fr}' && ls *.svg | xargs -P 3 -I{{}} sh -c 'rsvg-convert \"{{}}\" -o \"$(basename {{}} .svg).png\"'", shell=True, check=True)
    mixer(tl, dossier / "mix.wav")
    mp4 = dossier / f"aktior-{nom}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(fr / "%05d.png"), "-i", str(dossier / "mix.wav"),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-af", "volume=6dB,alimiter=limit=0.8:level=disabled", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(mp4)], check=True)
    # contrôle technique
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-show_entries", "format=duration",
                                    "-of", "json", str(mp4)], capture_output=True, text=True).stdout)
    ebu = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", ebu)[-1]); peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", ebu)[-1])
    if not -16 <= lufs <= -13.5 or peak > -0.6:        # recalage du volume vers -14,8 LUFS, ou crête trop haute après encodage (récit 07, 01/12/2026)
        tmp = dossier / "_vol.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "copy", "-af", f"volume={-14.8 - lufs:.1f}dB,alimiter=limit=0.8:level=disabled",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(tmp)], check=True)
        tmp.replace(mp4)
        ebu = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", ebu)[-1]); peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", ebu)[-1])
    duree = float(pr["format"]["duration"]); v = pr["streams"][0]
    # débordements : rien d'encré dans les marges (44 px à gauche et à droite, haut < 200, bas > 1480), hors scènes dont le décor sort du cadre
    deb = []; flux = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", "fps=2,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); i = 0
    while True:
        b = flux.stdout.read(W * H)
        if len(b) < W * H or sb.get("format") == "recit": break      # récit : plein cadre, contrôle visuel sur planche d'images
        tt = i / 2; i += 1; pl = tl.plan_a(tt)
        m = np.frombuffer(b, np.uint8).reshape(H, W) < 185
        est_scene = lambda q: q["gabarit"] == "scene" or (q["gabarit"] == "personnage" and q.get("cadrage") != "rapproche")
        scene_ = any(est_scene(tl.plan_a(tt + d)) for d in (-.6, 0, .6))   # l'échantillonnage peut tomber sur le plan voisin
        zones = {"haut": m[:200], "bas": m[1480:]}
        if not scene_: zones.update({"gauche": m[200:1480, :44], "droite": m[200:1480, W - 44:]})
        for k, z in zones.items():
            if z.sum() > 30: deb.append(f"{pl['id']} {k} à {tt:.1f} s")
    deb = sorted(set(d.rsplit(" à ", 1)[0] for d in deb))
    # lexique de prononciation : chaque nom du lexique présent dans un plan doit être reconnu dans la transcription de ce plan
    pron = [{"plan": p["id"], "nom": nom, "ok": re.search(motif, p["controle"]["transcription"], flags=re.I) is not None}
            for p in sb["plans"] if "controle" in p for nom, _, motif in NOMS_PROPRES if nom in p["texte"]]
    controle = {"duree_s": round(duree, 1), "duree_ok": 45 <= duree <= 90, "format_ok": (v["width"], v["height"]) == (1080, 1920),
                "lufs": lufs, "lufs_ok": -17 <= lufs <= -12, "crete_dbfs": peak, "crete_ok": peak <= -0.5, "cadre_ok": not deb, "debordements": deb,
                "sigles": {"erreurs": err, "avertissements": avis}, "prononciation": pron, "prononciation_ok": all(x["ok"] for x in pron),
                "voix": {p["id"]: p.get("controle") for p in sb["plans"] if "controle" in p}, "sources": sb.get("sources", [])}
    (dossier / "rapport.json").write_text(json.dumps(controle, ensure_ascii=False, indent=1))
    shutil.rmtree(fr)
    if sb.get("couverture"): couverture(tl, dossier / "couverture.png")
    print(json.dumps(controle, ensure_ascii=False, indent=1)); print(mp4)
    return tl

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--still" in args:
        i = args.index("--still"); produire(args[0], [float(x) for x in args[i + 1].split(",")])
    else:
        produire(args[0])
