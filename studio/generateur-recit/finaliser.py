import json, sys, shutil, pathlib
sys.path.insert(0, '/home/claude/studio/aktior-studio')
from distribution.metadonnees import generer
R = pathlib.Path('/home/claude/studio/aktior-studio/studio'); OUT = pathlib.Path('/mnt/user-data/outputs/recit10'); OUT.mkdir(parents=True, exist_ok=True)
txt = ["AKTIOR — 10 vidéos au format « récit » — textes par plateforme", "Sources : à coller en PREMIER COMMENTAIRE sous chaque publication.", ""]
bilan = []
for sbf in sorted((R / 'storyboards').glob('recit-*.json')):
    nom = sbf.stem; sb = json.loads(sbf.read_text()); n = nom.split('-')[1]
    mp4 = R / 'productions' / nom / f'aktior-{nom}.mp4'; rap = json.loads((R / 'productions' / nom / 'rapport.json').read_text())
    court = nom.replace('recit-', '')
    shutil.copy(mp4, OUT / f'{court}.mp4'); shutil.copy(R / 'productions' / nom / 'couverture.png', OUT / f'{court}-couverture.png')
    m = generer(sb, nom)
    txt += ["=" * 78, f"{n}. {sb['titre']}", f"Fichiers : {court}.mp4 · {court}-couverture.png · durée {rap['duree_s']} s", "=" * 78, "",
            "--- YOUTUBE SHORTS : titre", m['youtube']['titre'], "", "--- YOUTUBE SHORTS : description", m['youtube']['description'], "",
            "--- INSTAGRAM : légende", m['instagram']['legende'], "", "--- INSTAGRAM / TIKTOK : premier commentaire", m['instagram'].get('premier_commentaire', ''), "",
            "--- TIKTOK : légende", m['tiktok']['legende'], "", "--- X", m['x']['texte'], "", ""]
    ok = all(rap[k] for k in ('duree_ok', 'format_ok', 'lufs_ok', 'crete_ok'))
    bilan.append((nom, rap['duree_s'], rap['lufs'], ok, max(v['ecart'] for v in rap['voix'].values()), sb['voix']['moteur'], sum(len(p.get('vues', [])) for p in sb['plans'])))
(OUT / 'textes-par-plateforme.txt').write_text("\n".join(txt))
for b in bilan: print(*b)
