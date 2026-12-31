#!/usr/bin/env python3
"""The sound of the film. Everything but the narrator goes through the sound chip of its age:
  1993  11,025 samples a second, 8 bits, one ear     1995  22,050, squeezed to 4 bits (ADPCM)     2002  32,000, both ears     today  as it is
python3 cut/sound.py      reads out/film/timeline.json and voice/, writes out/film/sound.wav"""
import json,os,subprocess,sys
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); V2=HERE+'/..'; SFX=V2+'/../../game/assets/sfx/'; SR=48000
T=json.load(open(V2+'/out/film/timeline.json')); S=json.load(open(V2+'/script.json')); MARK=S.get('marks',{}); N=int(T['seconds']*SR); shot={q['id']:q for q in T['shots']}; A=lambda i:shot[i]['at']/T['fps']; L=lambda i:shot[i]['secs']; W=lambda i,u:A(i)+u*L(i)
def ff(args,data=None): return subprocess.run(['ffmpeg','-v','error']+args,input=data,capture_output=True,check=True).stdout
_c={}
def load(f):
    if f not in _c: _c[f]=np.frombuffer(ff(['-i',SFX+f,'-f','f32le','-ac','2','-ar',str(SR),'-']),np.float32).reshape(-1,2).copy()
    return _c[f].copy()
def chip(x,age):
    raw=x.astype(np.float32).tobytes(); I=['-f','f32le','-ac','2','-ar',str(SR),'-i','-']
    if age=='1993':
        y=np.frombuffer(ff(I+['-f','f32le','-ac','1','-ar','11025','-'],raw),np.float32); k=.9/max(np.abs(y).max(),1e-6); r=np.random.default_rng(1).uniform(-.5,.5,len(y)); y=(np.round(y*k*127+r*.6)/127/k).astype(np.float32); o=ff(['-f','f32le','-ac','1','-ar','11025','-i','-','-f','f32le','-ac','2','-ar',str(SR),'-'],y.tobytes())
    elif age=='1995': w=ff(I+['-c:a','adpcm_ima_wav','-ar','22050','-f','wav','-'],raw); o=ff(['-f','wav','-i','-','-f','f32le','-ac','2','-ar',str(SR),'-'],w)
    elif age=='2002': w=ff(I+['-f','s16le','-ac','2','-ar','32000','-'],raw); o=ff(['-f','s16le','-ac','2','-ar','32000','-i','-','-f','f32le','-ac','2','-ar',str(SR),'-'],w)
    else: return x
    y=np.frombuffer(o,np.float32).reshape(-1,2); z=np.zeros_like(x); n=min(len(x),len(y)); z[:n]=y[:n]; return z
world=np.zeros((N,2),np.float32); rng=np.random.default_rng(7)
def put(x,at,g=1.,fi=0.,fo=0.):
    x=x*g; a,b=int(fi*SR),int(fo*SR)
    if a: x[:a]*=np.linspace(0,1,a)[:,None]
    if b: x[-b:]*=np.linspace(1,0,b)[:,None]
    i=int(at*SR); j=max(0,-i); i=max(0,i); m=min(len(x)-j,N-i)
    if m>0: world[i:i+m]+=x[j:j+m]
