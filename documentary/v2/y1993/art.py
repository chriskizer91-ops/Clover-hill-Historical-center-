"""One palette of 256 colours out of his paintings, and the paintings made small in it.  (used by build.py)"""
import os,numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=os.path.join(HERE,'../shared/data/tex/')
def load(n): return np.asarray(Image.open(TEX+n+'.png').convert('RGBA')).astype(np.float64)/255
# ---- colour distance the way eyes see it (Oklab); used only here, at the workbench, never while drawing
M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]); M2=np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.7827717662,-.8086757660]])
def lin(c): return np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4)
def gam(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def lab(c): return np.cbrt(lin(np.asarray(c))@M1.T)@M2.T
def rgb(l): return gam(((np.asarray(l)@np.linalg.inv(M2).T)**3)@np.linalg.inv(M1).T)
# ---- the palette: 16 families, each a ramp from light to dark, measured in the paintings
def hue(c): l=lab(c); return np.degrees(np.arctan2(l[...,2],l[...,1]))%360,np.hypot(l[...,1],l[...,2]),l[...,0]
def pick(src):
    out=[]
    for n,h0,h1,c0 in src:
        a=load(n); p=a[a[...,3]>.9][:,:3]; p=p[::max(1,len(p)//40000)]; h,c,l=hue(p); ok=((h-h0)%360<=(h1-h0)%360)&(c>=c0); out.append(lab(p[ok]))
    return np.concatenate(out)
def ramp(n,src,hi,lo,curve=1.,boost=1.,cool=0.):
    p=pick(src); L=lo+(hi-lo)*(1-np.arange(n)/(n-1))**curve; out=[]; ls=p[:,0]; a0,a1=np.percentile(ls,2),np.percentile(ls,98)
    for l in L:
        q=min(max(l,a0),a1); w=np.exp(-((ls-q)/.035)**2)+1e-9; ab=(p[:,1:]*w[:,None]).sum(0)/w.sum()*boost
        if l<a0: ab=ab*(max(l,.0)/a0)**.8+np.array([0,-cool])*(1-l/a0)
        if l>a1: ab=ab*max(0,(1-l)/(1-a1))**.8
        out.append([l,*ab])
    return rgb(np.array(out))
def palette():
    R=[('greys',16,[('rock_big',0,359.9,0),('cloud_1',0,359.9,0)],1.,.02,1.,.35),
       ('stone',16,[('windmill_180',45,95,.0),('windmill_0',50,95,.0)],.93,.22,1.,.8),
       ('cream',8,[('player_front_idle',50,85,.02),('player_back_idle',50,85,.02),('windmill_blades',50,95,.01)],.96,.62,1.,1.),
       ('fox',16,[('player_front_idle',38,62,.10),('player_back_idle',38,62,.10)],.82,.24,1.,1.05),
       ('red',14,[('windmill_0',18,38,.09),('mushroom_bounce',18,35,.12)],.78,.22,1.,1.),
       ('leather',12,[('player_back_runA',25,60,.02),('signpost',30,65,.04)],.66,.20,1.,1.),
       ('dirt',20,[('tex_dirt',45,75,.03),('tex_m_dirt',45,75,.03)],.88,.21,1.,.88),
       ('gold',12,[('coin_front',60,105,.08),('flowers_yellow',70,105,.12)],.94,.33,1.,1.),
       ('grass',24,[('tex_grass',115,145,.1),('grass_tuft',110,145,.08),('tex_m_grass',115,145,.05)],.90,.17,.95,.88),
       ('leaf',16,[('tree_oak',100,140,.05),('bush',100,145,.05),('tree_birch',95,130,.05)],.90,.22,1.,.92),
       ('pine',16,[('tree_pine',125,175,.03),('enemy_back_walkA',120,170,.03)],.72,.14,1.,1.),
       ('teal',10,[('player_front_idle',165,195,.03),('player_side_jump',165,195,.03),('player_back_idle',165,195,.03)],.76,.20,1.,1.05),
       ('water',12,[('tex_water',160,220,.04)],.93,.27,1.,1.),
       ('sky',26,[('sky',205,260,.02),('cloud_1',235,265,.01)],.97,.32,.9,1.),
       ('lilac',16,[('far_mountains',245,290,.02)],.92,.12,1.,1.3)]
    P=[];names=[]
    for r in R: P.append(ramp(*r[1:])); names+=[(r[0],r[1])]
    P=np.concatenate(P); k=256-len(P)
    # the last ones: flower blue, and an evening sky from rose to violet that no painting has, mixed from his fox orange, cream and mountain lilac
    fb=ramp(6,[('flowers_blue',255,290,.09)],.72,.24); P=np.concatenate([P,fb]); names.append(('flower',6)); k-=6
    ev=np.array([[.90,.030,.075],[.85,.055,.085],[.79,.080,.080],[.73,.095,.062],[.67,.100,.035],[.60,.095,.008],[.53,.085,-.018],[.46,.070,-.040],[.39,.055,-.055],[.33,.040,-.060],[.27,.028,-.058],[.21,.015,-.050],[.16,.008,-.038],[.12,.004,-.026]]); u=np.linspace(0,len(ev)-1,k); ev=np.stack([np.interp(u,np.arange(len(ev)),ev[:,j]) for j in range(3)],1)
    P=np.concatenate([P,rgb(ev)]); names.append(('dusk',len(ev))); assert len(P)==256,len(P)
    return np.round(np.clip(P,0,1)*255).astype(np.uint8),names
class Pal:
    def __init__(s): s.rgb,s.names=palette(); s.snap(); s.lab=lab(s.rgb/255.); s.at={}; i=0; 
    def snap(s):
        """a VGA card keeps six bits for each of red, green and blue: every value is a multiple of four. All 256 stay different"""
        q=(s.rgb.astype(int)//4)*4; seen=set()
        for i in range(256):
            for d in ((0,0,0),(0,0,4),(0,0,-4),(4,0,0),(0,4,0),(-4,0,0),(0,-4,0),(4,0,4),(-4,0,-4)):
                c=tuple(np.clip(q[i]+d,0,252))
                if c not in seen: break
            assert c not in seen; seen.add(c); q[i]=c
        s.rgb=q.astype(np.uint8)
    def nearest(s,c,among=None):
        l=lab(c).reshape(-1,3); ix=np.arange(256) if among is None else np.asarray(among); q=s.lab[ix]; w=np.array([1.,1.6,1.6]); out=np.empty(len(l),np.uint8)
        for i in range(0,len(l),8192): d=(((l[i:i+8192,None]-q[None])*w)**2).sum(-1); out[i:i+8192]=ix[d.argmin(1)]
        return out.reshape(np.asarray(c).shape[:-1])
    def family(s,*n):
        out=[];i=0
        for a,k in s.names:
            if a in n: out+=range(i,i+k)
            i+=k
        return out
def colormaps(P):
    """32 darker copies. Step k keeps (32-k)/32 of the light, a touch less of the red and yellow than of the blue: the dark of this meadow is an evening, not a cellar"""
    out=[]
    for k in range(32):
        t=1-k/32; c=P.rgb/255.*np.array([t**1.06,t**1.02,t**.90]); m=P.nearest(c) if k else np.arange(256,dtype=np.uint8); out.append(m)
    return np.stack(out)
def swatch(P,z=16):
    a=P.rgb.reshape(16,16,3); return Image.fromarray(np.kron(a,np.ones((z,z,1),np.uint8)))

# ---- making a painting small. Area average (never a point sample), a little favour for dark lines, a clean one-bit edge, the ink kept on the outline
def box(a,w,h): return np.stack([np.asarray(Image.fromarray(a[...,k].astype(np.float32),'F').resize((w,h),Image.BOX)) for k in range(a.shape[2])],-1).astype(np.float64)
def crop(a,pad=0): m=a[...,3]>.5; y=np.where(m.any(1))[0]; x=np.where(m.any(0))[0]; return a[max(0,y[0]-pad):y[-1]+1+pad,max(0,x[0]-pad):x[-1]+1+pad]
def shrink(a,w,h,ink=.6,sharp=.5,p=.75):
    al=a[...,3:4]; B=box(np.concatenate([(a[...,:3]**p)*al,al],-1),w,h); A=B[...,3]; c=(B[...,:3]/np.maximum(A,1e-4)[...,None])**(1/p); m=A>.5
    # tidy the edge: no lone dots, no pinholes
    n=ndi.convolve(m.astype(int),np.ones((3,3),int),mode='constant')-m; m=(m&(n>=2))|(~m&(n>=7))
    A2=np.where(m,1.,0.); bl=lambda q,s:np.stack([ndi.gaussian_filter(q[...,k]*A2,s)/np.maximum(ndi.gaussian_filter(A2,s),1e-3) for k in range(3)],-1)
    c=np.clip(c+sharp*(c-bl(c,.9)),0,1)
    if ink>0: # the darkest quarter of what lies under a dot of the edge
        L=(a[...,:3]@[.3,.59,.11])*a[...,3]+(1-a[...,3])*9; H0,W0=L.shape; e=m&~ndi.binary_erosion(m,structure=ndi.generate_binary_structure(2,1),border_value=0)
        for y,x in zip(*np.where(e)):
            y0,y1,x0,x1=int(y*H0/h),int(np.ceil((y+1)*H0/h)),int(x*W0/w),int(np.ceil((x+1)*W0/w)); q=L[y0:y1,x0:x1].ravel(); k=np.argsort(q)[:max(1,int((q<8).sum()*.35))]
            if len(k): d=a[y0:y1,x0:x1,:3].reshape(-1,3)[k].mean(0); c[y,x]=c[y,x]*(1-ink)+d*ink
    return c,m
def index(P,c,m,fam=None): i=P.nearest(c,P.family(*fam) if fam else None).astype(np.int16); i[~m]=-1; return i   # -1 = hole
def show(P,i,bg=(110,150,70),z=6):
    q=np.where((i>=0)[...,None],P.rgb[np.maximum(i,0)],np.array(bg,np.uint8)).astype(np.uint8); return Image.fromarray(np.kron(q,np.ones((int(z*1.2+.01),z,1),np.uint8)))
