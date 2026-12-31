"""The game program: puts the valley, Pip, the Thornbug, lights and sky into the ordering table, sixty lines of maths instead of an engine."""
import sys, os, math, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../shared']
import psx, vram, art, world, pip, bug
from psx import TEX,SEMI,TWO,RAW,FLAT,NOFADE
from actors import pose, mix, META
U=256; ORG=np.array([0,0,-111.]); CH=1024                                      # whole units to a game unit: world, and characters
SKY=4096                                                                       # slots behind all depths
def lookat(eye,at,roll=0.):
    f=np.array(at,float)-np.array(eye,float); f/=np.linalg.norm(f); r=np.cross(f,(0,1,0)); r/=np.linalg.norm(r); d=np.cross(f,r); R=np.stack([r,d,f])
    if roll: c,s=math.cos(roll),math.sin(roll); R=np.array([[c,s,0],[-s,c,0],[0,0,1]])@R
    return R
def fov(deg): return int(round(120/math.tan(math.radians(deg)/2)))             # projection distance H for a picture so many degrees high
def rgbw(c): return int(max(0,min(255,c[0])))|(int(max(0,min(255,c[1])))<<8)|(int(max(0,min(255,c[2])))<<16)
class Mesh: pass
def mesh_of(parts,T,origin=ORG,scale=U,flat_beyond=True):
    """polygons -> corner list and faces, the way they would lie in main memory"""
    vi={};V=[];F=np.zeros(len(parts),psx.FACE)
    for k,q in enumerate(parts):
        P=q['pts']; n=len(P); c=q['col']; uv=q['uv']; nn=np.cross(P[1]-P[0],P[2]-P[0]); o=list(range(n))
        if q['n'] is not None and nn@np.array(q['n'],float)<0: o=[1,0,3,2] if n==4 else [0,2,1]
        ix=[]
        for i in o:
            p=tuple(np.rint((P[i]-origin)*scale).astype(int)); assert max(map(abs,p))<32768,(p,q['tag'])
            if p not in vi: vi[p]=len(V); V.append(p)
            ix.append(vi[p])
        f=F[k]; f['v']=ix+[-1]*(4-n); f['fl']=q['fl']; f['sub']=q['sub']; f['bias']=q['cls']
        for a,i in enumerate(o): f['c'][a][:3]=np.clip(np.rint(c[i]),0,255)
        if q['tex']:
            t=T[q['tex']]; f['fl']|=TEX; f['clut']=t.clut; f['tpage']=t.tp; f['mean'][:3]=np.clip(np.rint(t.mean),0,255)
            if q.get('two'):
                f['mean'][:3]=T['lip'].two[0]; f['mean2'][:3]=T['lip'].two[1]
                for a,i in enumerate(o): f['c'][a][3]=int(round(255*q['two'][i]))
            if q.get('card'): 
                for a,i in enumerate(o): f['uv'][a]=t.uv(*uv[i])
            else:
                w=uv.copy(); w[:,0]-=math.floor(w[:,0].min()/t.w+1e-6)*t.w; w[:,1]-=math.floor(w[:,1].min()/t.h+1e-6)*t.h; f['tw']=t.tw()
                for a,i in enumerate(o): f['uv'][a]=np.clip(np.rint(w[i]),0,255)
        else: f['mean'][:3]=128
        if q.get('sv') is not None: q['order']=o
    m=Mesh(); m.V=np.array(V,np.int16).reshape(-1,3); m.F=F; m.parts=parts; return m
class Character:
    """stiff pieces, each on one bone"""
    def __init__(s,M,cor,tex,scale=1.):
        s.P={}; B=np.array(M.B); VV=np.array(M.V)
        for b in np.unique(B):
            vi=np.where(B==b)[0]; mp={v:i for i,v in enumerate(vi)}; fs=[(f,c) for f,c in zip(M.F,cor) if f['ix'][0] in mp]; F=np.zeros(len(fs),psx.FACE); Nn=np.zeros((len(fs),4,3),np.int16)
            for i,(f,c) in enumerate(fs):
                n=len(f['ix']); F[i]['v']=[mp[x] for x in f['ix']]+[-1]*(4-n); F[i]['mean']=128; F[i]['bias']=f.get('bias',0); F[i]['fl']=(TEX|NOFADE) if f['uv'] else 0; F[i]['clut']=tex.clut; F[i]['tpage']=tex.tp
                for k in range(n):
                    q=np.array(f['c'][k] if isinstance(f['c'],list) else f['c'],float); a=.44+.56*c[k][1]; F[i]['c'][k][:3]=np.clip((np.full(3,128.) if f['uv'] else q)*a*1.05,0,255); Nn[i,k]=np.rint(np.clip(c[k][0],-1,1)*4095)
                    if f['uv']: F[i]['uv'][k]=[int(round(x)) for x in f['uv'][k]]
            m=Mesh(); m.V=np.rint(VV[vi]*CH).astype(np.int16); m.F=F; m.N=Nn; m.c=VV[vi].mean(0); s.P[int(b)]=m
        s.tris=sum(len(f['ix'])-2 for f in M.F); s.scale=scale
