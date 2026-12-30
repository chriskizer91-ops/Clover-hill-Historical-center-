"""Writes the plan as a page with a real picture of every shot:  python3 make_plan.py out/draft   ->  plan/index.html"""
import json, os, sys, html, subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.abspath(sys.argv[1]); os.chdir(HERE)
p=json.load(open(os.path.join(OUT,'plan.json'))); FPS=p['fps']; e=html.escape
info=json.loads(subprocess.check_output(['node','-p',"JSON.stringify(Object.fromEntries(require('./film/shots.js').map(s=>[s.id,{note:s.note,place:s.place}])))"]))
os.makedirs('plan/img',exist_ok=True)
AT={'open':.55,'paper':.97,'turn':.95,'mill1':.2,'gate1':.47,'gate2':.6,'gate3':.6,'ink':.55,'foam':.97,'flowers':.38,'planks':.45,'end':.5,'far':.5,'woods':.05,'run4':.6}   # the moment that says most
small={'pip2','gate1','creek','planks','cave','vox','run2'}
for s in p['shots']:
    n=s['to']-s['from']; i=min(n-1,int(n*AT.get(s['id'],.5))); src=f"{OUT}/shots/{s['id']}/{i:05d}.jpg"
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vf','scale=960:540:flags='+('neighbor' if s['id'] in small else 'lanczos'),'-q:v','4',f"plan/img/{s['id']}.jpg"],check=True)
subprocess.run(['ffmpeg','-v','error','-y']+sum([['-i',f'plan/img/pip{k}.jpg'] for k in(1,2,3,4)],[])+['-filter_complex',';'.join(f'[{i}]crop=360:500:290:30[c{i}]' for i in range(4))+';[c0][c1][c2][c3]hstack=4','-q:v','3','plan/img/four.jpg'],check=True)
t=lambda f:f"{int(f/FPS//60)}:{int(f/FPS%60):02d}"
GROUPS=[('Opening','sky',['ch-01','ch-02'],''),
('Billboard Meadow','leaf',['ch-03','ch-04','ch-05'],'A world of paper cut-outs: 105 flat cards standing on one slab of grass.'),
('PS1 Creek','creek',['ch-06','ch-07','ch-08','ch-09'],'Real ground at last, drawn small and blown up into square dots. It shivers, its planks bend, and its light is paint.'),
('Cel-Shaded Seaside','sea',['ch-10','ch-11','ch-12','ch-13'],'Real 3D that wants to be a cartoon. Hard-edged light, ink made from a hidden second copy, a sea that is one flat sheet.'),
('Real 3D Hilltop','hill',['ch-14','ch-15','ch-16','ch-17'],'Today: heavy sculptures pressed into pictures, live shadows, and a strict budget of about 1.5 million triangles a picture.'),
('Closing','sky',['ch-18'],'')]
lines={l['id']:l for l in p['lines']}; shots={}
for s in p['shots']: shots.setdefault(s['line'],[]).append(s)
bands=[]; bar=[]
for name,cls,ids,lead in GROUPS:
    a=shots[ids[0]][0]['from']; b=shots[ids[-1]][-1]['to']; bar.append(f'<span class="{cls}" style="flex:{b-a}"><b>{e(name)}</b><i>{round((b-a)/FPS)} s</i></span>')
    out=[]
    for i in ids:
        l=lines[i]; figs=''.join(f'<figure><img src="img/{s["id"]}.jpg" alt="{e(info[s["id"]]["note"][0] if info[s["id"]].get("note") else l["title"])}" width="960" height="540" loading="lazy"><figcaption>'+(f'<b>{e(info[s["id"]]["note"][0])}</b>'+(f' {e(info[s["id"]]["note"][1])}' if len(info[s["id"]]["note"])>1 else '') if info[s["id"]].get('note') else (f'<b>{e(info[s["id"]]["place"][0])}</b> {e(info[s["id"]]["place"][1])}' if info[s["id"]].get('place') else '<b>Title</b>' if s['id']=='open' else '<b>NOIZY STUDIO PRODUCTIONS</b>'))+'</figcaption></figure>' for s in shots[i])
        out.append(f'<article><header><time>{t(l["at"]*FPS)}</time><q>{e(l["text"])}</q></header><div class="figs n{min(len(shots[i]),4)}">{figs}</div></article>')
    bands.append(f'<section class="{cls}"><div class="in"><h2>{e(name)}</h2>'+(f'<p class="lead">{e(lead)}</p>' if lead else '')+''.join(out)+'</div></section>')