def loop(f,secs):
    x=load(f) if isinstance(f,str) else f; n=int(secs*SR); return np.tile(x,(n//len(x)+1,1))[:n].copy()
def curve(P): # loudness through (second, value) points
    return np.interp(np.arange(N)/SR,[p[0] for p in P],[p[1] for p in P]).astype(np.float32)[:,None]
def steps(kind,times,g=.36):
    for i,t in enumerate(times): put(load(f'{kind}_{i%3+1}.mp3'),t,g*rng.uniform(.85,1.1))
def every(a,b,d): return np.arange(a,b,d)
def seen(i): return i in shot
# ---- the places, no one louder than another
BED={'1993':'amb_z1_meadow.mp3','1995':'amb_z2_creek.mp3','2002':'amb_z3_seaside.mp3','now':'amb_z4_hilltop.mp3'}; bed={k:(lambda x:x*(.032/np.sqrt((x**2).mean())))(load(f)) for k,f in BED.items()}; runs=[]
for q in T['shots']:
    t0,t1=q['at']/T['fps'],(q['at']+q['n'])/T['fps']
    if runs and runs[-1][0]==q['age']: runs[-1][2]=t1
    else: runs.append([q['age'],t0,t1])
hush=np.ones((N,1),np.float32)
def quiet(a,b,k,i=.12,o=.5): # the world holds its breath
    global hush
    hush=np.minimum(hush,curve([(0,1),(a,1),(a+i,k),(b,k),(b+o,1),(T['seconds'],1)]))
m=dict(strips=(.33,.78),painter=.60,noise=(.35,.62)); m.update({k:v for k,v in {'strips':(MARK.get('strips',{}).get('stop'),MARK.get('strips',{}).get('go')),'painter':MARK.get('painter',{}).get('paint'),'noise':(MARK.get('noise',{}).get('a'),MARK.get('noise',{}).get('b'))}.items() if (v if not isinstance(v,tuple) else all(z is not None for z in v))})
quiet(W('strips',m['strips'][0]),W('strips',m['strips'][1]),.10); quiet(A('painter')+.02,W('painter',m['painter']),.12,.02,.9)
for age,t0,t1 in runs: x=.25 if t1-t0<3 else .5; put(loop(bed[age],t1-t0+2*x),t0-x,.62,x*1.6,x*1.6)
world*=hush
# ---- what makes a noise in the pictures
def ticks(a,b,rate,g): # a brush: a tiny soft click for every stroke we can follow
    t=a
    while t<b:
        n=int(.012*SR); e=np.exp(-np.arange(n)/(.0022*SR)); f=rng.uniform(1500,2600); x=(np.sin(2*np.pi*f*np.arange(n)/SR)*.6+rng.normal(size=n)*.35)*e; p=rng.uniform(.35,.65); put(np.stack([x*(1-p),x*p],1).astype(np.float32),t,g*rng.uniform(.6,1)); t+=rng.uniform(.7,1.3)/rate(min(1,(t-a)/(b-a)))
a,b=(W('strips',u) for u in m['strips']); steps('z1_step_grass',every(A('strips')+.2,a-.05,.571),.30); steps('z1_step_grass',every(b+.2,A('strips')+L('strips')-.1,.571),.30); ticks(a+.09*(b-a),b,lambda u:9+16*u,.050)
steps('z1_step_grass',every(A('dim')+.1,A('dim')+L('dim')-.1,8/35),.26); c=MARK.get('eight',{}).get('cut',.51); put(loop('spot_windmill.mp3',L('eight')*(1-c)+.2),W('eight',c)-.1,.30,.2,.4)
def ring(i,f,u,g): put(load(f),W(i,u),g)
mk=lambda i,k,d:MARK.get(i,{}).get(k,d)
ring('puppet','gate_1_picture_to_voxels.mp3',mk('puppet','ring',.08),.55); r0=mk('puppet','run',.83); steps('z2_step_grass',every(W('puppet',r0)+.15,A('puppet')+L('puppet')-.05,.218),.30)
ticks(A('painter')+.4,W('painter',m['painter']),lambda u:7+22*u,.045); put(loop('spot_waterfall_ps1.mp3',L('painter')*(1-m['painter'])+.6),W('painter',m['painter'])-.1,.30,.8,.5)
v=15.8/((.62-.09)*L('swim')); steps('z2_step_wood',every(W('swim',.105),W('swim',.60),1.396/v),.38); put(loop('spot_waterfall_ps1.mp3',L('swim')+.4),A('swim')-.2,.22,.3,.3)
steps('z2_step_stone',every(W('torch',.05),W('torch',.80),.36),.26); put(loop('spot_torch.mp3',L('torch')+.4)*np.linspace(.35,1,int((L('torch')+.4)*SR))[:,None],A('torch')-.1,.27,.2,.5)
ring('drawn','gate_2_voxels_to_triangles.mp3',mk('drawn','ring',.07),.55); put(load('z3_jump.mp3'),W('drawn',.395),.22); put(load('z3_land.mp3'),W('drawn',.395)+.42,.25)
v=.3103; steps('z3_step_sand',every(A('trail')+.1,A('trail')+L('trail')-.05,v),.30)
ring('follow','gate_3_triangles_to_real.mp3',.04,.40)
# the grain is a hiss, and it goes when the grain goes
n=int((W('noise',m['noise'][1])-A('noise')+.3)*SR); h=rng.normal(size=(n,2)).astype(np.float32); h=h-np.roll(h,1,0)*.55; tt=np.arange(n)/SR+A('noise'); h*=np.interp(tt,[A('noise'),A('noise')+.05,W('noise',m['noise'][0]),W('noise',m['noise'][1])],[0,1,1,0])[:,None]; put(h,A('noise'),.008)
put(loop('spot_thornbug.mp3',L('blades')),A('blades'),.14,.5,.5); put(loop('spot_windmill.mp3',L('tower')+.6),A('tower')-.3,.55,.4,.5); put(loop('spot_windmill.mp3',L('close')*.7),W('close',.3),.26,2.5,1.5); steps('z4_step_grass',every(A('dawn')+1.2,A('dawn')+L('dawn')*.5,.62),.10)
music=loop('music_unhurried_exploration.mp3',T['seconds'])*.34*(.55+.45*hush); k=int(1.5*SR); music[:k]*=np.linspace(0,1,k)[:,None]; world+=music
# ---- every age through its own chip, with a short overlap at the seams
out=np.zeros_like(world)
for i,(age,t0,t1) in enumerate(runs):
    o=.04; i0,i1=max(0,int((t0-o)*SR)),min(N,int((t1+o)*SR)); y=chip(world[i0:i1],age).copy(); w=np.ones(len(y),np.float32); n=int(2*o*SR)
    if i>0: w[:n]=np.sqrt(np.linspace(0,1,n))
    if i<len(runs)-1: w[-n:]=np.sqrt(np.linspace(1,0,n))
    out[i0:i1]+=y*w[:,None]
# ---- the narrator, and the world steps back while he speaks
voice=np.zeros((N,2),np.float32)
for l in T['lines']:
    x=np.frombuffer(ff(['-i',V2+'/voice/'+l['id']+'.wav','-f','f32le','-ac','2','-ar',str(SR),'-']),np.float32).reshape(-1,2); i=int(l['at']*SR); n=min(len(x),N-i); voice[i:i+n]+=x[:n]
n=int(.02*SR); e=np.abs(voice).max(1); e=np.array([e[i:i+n].max() for i in range(0,N,n)]); on=(e>.02).astype(np.float32); k=int(.35/.02); on=np.array([on[max(0,i-k//3):i+k].max() for i in range(len(on))]); g=np.empty_like(on); q=0
for i,o in enumerate(on): q+=(o-q)*(.18 if o>q else .03); g[i]=1.35*(1-.62*q)
out*=np.interp(np.arange(N),np.arange(len(g))*n,g)[:,None].astype(np.float32); db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('voice above the world (dB):',' '.join(f"{l['id'][3:]}:{db(voice[i0:i1])-db(out[i0:i1]):.0f}" for l in T['lines'] for i0,i1 in [(int(l['at']*SR),int((l['at']+l['seconds'])*SR))]))
out+=voice; k=int(.8*SR); out[:k]*=np.linspace(0,1,k)[:,None]; k=int(2.6*SR); out[-k:]*=np.linspace(1,0,k)[:,None]
ff(['-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','loudnorm=I=-16:TP=-1.5:LRA=11:linear=true','-ar',str(SR),V2+'/out/film/sound.wav'],out.tobytes()); print('sound:',round(N/SR,1),'s')
