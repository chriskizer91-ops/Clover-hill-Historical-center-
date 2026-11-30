# The Thornbug, sculpted in code as signed distance fields (same method as Pip's sculpt in pipwork/p4/sdf.py).
# Units: metres. Feet at y=0, faces +z, its left = +x. About 0.66 m tall to the top spike.
import numpy as np
F=np.float32
def V(*a):return np.array(a,F)
def nrm(v):v=np.asarray(v,F);return v/np.linalg.norm(v)
def length(p):return np.sqrt(np.einsum('ij,ij->i',p,p))
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def ellip(p,c,r):
    q=(p-c)/r;k0=length(q);k1=length(q/r);return k0*(k0-1)/np.maximum(k1,1e-6)
def rcone(p,a,b,r1,r2):  # iq's round cone
    a=np.asarray(a,F);b=np.asarray(b,F);ba=b-a;l2=ba@ba;rr=r1-r2;a2=l2-rr*rr;il2=1/l2
    pa=p-a;y=pa@ba;z=y-l2;x2v=pa*l2-np.outer(y,ba);x2=np.einsum('ij,ij->i',x2v,x2v);y2=y*y*l2;z2=z*z*l2
    k=np.sign(rr)*rr*rr*x2
    return np.where(np.sign(z)*a2*z2>k,np.sqrt(x2+z2)*il2-r2,np.where(np.sign(y)*a2*y2<k,np.sqrt(x2+y2)*il2-r1,(np.sqrt(x2*a2*il2)+y*rr)*il2-r1))
def _h(ix,iy,iz):
    n=(ix*73856093)^(iy*19349663)^(iz*83492791);n=(n^(n>>13))*1274126177;n=n^(n>>16);return (n&0xffff).astype(F)/F(65535)
def vnoise(q):
    i=np.floor(q).astype(np.int64);f=(q-i).astype(F);u=f*f*(3-2*f);x,y,z=i[:,0],i[:,1],i[:,2]
    a=_h(x,y,z);b=_h(x+1,y,z);c=_h(x,y+1,z);d=_h(x+1,y+1,z);e=_h(x,y,z+1);g=_h(x+1,y,z+1);hh=_h(x,y+1,z+1);k=_h(x+1,y+1,z+1)
    ux,uy,uz=u[:,0],u[:,1],u[:,2];l1=a+(b-a)*ux;l2=c+(d-c)*ux;l3=e+(g-e)*ux;l4=hh+(k-hh)*ux;m1=l1+(l2-l1)*uy;m2=l3+(l4-l3)*uy;return m1+(m2-m1)*uz
def cells(q):
    """distance to the nearest of a jittered grid of points (for hammered dents in the shell)"""
    i=np.floor(q).astype(np.int64);best=np.full(len(q),9.,F)
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                c=i+np.array([dx,dy,dz]);o=np.stack([_h(c[:,0],c[:,1],c[:,2]),_h(c[:,0]+7,c[:,1],c[:,2]),_h(c[:,0],c[:,1]+5,c[:,2])],1)
                best=np.minimum(best,length(c+o-q))
    return best

# ---- the shell: a tall dome, a little flared at the rim, cut away underneath; the front rim arches up over the face
SC=V(0,.2,-.03);SR=V(.31,.39,.335)
def rimY(x,z):return .178+.098*sst(.13,.30,z)*(1-sst(.095,.2,np.abs(x)))
def shell_pt(th,ps):   # a point on the dome (polar angle from the top, azimuth from the front) and its outward normal
    th=np.radians(th);ps=np.radians(ps);u=np.array([np.sin(th)*np.sin(ps),np.cos(th),np.sin(th)*np.cos(ps)],F)
    fl=1+.1*sst(.12,-.02,u[1]*SR[1]);r=SR*np.array([fl,1,fl],F);p=SC+u*r;n=nrm(u/r);return p,n
