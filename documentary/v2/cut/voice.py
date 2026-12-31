#!/usr/bin/env python3
"""Cuts one reading of the whole script into its lines, at the longest quiet place near the end of each.
python3 cut/voice.py take.mp3 "[second the 1st line ends, 2nd, ...]"      writes voice/<line>.wav and voice/voice.json. The recordings stay out of git."""
import json,os,subprocess,sys
import numpy as np
V2=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); SR=48000; IDS=[l['id'] for l in json.load(open(V2+'/script.json'))['lines']]
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32); ends=json.loads(sys.argv[2]); assert len(ends)==len(IDS)
n=480; e=20*np.log10(np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)])+1e-6); q=e<-42; runs=[]; s=None
for i,v in enumerate(list(q)+[False]):
    if v and s is None: s=i
    if not v and s is not None: runs.append((s/100,i/100)); s=None
cuts=[max((r for r in runs if r[1]>t-.6 and r[0]<t+.6),key=lambda r:r[1]-r[0]) for t in ends[:-1]]; assert min(b-a for a,b in cuts)>.4 and all(a[1]<b[0] for a,b in zip(cuts,cuts[1:]))
P=[0]+[(a+b)/2 for a,b in cuts]+[len(x)/SR]; os.makedirs(V2+'/voice',exist_ok=True); J={}; y=[x[int(a*SR):int(b*SR)] for a,b in zip(P,P[1:])]
def trim(z):
    m=np.array([np.abs(z[i:i+240]).max() for i in range(0,len(z)-240,240)])>.006; i=np.where(m)[0]; return max(0,i[0]*240-int(.03*SR)),min(len(z),i[-1]*240+int(.16*SR))
for k,(i,z) in enumerate(zip(IDS,y)):
    a,b=trim(z); z=z[a:b].copy(); f=int(.012*SR); z[:f]*=np.linspace(0,1,f); f=int(.05*SR); z[-f:]*=np.linspace(1,0,f); loud=np.sqrt((z[np.abs(z)>.01]**2).mean()); g=(.13/loud)**.7*min(1.,.9/max(np.abs(z).max()*(.13/loud)**.7,.9)); z=z*g
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','1','-ar',str(SR),'-i','-',f'{V2}/voice/{i}.wav'],input=z.astype(np.float32).tobytes(),check=True); J[i]=dict(seconds=round(len(z)/SR,3),starts=round(P[k]+a/SR,3))
json.dump(J,open(V2+'/voice/voice.json','w'),indent=1); print(' '.join(f"{i[3:]}:{v['seconds']:.1f}" for i,v in J.items()),'=',round(sum(v['seconds'] for v in J.values()),1))
