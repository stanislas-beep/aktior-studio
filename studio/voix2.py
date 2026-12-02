"""Chaîne voix n° 2 (30/11/2026) : génération phrase par phrase, plusieurs prises triées, appui sur le mot clé, traitement « radio ».

Activée par `"chaine": 2` dans le bloc `voix` du storyboard. Sans cette clé, l'ancienne chaîne (un bloc généré d'un trait) reste utilisée :
les vidéos déjà produites ne sont jamais régénérées.

Par plan, clé facultative `"diction"` : une entrée par phrase, dans l'ordre —
    {"tempo": 0.96, "pause": 0.45, "avant": 0.15, "appui": "énorme"}
tempo  : vitesse de la phrase (1 = naturelle, 0.94 = posée, 1.04 = enlevée) ;
pause  : silence après la phrase (s) ; avant : silence avant (s) ;
appui  : mot mis en valeur (léger temps avant, mot un peu ralenti et un peu plus fort).
Toute valeur absente est déduite de la phrase (question, phrase très courte, chiffre, phrase longue) : le débit n'est jamais uniforme.
"""
import os, re, json, hashlib, pathlib, subprocess, tempfile, difflib, unicodedata
import numpy as np

CACHE = pathlib.Path(os.environ.get("STUDIO_PRISES_DIR", pathlib.Path(__file__).parent / "productions" / "_prises"))

PRISES = {"kyutai": 3, "pocket": 5}
_ASR = {}

def decouper(texte):
    """Une phrase = jusqu'à . ? ! … (les deux-points restent dans la phrase)."""
    out = []
    for ph in (p.strip() for p in re.split(r"(?<=[.?!…])\s+", texte.strip()) if p.strip()):
        if out and len(ph.split()) <= 2: out[-1] += " " + ph        # un ou deux mots seuls sonnent faux en synthèse : on les dit avec la phrase d'avant
        else: out.append(ph)
    return out

def diction_auto(ph, i, n):
    """Débit et silences déduits de la phrase. Les silences sont volontairement contrastés (0,15 à 0,6 s) : des pauses égales sonnent mécanique."""
    mots = len(ph.split()); d = {"tempo": 1.01, "pause": 0.24, "avant": 0.0, "appui": None}
    if ph.endswith("?"): d.update(tempo=0.99, pause=0.56)                 # on laisse la question en l'air
    elif mots <= 3: d.update(tempo=0.95, pause=0.46, avant=0.16)          # phrase coup de poing : posée, isolée
    elif re.search(r"\d", ph): d.update(tempo=0.97, pause=0.42)           # un chiffre : on le laisse entendre
    elif mots >= 12: d.update(tempo=1.03, pause=0.32)                     # phrase longue : un peu plus enlevée
    elif mots <= 5: d.update(tempo=1.02, pause=0.16)                      # petit élément d'énumération : on enchaîne
    d["pause"] = round(d["pause"] * (0.85 + 0.3 * (sum(map(ord, ph)) % 100) / 100), 2)   # variation fixe par phrase (±15 %)
    if i == n - 1: d["pause"] = 0.12                                      # la respiration entre plans fait le reste
    return d

def _norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9']", "", s).replace("'", "")

def _ff(a, sr, filtre, sr_out=None):
    """Passe un signal mono dans une chaîne de filtres ffmpeg."""
    import soundfile as sf
    with tempfile.TemporaryDirectory() as d:
        e, s = os.path.join(d, "e.wav"), os.path.join(d, "s.wav")
        sf.write(e, a.astype("float32"), sr, subtype="FLOAT")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", e, "-af", filtre] + (["-ar", str(sr_out)] if sr_out else []) + ["-c:a", "pcm_f32le", s], check=True)
        b, sr2 = sf.read(s, dtype="float32")
    return (b if b.ndim == 1 else b[:, 0]), sr2

def _rogner(a, sr):
    import librosa
    _, (i, j) = librosa.effects.trim(a, top_db=38, frame_length=1024, hop_length=256)
    i, j = max(0, i - int(.02 * sr)), min(len(a), j + int(.05 * sr)); a = a[i:j].copy()
    f = int(.008 * sr); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    return a

def _transcrire(a, sr):
    from faster_whisper import WhisperModel
    import librosa
    if "m" not in _ASR: _ASR["m"] = WhisperModel("small", device="cpu", compute_type="int8")
    x = librosa.resample(a.astype("float32"), orig_sr=sr, target_sr=16000)
    segs = list(_ASR["m"].transcribe(x, language="fr", beam_size=1, word_timestamps=True)[0])
    return " ".join(s.text for s in segs).strip(), [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]