SPIKES=[]
for th,ps,L,rb in [(8,0,.105,.05)]+[(40,30+60*k,.085,.037) for k in range(6)]+[(76,a,.078,.035) for a in(58,100,140,180,220,260,302)]:
    p,n=shell_pt(th,ps);SPIKES.append((p-n*.02,p+n*L,rb))
# ---- legs: four stubby legs, hip -> knee -> foot (front left, front right, back left, back right)
LEGS=[]
for sx,sz in((1,1),(-1,1),(1,-1),(-1,-1)):
    LEGS.append(dict(s=(sx,sz),hip=V(sx*.17,.16,sz*.15),knee=V(sx*.262,.178,sz*.225),ank=V(sx*.285,.048,sz*.27),foot=V(sx*.29,.026,sz*.283)))
EYES=[V(s*.07,.232,.338) for s in(1,-1)];ER=.047
PINC=[[V(s*.045,.172,.345),V(s*.072,.137,.405),V(s*.063,.098,.447),V(s*.026,.082,.465)] for s in(1,-1)]
PINR=[.027,.022,.016,.006]

LBL=dict(shell=0,spike=1,belly=2,head=3,eye=4,lid=5,pincer=6,leg=7,shin=8,foot=9)
ORDER=['shell','spike','belly','head','eye','lid','pincer','leg','shin','foot']

def parts(p,eyes=True):
    D={};x,y,z=p[:,0],p[:,1],p[:,2]
    q=p-SC;fl=1+.1*sst(.12,-.02,q[:,1]);r=np.stack([SR[0]*fl,np.full(len(p),SR[1],F),SR[2]*fl],1)
    qq=q/r;k0=length(qq);k1=length(qq/r);dome=k0*(k0-1)/np.maximum(k1,1e-6)
    D['shell']=smax(dome,rimY(x,z)-y,.012)
    sp=1e9
    for a,b,rb in SPIKES:sp=np.minimum(sp,rcone(p,a,b,rb,.007))
    D['spike']=sp
    D['belly']=smin(ellip(p,V(0,.165,-.035),V(.255,.085,.3)),ellip(p,V(0,.2,-.03),V(.27,.06,.31)),.03)
    hd=ellip(p,V(0,.212,.25),V(.148,.1,.125))
    hd=smin(hd,ellip(p,V(0,.278,.302),V(.125,.032,.06)),.025)   # the heavy brow plate over the eyes
    D['head']=hd
    if eyes:
        ey=1e9;ld=1e9
        for E,s in zip(EYES,(1,-1)):
            ey=np.minimum(ey,length(p-E)-ER)
            n=nrm(V(-s*.62,1,.3));cut=(p-E-V(0,.014,0))@n    # grumpy lid: the cut line falls toward the middle of the face
            ld=np.minimum(ld,np.maximum(length(p-E)-ER-.006,-cut))
        D['eye']=ey;D['lid']=ld
    else:D['eye']=np.full(len(p),1e9,F);D['lid']=np.full(len(p),1e9,F)
    pc=1e9
    for pts in PINC:
        for i in range(3):pc=smin(pc,rcone(p,pts[i],pts[i+1],PINR[i],PINR[i+1]),.008)
    D['pincer']=pc
    lg=1e9;sh=1e9;ft=1e9
    for L in LEGS:
        lg=smin(lg,rcone(p,L['hip'],L['knee'],.046,.04),.01)
        sh=smin(sh,smin(length(p-L['knee'])-.044,rcone(p,L['knee'],L['ank'],.042,.035),.012),.01)
        ft=np.minimum(ft,ellip(p,L['foot'],V(.048,.027,.057)))
    D['leg']=lg;D['shin']=sh;D['foot']=ft
    return D
def combine(D):
    b=smin(D['shell'],D['belly'],.02);b=smin(b,D['spike'],.014);b=smin(b,D['head'],.03);b=smin(b,D['leg'],.018)
    d=np.minimum(b,D['shin']);d=smin(d,D['foot'],.012);d=np.minimum(d,D['eye']);d=smin(d,D['lid'],.006);d=smin(d,D['pincer'],.01)
    return d
