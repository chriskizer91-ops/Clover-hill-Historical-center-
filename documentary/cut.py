"""Puts the film together: pictures, small notes, words, sound.
  python3 cut.py <out folder> film.mp4 [--words] [--draft "text"] [--height 1080]
--words writes what the narrator says at the bottom. Without recordings in voice/ the narration is left silent."""
import sys, os, json, subprocess, argparse
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); GAME=os.path.join(HERE,'..','game','assets','sfx'); SR=48000
p=argparse.ArgumentParser(); p.add_argument('out'); p.add_argument('film'); p.add_argument('--words',action='store_true'); p.add_argument('--draft',default=''); p.add_argument('--height',type=int,default=1080); p.add_argument('--every',type=int,default=1); p.add_argument('--crf',type=int,default=19); p.add_argument('--sound',action='store_true',help='only make the sound'); p.add_argument('--workers',type=int,default=4); a=p.parse_args()
plan=json.load(open(os.path.join(a.out,'plan.json'))); FPS=plan['fps']; N=plan['frames']; H=a.height; W=H*16//9
notes=json.loads(subprocess.check_output(['node','-p',"JSON.stringify(Object.fromEntries(require('./film/shots.js').map(s=>[s.id,{note:s.note,place:s.place}])))"],cwd=HERE))
work=os.path.join(a.out,'cut'); os.makedirs(work,exist_ok=True)

# ---- the words on the picture, each a see-through picture of its own ----
cards=[]   # name, first second, last second, kind, texts
lines={l['id']:l for l in plan['lines']}
first=lines['ch-01']; cards.append(('title',.9,first['at']+1.9,'title',['Clover Hill','A natural history of game worlds']))
for s in plan['shots']:
    n=notes.get(s['id']); t0,t1=s['from']/FPS,s['to']/FPS
    if n.get('place'):   # the region's name first, then the note, if there is one
        m=t1-.15 if not n.get('note') else t0+(t1-t0)*.46
        cards.append(('place-'+s['id'],t0+.2,m,'place',n['place'])); t0=m+.1
    if n.get('note'): cards.append(('note-'+s['id'],t0+min(.3,(t1-t0)*.08),t1-min(.15,(t1-t0)*.06),'note',n['note']))
if a.words:
    for l in plan['lines']: cards.append(('say-'+l['id'],l['at'],l['at']+l['seconds']+.25,'say',[l['text']]))
last=lines['ch-18']; end0=last['at']+last['seconds']+.7
cards.append(('end',end0,plan['seconds']-.7,'end',['Clover Hill','NOIZY STUDIO PRODUCTIONS','Narrator: ElevenLabs AI voice “David”']))
if a.draft: cards.append(('draft',0,plan['seconds'],'draft',[a.draft]))
json.dump({'w':W,'h':H,'dir':os.path.abspath(work),'cards':[c for c in cards]},open(os.path.join(work,'cards.json'),'w'))
if not a.sound: subprocess.run(['node',os.path.join(HERE,'film','cards.js'),os.path.join(work,'cards.json')],check=True)

# ---- sound ----
def load(name,rate=1.0):
    f=name if os.path.isabs(name) else os.path.join(GAME,name)
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
T=int(plan['seconds']*SR); mix=np.zeros((T,2),np.float32)
def put(x,at,gain,fade=(0,0)):
    x=x*gain; n0,n1=int(fade[0]*SR),int(fade[1]*SR)
    if n0: x[:n0]*=np.linspace(0,1,n0)[:,None]
    if n1: x[-n1:]*=np.linspace(1,0,n1)[:,None]
    i=int(at*SR); j=max(0,-i); i=max(0,i); m=min(len(x)-j,T-i)
    if m>0: mix[i:i+m]+=x[j:j+m]