class Console:
    def __init__(s,parts=('land','water','grotto')):
        s.mem=vram.Memory(); s.spr=art.fill(s.mem); s.T=s.mem.T; W=world.valley(); s.light=W['light'].wake(); s.surface=world.surface()
        s.land=mesh_of(W['land'].p,s.T); s.water=mesh_of(W['water'].p,s.T); s.grotto=mesh_of(W['grotto'].p,s.T)
        M,cor=pip.arrays(); s.pip=Character(M,cor,s.T['pip']); M,cor=bug.arrays(); s.bug=Character(M,cor,s.T['bug']); s.buf=0; s.tick=0
    # ---- one picture
    def begin(s,eye,at,h=257,far=(252,214,172),fog=(80,330),roll=0.):
        """fog: distances (units) at which colours begin and end to turn into `far`"""
        s.eye=np.array(eye,float); s.R=lookat(eye,at,roll); s.H=h; a,b=fog; hz=lambda d:h*65536/(d*U)      # IR0 = DQA*h/sz + DQB, the GTE's own depth cueing
        A=-4096*4096/(hz(a)-hz(b)); B=-A*hz(a); s.dqa=int(np.clip(round(A),-32768,32767)); s.dqb=int(round(B)); s.fogc=far
        psx.ctl(h,160,120,s.dqa,s.dqb,far,0); psx.ot_clear(); s.t=-(s.R@((s.eye-ORG)*U)); s.M=psx.mat(s.R,s.t)
        y=s.buf*256; psx.gp0(0xE3000000|(y<<10),0xE4000000|319|((y+239)<<10),0xE5000000|(y<<11),0xE1000200,0xE2000000,0xE6000000); s.back=y
    def end(s,limit=-1,clear=(236,190,160)):
        psx.gp0(0x02000000|rgbw(clear),s.back<<16,(240<<16)|320); s.n=psx.ot_draw(limit); s.st=psx.stats(); s.st['bytes']=psx.packet_bytes(); f=psx.frame(0,s.back); s.buf^=1; return f
    # ---- the valley
    def world(s,m,fade=(24,46),flat=58,err=5,bias=0,near=.75,**k):
        d=psx.draw(fade0=fade[0]*U,fade1=fade[1]*U,nfade=4,zflat=flat*U,errpx=err,near_z=near*U,bias=bias,**k); psx.mesh(s.M,m.V,m.F,d)
    def project(s,p): return psx.rtps(s.M,(np.asarray(p,float).reshape(-1,3)-ORG)*U)
    def quad(s,pts,uv,tex,col,bias=0,mode=None,flat=None,otz=None,raw=False,near=60,fade=False,win=False):
        """one free polygon of four corners (a b / c d); mode: None solid, 0..3 the four ways of mixing"""
        q=s.project(pts)
        if (q[:,2]<near).any() or (q[:,0]>=320).all() or (q[:,0]<0).all() or (q[:,1]<0).all() or (q[:,1]>=240).all() or (abs(q[:,:2])>1000).any(): return 0
        z=int(q[:,2].sum()*1024>>16)+bias if otz is None else otz; z=max(1,min(4095,z)) if otz is None else z; col=[col]*len(q) if np.ndim(col)==1 else col; n=len(q)
        op=0x20|(8 if n==4 else 0)|(4 if tex else 0)|(2 if mode is not None else 0)|(0x10 if not raw else 1); w=[]
        if win: w.append(s.T[tex].tw())
        t=s.T[tex] if tex else None; tp=((t.tp if tex else 0x200)&~0x60)|((mode if mode is not None else 0)<<5)
        if not tex and mode is not None: w.append(0xE1000000|tp)
        clut=t.clut if tex else 0
        if fade and tex: zz=q[:,2].mean(); a,b=fade; clut+=64*int(np.clip((zz/U-a)/(b-a)*t.fades,0,t.fades-1))
        for i in range(n):
            if i==0 or not raw: w.append(rgbw(col[i])|((op<<24) if i==0 else 0))
            w.append((int(q[i,1])&0xFFFF)<<16|(int(q[i,0])&0xFFFF))
            if tex: u,v=t.uv(*uv[i]) if not win else [int(round(max(0,min(255,a)))) for a in uv[i]]; w.append(u|(v<<8)|((clut<<16) if i==0 else (tp<<16) if i==1 else 0))
        if win: w.append(0xE2000000)
        psx.ot_add(z,w); return n-2
    def sprite(s,p,w,h,tex,col=(128,128,128),mode=None,bias=0,flip=False,rot=0.,anchor=.5,box=None,otz=None,fade=False):
        """a card that faces the camera. box: the used part of the picture"""
        t=s.T[tex]; x,y,a,b=box or (0,0,t.w,t.h); r,d=s.R[0],s.R[1]; p=np.array(p,float); c,sn=math.cos(rot),math.sin(rot); o=[]
        for i,j in((0,0),(1,0),(0,1),(1,1)): X=(i-.5)*w; Y=(j-1+anchor)*h; X,Y=X*c-Y*sn,X*sn+Y*c; o.append(p+r*X+d*Y)
        e=1 if False else 0; uv=[(x,y),(x+a-1,y),(x,y+b-1),(x+a-1,y+b-1)]; uv=[uv[1],uv[0],uv[3],uv[2]] if flip else uv; s.quad(o,uv,tex,np.array(col),bias,mode,otz=otz,fade=fade)
    # ---- characters
    def character(s,ch,mats,pos,yaw,L=None,tint=None,bias=0,apart=None,scale=1.,lift=None,only=None,zcomp=0,cut=None):
        """mats: one 3x4 matrix a bone (already rounded to 15 a second). L: light (3 directions, 3 colours, ambient). apart: shift of each piece"""
        c,sn=math.cos(yaw),math.sin(yaw); Y=np.array([[c,0,sn],[0,1,0],[-sn,0,c]]); L=L or dict(); d=psx.draw(near_z=90,bias=bias,lit=1,L=np.rint(np.array(L.get('dir',np.zeros((3,3))))*4095),LC=np.rint(np.array(L.get('col',np.zeros((3,3)))).T*4096),BK=np.rint(np.array(L.get('amb',(1,1,1)))*4096))
        if tint is not None: d.tint[0],d.tint[1],d.tint[2]=[int(np.clip(x,0,255)) for x in tint]; d.tint[3]=1
        cam=psx.mat(s.R*(U/CH),s.t)
        zc=(s.R@((np.array(pos,float)+[0,.6*scale,0]-ORG)*U)+s.t)[2]; psx.lot_begin(zc-1024)
        for b,m in ch.P.items():
            if only is not None and b not in only: continue
            A=mats[b]; Rb=psx.mat(Y@A[:,:3]*scale,[0,0,0]); o=Y@(A[:,3]*scale+(apart[b] if apart is not None and b in apart else 0))+np.array(pos,float); tt=psx.mat(np.eye(3),[0,0,0]); M=psx.comp(cam,Rb)
            tw=s.R@((o-ORG)*U)+s.t
            for i in range(3): M.t[i]=int(round(tw[i]))
            psx.mesh(M,m.V,m.F,d,m.N,Rb)
        psx.lot_end(int(zc*3*(4096//3))>>16 if False else (int(zc)>>4)+bias)
    def shade_at(s,p,sunvis=None):
        """the light on Pip where he stands: sun, a second lamp, and the soft rest"""
        v=s.light.sun(np.array(p)+[0,.7,0]) if sunvis is None else sunvis; return v
    def shadow(s,p,r,k=1.,n=8):
        """the round dark spot on the ground; follows the slope"""
        G=s.surface if not hasattr(s,'gy') or s.gy is None else s.gy; x,_,z=p; q=[(x-r,z-r),(x+r,z-r),(x-r,z+r),(x+r,z+r)]; s.quad([(a,G(a,b)+.03,b) for a,b in q],[(0,0),(31,0),(0,31),(31,31)],'blob',np.array([150,112,66])*k,8,2)
def _flat(s,p,r,k=1.,c=(150,112,66)):
    x,y,z=p; s.quad([(x-r,y+.02,z-r),(x+r,y+.02,z-r),(x-r,y+.02,z+r),(x+r,y+.02,z+r)],[(0,0),(31,0),(0,31),(31,31)],'blob',np.array(c)*k,4,2)
Console.shadow_flat=_flat
POSE15=lambda what,t: pose(what,math.floor(t*15+1e-6)/15)                       # poses stored fifteen times a second
def units(A): return np.concatenate([np.rint(A[...,:3]*4096)/4096,np.rint(A[...,3:]*CH)/CH],-1)
