"""Build the listening page sounds/index.html from registry.json."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
reg = json.load(open(os.path.join(HERE, 'registry.json')))

ERA = {1: '16-bit style', 2: 'PS1 style', 3: 'GameCube style', 4: 'modern style'}
ZONES = [
    (1, 'Zone 1 · Billboard Meadow', '16-bit / N64 era. Simple chip tones made from basic waves: short, punchy, a bit beepy.'),
    (2, 'Zone 2 · PS1 Creek', 'PlayStation 1 era. Sounds like small, slightly crunchy recordings at half quality, with that big PS1 echo.'),
    (3, 'Zone 3 · Cel-shaded Seaside', 'GameCube era (Wind Waker). Bright, bouncy and cartoony: plucks, marimba and little chimes.'),
    (4, 'Zone 4 · Real 3D Hilltop', 'Today. Clean, layered, natural sounds with real space around them.'),
]
ORDER = ['coin', 'jump', 'land', 'step_grass', 'step_wood', 'step_stone', 'step_sand', 'step_wade', 'stomp', 'hit', 'splash', 'bounce']


def files(sid):
    m = reg[sid]
    f = {'mp3': sid + '.mp3'}
    if m['loop']:
        f['ogg'] = sid + '.ogg'
    return f


def item_for(sids, kind):
    m = reg[sids[0]]
    z = m['zone']
    label = m['label']
    if isinstance(z, int) and m['group'] not in ('amb', 'spot'):
        label = f"{label}, {ERA[z]}"
    if kind == 'walk':
        label += f" ({len(sids)} versions)"
    return dict(id=m['group'] + '_z%s' % z if kind == 'walk' else sids[0], label=label, desc=m['desc'], kind=kind,
                files=[files(s) for s in sids], zone=z, group=m['group'],
                pace=0.45 if 'wade' in m['group'] else 0.32)


sections = []
coins = [item_for([f'z{z}_coin'], 'one') for z in (1, 2, 3, 4)]
for z, title, style in ZONES:
    its, loops = [], []
    for g in ORDER:
        sids = sorted(s for s, m in reg.items() if m['zone'] == z and m['group'] == g)
        if not sids:
            continue
        its.append(item_for(sids, 'walk' if g.startswith('step') else 'one'))
    for s, m in sorted(reg.items()):
        if m['zone'] == z and m['group'] in ('amb', 'spot'):
            loops.append(item_for([s], 'loop' if m['loop'] else 'one'))
    loops.sort(key=lambda i: (i['group'] != 'amb', i['label']))
    sections.append(dict(key=f'z{z}', title=title, style=style, items=its, loops=loops))
gates = [item_for([s], 'one') for s in sorted(s for s, m in reg.items() if m['zone'] == 'gates')]
sections.append(dict(key='gates', title='Gate transformations', style='One sound for each time Pip changes into the next era\'s model.', items=gates, loops=[]))
fin = [item_for([s], 'one') for s in ('star_collect', 'level_clear', 'tip_bubble')]
fin.append(item_for(['spot_thornbug'], 'loop'))
sections.append(dict(key='fin', title='Finish, tips and Thornbugs', style='Used everywhere. The tip sound is kept soft because it plays often.', items=fin, loops=[]))

music = []
for f, name in (('pastoral-pixel', 'Pastoral Pixel'), ('unhurried-exploration', 'Unhurried Exploration'),
                ('golden-hour', 'Golden Hour'), ('pastoral-quiet', 'Pastoral Quiet')):
    if os.path.exists(os.path.join(OUT, 'music', f + '.mp3')):
        music.append(dict(id='music_' + f, label=name, desc='First minute of the track', kind='music',
                          files=[{'mp3': 'music/' + f + '.mp3'}]))

data = dict(coins=coins, sections=sections, music=music)
tpl = open(os.path.join(HERE, 'page_template.html')).read()
html = tpl.replace('/*DATA*/null', json.dumps(data, separators=(',', ':')))
open(os.path.join(OUT, 'index.html'), 'w').write(html)
n = len(coins) * 0 + sum(len(s['items']) + len(s['loops']) for s in sections) + len(music)
print('page written,', n, 'cards')