def loop(x,secs):
    n=int(secs*SR); return np.tile(x,(n//len(x)+1,1))[:n]
Z=lambda sid: 1 if sid in('open','pip1','paper','turn','mill1','run1') else 2 if sid in('pip2','gate1','creek','planks','cave','vox','run2') else 3 if sid in('pip3','gate2','sea','steps','ink','foam','flowers') else 4
BED={1:'amb_z1_meadow.mp3',2:'amb_z2_creek.mp3',3:'amb_z3_seaside.mp3',4:'amb_z4_hilltop.mp3'}
beds={k:load(v) for k,v in BED.items()}
beds={k:x*(.032/np.sqrt((x**2).mean())) for k,x in beds.items()}   # no region louder than another
runs=[]   # shots next to each other in the same region share one bed
for s in plan['shots']:
    z=Z(s['id'])
    if runs and runs[-1][0]==z: runs[-1][2]=s['to']/FPS
    else: runs.append([z,s['from']/FPS,s['to']/FPS])
for z,t0,t1 in runs:
    x=.35 if t1-t0<2 else .7; put(loop(beds[z],t1-t0+2*x),t0-x,.6,(x*1.6,x*1.6))
music=load('music_unhurried_exploration.mp3'); put(loop(music,plan['seconds']),0,.34,(1.5,3.5))
shot={s['id']:s for s in plan['shots']}
for sid,f,wait in(('gate1','gate_1_picture_to_voxels.mp3',.25),('gate2','gate_2_voxels_to_triangles.mp3',.4),('gate3','gate_3_triangles_to_real.mp3',.6)): put(load(f),shot[sid]['from']/FPS+(.15 if sid=='gate3' else .45)+wait,.6)
for sid,f,g in(('cave','spot_torch.mp3',.3),('mill4','spot_windmill.mp3',.5),('stones','spot_windmill.mp3',.6),('sea','spot_lighthouse.mp3',.35)):
    s=shot[sid]; L=(s['to']-s['from'])/FPS; put(loop(load(f),L+.6),s['from']/FPS-.3,g,(.5,.5))
for sid,z,ground in(('run1',1,'grass'),('run2',2,'grass'),('flowers',3,'sand'),('run4',4,'grass')):   # one step every 1.4 units at 6.4 units a second
    s=shot[sid]; t=s['from']/FPS+.1; k=0
    while t<s['to']/FPS-.1: put(load(f'z{z}_step_{ground}_{k%3+1}.mp3'),t,.4); t+=.218; k+=1
voice=np.zeros((T,2),np.float32); have=0
for l in plan['lines']:
    f=os.path.join(HERE,'voice',l['id']+'.wav')
    if os.path.exists(f):
        have+=1; x=load(f); i=int(l['at']*SR); m=min(len(x),T-i); voice[i:i+m]+=x[:m]
if have:   # the world steps back while somebody speaks
    e=np.abs(voice).max(1); n=int(.02*SR); e=np.array([e[i:i+n].max() for i in range(0,T,n)]); on=(e>.02).astype(np.float32)
    k=int(.35/.02); on=np.array([on[max(0,i-k//3):i+k].max() for i in range(len(on))]); g=np.empty_like(on); v=0
    for i,o in enumerate(on): v+=(o-v)*(.18 if o>v else .03); g[i]=1-.67*v
    mix*=np.interp(np.arange(T),np.arange(len(g))*n,g)[:,None].astype(np.float32)
    talk=np.abs(voice).max(1)>.02; db=lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9)
    print('voice above the world, line by line (dB):',', '.join(f"{l['id'][3:]} {db(voice[i0:i1])-db(mix[i0:i1]):.0f}" for l in plan['lines'] for i0,i1 in [(int(l['at']*SR),int((l['at']+l['seconds'])*SR))]))
mix+=voice
mix[:int(.8*SR)]*=np.linspace(0,1,int(.8*SR))[:,None]; mix[-int(2*SR):]*=np.linspace(1,0,int(2*SR))[:,None]
wav=os.path.join(work,'sound.wav'); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','loudnorm=I=-16:TP=-1.5:LRA=11:linear=true','-ar',str(SR),wav],input=mix.tobytes(),check=True)

if a.sound: print(wav); sys.exit()

# ---- picture ----
from PIL import Image
from multiprocessing import Pool
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
C=[]
for name,t0,t1,kind,_ in cards:
    im=Image.open(os.path.join(work,name+'.png')).convert('RGBA'); box=im.getchannel('A').getbbox()
    if box: q=np.asarray(im.crop(box),np.float32); C.append((t0,t1,.01 if kind=='draft' else min(.35,(t1-t0)*.2),box,q[:,:,:3],q[:,:,3:]/255))
order=[(s['id'],i) for s in plan['shots'] for i in range(s['to']-s['from'])]
def paint(k):
    sid,i=order[k]; t=k/FPS; im=Image.open(f"{a.out}/shots/{sid}/{i//a.every:05d}.jpg").convert('RGB')
    if im.size!=(W,H): im=im.resize((W,H),Image.NEAREST if im.width<=W//2 and W%im.width==0 else Image.LANCZOS)     # the PlayStation's dots stay clean squares
    x=np.asarray(im,np.float32).copy()
    for t0,t1,f,(x0,y0,x1,y1),rgb,al in C:
        if t0<=t<t1: g=al*ease((t-t0)/f)*ease((t1-t)/f); x[y0:y1,x0:x1]+=(rgb-x[y0:y1,x0:x1])*g
    x*=ease(t/1.0)*ease((plan['seconds']-t-.15)/1.4); return x.clip(0,255).astype(np.uint8).tobytes()
if __name__=='__main__':
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wav,'-c:v','libx264','-preset','medium' if H>=1080 else 'fast','-crf',str(a.crf),'-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',a.film],stdin=subprocess.PIPE)
    with Pool(a.workers) as pool:
        for b in pool.imap(paint,range(N),chunksize=8): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print('film:',a.film,f"{plan['seconds']} s, voice on {have} of {len(plan['lines'])} lines")
