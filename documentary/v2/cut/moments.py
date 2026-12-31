#!/usr/bin/env python3
"""For checking: the picture that stands on the screen at the middle of every phrase the narrator says.
python3 cut/moments.py words.json out.jpg [first line] [last line]     words.json: [[word, start, end], ...] in seconds of the whole reading"""
import json,os,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
V2=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); W=json.load(open(sys.argv[1])); V=json.load(open(V2+'/voice/voice.json')); T=json.load(open(V2+'/out/film/timeline.json')); a,b=(int(x) for x in sys.argv[3:5]); L=[]
for l in T['lines'][a-1:b]:
    s=V[l['id']]['starts']; e=s+l['seconds']; P=[]
    for w,t0,t1 in W:
        if s-.05<=t0<e:
            if P and t0-P[-1][2]<.30 and len(P[-1][0])<26: P[-1][0]+=' '+w; P[-1][2]=t1
            else: P.append([w,t0,t1])
    L+=[(p[0],l['at']+(p[1]+p[2])/2-s) for p in P]
D='/tmp/claude-0/s/426524549315/scratchpad/mom' if os.path.isdir('/tmp/claude-0') else V2+'/out/moments'; subprocess.run(['rm','-rf',D]); K=[round(t*T['fps']) for _,t in L]; subprocess.run([sys.executable,V2+'/cut/cut.py','--missing','--frames',','.join(map(str,K)),'--out',D]+sys.argv[5:],check=True)
c=4; w,h=480,270; o=Image.new('RGB',(c*w,(h+26)*((len(L)+c-1)//c)),(20,20,20)); d=ImageDraw.Draw(o); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17)
for i,((p,t),k) in enumerate(zip(L,K)): x,y=(i%c)*w,(i//c)*(h+26); o.paste(Image.open(f'{D}/{k:05d}.jpg').resize((w,h),3),(x,y+26)); d.text((x+4,y+3),p[:46],font=f,fill=(255,220,90))
o.save(sys.argv[2],quality=88)
