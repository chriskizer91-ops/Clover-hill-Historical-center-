# cut-stone walls: courses of blocks with bevelled, chipped edges, sunk mortar, chisel marks. Heights in metres.
import numpy as np
from common import *
STONE=load('tex_stone_side');STOP=load('tex_stone_top');GRASS=load('tex_grass')
def masonry(X,Y,P3,Wm,course=.36,block=.7,joint=.014,bev=.03,depth=.024,seed=0,rough=1.,ruin=0.):
    r=np.floor(Y/course).astype(np.int64);fy=Y/course-r;nb=max(3,int(round(Wm/block)));bw=Wm/nb
    off=rnd_cell(r,r*0,seed);xb=X/bw+off;c=np.floor(xb).astype(np.int64);fx=xb-c;cid=c%nb
    r1=rnd_cell(cid,r,seed+1);r2=rnd_cell(cid,r,seed+2);r3=rnd_cell(cid,r,seed+3);r4=rnd_cell(cid,r,seed+4)
    dx=np.minimum(fx,1-fx)*bw-joint/2;dy=np.minimum(fy,1-fy)*course-joint/2;rc=.035
    d=np.minimum(np.minimum(dx,dy),rc-np.hypot(np.maximum(rc-dx,0),np.maximum(rc-dy,0)))
    chipN=vnoise(P3*F(5.5)+r1[...,None]*F(7));d=d-sst(.52,.8,chipN)*(.012+.03*ruin)     # chipped edges eat into the block
    prof=sst(0,bev,d);H=depth*prof+prof*((r1-.5)*.018+(fx-.5)*(r2-.5)*.016+(fy-.5)*(r3-.5)*.012)
    n1=fbm(P3*F(9),4);n2=fbm(P3*F(38),3);pits=sst(.74,.86,vnoise(P3*F(34)+F(5)))
    H=H+prof*rough*(.008*n1+.003*n2-.0025*pits)
    crack=np.abs(fbm(P3*F(.8)+F(seed),3));H=H-prof*sst(.004,.0,crack)*sst(.55,.7,vnoise(P3*F(.9)+F(2)))*(.006+.012*ruin)   # hairline cracks running across blocks
    mort=d<=0;H=np.where(mort,-.007+.003*fbm(P3*F(70),2),H)
    return H,prof,mort,(r1,r2,r3,r4),crack
def stone_paint(P3,Nw,H,prof,mort,rr,ao,tile=1.6,warm=(1.,1.,1.),moss=0.,mossY=None):
    r1,r2,r3,r4=rr;sm=ndi_blur(STONE,6)
    base=bil(sm,r1*7.13+r3,r2*5.71+r4)            # each block takes one tone from his stone picture
    det=tri(STONE,P3,Nw,tile);dm=det/np.maximum(ndi_mean(det),1e-3)
    col=base*(.6+.4*dm)*(.92+.2*(r4-.5))[...,None]
    mcol=np.array([.47,.44,.4],F)*(.9+.3*fbm(P3*F(30),2))[...,None]
    col=np.where(mort[...,None],mcol,col);col=col*(.7+.32*ao)[...,None]
    col=col+(.06*sst(.5,.0,prof)*(~mort))[...,None]      # worn, paler edges
    col=col*np.array(warm,F)
    if moss>0:
        g=bil(GRASS,P3[...,0]*.7+P3[...,2]*.3,P3[...,1]*.7)*np.array([.4,.47,.24],F)
        m=moss*sst(.5,.72,fbm(P3*F(1.3)+F(9),4)+.5+.15*(1-ao))*(mossY if mossY is not None else 1.)
        col=col*(1-m[...,None])+g*m[...,None]
    return np.clip(col,0,1)
def ndi_blur(img,s):
    from scipy import ndimage as ndi
    return ndi.gaussian_filter(img,(s,s,0),mode='wrap')
def ndi_mean(a):return a.mean(axis=tuple(range(a.ndim-1)),keepdims=True)