TABLE=[('Billboard Meadow','Flat paintings on 2 triangles each, always turned to face you','Flipbook: 2 drawings for a run, 3 for a spinning coin','Painted into the pictures. A soft dark dot is the only shadow'),
('PS1 Creek','Solid ground of triangles. Corners snap to whole pixels, pictures bend, 32,768 colours with a fine speckle','Flipbook again: 4 whole block models of Pip, swapped','Worked out once and stored as colour in the corners of the rock'),
('Cel-Shaded Seaside','Flat-coloured triangles, with a bigger black copy turned inside out for the ink line','24 bones. Eyes are 8 drawings, swapped. Grass parts, flowers grow','3 shades with hard edges'),
('Real 3D Hilltop','Sculpted at millions of triangles, then pressed into pictures on a light model. Far trees are flat pictures','The same 24 bones, 7 layers of fur, one wind for every blade','Live shadows from the sun, glow, mist, soft dark in the corners')]
rows=''.join('<tr>'+''.join(f'<{"th scope=row" if k==0 else "td"}>{e(c)}</{"th" if k==0 else "td"}>' for k,c in enumerate(r))+'</tr>' for r in TABLE)
page=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Clover Hill film plan</title>
<meta name="claude:search" content="Storyboard and script for a two-minute nature documentary filmed inside the game Clover Hill. Shows every shot with a real still, the narration line and its time, plus a table comparing how four eras of game graphics draw, move and light their worlds. Bright storybook look with full-width colour bands. Also called a shot list or film plan.">
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;600;700;800&display=swap');
:root{{color-scheme:light;--ink:#2b2118;--paper:#fffaf0}}*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:#8fd0ff;color:var(--ink);font:500 17px/1.5 'Baloo 2',system-ui,sans-serif;overflow-x:clip}}
.in{{max-width:1160px;margin:0 auto;padding:clamp(28px,4vw,56px) max(16px,4vw)}}
h1{{font-size:clamp(36px,6vw,52px);line-height:1.05;margin:0 0 6px;font-weight:800}}h2{{font-size:clamp(30px,4.6vw,42px);line-height:1.08;margin:0;font-weight:800}}
p{{margin:8px 0;max-width:68ch}}.lead{{font-size:19px;margin:6px 0 0}}img{{display:block;width:100%;height:auto}}
.four{{border:4px solid var(--ink);border-radius:22px;overflow:hidden;box-shadow:0 6px 0 var(--ink);margin:20px 0 10px}}
.names{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;text-align:center;font-weight:700;line-height:1.2}}.names small{{display:block;font-size:14px;font-weight:600}}
.bar{{display:flex;border:3px solid var(--ink);border-radius:16px;overflow:hidden;margin:26px 0 0}}.bar span{{padding:8px 6px;text-align:center;border-left:3px solid var(--ink);line-height:1.15}}.bar span:first-child{{border-left:0}}.bar b{{display:block;font-size:14px;overflow:hidden}}.bar i{{font-style:normal;font-size:14px}}
.sky{{background:#cdeaff}}.leaf{{background:#a9dc7f}}.creek{{background:#e2a673}}.sea{{background:#58b8f0}}.hill{{background:#86c670}}
section{{border-top:4px solid var(--ink)}}
article{{margin:26px 0 0}}article header{{display:flex;gap:14px;align-items:baseline;margin-bottom:12px}}time{{background:#ffd23f;border:2px solid var(--ink);border-radius:10px;padding:0 10px;font-weight:800;flex:none}}q{{font-size:clamp(20px,2.6vw,25px);line-height:1.3;font-weight:700;quotes:none}}
.figs{{display:grid;gap:14px;grid-template-columns:repeat(2,minmax(0,1fr))}}.n1{{grid-template-columns:minmax(0,1fr)}}.n4{{grid-template-columns:repeat(4,minmax(0,1fr))}}
figure{{margin:0;background:var(--paper);border:3px solid var(--ink);border-radius:16px;overflow:hidden}}figcaption{{padding:8px 14px 10px;font-size:16px;line-height:1.3}}figcaption b{{font-weight:800}}
.how{{background:var(--paper)}}table{{width:100%;border-collapse:collapse;margin-top:18px}}th,td{{text-align:left;vertical-align:top;padding:12px 14px 12px 0;border-top:2px solid rgba(43,33,24,.2);font-size:16px;line-height:1.35;font-weight:500}}thead th{{font-weight:800;border-top:0}}tbody th{{font-weight:800;font-size:18px;width:19%}}
.next{{background:#ffd23f}}.next ol{{padding-left:24px;max-width:70ch}}.next li{{margin:8px 0}}
@media(max-width:700px){{.n4{{grid-template-columns:repeat(2,minmax(0,1fr))}}.n2,.n3{{grid-template-columns:minmax(0,1fr)}}.bar{{display:none}}thead{{display:none}}tr{{display:block;padding:14px 0;border-top:2px solid rgba(43,33,24,.2)}}tbody th,td{{display:block;width:auto;border:0;padding:3px 0}}td::before{{font-weight:800;display:block}}td:nth-of-type(1)::before{{content:'How it is drawn'}}td:nth-of-type(2)::before{{content:'How it moves'}}td:nth-of-type(3)::before{{content:'Light'}}}}
</style>
</head>
<body>
<header class="in">
<h1>Clover Hill film plan</h1>
<p class="lead">A nature documentary, {round(p['seconds']/60*2)/2:g} minutes long, that follows one small fox through four ages of video games. {len(p['lines'])} lines of narration over {len(p['shots'])} shots, every picture filmed inside the game.</p>
<div class="four"><img src="img/four.jpg" alt="The same portrait of Pip four times: flat picture, blocks, cartoon, sculpted" width="1440" height="500"></div>
<div class="names"><span>Flat picture<small>2 triangles</small></span><span>Blocks<small>7,282 cubes</small></span><span>Cartoon<small>2,894 triangles</small></span><span>Sculpted<small>92,993 triangles</small></span></div>
<div class="bar">{''.join(bar)}</div>
</header>
<section class="how"><div class="in"><h2>How each region is built</h2>
<table><thead><tr><th>Region</th><th>How it is drawn</th><th>How it moves</th><th>Light</th></tr></thead><tbody>{rows}</tbody></table></div></section>
{''.join(bands)}
<section class="next"><div class="in"><h2>What is missing</h2>
<p class="lead">Only the voice. Times here are a careful guess; the real recordings set the final ones, and every shot stretches to fit.</p>
<ol><li>The 18 lines get recorded with your ElevenLabs voice.</li><li>The recordings drop into their places by their numbers, ch-01 to ch-18.</li><li>The film is drawn again at full size, 1080p.</li></ol></div></section>
</body>
</html>
'''
open('plan/index.html','w').write(page); print('plan/index.html',sum(os.path.getsize('plan/img/'+f) for f in os.listdir('plan/img'))//1024,'KB of pictures')
