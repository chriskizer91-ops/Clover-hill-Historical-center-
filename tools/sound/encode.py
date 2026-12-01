"""Encode wav -> mp3 (all) + ogg (loops) into the sounds folder; make music previews."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
reg = json.load(open(os.path.join(HERE, 'registry.json')))


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


for sid, m in sorted(reg.items()):
    src = os.path.join(HERE, 'wav', sid + '.wav')
    st = m['ch'] == 2
    lo = m['sr'] < 30000
    br = ('64k' if lo else '96k') if not st else ('80k' if lo else '128k')
    if m['loop'] and not lo and st:
        br = '112k'
    run(['ffmpeg', '-y', '-i', src, '-c:a', 'libmp3lame', '-b:a', br, os.path.join(OUT, sid + '.mp3')])
    if m['loop']:
        run(['ffmpeg', '-y', '-i', src, '-c:a', 'libvorbis', '-q:a', '3', os.path.join(OUT, sid + '.ogg')])
    print('encoded', sid)

# music previews (first 60 s, faded) from What the Water Brings - read only source
MUS = '/home/claude/chriskizer91-ops/what-the-water-brings/music'
os.makedirs(os.path.join(OUT, 'music'), exist_ok=True)
for f in sorted(os.listdir(MUS)):
    if f.endswith('.mp3'):
        run(['ffmpeg', '-y', '-i', os.path.join(MUS, f), '-t', '60', '-af', 'afade=t=in:d=0.05,afade=t=out:st=56:d=4',
             '-c:a', 'libmp3lame', '-b:a', '96k', os.path.join(OUT, 'music', f)])
        print('music preview', f)