def label(D):return np.argmin(np.stack([D[k] for k in ORDER],1),1)

def grooves(p):
    """the lines between the shell's plates: a list of (distance to the line, how strongly it shows)"""
    q=p-SC;x,y,z=p[:,0],p[:,1],p[:,2];ax=np.abs(x)
    up=sst(.262,.292,y)
    return [(ax,sst(.0,.09,q[:,1])*sst(.31,.2,z)),                                   # the seam down the middle
            (np.abs(y-.268-.03*sst(.0,.3,z)),1-sst(.15,.23,z)*(1-sst(.12,.2,ax))),     # the band round the bottom of the dome
            (np.abs(z-(.095+.09*sst(.5,.22,y))),up),                                  # the front plate's back edge
            (np.abs(z+.2-.05*sst(.55,.3,y)),up)]                                       # the rear plate
def detail(p,lab):
    out=np.zeros(len(p),F);x,y,z=p[:,0],p[:,1],p[:,2]
    sh=lab==LBL['shell']
    if sh.any():
        q=p[sh];cut=0
        for gd,m in grooves(q):cut=cut+m*(-.0075*np.exp(-(gd/.0065)**2)+.0018*np.exp(-((gd-.016)/.007)**2))   # a V groove with a raised bevel either side
        dents=cells(q*55);hm=.0011*np.clip(dents-.45,-.45,.3)                        # hammered dents, like a real beetle's shell
        pores=-.00035*vnoise(q*260)
        rings=.00022*np.sin((q[:,1]-.2)*330+vnoise(q*30)*4)                        # growth lines that run round the dome
        scr=1-np.abs(2*vnoise(q*np.array([300,40,300],F)+3.1)-1);scratch=-.0004*np.clip(scr-.86,0,1)/.14
        out[sh]=cut+hm+pores+rings+scratch
    s=lab==LBL['spike']
    if s.any():
        q=p[s];best=np.full(len(q),9.,F);t=np.zeros(len(q),F)
        for a,b,rb in SPIKES:
            ba=b-a;h=np.clip(((q-a)@ba)/(ba@ba),0,1);d=length(q-a-np.outer(h,ba));m=d<best;best[m]=d[m];t[m]=h[m]
        out[s]=-.0009*(1-np.abs(np.sin(t*42)))*(1-t)-.0003*vnoise(q*200)                         # ridged growth rings toward the base
    b=lab==LBL['belly']
    if b.any():
        q=p[b];out[b]=-.003*np.clip(1-np.abs(np.sin(q[:,2]*48)),0,1)**6-.0006*vnoise(q*150)       # the belly's segments
    for nm,f,amp in(('leg',70,.0012),('shin',62,.0014)):
        m=lab==LBL[nm]
        if m.any():
            q=p[m];out[m]=-amp*np.clip(1-np.abs(np.sin(q[:,1]*f+q[:,0]*20)),0,1)**8-.0005*vnoise(q*180)
    for nm,amp in(('head',.0009),('lid',.0007),('foot',.0012),('pincer',.0006)):
        m=lab==LBL[nm]
        if m.any():q=p[m];out[m]=-amp*vnoise(q*140)-amp*.5*vnoise(q*320)
    return out

def sdf(p,hi=False,want_label=False,eyes=True):
    D=parts(p,eyes);d=combine(D);lab=label(D)
    if hi:d=d+detail(p,lab)
    return (d,lab) if want_label else d
def batched(fn,p,n=150000):
    outs=[fn(p[i:i+n]) for i in range(0,len(p),n)]
    if isinstance(outs[0],tuple):return tuple(np.concatenate([o[k] for o in outs]) for k in range(len(outs[0])))
    return np.concatenate(outs)
LO=np.array([-.46,-.01,-.43]);HI=np.array([.46,.72,.53])
