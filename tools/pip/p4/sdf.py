# Pip, sculpted in code: signed distance fields. Units: metres-ish, feet at y=0, facing +z, his left = +x.
import numpy as np
F=np.float32
def V(*a):return np.array(a,F)
def nrm(v):v=np.asarray(v,F);return v/np.linalg.norm(v)
def length(p):return np.sqrt(np.einsum('ij,ij->i',p,p))
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def ellip(p,c,r):
    q=(p-c)/r;k0=length(q);k1=length(q/r);return k0*(k0-1)/np.maximum(k1,1e-6)
def ellipR(p,c,r,R):  # rotated ellipsoid, R: 3x3 world->local rows
    q=(p-c)@R.T;return ellip(q,V(0,0,0),r)
def rcone(p,a,b,r1,r2):  # iq round cone
    a=V(*a);b=V(*b);ba=b-a;l2=ba@ba;rr=r1-r2;a2=l2-rr*rr;il2=1/l2
    pa=p-a;y=pa@ba;z=y-l2;x2v=pa*l2-np.outer(y,ba);x2=np.einsum('ij,ij->i',x2v,x2v);y2=y*y*l2;z2=z*z*l2
    k=np.sign(rr)*rr*rr*x2
    d=np.where(np.sign(z)*a2*z2>k,np.sqrt(x2+z2)*il2-r2,np.where(np.sign(y)*a2*y2<k,np.sqrt(x2+y2)*il2-r1,(np.sqrt(x2*a2*il2)+y*rr)*il2-r1))
    return d
def rbox(p,c,h,r,R=None):
    q=p-c
    if R is not None:q=q@R.T
    q=np.abs(q)-(h-r);return length(np.maximum(q,0))+np.minimum(np.max(q,axis=1),0)-r
def torus(p,c,R0,r,sx=1,sz=1):
    q=p-c;qx=length(np.stack([q[:,0]/sx,q[:,2]/sz],1))-R0;return np.sqrt(qx*qx+q[:,1]**2)-r
def rotY(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,-s],[0,1,0],[s,0,c]],F)
def rotX(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,s],[0,-s,c]],F)
def rotZ(a):c,s=np.cos(a),np.sin(a);return np.array([[c,s,0],[-s,c,0],[0,0,1]],F)
def cyl(p,c,r,y0,y1,rr=.01):  # vertical rounded cylinder
    q=p-c;dx=np.sqrt(q[:,0]**2+q[:,2]**2)-(r-rr);hy=(y1-y0)/2;dy=np.abs(q[:,1]-(y0+y1)/2+c[1])-(hy-rr)
    return np.minimum(np.maximum(dx,dy),0)+length(np.stack([np.maximum(dx,0),np.maximum(dy,0)],1))-rr

# ---- value noise (for the sculpted detail) ----
def _h(ix,iy,iz):
    n=(ix*73856093)^(iy*19349663)^(iz*83492791);n=(n^(n>>13))*1274126177;n=n^(n>>16);return (n&0xffff).astype(F)/F(65535)
def vnoise(q):
    i=np.floor(q).astype(np.int64);f=(q-i).astype(F);u=f*f*(3-2*f)
    x,y,z=i[:,0],i[:,1],i[:,2];r=0
    a=_h(x,y,z);b=_h(x+1,y,z);c=_h(x,y+1,z);d=_h(x+1,y+1,z);e=_h(x,y,z+1);g=_h(x+1,y,z+1);hh=_h(x,y+1,z+1);k=_h(x+1,y+1,z+1)
    ux,uy,uz=u[:,0],u[:,1],u[:,2]
    l1=a+(b-a)*ux;l2=c+(d-c)*ux;l3=e+(g-e)*ux;l4=hh+(k-hh)*ux
    m1=l1+(l2-l1)*uy;m2=l3+(l4-l3)*uy;return m1+(m2-m1)*uz

# ---- the parts ----
EARS=[]
for s in(-1,1):
    base=V(s*.2,1.08,-.045);tip=V(s*.285,1.36,-.085)
    up=nrm(tip-base);fwd=nrm(V(s*.12,.05,1.0));fwd=nrm(fwd-up*(fwd@up));side=np.cross(up,fwd)
    EARS.append((base,tip,np.stack([side,up,fwd]).astype(F)))
TAIL=[(V(.05,.29,-.12),.055),(V(.15,.31,-.24),.09),(V(.24,.40,-.34),.125),(V(.29,.53,-.39),.125),(V(.32,.65,-.415),.085),(V(.345,.735,-.42),.02)]
SPN=nrm(V(-.694,-.72,0));SPD=-.307   # the satchel strap's plane
BAGR=rotY(-.42)
LBL=dict(head=0,body=1,tail=2,arm=3,paw=4,leg=5,boot=6,sole=7,gold=8,scarf=9,bag=10,strap=11,eye=12,nose=13,ear=14,cheek=15,tuft=16)
EYES=[(V(s*.13,.935,.183),rotY(-s*.42)) for s in(-1,1)]

