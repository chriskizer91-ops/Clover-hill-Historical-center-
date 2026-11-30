# The windmill, sculpted: stone tower (every block), shingled cap (every shingle), plank and canvas sails, paving. Baked into one 2048 atlas.
import numpy as np,time,json
from common import *
import stone
OUT='/home/claude/clover/work4/sculpt/out/';R=2048;t0=time.time()
DOOR=load('sw/sw_door');ROOF=load('sw/sw_roof');PLANK=load('tex_planks');CREAM=load('sw/sw_cream');STOP=stone.STOP
TH_=8.6
def tower_r(y):return 2.9-.9*(y/TH_)+.2*np.clip(1-y/1.15,0,1)**2
RP=np.array([(3.15,0),(2.75,.34),(2.05,1.05),(1.25,2.15),(.5,3.25),(.14,3.85),(.02,3.97)],F);RL=np.r_[0,np.cumsum(np.linalg.norm(np.diff(RP,axis=0),axis=1))];RLEN=RL[-1]
def roof_rt(t):
    s=t*RLEN;return np.interp(s,RL,RP[:,0]),np.interp(s,RL,RP[:,1])
AT=Atlas(R);stats={};SC=[]
# ---------------- tower ----------------
w,h=2048,1024;TH,Y=np.meshgrid((np.arange(w)+.5)/w*2*np.pi,(h-.5-np.arange(h))/h*TH_);rr_=tower_r(Y)
Pb=np.stack([np.sin(TH)*rr_,Y,np.cos(TH)*rr_],-1).astype(F);Nb=grid_normals(Pb,True)
if (Nb[...,0]*Pb[...,0]+Nb[...,2]*Pb[...,2]).sum()<0:Nb=-Nb
Wm=2*np.pi*2.45;X=TH*2.45
H1,prof,mort,rr,ck=stone.masonry(X,Y,Pb,Wm,course=.43,block=.82,seed=3,depth=.028)
H2,prof2,mort2,rr2,_=stone.masonry(X,Y,Pb,Wm,course=.575,block=1.05,seed=8,depth=.045,rough=1.6,bev=.045)
pl=(Y<1.15)                                            # the plinth: bigger, rougher stones that stand proud
Hm=np.where(pl,H2+.035,H1);prof=np.where(pl,prof2,prof);mort=np.where(pl,mort2,mort);rr=tuple(np.where(pl,a,b) for a,b in zip(rr2,rr))
Hm=Hm-.02*sst(.06,0,np.abs(Y-1.15))                   # a groove where the plinth ends
dx=(TH-np.pi)*tower_r(Y);lab=np.zeros((h,w),np.int8)   # 0 stone 1 door-stone 2 wood 3 iron 4 glass 5 window bars
# the door: his own door picture, and its relief worked out from the picture (stone arch proud, planks sunk, iron bands between)
du=(dx/1.9+.5);dv=1-Y/2.6;ind=(du>0)&(du<1)&(dv>0)&(dv<1)
dc=bil(DOOR,np.clip(du,0,1),np.clip(dv,0,1));dl=lum(dc);ds=dc.max(-1)-dc.min(-1)
dark=(dl<.13);ind&=~(dark&(dv<.45)&(np.abs(du-.5)>.3))
woodm=ind&(dc[...,0]>dc[...,2]*1.5)&(ds>.2);ironm=ind&(dl<.3)&~woodm&(np.abs(du-.5)<.42)&(dv>.12);stonem=ind&~woodm&~ironm
from scipy import ndimage as ndi
bl=lambda a,s:ndi.gaussian_filter(a.astype(F),s)
dH=np.where(woodm,-.13,np.where(ironm,-.095,.055))+.03*(bl(dl,1.2)-bl(dl,7))-.02*sst(.22,.08,bl(dl,1.))*woodm
dH=bl(dH,1.7);indf=bl(ind,2.5);Hm=Hm*(1-indf)+dH*indf;lab[stonem]=1;lab[woodm]=2;lab[ironm]=3
# round window over the door, two slit windows round the sides
def window(cth,cy,rad,slit=False):
    global Hm,lab
    ddx=(TH-cth)*tower_r(Y);ddy=Y-cy
    if slit:d=np.maximum(np.abs(ddx)-rad*.5,np.abs(ddy+.0)-rad*1.3);d=np.where(ddy>rad*.8,np.hypot(ddx,ddy-rad*.8)-rad*.5,np.maximum(np.abs(ddx)-rad*.5,-ddy-rad*1.3))
    else:d=np.hypot(ddx,ddy)-rad
    ring=(d>0)&(d<.2);inside=d<=0;ang=np.arctan2(ddy,ddx)
    vous=np.abs(((ang/(2*np.pi)*(10 if not slit else 8))%1)-.5)*2
    Hr=.06*sst(0,.025,d)*sst(.2,.17,d)*(1-.5*sst(.9,1.,vous))+.004*fbm(Pb*F(30),2)
    Hm=np.where(ring,Hr,Hm);Hm=np.where(inside,-.16+(.0 if slit else .1*((np.abs(ddx)<.035)|(np.abs(ddy)<.035))),Hm)
    lab[ring]=1;lab[inside]=4
    if not slit:lab[inside&((np.abs(ddx)<.035)|(np.abs(ddy)<.035))]=5