def _vivacite(a, sr, feminin):
    """Mesure de vie d'une prise : étendue de la mélodie (demi-tons), relief de l'intensité, silence interne le plus long."""
    import librosa
    f0, vo, _ = librosa.pyin(a, fmin=120 if feminin else 65, fmax=450 if feminin else 300, sr=sr, frame_length=1024, hop_length=240)
    if vo.sum() < 8: return 0.0, 0.0, 0.0
    st = 12 * np.log2(f0[vo] / np.nanmedian(f0[vo])); etendue = float(np.percentile(st, 95) - np.percentile(st, 5))
    rms = librosa.feature.rms(y=a, frame_length=1024, hop_length=240)[0]; db = 20 * np.log10(np.maximum(rms, 1e-5))
    relief = float(np.std(db[db > db.max() - 30]))
    sil = db < db.max() - 38; plus_long = run = 0
    for s in sil:
        run = run + 1 if s else 0; plus_long = max(plus_long, run)
    return etendue, relief, plus_long * 240 / sr

def _appuyer(a, sr, mots, cible):
    """Mise en valeur d'un mot : court temps avant, mot ralenti de 7 %, +1,5 dB, raccords en fondu."""
    c = _norm(cible); k = next((i for i, (w, s, e) in enumerate(mots) if _norm(w).startswith(c)), None)
    if k is None: return a, False
    s, e = mots[k][1], mots[k][2]; i, j = int(max(0, s - .01) * sr), int(min(len(a) / sr, e + .02) * sr)
    if j - i < int(.12 * sr): return a, False
    mot, _ = _ff(a[i:j], sr, "atempo=0.93"); mot = mot * 10 ** (1.5 / 20)
    f = int(.012 * sr); mot[:f] *= np.linspace(0.84, 1, f); mot[-f:] *= np.linspace(1, 0.84, f)
    avant, apres = a[:i].copy(), a[j:].copy()
    g = int(.006 * sr)
    if len(avant) > g: avant[-g:] *= np.linspace(1, 0.6, g)
    if len(apres) > g: apres[:g] *= np.linspace(0.6, 1, g)
    temps = np.zeros(int(.05 * sr), "float32") if k > 0 else np.zeros(0, "float32")
    return np.concatenate([avant, temps, mot, apres]).astype("float32"), True

RADIO = {   # le timbre des variantes B (chaleureuse) et C (narrative) est conservé ; on ajoute dé-essage, compression légère, un peu d'air, limiteur
    "chaleureuse": "highpass=f=60,equalizer=f=250:t=q:w=1.2:g=2,equalizer=f=4500:t=q:w=1.5:g=-2,deesser=i=0.4,"
                   "acompressor=threshold=-22dB:ratio=2.5:attack=15:release=160:makeup=2,aresample=48000,aexciter=amount=1.5:drive=6:freq=6000:ceil=16000:blend=0,alimiter=limit=0.89:level=disabled",
    "narrative":   "highpass=f=65,equalizer=f=250:t=q:w=1.2:g=1.5,equalizer=f=4000:t=q:w=1.5:g=-2.5,deesser=i=0.3,"
                   "acompressor=threshold=-22dB:ratio=2.2:attack=15:release=160:makeup=2,aresample=48000,aexciter=amount=1.5:drive=6:freq=6000:ceil=16000:blend=0,alimiter=limit=0.89:level=disabled",
    "claire":      "highpass=f=80,equalizer=f=300:t=q:w=1.2:g=-1.5,deesser=i=0.4,"
                   "acompressor=threshold=-22dB:ratio=2.5:attack=12:release=140:makeup=2,aresample=48000,aexciter=amount=1.5:drive=6:freq=6000:ceil=16000:blend=0,alimiter=limit=0.89:level=disabled",
}

def _generer(S, tv, v, k):
    t = v.get("temperature", 0.7) + (0, 0.05, -0.05, 0.1, 0.0)[k % 5]
    try:      # tirage propre à chaque phrase et à chaque prise (sans cela, deux rendus redonnent exactement les mêmes prises) ; « graine » dans la voix du storyboard pour retirer
        import torch; torch.manual_seed(int(hashlib.sha1(f'{tv}|{k}|{v.get("graine", 3)}'.encode()).hexdigest()[:8], 16))
    except Exception: pass
    if v.get("moteur") == "kyutai":
        return S._kyutai(tv, v["locuteur"], t, v.get("cfg", 2.0))
    return S._pocket(tv, v.get("locuteur", "estelle"), round(t, 2))