def parts(p,detail=False):
    """returns dict name->distance (each a group of pieces)"""
    D={}
    # head
    h=ellip(p,V(0,1.0,-.02),V(.285,.25,.255))
    h=smin(h,ellip(p,V(0,.875,.0),V(.27,.115,.215)),.06)
    h=smin(h,ellip(p,V(0,.872,.155),V(.105,.07,.1)),.05)   # muzzle
    ch=1e9
    for s in(-1,1):
        for (a,b,r1,r2) in[((s*.19,.88,.04),(s*.335,.86,.0),.075,.022),((s*.15,.83,.06),(s*.29,.79,.03),.065,.02),((s*.23,.96,-.05),(s*.34,.945,-.08),.06,.02),((s*.08,.8,.1),(s*.15,.76,.08),.055,.02)]:
            ch=smin(ch,rcone(p,a,b,r1,r2),.02)
    D['cheek']=ch
    tf=1e9
    for (a,b,r1,r2) in[((0,1.17,.12),(-.06,1.25,.21),.06,.014),((.02,1.19,.06),(.08,1.26,.12),.055,.014),((-.03,1.2,.02),(-.03,1.275,.08),.055,.016),((-.06,1.16,.15),(-.15,1.16,.22),.045,.014),((.07,1.15,.12),(.14,1.19,.18),.045,.014)]:
        tf=smin(tf,rcone(p,a,b,r1,r2),.015)
    D['tuft']=tf
    D['head']=h
    # ears: a flattened round cone with a hollow on the front
    ea=1e9
    for base,tip,R in EARS:
        q=(p-base)@R.T;L=np.linalg.norm(tip-base)
        q2=q*V(1,1,2.3);d=rcone(q2,(0,0,0),(0,L,0),.118,.014)/2.3
        hol=rcone((q-V(0,.05,.05))*V(1,1,2.0),(0,0,0),(0,L*.8,0),.08,.01)/2.0
        d=smax(d,-hol,.02);ea=np.minimum(ea,d)
    D['ear']=ea
    D['nose']=ellip(p,V(0,.905,.258),V(.036,.025,.026))
    ey=1e9
    for c,R in EYES:ey=np.minimum(ey,ellipR(p,c,V(.064,.068,.036),R))
    D['eye']=ey
    # body
    b=ellip(p,V(0,.43,.02),V(.235,.255,.19))
    b=smin(b,ellip(p,V(0,.6,0),V(.175,.13,.15)),.06)
    b=smin(b,ellip(p,V(0,.33,-.06),V(.22,.12,.15)),.06)
    D['body']=b
    ar=1e9;pw=1e9;lg=1e9;bt=1e9;so=1e9;gd=1e9
    for s in(-1,1):
        ar=np.minimum(ar,rcone(p,(s*.18,.62,-.02),(s*.285,.45,-.05),.062,.055))
        pw=np.minimum(pw,ellipR(p,V(s*.298,.395,-.045),V(.058,.074,.06),rotZ(s*.25)))
        lg=np.minimum(lg,rcone(p,(s*.12,.28,-.01),(s*.135,.12,0),.085,.068))
        c=V(s*.135,0,.0)
        shaft=cyl(p,c,.082,.03,.165,.02);cuff=cyl(p,c,.098,.115,.19,.025)
        foot=np.maximum(ellip(p,V(s*.135,.055,.04),V(.095,.065,.145)),-p[:,1]+.018)
        bt=np.minimum(bt,smin(smin(shaft,foot,.03),cuff,.01))
        so=np.minimum(so,np.maximum(ellip(p,V(s*.135,.055,.04),V(.1,.07,.15)),np.maximum(p[:,1]-.026,-p[:,1])))
        gd=np.minimum(gd,ellip(p,V(s*.205,.152,.045),V(.019,.019,.012)) if True else 1e9)
    # the studs sit on the outside of each cuff, turned out a little
    D['arm']=ar;D['paw']=pw;D['leg']=lg;D['boot']=bt;D['sole']=so
    # tail: a chain of round cones
    t=1e9
    for i in range(len(TAIL)-1):t=smin(t,rcone(p,TAIL[i][0],TAIL[i+1][0],TAIL[i][1],TAIL[i+1][1]),.08) if i else rcone(p,TAIL[0][0],TAIL[1][0],TAIL[0][1],TAIL[1][1])
    D['tail']=t
    # scarf: two wraps round the neck and the end hanging down his left front, with fringe
    sc=torus(p*V(1,.75,1),V(0,.73*.75,-.005),.172,.042,1.12,1.0)
    sc=smin(sc,torus(p*V(1,.8,1),V(0,.672*.8,.0),.185,.036,1.1,1.0),.02)
    hang=rbox(p,V(.135,.565,.172),V(.068,.115,.022),.018,rotZ(-.08)@rotX(-.18))
    sc=smin(sc,hang,.03)
    fr=1e9
    for i in range(5):
        x=.083+i*.026;fr=np.minimum(fr,rbox(p,V(x+.005,.432,.19),V(.008,.03,.01),.006,rotX(-.18)))
    D['scarf']=np.minimum(sc,fr)
    # satchel on his left hip, flap and gold button, and the strap across his chest
    bg=rbox(p,V(.165,.335,.2),V(.092,.078,.045),.022,BAGR)
    flap=rbox(p,V(.165,.37,.205),V(.096,.05,.05),.02,BAGR)
    D['bag']=np.minimum(bg,flap)
    gd=np.minimum(gd,ellipR(p,(V(.165,.352,.2)+V(0,0,.052)@BAGR),V(.017,.017,.01),BAGR))
    sh=ellip(p,V(0,.47,.02),V(.252,.275,.21))   # a skin just over the body
    band=np.maximum(np.abs(sh)-.009,np.abs(p@SPN-SPD)-.022)
    D['strap']=band
    # buckle: a little gold frame on the strap
    bc=V(-.095,.52,0.0);bc[2]=.02+.215*np.sqrt(max(0,1-(bc[0]/.252)**2-((bc[1]-.47)/.275)**2))
    Rb=rotZ(-.8)@rotY(.3)
    fr_o=rbox(p,bc,V(.032,.026,.008),.004,Rb);fr_i=rbox(p,bc,V(.02,.014,.02),.002,Rb)
    gd=np.minimum(gd,np.maximum(fr_o,-fr_i))
    D['gold']=gd
    return D