window(np.pi,5.55,.46);window(np.pi-2.0,4.3,.32,True);window(np.pi+2.0,4.3,.32,True);window(.35,6.2,.3,True)
Ptw=Pb+Nb*Hm[...,None];Ntw=grid_normals(Ptw,True)
if (Ntw*Nb).sum()<0:Ntw=-Ntw
ao=cavity(Hm,120,(.012,.035,.09,.22),(.5,.38,.32,.3),True)*(1-.42*sst(7.7,8.5,Y))*(1-.3*sst(.35,.0,Y))
streak=.84+.16*sst(-.2,.25,fbm(np.stack([TH*9,Y*.35,Y*0],-1).astype(F),3))
col=stone.stone_paint(Pb,Nb,Hm,prof,mort,rr,ao,tile=1.5,warm=(1.16,1.08,.9),moss=.45,mossY=sst(1.5,.1,Y)*sst(-.2,.7,np.cos(TH)))
col=col*np.where(pl,np.array([.86,.86,.9],F),np.array([1,1,1],F))[...,None].squeeze()[...,None] if False else col*np.where(pl[...,None],np.array([.84,.84,.88],F),np.array([1,1,1],F))
col=col*streak[...,None]
dcol=dc*(.6+.4*ao)[...,None];col=np.where((lab==2)[...,None]|(lab==3)[...,None]|((lab==1)&ind)[...,None],dcol,col)
ringc=bil(STOP,X*.4,Y*.4)*np.array([1.06,1.,.88],F)*(.6+.4*ao)[...,None];col=np.where(((lab==1)&~ind)[...,None],ringc,col)
col=np.where((lab==4)[...,None],np.array([.1,.17,.26],F),col);col=np.where((lab==5)[...,None],np.array([.34,.2,.11],F),col)
rough=np.where(lab==4,.08,np.where(lab==3,.42,np.where(lab==2,.7,.9)));metal=np.where(lab==3,.85,0.)
AT.put(0,0,np.clip(col,0,1),h2n(Hm,w/(2*np.pi*rr_),h/TH_,True),ao,rough,metal);stats['tower']=2*w*(h-1);SC.append((Ptw,Ntw,col,ao));print('tower',round(time.time()-t0),flush=True)
# ---------------- roof: rows of scalloped shingles ----------------
h=512;TH,T=np.meshgrid((np.arange(w)+.5)/w*2*np.pi,(h-.5-np.arange(h))/h);rr_,yy=roof_rt(T);S=T*RLEN
Pb=np.stack([np.sin(TH)*rr_,yy+8.35,np.cos(TH)*rr_],-1).astype(F);Nb=grid_normals(Pb,True)
if (Nb[...,1]).sum()<0:Nb=-Nb
rowh=.37;row=np.floor(S/rowh).astype(np.int64);sy=1-(S/rowh-row)                 # sy: 0 at the top of a row, 1 at its drip edge
rmid,_=roof_rt((row+.5)*rowh/RLEN);nsh=np.maximum(5,np.round(2*np.pi*rmid/.36)).astype(np.int64)
xs=TH/(2*np.pi)*nsh+rnd_cell(row,row*0,3)+.5*(row%2);ci=np.floor(xs).astype(np.int64);fx=xs-ci;cid=ci%nsh
q1=rnd_cell(cid,row,11);q2=rnd_cell(cid,row,12);q3=rnd_cell(cid,row,13)
bcurve=1-.4*(1-np.sqrt(np.clip(1-(2*fx-1)**2,0,1)))-.06*q1                        # the rounded drip edge of each shingle
dedge=np.minimum((bcurve-sy)*rowh,np.minimum(fx,1-fx)*(2*np.pi*rmid/nsh)-.006);inside=dedge>0
thick=.03*(.75+.6*q2);Hs=thick*(.3+.7*sy)*sst(0,.012,dedge)+(q3-.5)*.012*sst(0,.02,dedge)*sy
Hs=Hs+inside*(.0022*np.sin(fx*nsh/nsh*2*np.pi*9+q1*6)+.004*fbm(Pb*F(14),3)-.006*sst(.7,.85,vnoise(Pb*F(8)+F(q1[...,None]*5)))*sst(.03,0,dedge))
Hs=np.where(inside,Hs,.004+.003*fbm(Pb*F(40),2));Hs=Hs*sst(1.,.965,T)+.0*T
ao=cavity(Hs,100,(.01,.03,.08),(.55,.4,.3),True)*(1-.25*sst(.06,0,T))
rb=stone.ndi_blur(ROOF,5);base=bil(rb,q1*3.7+q2,q2*5.3+q3);det=bil(ROOF,TH*4/(2*np.pi)*3,S*.9)
col=base*(.6+.4*det/np.maximum(det.mean((0,1),keepdims=True),1e-3))*(.82+.4*q3)[...,None]*(.5+.5*ao)[...,None]
col=col+(.05*sst(.012,0,dedge)*inside)[...,None]
lich=sst(.6,.72,fbm(Pb*F(2.2)+F(5),4)+.5)*sst(-.2,.5,np.cos(TH))*.45*inside;col=col*(1-lich[...,None])+np.array([.5,.5,.33],F)*lich[...,None]
AT.put(0,1024,np.clip(col,0,1),h2n(Hs,w/(2*np.pi*np.maximum(rr_,.12)),h/RLEN,True),ao,.78);Prf=Pb+Nb*Hs[...,None];Nrf=grid_normals(Prf,True)
if (Nrf*Nb).sum()<0:Nrf=-Nrf
stats['roof']=2*w*(h-1);SC.append((Prf,Nrf,col,ao));print('roof',round(time.time()-t0),flush=True)
# ---------------- planks (4 m x 1 m): his plank picture, relief from the picture plus grain ----------------
w2,h2=1024,256;U,V=np.meshgrid((np.arange(w2)+.5)/w2,(np.arange(h2)+.5)/h2);pc=bil(PLANK,U*2,V*.5);l=lum(pc)
P3=np.stack([U*4,V,U*0],-1).astype(F)
Hw=.02*(bl(l,1.3)-bl(l,9))-.014*sst(.3,.12,bl(l,1.))+.0018*fbm(P3*np.array([6,90,1],F),3)+.004*fbm(P3*F(5),3)
aow=cavity(Hw,256,(.008,.025,.06),(.5,.4,.3));AT.put(0,1536,np.clip(pc*(.6+.4*aow)[...,None],0,1),h2n(Hw,256,256),aow,.74);stats['planks']=2*(w2-1)*(h2-1);WOOD=(Hw,pc,aow)
# ---------------- sail canvas (3.3 m x 1.1 m... drawn 512 x 256) ----------------
w3,h3=512,256;U,V=np.meshgrid((np.arange(w3)+.5)/w3,(np.arange(h3)+.5)/h3);cc=bil(CREAM,U*2,V);P3=np.stack([U*3.3,V*1.1,U*0],-1).astype(F)
Hc=.0012*np.sin(U*w3*np.pi/2)*np.sin(V*h3*np.pi/2)+.012*fbm(P3*F(1.6),3)+.004*fbm(P3*F(6),3)
hem=np.minimum(np.minimum(U,1-U)*3.3,np.minimum(V,1-V)*1.1);Hc=Hc+.006*sst(.07,.04,hem)-.003*sst(.012,0,np.abs(hem-.055))*(np.sin(U*400)>0)
aoc=cavity(Hc,155,(.01,.04,.12),(.4,.35,.3));dirt=.88+.12*sst(-.3,.3,fbm(P3*np.array([1.,5.,1.],F),3))
AT.put(1024,1536,np.clip(cc*(.72+.28*aoc)[...,None]*dirt[...,None]*np.array([1.,.985,.94],F),0,1),h2n(Hc,155,233),aoc,.92);stats['canvas']=2*(w3-1)*(h3-1);CLOTH=(Hc,cc,aoc)
# ---------------- paving (2.5 m x 2.5 m flagstones): his stone-top picture ----------------
w4=512;U,V=np.meshgrid((np.arange(w4)+.5)/w4,(np.arange(w4)+.5)/w4);pv=bil(STOP,U,V);l=lum(pv);rng=np.random.default_rng(4);pts=rng.random((16,2))
d=np.sort(np.stack([np.hypot((U-px+.5)%1-.5,(V-py+.5)%1-.5) for px,py in pts],-1),-1);edge=(d[...,1]-d[...,0])*2.5
P3=np.stack([U*2.5,V*2.5,U*0],-1).astype(F);Hp=.022*sst(.0,.035,edge-.012)+.012*(bl(l,1.2)-bl(l,8))+.004*fbm(P3*F(9),3);Hp=np.where(edge<.012,-.008,Hp)
aop=cavity(Hp,205,(.01,.03,.08),(.5,.4,.3));AT.put(1536,1536,np.clip(pv*(.6+.42*aop)[...,None]*np.array([1.04,1.,.9],F),0,1),h2n(Hp,205,205),aop,.9);stats['paving']=2*(w4-1)**2
# sails for the sculpt picture: four arms, each a plank spar, lattice bars and a canvas
def sheet(Hmap,colmap,aomap,O,Ux,Vx,Lu,Lv,sub=None):
    hh,ww=Hmap.shape;u,v=np.meshgrid(np.linspace(0,1,ww),np.linspace(0,1,hh));O=np.array(O,F);Ux=np.array(Ux,F);Vx=np.array(Vx,F);Nn=np.cross(Ux,Vx)
    P=O+u[...,None]*Ux*Lu+v[...,None]*Vx*Lv+Nn*Hmap[...,None];return P.astype(F),np.broadcast_to(Nn,P.shape).astype(F),colmap,aomap
