"""Lexique de prononciation : anglicismes, sociétés et personnes étrangères.

Chaque entrée : graphie affichée → (ce que la voix doit lire, motif regex de contrôle par transcription).
La graphie affichée reste dans les sous-titres ; seule la voix lit la respelling.
Tester une entrée : python3 prononciation.py "Goldman Sachs" (génère, retranscrit, vérifie).
Règle pour les agents : tout nom étranger ou anglicisme nouveau d'un storyboard doit figurer ici (sinon le Contrôle le signale).
"""
LEXIQUE = {
    # sociétés et marques
    "Goldman Sachs": ("Goldmane Saks", r"goldman+e?\s*s[a-z]*"),
    "PagesJaunes": ("Page Jaune", r"pages?\s*jaunes?"),
    "Volkswagen": ("Volkswaguène", r"vol\w*\s*\w*ag[a-z]*"),
    "Porsche": ("Porche", r"porsche|porche"),
    "Exxon": ("Exxonne", r"exx?on+e?"),
    "GameStop": ("Gueïme Stop", r"game\s*stop|gu?eime\s*stop"),
    "Lehman Brothers": ("Lémane Brozeurze", r"le?h?man\s*bro\w*"),
    "Enron": ("Enronne", r"en+ron+e?"),
    "McDonald's": ("Mac Donaldze", r"m[a]?c\s*donald\w*"),
    "Ryanair": ("Raïane-ère", r"ry?a\w*\s*n?air|ra\w*n\s*[eè]re?"),
    "Amazon": ("Amazone", r"amazon+e?"),
    "Nvidia": ("Ènn-vidia", r"n\s*vidia|envidia"),
    "Apple": ("Apeul", r"apple|apeul"),
    "Wall Street": ("Wôl Strite", r"wall\s*street"),
    "Nasdaq": ("Nazdak", r"nasdaq|nazdak"),
    "Dow Jones": ("Dao Djonze", r"dow\s*jones"),
    "Berkshire Hathaway": ("Berkcheur Hasaouè", r"berk\w*\s*h?a\w*"),
    "BlackRock": ("Blak Rok", r"black\s*rock"),
    "KKR": ("Ka Ka Ère", r"k\s*k\s*r|kaka\s*[eè]re"),
    "Elliott": ("Èliotte", r"[eé]lliott?e?"),
    # personnes
    "Warren Buffett": ("Warène Bufète", r"warr?[eè]n+e?\s*buff\w*"),
    "Benjamin Graham": ("Bènjamine Gréyame", r"benjamin\w*\s*gra\w*"),
    "Peter Lynch": ("Piteur Linnche", r"peter\s*lyn\w*|piteur\s*lin\w*"),
    "Michael Burry": ("Maïkeul Beuri", r"mic\w*\s*bur+y|ma[iï]keul\s*beuri"),
    "George Soros": ("Djordje Soros", r"georg\w*\s*soros"),
    "Lakshmi Mittal": ("Lakchmi Mittal", r"lak\w*\s*mittal"),
    # anglicismes
    "short squeeze": ("short squize", r"short\s*squeeze"),
    "hedge fund": ("hèdje feunde", r"hedge\s*funds?"),
    "hedge funds": ("hèdje feundze", r"hedge\s*funds?"),
    "private equity": ("praïvète èkouiti", r"private\s*equity"),
    "trader": ("trédeur", r"trader|tr[ée]deur"),
    "traders": ("trédeurs", r"traders?|tr[ée]deurs?"),
    "start-up": ("starte-eupe", r"start\s*-?\s*up"),
    "cash-flow": ("cache flo", r"cash\s*-?\s*flow"),
    "free cash-flow": ("fri cache flo", r"free\s*cash\s*-?\s*flow"),
    "trading": ("trédingue", r"trading"),
    "krach": ("crac", r"kr?ach|crac"),
}

def pour_la_voix(texte):
    for nom in sorted(LEXIQUE, key=len, reverse=True):
        texte = texte.replace(nom, LEXIQUE[nom][0])
    return texte

if __name__ == "__main__":
    import sys, re, subprocess, numpy as np
    sys.path.insert(0, ".")
    import studio
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    voix = sys.argv[2] if len(sys.argv) > 2 else "estelle"
    noms = [sys.argv[1]] if len(sys.argv) > 1 and sys.argv[1] != "tout" else list(LEXIQUE)
    ko = 0
    for nom in noms:
        dit, motif = LEXIQUE[nom]
        a, sr = studio._pocket(f"Aujourd'hui, parlons de {dit}, tout simplement.", voix)
        import soundfile as sf; sf.write("/tmp/pron/t.wav", a, sr)
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "/tmp/pron/t.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
        h = " ".join(s.text for s in m.transcribe(x, language="fr")[0]).lower()
        ok = re.search(motif, h, flags=re.I) is not None
        ko += not ok
        print(("OK  " if ok else "KO  ") + f"{nom:22s} → {dit:24s} | {h.strip()}")
    print(f"{len(noms) - ko}/{len(noms)} conformes")