def plan(S, p, v, journal=None):
    """Voix d'un plan : renvoie (signal, fréquence, détail par phrase)."""
    phs = decouper(p["texte"]); dic = p.get("diction") or []; n_prises = int(os.environ.get("STUDIO_PRISES", v.get("prises", PRISES.get(v.get("moteur"), 3))))
    feminin = v.get("moteur") == "pocket" or "developpeuse" in v.get("locuteur", "") or v.get("genre") == "f"
    morceaux, detail, sr = [], [], None
    for i, ph in enumerate(phs):
        d = diction_auto(ph, i, len(phs)); d.update({k: x for k, x in (dic[i] if i < len(dic) else {}).items() if x is not None})
        tv = S.texte_pour_voix(ph); ref = S._mots(ph); prises = []
        # cache par phrase : la prise retenue est gardée ; changer un tempo, une pause ou un appui ne régénère rien
        cle = hashlib.sha1(f'{tv}|{v.get("moteur")}|{v.get("locuteur")}|{v.get("temperature")}|{v.get("cfg")}|{n_prises}|g{v.get("graine", 3)}'.encode()).hexdigest()[:16]
        fc = CACHE / f"{cle}.npz"
        if fc.exists():
            z = np.load(fc, allow_pickle=True); sr = int(z["sr"]); mem = json.loads(str(z["meta"]))
            prises = mem["prises"]; retenue = dict(prises[mem["retenue"] - 1], a=z["a"], mots=[tuple(m) for m in mem["mots"]])
            prises[mem["retenue"] - 1] = retenue
        k = -1
        while not fc.exists() and (len(prises) < n_prises or (min(x["ecart"] for x in prises) > 0.001 and len(prises) < n_prises + 4)):   # jusqu'à 4 prises de plus tant qu'aucune n'est retranscrite mot pour mot
            k += 1
            a, sr = _generer(S, tv, v, k); a = _rogner(a, sr)
            hyp, mots = _transcrire(a, sr)
            ecart = 1 - difflib.SequenceMatcher(None, ref, S._mots(hyp)).ratio()
            if not S.nombres_ok(ph, hyp): ecart = max(ecart, 0.5)       # chiffre faux : prise écartée
            if S._hesitation(ph, hyp): ecart = max(ecart, 0.5)         # « euh » ajouté par la voix : prise écartée
            et, rel, sil = _vivacite(a, sr, feminin)
            prises.append({"a": a, "ecart": round(ecart, 3), "hyp": hyp, "mots": mots, "etendue": round(et, 2), "relief": round(rel, 2), "silence": round(sil, 2), "duree": len(a) / sr})
            if journal: journal(f"  {p['id']} phrase {i + 1} prise {k + 1} : écart {ecart:.2f}, mélodie {et:.1f} dt, relief {rel:.1f} dB, {len(a) / sr:.1f} s — {hyp}")
        med = float(np.median([x["duree"] for x in prises]))
        for x in ([] if fc.exists() else prises):      # note de vie : mélodie + relief, moins les prises précipitées, traînantes, hachées ou à la mélodie aberrante
            x["note"] = min(x["etendue"], 12) + 0.6 * min(x["relief"], 9) - (2 if abs(x["duree"] - med) > 0.18 * med else 0) - (2 if x["silence"] > 0.5 else 0) - (3 if x["etendue"] > 13.5 else 0)
        if not fc.exists():
            mini = min(x["ecart"] for x in prises)
            retenue = max((x for x in prises if x["ecart"] <= mini + 0.001), key=lambda x: x["note"])
            CACHE.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(fc, a=retenue["a"], sr=sr, meta=json.dumps({"retenue": next(n for n, x in enumerate(prises) if x is retenue) + 1, "mots": retenue["mots"],
                                "prises": [{k: x[k] for k in ("ecart", "etendue", "relief", "silence", "duree", "hyp")} for x in prises]}, ensure_ascii=False))
        a = retenue["a"]; appui = False; d["tempo"] = d["tempo"] * v.get("tempo", 1.0); d["pause"] = d["pause"] * v.get("pauses", 1.0); d["avant"] = d["avant"] * v.get("pauses", 1.0)
        if d.get("appui"): a, appui = _appuyer(a, sr, retenue["mots"], d["appui"])
        if abs(d["tempo"] - 1) > 0.005: a, _ = _ff(a, sr, f"atempo={d['tempo']:.3f}")
        morceaux += [np.zeros(int(d["avant"] * sr), "float32"), a.astype("float32"), np.zeros(int(d["pause"] * sr), "float32")]
        detail.append({"phrase": ph, "prises": [{k: x.get(k) for k in ("ecart", "etendue", "relief", "duree", "hyp")} for x in prises], "retenue": next(n for n, x in enumerate(prises) if x is retenue) + 1,
                       "ecart": retenue["ecart"], "tempo": round(d["tempo"], 3), "pause": round(d["pause"], 2), "appui": d.get("appui") if appui else None})
    a = np.concatenate(morceaux)
    style = v.get("post") or ("claire" if feminin else "chaleureuse")
    a, sr = _ff(a, sr, RADIO.get(style, RADIO["claire"]))
    a = a * (10 ** (-19.8 / 20) / max(float(np.sqrt((a ** 2).mean())), 1e-6))
    a = np.tanh(a / 0.8) * 0.8        # écrêtage doux (l'ancienne chaîne coupait net à 0,7)
    return a.astype("float32"), sr, detail

def duck(voix, nappe, sr, haut=0.085, bas=0.028):
    """La musique baisse quand la voix parle : enveloppe de la voix lissée (attaque 60 ms, retour 350 ms)."""
    n = len(voix); pas = int(.01 * sr); env = np.array([np.abs(voix[i:i + pas]).max() if i < n else 0 for i in range(0, n, pas)])
    parle = (env > 0.012).astype(float); g = np.zeros_like(parle); y = 0.0
    for i, x in enumerate(parle):
        y += (x - y) * (0.01 / 0.06 if x > y else 0.01 / 0.35); g[i] = y
    gain = np.interp(np.arange(n), np.arange(len(g)) * pas, haut + (bas - haut) * g)
    return nappe * gain