for k in range(4):
    a=np.pi/4+k*np.pi/2;ca,sa=np.cos(a),np.sin(a);ax=(-sa,ca,0);sd=(ca,sa,0);O=np.array([0,7.0,-3.2])
    for off,wd,src in((0.,.22,WOOD),(.3,1.1,CLOTH)):
        Hm_,c_,a_=src;P,Nn,c,a_=sheet(Hm_ if src is CLOTH else Hm_[:64],c_ if src is CLOTH else c_[:64],a_ if src is CLOTH else a_[:64],O+np.array(sd)*off+np.array(ax)*(.6 if src is CLOTH else .3),ax,sd,3.9 if src is WOOD else 3.3,wd)
        SC.append((P,Nn if Nn[0,0,2]<0 else -Nn,c,a_));stats['sail%d%s'%(k,'c' if src is CLOTH else 'w')]=2*(P.shape[0]-1)*(P.shape[1]-1)
AT.save(OUT+'z4_mill',(88,86,86));json.dump(dict(stats=stats,RP=RP.tolist(),RLEN=float(RLEN)),open(OUT+'mill.json','w'));print('saved',stats,sum(stats.values()),round(time.time()-t0),flush=True)
P=np.concatenate([s[0].reshape(-1,3) for s in SC]);Nn=np.concatenate([s[1].reshape(-1,3) for s in SC]);C=np.concatenate([np.asarray(s[2]).reshape(-1,3) for s in SC]);Ao=np.concatenate([s[3].reshape(-1) for s in SC])
for nm,yw,pt,zm,ctr in(('full',np.pi+.55,.12,7.2,(0,6.2,0)),('door',np.pi+.3,.05,2.3,(0,1.8,-2.9)),('roof',np.pi+.6,.3,3.2,(0,9.3,-1.5))):
    splat(P,Nn,np.array([.74,.74,.76],F),Ao,1500,yw,pt,(.45,.7,-.55),zoom=zm,center=ctr).save(OUT+f'sculpt_mill_{nm}_clay.png')
    if nm=='full':splat(P,Nn,np.clip(C,0,1),Ao*0+1,1500,yw,pt,(.45,.7,-.55),zoom=zm,center=ctr).save(OUT+f'sculpt_mill_{nm}.png')
print('done',round(time.time()-t0))