ORDER=['head','body','tail','arm','paw','leg','boot','sole','gold','scarf','bag','strap','eye','nose','ear','cheek','tuft']
def combine(D):
    fur=smin(smin(smin(D['head'],D['cheek'],.025),D['tuft'],.03),D['ear'],.035)
    bod=smin(smin(D['body'],D['arm'],.04),D['leg'],.04)
    bod=smin(bod,D['paw'],.025);bod=smin(bod,D['tail'],.04)
    fur=smin(fur,bod,.03)
    d=np.minimum(fur,D['boot']);d=np.minimum(d,D['sole']);d=np.minimum(d,D['scarf']);d=np.minimum(d,D['bag']);d=np.minimum(d,D['strap'])
    d=np.minimum(d,D['gold']);d=np.minimum(d,D['eye']);d=np.minimum(d,D['nose'])
    return d
def label(D):
    M=np.stack([D[k] for k in ORDER],1);return np.argmin(M,1)

FURL=[LBL[k] for k in('head','body','tail','arm','paw','leg','ear','cheek','tuft')]
def detail(p,D,lab):
    """surface detail for the sculpt: fur clumps and strands, knitted scarf, leather grain"""
    out=np.zeros(len(p),F)
    fur=np.isin(lab,FURL)
    if fur.any():
        q=p[fur]
        # fur flows downward on the body and head, along the tail on the tail
        tl=lab[fur]==LBL['tail'];ax=np.where(tl[:,None],nrm(V(.25,.55,-.3)),V(0,1,0))
        along=np.einsum('ij,ij->i',q,ax)[:,None]*ax;perp=q-along;qq=perp+along*.28
        n1=vnoise(qq*38);n2=vnoise(qq*85+7.1);n3=vnoise(qq*20+3.3)
        r1=1-np.abs(2*n1-1);r2=1-np.abs(2*n2-1)
        amp=np.where(tl,1.6,1.0)*np.where(lab[fur]==LBL['cheek'],1.4,1.0)
        out[fur]=-(r1*.0042+r2*.0016+n3*.003)*amp+.0045*amp
    sc=lab==LBL['scarf']
    if sc.any():
        q=p[sc];a=np.arctan2(q[:,0],q[:,2]);rib=np.abs(np.sin(a*26+q[:,1]*12))
        out[sc]=-(.0024*rib+.0008*vnoise(q*110))
    lt=np.isin(lab,[LBL['boot'],LBL['bag'],LBL['strap'],LBL['sole']])
    if lt.any():
        q=p[lt];out[lt]=-.0012*vnoise(q*110)-.0006*vnoise(q*45)
    return out

def sdf(p,hi=False,want_label=False):
    D=parts(p);d=combine(D);lab=label(D)
    if hi:d=d+detail(p,D,lab)
    return (d,lab) if want_label else d
def batched(fn,p,n=150000):
    outs=[fn(p[i:i+n]) for i in range(0,len(p),n)]
    if isinstance(outs[0],tuple):return tuple(np.concatenate([o[k] for o in outs]) for k in range(len(outs[0])))
    return np.concatenate(outs)
