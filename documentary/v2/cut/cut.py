#!/usr/bin/env python3
"""Puts the film together. The old ages stand in their own 4:3 beside the field notebook; today fills the whole width.
python3 cut/cut.py film.mp4 [--height 1080] [--crf 17] [--workers 4] [--frames 0,300,900 --out DIR (only these pictures)]"""
import argparse,json,os,subprocess,sys
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); V2=os.path.join(HERE,'..'); F=V2+'/out/film'
p=argparse.ArgumentParser(); p.add_argument('film',nargs='?'); p.add_argument('--height',type=int,default=1080); p.add_argument('--crf',type=int,default=17); p.add_argument('--workers',type=int,default=4); p.add_argument('--frames'); p.add_argument('--out'); p.add_argument('--part',help='first,last: only these seconds of the film'); p.add_argument('--missing',action='store_true',help='grey where a picture is not drawn yet'); p.add_argument('--pre',help='a folder with small quick pictures to stand in for those'); a=p.parse_args()
T=json.load(open(F+'/timeline.json')); NOTES=json.load(open(HERE+'/notes.json')); FPS=T['fps']; N=T['frames']; W,H,P=1920,1080,480
ease=lambda x:(lambda q:q*q*(3-2*q))(min(1.,max(0.,x)))
# ---- the states of the notebook and the cards
ST=[]; PAGE={}; CARD=[]; LIT={}   # LIT: when a card with a strip of photographs lights the next one
for q in T['shots']:
    i=q['id']
    if q['age']!='now':
        pg=NOTES['pages'][q['age']]; L=NOTES['shots'].get(i) or [[0,'','']]; PAGE[i]=[]
        for k,(u,h,x,*r) in enumerate(L): n=f'{i}-{k}'; ST.append(dict(name=n,kind='page',year=q['age'],machine=pg['machine'],pic=os.path.join(V2,(r[0] if r else NOTES['pics'].get(i,pg['pic']))),facts=[pg['facts'][z] for z in NOTES['facts'].get(i,range(len(pg['facts'])))],head=h,text=x)); PAGE[i].append((u,n))
    else:
        for k,(u,h,x,*r) in enumerate(NOTES['cards'].get(i,[])): n=f'{i}-{k}'; z=r.pop() if r and isinstance(r[-1],dict) else None; ST+=[dict(name=n+(f'-{y}' if y else ''),kind='card',head=h,text=x,**(dict(strip=os.path.join(V2,z['strip']),lit=v) if z else {})) for y,(_,v) in enumerate(z['lit'] if z else [(0,0)])]; LIT[n]=[(q['at']+w)/FPS for w,_ in z['lit'][1:]] if z else []; L=NOTES['cards'][i]; t0=(q['at']/FPS)+u*q['secs']; t1=(q['at']/FPS)+(L[k+1][0]*q['secs']-.25 if k+1<len(L) else q['secs']-.25); t1=(q['at']/FPS)+r[0]*q['secs'] if r else t1; CARD.append((n,t0,min(t1,t0+7.)))
say={l['id']:l for l in T['lines']}; d,c=NOTES['ends']['dawn'],NOTES['ends']['close']; first,last=T['lines'][0],T['lines'][-1]
ST+=[dict(name='title',kind='title',head=d[0],text=d[1]),dict(name='end',kind='end',head=c[0],text=c[1],small=c[2])]; CARD+=[('title',.9,first['at']+first['seconds']*.45),('end',last['at']+last['seconds']+.7,T['seconds']-.6)]
work=F+'/pages'; os.makedirs(work,exist_ok=True); json.dump(ST,open(work+'/states.json','w'))
if not os.environ.get('CUT_CHILD'): subprocess.run(['node',HERE+'/notebook.js',work+'/states.json',work],check=True)
_p={}
def pic(n):
    if n not in _p: _p[n]=np.asarray(Image.open(f'{work}/{n}.png').convert('RGBA'),np.float32)
    return _p[n]
