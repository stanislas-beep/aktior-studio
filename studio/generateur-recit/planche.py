import sys, json, subprocess, pathlib, glob
sys.path.insert(0, '/home/claude/studio/aktior-studio/studio')
import studio as S
nom = sys.argv[1]
sb = json.load(open(f'/home/claude/studio/aktior-studio/studio/storyboards/{nom}.json'))
for p in sb['plans']:
    if p['gabarit'] == 'fin': continue
    ws = [w for w in S.colle(p['texte']).split(' ') if w not in ('?', ':', '!')]
    p['words'] = [{'w': w, 's': round(i * .36, 2)} for i, w in enumerate(ws)]; p['dur'] = len(ws) * .36 + .3
tl = S.Timeline(sb); ts = []
for p in sb['plans']:
    if p['gabarit'] == 'fin': continue
    for i, v in enumerate(p['vues']):
        d = p['t0'] if i == 0 else tl.quand(p, v['au'], v.get('delai', -.12))
        f = (tl.quand(p, p['vues'][i+1]['au'], p['vues'][i+1].get('delai', -.12)) if i + 1 < len(p['vues']) else p['t0'] + p['duree_plan'])
        ts.append(f - .08)
for f in glob.glob('/tmp/pl/*'): pathlib.Path(f).unlink()
pathlib.Path('/tmp/pl').mkdir(exist_ok=True)
for k, t in enumerate(ts):
    pathlib.Path(f'/tmp/pl/e{k:02d}.svg').write_text(S.image(tl, t))
    subprocess.run(['rsvg-convert', '-w', '300', f'/tmp/pl/e{k:02d}.svg', '-o', f'/tmp/pl/e{k:02d}.png'], check=True)
subprocess.run(f'cd /tmp/pl && montage e*.png -tile 10x -geometry +4+4 -background "#888" /tmp/pl_{nom}.png', shell=True, check=True)
print(nom, len(ts), 'vues')
