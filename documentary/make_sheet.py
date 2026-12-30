"""Writes the recording sheet from script.json:  python3 make_sheet.py   ->  clover-hill-recording-sheet.html
One file, no pictures in it on purpose: a chat assistant reads it as text."""
import json, os, html
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import timing
plan=timing.plan(); s=json.load(open('script.json')); V=s['voice']; L=plan['lines']; n=len(L); e=html.escape
CSSOF={'Opening':'sky','Billboard Meadow':'leaf','Gate one':'gate','PS1 Creek':'creek','Gate two':'gate','Cel-Shaded Seaside':'sea','Gate three':'gate','Real 3D Hilltop':'hill','Closing':'sky'}
def mmss(t): return f"{int(t//60)}:{int(t%60):02d}"
ASK=f"""Please record the narration in the attached file, clover-hill-recording-sheet.html. It has {n} short lines.

Use ElevenLabs with this exact voice: {V['name']}, voice ID {V['id']}. Do not use any other voice. If you cannot use that voice, stop and tell me why.

Follow the instructions inside the file. When you are done, give me one HTML file to download, called clover-hill-voices.html, with all {n} recordings stored inside it and labelled {L[0]['id']} to {L[-1]['id']}. In your reply, tell me which voice and settings were really used, and anything you could not check."""
rows=[]; part=None
for l in L:
    if l['part']!=part:
        if part: rows.append('</section>')
        part=l['part']; rows.append(f'<section class="{CSSOF[part]}"><h3>{e(part)}</h3>')
    rows.append(f'''<article id="{l['id']}" data-line="{l['id']}">
<header><b>{l['id']}</b> <span>{e(l['title'])}</span> <small>in the film at {mmss(l['at'])}, about {round(l['seconds'])} seconds</small></header>
<blockquote class="text">{e(l['text'])}</blockquote>
<p class="how">Mood, not spoken: {e(l['say'])}</p>
<p class="file">Name if saved on its own: {l['id']}.mp3</p>
</article>''')
rows.append('</section>')
example=f'''<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Clover Hill voices</title></head>
<body>
<h1>Clover Hill voices</h1>
<p>Voice: THE NAME AND ID THAT WERE REALLY USED</p>

<figure>
  <figcaption>{L[0]['id']}: {e(L[0]['text'])}</figcaption>
  <audio controls data-line="{L[0]['id']}" src="data:audio/mpeg;base64,PUT THE WHOLE MP3 HERE"></audio>
</figure>

(the same block for every line, {L[1]['id']} to {L[-1]['id']})

</body>
</html>'''
data=json.dumps({'voice_id':V['id'],'return_file':'clover-hill-voices.html','audio':'mp3, 44100 Hz, 128 kbps, mono or stereo','lines':[{'line':l['id'],'save_as':l['id']+'.mp3','text':l['text']} for l in L]},ensure_ascii=False,indent=1).replace('</','<\\/')
page=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Clover Hill recording sheet</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;600;700;800&display=swap');
:root{{color-scheme:light}}*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:#8fd0ff;color:#2b2118;font:500 17px/1.5 'Baloo 2',system-ui,sans-serif}}
main{{max-width:820px;margin:0 auto;padding:28px 16px 64px}}
h1{{font-size:clamp(34px,8vw,50px);line-height:1.05;margin:0 0 8px;font-weight:800}}h2{{font-size:28px;line-height:1.15;margin:0 0 10px;font-weight:800}}h3{{font-size:22px;margin:0 0 12px;font-weight:800}}
.card,article{{background:#fffaf0;border:3px solid #2b2118;border-radius:20px;box-shadow:0 5px 0 #2b2118;padding:18px 20px;margin:22px 0}}
section{{border:3px solid #2b2118;border-radius:26px;padding:16px;margin:22px 0}}section article{{margin:0 0 16px;box-shadow:0 3px 0 #2b2118}}section article:last-child{{margin-bottom:4px}}
.sky{{background:#cdeaff}}.leaf{{background:#a9dc7f}}.creek{{background:#d99a63}}.sea{{background:#4fb2ee}}.hill{{background:#7fc06a}}.gate{{background:#d9d5cb}}
ol,ul{{padding-left:24px;margin:8px 0}}li{{margin:6px 0}}p{{margin:8px 0}}p,li{{overflow-wrap:anywhere}}
article header{{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline}}article header b{{background:#ffd23f;border:2px solid #2b2118;border-radius:10px;padding:0 9px;font-size:19px}}article header span{{font-weight:700;font-size:19px}}article header small{{font-size:14px}}
blockquote{{margin:12px 0;font-size:22px;line-height:1.35;font-weight:700}}.how{{font-size:16px}}.file{{font-size:16px;font-weight:700}}
pre{{background:#2b2118;color:#fffaf0;border-radius:14px;padding:14px 16px;white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.5 ui-monospace,Menlo,Consolas,monospace;margin:12px 0}}
button{{font:700 18px 'Baloo 2',sans-serif;min-height:48px;padding:6px 22px;border-radius:14px;border:3px solid #2b2118;background:#4caf50;color:#fff;box-shadow:0 4px 0 #2b2118;cursor:pointer}}button:focus-visible{{outline:3px solid #0b5d63;outline-offset:3px}}
a{{color:#0b4f8a}}
</style>
</head>
<body>
<main>
<h1>Clover Hill recording sheet</h1>
<p>The narration for a two-minute film: {n} lines, one voice.</p>

<div class="card" id="for-christopher">
<h2>What you do</h2>
<ol>
<li>In ChatGPT, connect the ElevenLabs app and sign in.</li>
<li>Attach this file and paste the message below.</li>
<li>Bring the file it gives you, <b>clover-hill-voices.html</b>, back to Claude.</li>
</ol>
<pre id="ask">{e(ASK)}</pre>
<button id="copy" type="button">Copy the message</button>
<p>If ChatGPT can't use this voice, don't accept a different one. Make the {n} lines yourself on the <a href="{V['link']}">voice's own page</a>, save each under the name written beside it, and send Claude those files instead.</p>
</div>

<div class="card" id="for-the-assistant">
<h2>Instructions for the assistant making the recordings</h2>
<p>This part is for you, the assistant. The card above is for the person.</p>
<p><b>Voice.</b> ElevenLabs, the voice called {V['name']}, voice ID <b>{V['id']}</b> ({V['link']}). Other voices share that name, so go by the ID. Use it for every line and no other. If the voice only has to be added to the person's own voices first, tell them how and wait. If it can't be used at all, stop and say so. Never switch to another voice, to a built-in voice, or to silent placeholder files.</p>
<p><b>Settings.</b> The same for every line, so that they match: model Eleven Multilingual v2, stability 50%, similarity 75%, style 0%, speaker boost on, speed 0.95. If a setting is not offered, leave it at its default.</p>
<ul>
<li>Make <b>{n} separate recordings</b>, one for each line below. Do not join them.</li>
<li>Send only the words in the large text to the voice. The line number, the title and the mood are never sent and never spoken. If you make more than one take, use the mood to choose: a calm, warm nature documentary, never hurried, never like an advert.</li>
<li>Three dots are a natural pause. Do not use pause tags and do not add silence: longer pauses are made later, in the film.</li>
<li>The times in the film are for information. A line may be shorter or longer.</li>
<li>Voice only: no music, no effects, no spoken introduction.</li>
<li>MP3, 44100 Hz, 128 kbps, mono or stereo.</li>
</ul>
<p><b>What to give back.</b> One HTML file called <b>clover-hill-voices.html</b> that holds all {n} recordings inside itself. Separate MP3 files are not needed. Each recording goes in an audio element that carries its line number in <b>data-line</b>, with the complete MP3 as a base64 data address. Do not link to files on a server: such links stop working. The file will be 2 to 4 MB, so build it with code from the saved MP3s, never by typing out or shortening the audio. It must look like this:</p>
<pre id="example">{e(example)}</pre>
<p><b>Before you hand it over, check with code:</b> there are {n} audio elements, {L[0]['id']} to {L[-1]['id']}, each once; each one decodes and lasts more than a second; no two are the same; none of the example's placeholder words are left in the file.</p>
<p><b>If only some lines worked,</b> give back the file with those and list the missing numbers. The rest can follow in a second file made the same way.</p>
<p><b>In your reply,</b> name the voice and the settings that were really used, and say what you could not check, such as listening to the result.</p>
</div>

<h2>The lines</h2>
{chr(10).join(rows)}
</main>
<script type="application/json" id="recording-list">
{data}
</script>
<script>
{{
const b=document.getElementById('copy'),t=document.getElementById('ask');
b.addEventListener('click',async()=>{{
  let ok=false;
  try{{await navigator.clipboard.writeText(t.textContent);ok=true}}catch(x){{const r=document.createRange(),s=getSelection();r.selectNodeContents(t);s.removeAllRanges();s.addRange(r);try{{ok=document.execCommand('copy')}}catch(y){{}}}}
  b.textContent=ok?'Copied':'Hold your finger on the text to copy it';
}});
}}
</script>
</body>
</html>
'''
open('clover-hill-recording-sheet.html','w').write(page); print('clover-hill-recording-sheet.html',len(page)//1024,'KB',n,'lines')