def page(n): return pic(n)[:,:P+8,:3]
def seen(q,i):
    b=f"{F}/shots/{q['id']}/{i:05d}"
    for e in('.png','.jpg'):
        if os.path.exists(b+e): return Image.open(b+e).convert('RGB')
    if a.missing:
        if a.pre and not os.path.isdir(os.path.dirname(b)): b=f"{a.pre}/shots/{q['id']}/{i:05d}"
        ex=[f for f in sorted(os.listdir(os.path.dirname(b))) if f.endswith(('.png','.jpg'))] if os.path.isdir(os.path.dirname(b)) else []
        return Image.open(os.path.join(os.path.dirname(b),ex[min(len(ex)-1,i*len(ex)//q['n'])])).convert('RGB') if ex else Image.new('RGB',(1920,1080),(90,96,100))
    raise SystemExit(f'missing picture {b}')
def old(im): # dots stay sharp: first every dot becomes a block, then the blocks are fitted
    k=6 if im.width<=320 else 3; return np.asarray(im.resize((im.width*k,im.height*k),Image.NEAREST).resize((W-P,H),Image.BOX if im.width<=320 else Image.BILINEAR),np.float32)
grain=np.random.default_rng(3).uniform(-.9,.9,(H+64,W+64,1)).astype(np.float32)
order=[(q,i) for q in T['shots'] for i in range(q['n'])]; first_of={'puppet':'dim','drawn':'torch'}
def paint(k):
    q,i=order[k]; t=k/FPS; s=i/FPS; u=i/max(1,q['n']-1); x=np.empty((H,W,3),np.float32); im=seen(q,i)
    if q['age']!='now':
        x[:,P:]=old(im); L=PAGE[q['id']]; j=max(z for z,(v,_) in enumerate(L) if u>=v or z==0); g=page(L[j][1])
        if j>0: f=ease((u-L[j][0])*q['secs']/.22); g=page(L[j-1][1])*(1-f)+g*f
        if q['id'] in first_of and s<.55: # a new page is pushed in over the old one
            o=page(PAGE[first_of[q['id']]][-1][1]); e=round((P+8)*ease(s/.55)); z=o.copy(); z[:,:e]=g[:,P+8-e:]; g=z
        x[:,:P]=g[:,:P]; x[:,P-8:P]=(43,33,24)
    else:
        if im.size!=(W,H): im=im.resize((W,H),Image.LANCZOS)
        y=np.asarray(im,np.float32); r=np.random.default_rng(k).integers(0,64,2); y=y+grain[r[0]:r[0]+H,r[1]:r[1]+W]
        if q['id']=='follow' and s<1.25: # the notebook leaves and the picture opens
            e=ease(s/1.25); o=round(240*(1-e)); w=round(P*(1-e)); x[:]=0; x[:,o:]=y[:,:W-o]; g=page(PAGE['trail'][-1][1])
            if w>0: x[:,:w]=g[:,P-w:P]; x[:,max(0,w-8):w]=(43,33,24)
        else: x=y
        if q['id']=='close' and s<.6: b=T['shots'][T['shots'].index(q)-1]; f=ease(s/.6); x=np.asarray(seen(b,b['n']-1).resize((W,H)),np.float32)*(1-f)+x*f
    for n,t0,t1 in CARD:
        if t0<=t<t1:
            y=sum(t>=w-1e-6 for w in LIT.get(n,[])); c=pic(n+(f'-{y}' if y else '')); f=ease((t-t0)/(.7 if n in('title','end') else .3))*ease((t1-t)/(.6 if n in('title','end') else .3)); ys=np.where(c[:,:,3].any(1))[0]; xs=np.where(c[:,:,3].any(0))[0]; b=np.s_[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; al=c[b][:,:,3:]/255*f; x[b]=x[b]*(1-al)+c[b][:,:,:3]*al
    x=x*ease(t/1.0)*ease((T['seconds']-t-.10)/1.5); im=Image.fromarray(x.clip(0,255).astype(np.uint8))
    return im if a.height==H else im.resize((a.height*16//9,a.height),Image.LANCZOS)
def raw(k): return paint(k).tobytes()
if __name__=='__main__':
    if a.frames:
        os.makedirs(a.out,exist_ok=True)
        for k in map(int,a.frames.split(',')): paint(k).save(f'{a.out}/{k:05d}.jpg',quality=92)
        sys.exit()
    from multiprocessing import Pool
    K0,K1=(round(float(x)*FPS) for x in a.part.split(',')) if a.part else (0,N); h=a.height; ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{h*16//9}x{h}','-r',str(FPS),'-i','-','-ss',str(K0/FPS),'-t',str((K1-K0)/FPS),'-i',F+'/sound.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','slow' if h>=1080 else 'medium','-crf',str(a.crf),'-c:a','aac','-b:a','192k','-movflags','+faststart',a.film],stdin=subprocess.PIPE)
    with Pool(a.workers) as pool:
        from collections import deque
        ahead=deque()      # painting is faster than packing: never more than 48 finished pictures wait (6 MB each)
        for k in range(K0,K1):
            ahead.append(pool.apply_async(raw,(k,)))
            if len(ahead)>=48: ff.stdin.write(ahead.popleft().get())
        while ahead: ff.stdin.write(ahead.popleft().get())
    ff.stdin.close(); assert ff.wait()==0; print('film:',a.film,round(T['seconds'],1),'s')
