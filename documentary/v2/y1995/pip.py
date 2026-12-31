"""The PlayStation Pip: 22 stiff pieces, one 128 x 128 picture with 256 colours. Built by hand over the shared fox.
   python3 pip.py     builds build/pip.npz and ../shared/data/pip95.npz"""
import os, sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../shared']
ART=H+'/../../../game/assets/'
ORANGE=(243,126,34); ORDARK=(205,92,24); CREAM=(252,230,202); CREAMD=(226,190,160); BROWN=(124,68,48); BRDARK=(84,42,32); INK=(52,28,24); TEAL=(46,146,134); TEALD=(28,100,98); GOLD=(236,186,84)
SS=8                                                                         # painted eight times as large, then shrunk

# ------------------------------------------------------------------ the picture
PATCH=dict(                                                                  # name: place in the picture (x,y,w,h), what it shows (u0,u1,v0,v1) in units of his body
    face =((0,0,64,54),(-.305,.305,.735,1.235)),
    blink=((0,54,64,20),(-.305,.305,.846,1.032)),
    belly=((64,0,40,46),(-.245,.245,.165,.715)),
    side =((104,0,24,46),(-.15,.175,.735,1.235)),                              # side of the head: across is depth (z), front on the right
    back =((0,74,32,32),(-.245,.245,.165,.715)),
    scarf=((64,46,40,16),(-.265,.265,.63,.79)),
    stail=((104,46,16,28),(.055,.215,.415,.655)),
    earf =((64,62,24,34),(.055,.335,1.01,1.385)),
    earb =((88,62,16,24),(.055,.335,1.01,1.385)),
    boot =((104,74,24,24),(-.10,.19,0.,.215)),                                 # side of a boot: across is depth
    bootf=((32,74,24,22),(-.105,.105,0.,.215)),
    bagf =((32,96,24,24),(.06,.27,.255,.455)),
    bags =((56,96,16,24),(.13,.285,.255,.455)),
    tail =((72,96,32,32),(0,1,0,1)),
    glove=((104,98,24,28),(0,1,0,1)),
    fur  =((0,108,16,16),(0,1,0,1)), sole=((16,108,8,8),(0,1,0,1)), white=((24,118,8,8),(0,1,0,1)))
def uvof(n,a,b):
    (x,y,w,h),(a0,a1,b0,b1)=PATCH[n]; return (x+np.clip((a-a0)/(a1-a0),0,1)*(w-1), y+np.clip((b1-b)/(b1-b0),0,1)*(h-1))
def paint_all():
    rng=np.random.RandomState(7); T=Image.new('RGBA',(128,128),(0,0,0,0))
    F=Image.open(ART+'player_front_idle.png').convert('RGBA'); S=Image.open(ART+'player_side_idle.png').convert('RGBA')
    def grab(im,cx,r,n,sg=1):                                                 # a piece of a painting, by body units; 265 dots to a unit, feet at line 440
        (x,y,w,h),(a0,a1,b0,b1)=PATCH[n]; X=np.linspace(a0,a1,w*SS); Y=np.linspace(b1,b0,h*SS); gx,gy=np.meshgrid(cx+sg*X*r,440-Y*r); a=np.asarray(im).astype(float)
        x0=np.clip(gx.astype(int),0,510);y0=np.clip(gy.astype(int),0,510);fx=(gx-x0)[...,None];fy=(gy-y0)[...,None]
        c=(a[y0,x0]*(1-fx)+a[y0,x0+1]*fx)*(1-fy)+(a[y0+1,x0]*(1-fx)+a[y0+1,x0+1]*fx)*fy; return Image.fromarray(np.clip(c,0,255).astype(np.uint8),'RGBA')
    def new(n,c): (x,y,w,h),_=PATCH[n]; return Image.new('RGBA',(w*SS,h*SS),c+(255,))
    def P(n,a,b): (x,y,w,h),(a0,a1,b0,b1)=PATCH[n]; return ((a-a0)/(a1-a0)*w*SS,(b1-b)/(b1-b0)*h*SS)
    def poly(im,n,pts,c,out=None,wd=6): d=ImageDraw.Draw(im); q=[P(n,*p) for p in pts]; d.polygon(q,fill=c); (d.line(q+[q[0]],fill=out,width=wd,joint='curve') if out else None)
    def line(im,n,pts,c,wd): ImageDraw.Draw(im).line([P(n,*p) for p in pts],fill=c,width=wd,joint='curve')
    def fur(im,k=10,ln=60,s=0):                                                # soft strokes, the way his fur is painted
        r=np.random.RandomState(s); w,h=im.size; o=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(o)
        for i in range(w*h//900):
            x,y=r.randint(0,w),r.randint(0,h); l=r.randint(ln//2,ln); dk=r.rand()<.5; d.line([(x,y),(x+r.randint(-8,8),y+l)],fill=(255,190,110,k*3) if not dk else (150,60,10,k*3),width=r.randint(4,10))
        return Image.alpha_composite(im,o)
    def shade(im,top,bot):                                                     # lighter above, darker below
        a=np.asarray(im).astype(float); g=np.linspace(top,bot,a.shape[0])[:,None,None]; a[...,:3]=np.clip(a[...,:3]*g,0,255); return Image.fromarray(a.astype(np.uint8),'RGBA')
    def zig(a,b,n,amp,sg=1,seed=0):                                            # a jagged fur edge between two points
        r=np.random.RandomState(seed); o=[]; dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy); nx,ny=-dy/l*sg,dx/l*sg
        for i in range(n*2+1): t=i/(n*2); k=(amp*(.7+.6*r.rand()) if i%2 else 0); o.append((a[0]+dx*t+nx*k,a[1]+dy*t+ny*k))
        return o
    done={}
    # ---- the face: his own painting. Only what lies outside the skull (ears, outline) is painted over with fur
    face=grab(F,258.6,265,'face'); a=np.asarray(face).astype(float); w,h=face.size; gx,gy=np.meshgrid(np.linspace(-.305,.305,w),np.linspace(1.235,.735,h))
    furim=np.asarray(shade(fur(new('face',ORANGE),8,70,3),1.05,.98)).astype(float)
    top=1.085-.55*np.maximum(0,np.abs(gx)-.10)**1.5-.35*np.maximum(0,np.abs(gx)-.17)                  # below this line the painting is his brow and cheeks
    k=np.clip((gy-top)/.03,0,1)[...,None]
    tuft=((np.abs(gx+.02)<.13)&(gy<1.17)&(gy>1.03)&(np.abs(gx+.02)<.13-.3*np.maximum(0,1.09-gy)));  k=np.where(tuft[...,None],np.clip((gy[...,None]-1.13)/.03,0,1),k)
    a=a*(1-k)+furim*k
    edge=np.clip((np.abs(gx)-.245)/.02,0,1)[...,None]*((gy<1.05)&(gy>.90))[...,None]; a=a*(1-edge)+furim*edge     # the dark outline at the temples
    cr=np.zeros_like(a)+np.array(CREAM+(255,)); e2=(np.clip((np.abs(gx)-(.278-1.1*np.maximum(0,.83-gy)))/.015,0,1)*(gy<=.90))[...,None]; a=a*(1-e2)+cr*e2
    bot=np.clip((.772-gy)/.01,0,1)[...,None]; a=a*(1-bot)+(cr*np.array([.93,.88,.84,1]))*bot; a[...,3]=255
    face=Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA')
    # eyes, nose and mouth again by hand, so that they stay clear when every dot counts
    X=lambda x,y:P('face',x,y); d=ImageDraw.Draw(face)
    def ell(d,cx,cy,rx,ry,c,n='face'): x0,y0=P(n,cx-rx,cy+ry); x1,y1=P(n,cx+rx,cy-ry); d.ellipse([x0,y0,x1,y1],fill=c)
    def eye(im,closed,n='face'):
        d=ImageDraw.Draw(im)
        for sg in(-1,1):
            cx,cy=sg*.131,.938
            if closed:
                d.arc([P(n,cx-.062,cy+.05)[0],P(n,cx-.062,cy+.045)[1],P(n,cx+.062,cy-.05)[0],P(n,cx+.062,cy-.05)[1]],20,160,fill=INK,width=13); continue
            ell(d,cx,cy+.004,.069,.084,INK,n); ell(d,cx+sg*.003,cy-.004,.060,.076,(255,250,242),n); ell(d,cx-sg*.008,cy-.002,.043,.068,(58,32,26),n); ell(d,cx-sg*.008,cy-.022,.030,.040,(104,60,40),n); ell(d,cx-sg*.008,cy-.004,.022,.034,(26,14,14),n)
            ell(d,cx-sg*.008-.014,cy+.030,.019,.022,(255,255,255),n); ell(d,cx-sg*.008+.016,cy-.036,.009,.010,(214,180,160),n)
    base=face.copy(); d0=ImageDraw.Draw(base)
    for sg in(-1,1):                                                           # skin where the open eye was
        for yy in np.linspace(.86,1.03,60): ell(d0,sg*.131,yy,.074*math.sqrt(max(0,1-((yy-.94)/.092)**2)),.004,ORANGE if yy>.895 else CREAM)
        ell(d0,sg*.055,.902,.03,.02,CREAM)
    eye(face,False)
    d=ImageDraw.Draw(face)
    ell(d,0,.905,.041,.026,INK); ell(d,0,.907,.034,.020,(96,52,40)); ell(d,-.008,.915,.013,.007,(206,150,130))
    d.arc([*X(-.052,.885),*X(.052,.832)],25,155,fill=INK,width=11)
    done['face']=face
    b=base.copy(); eye(b,True); (x,y,w,h),(a0,a1,b0,b1)=PATCH['blink']; t0=P('face',0,b1)[1]; done['blink']=b.crop((0,int(round(t0/SS))*SS,64*SS,(int(round(t0/SS))+20)*SS))
    # ---- side of the head
    im=fur(new('side',ORANGE),9,70,5); im=shade(im,1.03,.96); n='side'
    poly(im,n,[(.20,.893),(.10,.893),(.075,.915),(.05,.895),(.0,.918),(-.02,.892),(-.09,.900),(-.045,.86),(-.105,.835),(-.04,.812),(-.085,.775),(0,.70),(.20,.70)],CREAM)
    line(im,n,[(-.09,.900),(-.045,.86),(-.105,.835),(-.04,.812),(-.085,.775)],CREAMD,8); done[n]=im
    # ---- belly with the strap
    im=fur(new('belly',ORANGE),9,70,1); im=shade(im,1.0,.95); n='belly'
    L=zig((-.075,.70),(-.150,.42),4,.022,1,4)+zig((-.150,.42),(-.085,.215),3,.022,1,5); R=[(-x,y) for x,y in L]; poly(im,n,L+[(0,.185)]+R[::-1],CREAM)
    poly(im,n,[(-.02,.70),(.075,.70),(.14,.42),(.08,.22),(0,.19),(.06,.30),(.075,.45)],(246,216,184))
    st=[(-.205,.70),(.125,.335)]
    line(im,n,st,INK,46); line(im,n,st,BROWN,32); line(im,n,[(x+.012,y+.011) for x,y in st],(158,94,66),7)
    c=(-.110,.592); poly(im,n,[(c[0]-.045,c[1]+.012),(c[0]+.008,c[1]+.05),(c[0]+.045,c[1]-.012),(c[0]-.008,c[1]-.05)],GOLD,INK,7); poly(im,n,[(c[0]-.018,c[1]+.005),(c[0]+.003,c[1]+.02),(c[0]+.018,c[1]-.005),(c[0]-.003,c[1]-.02)],BROWN,(150,100,40),5); done[n]=im
    im=fur(new('back',ORANGE),9,70,9); im=shade(im,1.0,.94); n='back'; st=[(.215,.69),(-.10,.36)]; line(im,n,st,INK,46); line(im,n,st,BROWN,32); line(im,n,[(x-.012,y+.011) for x,y in st],(158,94,66),7); done[n]=im
    # ---- scarf: the folds of his painting
    im=new('scarf',TEAL); n='scarf'; g=grab(F,258.6,265,'scarf'); a=np.asarray(g).astype(float); lum=a[...,:3].mean(-1); ok=(a[...,3]>200)&(a[...,2]>a[...,0]+15)
    base_=np.asarray(im).astype(float); base_[ok]=a[ok]; im=Image.fromarray(base_.astype(np.uint8),'RGBA')
    line(im,n,[(-.27,.735),(-.12,.70),(.06,.698),(.27,.745)],TEALD,14); line(im,n,[(-.27,.752),(-.12,.717),(.06,.715),(.27,.762)],(92,190,172),9); line(im,n,[(-.27,.665),(0,.648),(.27,.668)],TEALD,16); line(im,n,[(-.2,.785),(0,.775),(.2,.785)],TEALD,16)
    done[n]=im
    im=new('stail',TEAL); n='stail'
    for x,c,w in((.085,TEALD,9),(.118,(84,182,166),9),(.15,TEALD,8),(.18,(84,182,166),8)): line(im,n,[(x+.012,.66),(x,.47)],c,w)
    line(im,n,[(.05,.478),(.22,.478)],TEALD,8)
    q=np.asarray(im).copy(); gx,gy=np.meshgrid(np.linspace(.055,.215,im.size[0]),np.linspace(.655,.415,im.size[1])); gap=(np.mod((gx-.055)/.16*4,1)>.74)&(gy<.468); q[gap]=0; done[n]=Image.fromarray(q)
    # ---- ears
    im=new('earf',ORANGE); n='earf'; T_=(.262,1.375)
    im=shade(fur(im,8,60,6),1.0,.97)
    poly(im,n,[(.12,1.30),(.15,1.262),(.165,1.285),(.19,1.262),(.27,1.24),(.30,1.20),(.315,1.215),(.345,1.18),(.35,1.40),(.10,1.40)],BROWN)
    poly(im,n,[(.105,1.165),(.165,1.265),(.245,1.338),(.288,1.27),(.302,1.17),(.285,1.045),(.20,1.03)],CREAMD,BRDARK,10)
    poly(im,n,[(.14,1.115),(.17,1.175),(.185,1.155),(.222,1.255),(.232,1.18),(.262,1.20),(.252,1.13),(.285,1.125),(.262,1.03),(.18,1.02)],(255,244,226)); done[n]=im
    im=new('earb',ORANGE); n='earb'; im=shade(im,1.,.95); poly(im,n,[(.05,1.24)]+zig((.05,1.24),(.34,1.20),4,.035,-1,3)+[(.35,1.40),(.05,1.40)],BRDARK); done[n]=im
    # ---- boots
    for n,x0,x1 in(('boot',-.10,.19),('bootf',-.105,.105)):
        im=new(n,BROWN); a=np.asarray(im).astype(float); gy=np.linspace(.215,0,a.shape[0])[:,None]; a[...,:3]*=(1.06-.22*np.clip((.13-gy)/.13,0,1))[...,None]; im=Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA')
        poly(im,n,[(x0,.215),(x1,.215),(x1,.150),(x0,.150)],(142,80,56)); line(im,n,[(x0,.147),(x1,.147)],BRDARK,14); line(im,n,[(x0,.207),(x1,.207)],(176,110,78),10)
        poly(im,n,[(x0,.026),(x1,.026),(x1,0),(x0,0)],BRDARK); line(im,n,[(x0,.028),(x1,.028)],INK,8)
        if n=='boot': line(im,n,[(.03,.14),(.055,.10),(.12,.095),(.18,.07)],BRDARK,7); ell_=(.045,.180)
        else: line(im,n,[(-.07,.05),(-.05,.095),(.05,.095),(.07,.05)],(156,94,68),10); ell_=None
        if ell_: d=ImageDraw.Draw(im); ell(d,ell_[0],ell_[1],.019,.019,INK,n); ell(d,ell_[0],ell_[1]+.002,.014,.014,GOLD,n)
        done[n]=im
    # ---- satchel
    im=new('bagf',BROWN); n='bagf'; im=shade(im,1.1,.88); poly(im,n,[(.055,.46),(.275,.46),(.265,.365),(.235,.338),(.095,.338),(.065,.365)],(146,84,58),BRDARK,11); line(im,n,[(.075,.447),(.255,.447)],(184,116,82),9); d=ImageDraw.Draw(im); ell(d,.165,.366,.017,.017,INK,n); ell(d,.165,.369,.012,.012,GOLD,n)
    line(im,n,[(.06,.30),(.27,.30)],BRDARK,7); line(im,n,[(.06,.262),(.27,.262)],INK,9); done[n]=im
    im=new('bags',(104,56,40)); n='bags'; im=shade(im,1.1,.85); line(im,n,[(.13,.35),(.285,.35)],BRDARK,9); line(im,n,[(.20,.455),(.20,.26)],(134,76,54),10); done[n]=im
    # ---- tail: orange below, cream tip with a jagged edge (down the picture is from root to tip)
    im=fur(new('tail',ORANGE),9,70,12); n='tail'; poly(im,n,[(0,.0),(0,.42)]+zig((0,.42),(1,.42),5,.11,1,8)+[(1,0)],CREAM); im=shade(im,1.02,.96); done[n]=im
    # ---- arm: orange fur down to the glove
    im=fur(new('glove',ORANGE),9,60,14); n='glove'; poly(im,n,[(0,0),(0,.60)]+zig((0,.60),(1,.60),4,.09,1,9)+[(1,0)],BROWN); line(im,n,[(.30,.0),(.30,.22)],BRDARK,8); line(im,n,[(.45,.0),(.45,.20)],BRDARK,8); done[n]=im
    done['fur']=fur(new('fur',ORANGE),9,60,20); done['sole']=new('sole',(60,34,28)); done['white']=new('white',(255,255,255))
    for n,im in done.items(): (x,y,w,h),_=PATCH[n]; T.paste(im.resize((w,h),Image.BOX if n in('stail',) else Image.LANCZOS),(x,y))
    a=np.asarray(T).copy(); a[...,3]=np.where(a[...,3]>127,255,0); return a

# ------------------------------------------------------------------ the body
BONE={n:i for i,n in enumerate('root hips spine chest head earL earR armL handL armR handR legL shinL footL legR shinR footR tail0 tail1 tail2 tail3 tail4 scarf bag'.split())}
class Model:
    def __init__(s,bones=None): s.bones=bones or BONE; s.V=[];s.B=[];s.F=[]                                      # F: corners, uv per corner or None, colour, piece
    def v(s,p,b): s.V.append(tuple(float(x) for x in p)); s.B.append(s.bones[b]); return len(s.V)-1
    def f(s,ix,uv=None,c=ORANGE,piece='',out=None,smooth=True,bias=0):                # out: a point inside; the face is turned to look away from it
        P=[np.array(s.V[i]) for i in ix]; n=np.cross(P[1]-P[0],P[2]-P[0])
        if len(ix)==4 and np.linalg.norm(n)<1e-9: n=np.cross(P[1]-P[3],P[2]-P[3])*-1
        if out is not None and np.dot(n,sum(P)/len(P)-np.array(out))<0:
            o=[1,0,3,2] if len(ix)==4 else [0,2,1]; ix=[ix[k] for k in o]; uv=[uv[k] for k in o] if uv else None
        s.F.append(dict(ix=list(ix),uv=uv,c=c,piece=piece,smooth=smooth,bias=bias))
    def loft(s,rings,uvf=None,c=ORANGE,piece='',inside=None,skip=None,wrap=True):   # rings of corner numbers; corners a,b on one ring, c,d on the next
        m=len(rings[0])
        for r in range(len(rings)-1):
            for k in range(m if wrap else m-1):
                if skip and skip(r,k): continue
                q=[rings[r][k],rings[r][(k+1)%m],rings[r+1][k],rings[r+1][(k+1)%m]]; cen=inside(r) if callable(inside) else inside
                u=uvf(r,k,q) if uvf else None; s.f(q,u,c(r,k) if callable(c) else c,piece,cen)
    def cap(s,ring,tip,uvf=None,c=ORANGE,piece='',inside=None):
        m=len(ring)
        for k in range(m): q=[ring[k],ring[(k+1)%m],tip]; s.f(q,uvf(k,q) if uvf else None,c,piece,inside)
    def lid(s,ring,c=ORANGE,piece='',inside=None,uv=None):                       # closes a ring with as few triangles as possible
        n=len(ring); a,b=0,n-1; k=0
        while b-a>1:
            if k%2==0: s.f([ring[a],ring[a+1],ring[b]],uv,c,piece,inside,bias=24); a+=1
            else: s.f([ring[a],ring[b-1],ring[b]],uv,c,piece,inside,bias=24); b-=1
            k+=1
def build():
    M=Model(); V=lambda i:M.V[i]
    def planar(n,f): return lambda q:[uvof(n,*f(V(i))) for i in q]
    # ---- head: 12 round, 5 high; the front carries the painted face
    lon=[0,22,48,78,108,142,180]; TAB=[(1.185,[.185,.187,.190,.200,.198,.188,.178]),(1.095,[.243,.247,.258,.272,.268,.250,.236]),(.985,[.262,.264,.276,.298,.296,.272,.254]),(.885,[.292,.268,.270,.300,.284,.252,.234]),(.795,[.236,.236,.240,.262,.246,.214,.194])]
    ang=[-a for a in lon[1:-1]][::-1]; order=[0]+lon[1:-1]+[180]+ang
    rings=[]
    for y,r in TAB:
        R=dict(zip(lon,r)); rings.append([M.v((math.sin(math.radians(a))*R[abs(a)],y,-.02+math.cos(math.radians(a))*R[abs(a)]),'head') for a in order])
    C0=(0,.98,-.02); top=M.v((0,1.238,-.03),'head')
    fr=planar('face',lambda p:(p[0],p[1])); sd=planar('side',lambda p:(p[2],p[1])); m=12
    def huv(r,k,q):
        a=abs(order[k]);b=abs(order[(k+1)%12]); hi=max(a,b)
        return fr(q) if hi<=78 else sd(q) if hi<=108 or(hi<=142 and r>=1) else None
    M.loft(rings,huv,lambda r,k:ORANGE,'head',C0); M.cap(rings[0],top,lambda k,q:fr(q) if max(abs(order[k]),abs(order[(k+1)%12]))<=78 else None,ORANGE,'head',C0)
    M.lid(rings[-1],(196,140,96),'head',C0)
    # nose: a small dark pyramid on top of the painted one
    n=[M.v(p,'head') for p in((-.046,.929,.256),(.046,.929,.256),(0,.872,.262),(0,.907,.294))]
    for a,b in((0,1),(1,2),(2,0)): M.f([n[a],n[b],n[3]],None,(118,70,56) if a==0 else (66,36,30),'nose',(0,.905,.2))
    def spike(base,tip,w,b,c,ct,piece,inside,up=(0,1,0)):                       # three-sided tuft of fur
        base,tip=np.array(base,float),np.array(tip,float); d=tip-base; d/=np.linalg.norm(d); s=np.cross(d,up); s/=np.linalg.norm(s); u=np.cross(s,d)
        q=[M.v(base+s*w*.9,b),M.v(base-s*w*.9,b),M.v(base-u*w*.8,b),M.v(tip,b)]
        if piece=='hair': q[2]=M.v(base+u*w*.9,b)
        for a,e in((0,1),(1,2),(2,0)): M.f([q[a],q[e],q[3]],None,[c,c,ct],piece,tuple(base-d*.02))
    # hair: his tuft, three locks swept to one side and one up
    for base,tip,w in(((-.035,1.195,.10),(-.150,1.165,.215),.052),((.035,1.205,.095),(-.015,1.190,.245),.050),((.0,1.215,.03),(-.030,1.325,.095),.055),((.065,1.20,.04),(.105,1.285,.09),.045)): spike(base,tip,w,'head',(250,140,40),(255,172,70),'hair',C0)
    # cheeks: one orange and two cream tufts a side
    for sg in(-1,1):
        for y,x,l,dy,c,ct,w in((.965,.270,.375,-.012,(236,120,34),(255,160,70),.052),(.880,.262,.388,-.020,(244,220,190),(255,246,230),.050),(.808,.222,.338,-.030,(236,210,180),(255,244,226),.046)):
            q=[M.v(p,'head') for p in((sg*x,y+w,-.045),(sg*(x-.012),y-w,-.045),(sg*(x+.012),y,.030),(sg*l,y+dy,-.075))]
            for a,b,e in((0,2,3),(2,1,3),(1,0,3)): M.f([q[a],q[b],q[e]],None,[c,c,ct],'cheek',(sg*x*.8,y,-.04))
    # ---- ears
    for sg,b in((1,'earL'),(-1,'earR')):
        A_,B_,Tp,N_=[M.v((sg*x,y,z),b) for x,y,z in((.085,1.165,-.045),(.290,1.030,-.045),(.268,1.380,-.080),(.148,1.292,-.055))]; O_=M.v((sg*.330,1.205,-.065),b); K=M.v((sg*.205,1.12,-.150),b); cen=(sg*.22,1.18,-.085)
        ef=planar('earf',lambda p:(abs(p[0]),p[1])); eb=planar('earb',lambda p:(abs(p[0]),p[1]))
        for q in([A_,B_,N_,O_],[N_,O_,Tp]): M.f(q,ef(q),ORANGE,'ear',(sg*.22,1.18,-.12))
        for q in([A_,N_,K],[N_,Tp,K],[Tp,O_,K],[O_,B_,K]): M.f(q,eb(q),ORANGE,'ear',(sg*.22,1.18,-.06))
    # ---- scarf round the neck
    m=10; sc=lambda y,rx,rz,b='chest',cz=0.,dy=0: [M.v((math.sin(2*math.pi*(k+.5)/m)*rx,y-dy*math.cos(2*math.pi*(k+.5)/m),cz+math.cos(2*math.pi*(k+.5)/m)*rz),b) for k in range(m)]
    R=[sc(.785,.200,.190,dy=.012),sc(.725,.264,.246,dy=.012),sc(.640,.236,.220,dy=.012)]; suv=planar('scarf',lambda p:(p[0],p[1])); M.loft(R,lambda r,k,q:suv(q),TEAL,'scarf',(0,.71,0)); M.lid(R[0],(24,78,78),'scarf',(0,.5,0))
    # the hanging end
    z0=lambda y:.214-(.65-y)*.02; ys=(.672,.545,.418); xs=((.066,.200),(.062,.206),(.058,.212)); q=[[M.v((x,y,zz),'scarf') for x,zz in((xs[i][0],z0(y)+.018),(xs[i][1],z0(y)+.010),(xs[i][1],z0(y)-.030),(xs[i][0],z0(y)-.026))] for i,y in enumerate(ys)]
    st=planar('stail',lambda p:(p[0],p[1])); M.loft(q,lambda r,k,f:st(f) if k in(0,2) else None,lambda r,k:TEAL if k==0 else TEALD,'scarfend',(.135,.545,.19))
    # ---- chest and hips: his belly over both
    m=8; tr=lambda y,f,s,b_,bone,sx=0: [M.v((math.sin(2*math.pi*(k+.5)/m)*s*1.04,y,math.cos(2*math.pi*(k+.5)/m)*(f if k in(0,1,6,7) else b_)*1.06),bone) for k in range(m)]
    bf=planar('belly',lambda p:(p[0],p[1])); bk=planar('back',lambda p:(p[0],p[1])); bu=lambda r,k,q:bf(q) if k in(0,6,7) else bk(q) if k in(2,3,4) else None
    ch=[tr(.70,.150,.165,.150,'chest'),tr(.575,.196,.210,.168,'chest'),tr(.405,.240,.242,.200,'chest')]; M.loft(ch,bu,ORANGE,'chest',(0,.52,0))
    hp=[tr(.455,.172,.186,.150,'hips'),tr(.345,.222,.236,.200,'hips'),tr(.245,.165,.205,.168,'hips')]; hb=M.v((0,.172,0),'hips'); M.loft(hp,bu,ORANGE,'hips',(0,.33,0)); M.cap(hp[-1],hb,lambda k,q:bf(q) if k in(0,6,7) else None,ORDARK,'hips',(0,.33,0)); M.lid(hp[0],ORDARK,'hips',(0,.3,0))
    # ---- arms and legs. A tube follows a line; cross-sections stand square to it
    def tube(path,rad,n,bone,piece,uvf=None,c=ORANGE,rot=0.,flat=1.,caps=(None,None),sx=(1,0,0)):
        path=[np.array(p,float) for p in path]; R=[]; inside=sum(path)/len(path)
        for i,p in enumerate(path):
            t=path[min(i+1,len(path)-1)]-path[max(i-1,0)]; t/=np.linalg.norm(t); a=np.cross(t,(0,0,1.)); a/=np.linalg.norm(a); b=np.cross(t,a); r=rad[i]; r=(r,r) if np.isscalar(r) else r
            R.append([M.v(p+a*math.cos(rot+2*math.pi*k/n)*r[0]+b*math.sin(rot+2*math.pi*k/n)*r[1],bone) for k in range(n)])
        M.loft(R,uvf(R) if uvf else None,c,piece,lambda r:(path[r]+path[r+1])/2)
        for e,ring in((0,R[0]),(1,R[-1])):
            if caps[e]=='open': continue
            elif caps[e] is None: M.lid(ring,ORDARK if c==ORANGE else c,piece,inside)
            else: tp=M.v(caps[e][0],bone); M.cap(ring,tp,(lambda k,q:[uvof(caps[e][2],*caps[e][3])]*3) if len(caps[e])>2 else None,caps[e][1],piece,inside)
        return R
    for sg,L in((1,'L'),(-1,'R')):
        P=lambda x,y,z:(sg*x,y,z)
        gl=lambda p:p
        tube([P(.185,.625,-.045),P(.292,.482,-.055)],[(.062,.060),(.060,.058)],5,'arm'+L,'upperarm',lambda R:lambda r,k,q:[uvof('fur',(k+i%2)/5.,1-i//2) for i in range(4)],ORANGE,.3,caps=(None,'open'))
        cuts=(1,.66,.20)
        tube([P(.268,.512,-.054),P(.308,.425,-.052),P(.330,.352,-.046)],[(.056,.055),(.062,.062),(.066,.070)],5,'hand'+L,'forearm',lambda R:lambda r,k,q:[uvof('glove',(k+i%2)/5.,cuts[r+i//2]) for i in range(4)],ORANGE,.3,caps=(None,(P(.333,.312,-.042),BROWN)))
        th=[M.v(P(*p),'hand'+L) for p in((.292,.405,.004),(.300,.352,.012),(.270,.372,.0),(.272,.350,.045))]
        for a,b in((0,1),(1,2),(2,0)): M.f([th[a],th[b],th[3]],None,BROWN,'forearm',P(.30,.375,-.01))
        tube([P(.135,.295,.0),P(.133,.180,.0)],[(.094,.098),(.086,.090)],6,'leg'+L,'thigh',lambda R:lambda r,k,q:[uvof('fur',(k+i%2)/6.,1-i//2) for i in range(4)],ORANGE,.52,caps=(None,'open'))
        # boot: 6 round. ring corners: front, front-out, back-out, back, back-in, front-in
        bx=.135; ring=lambda y,f,s,b_: [M.v(P(bx+x,y,z),'foot'+L) for x,z in((s*.62,f),(s,f*.30),(s*.72,-b_),(-s*.72,-b_),(-s,f*.30),(-s*.62,f))]
        B=[ring(.212,.092,.103,.092),ring(.138,.104,.096,.092),ring(.058,.186,.104,.100),ring(0,.180,.098,.096)]
        def buv(r,k,q):
            return [uvof('bootf',(V(i)[0]*sg-bx),V(i)[1]) for i in q] if k in(5,2) else [uvof('boot',V(i)[2],V(i)[1]) for i in q]
        M.loft(B,buv,BROWN,'boot',P(bx,.1,.0)); M.lid(B[0],ORDARK,'boot',P(bx,.1,0)); M.lid(B[-1],(58,34,28),'boot',P(bx,.1,0))
    # ---- tail: four pieces along the curve of the shared fox
    path=[(.045,.245,-.165),(.150,.300,-.262),(.245,.405,-.368),(.300,.560,-.415),(.335,.690,-.420)]; rad=[(.052,.052),(.092,.090),(.112,.108),(.110,.106),(.074,.072)]; tb=['tail1','tail2','tail3','tail4']; vv=[1,.88,.74,.50,.20]
    for i in range(4):
        a,b=np.array(path[i]),np.array(path[i+1]); uvf=(lambda i:lambda R:lambda r,k,q:[uvof('tail',(k+j%2)/5.,vv[i+j//2]) for j in range(4)])(i)
        e=(b-a)/np.linalg.norm(b-a)*.018; tube([a-e*(i>0),b+e*(i<3)],[rad[i],rad[i+1]],5,tb[i],'tail',uvf,ORANGE if i<3 else CREAM,.2,caps=(None,None if i<3 else ((.352,.775,-.425),(255,240,220))))
    # ---- satchel
    x0,x1,y0,y1,zb,zf=.062,.266,.258,.450,.140,.268; q=[M.v(p,'bag') for p in((x0,y1,zf-.012),(x1,y1,zf-.012),(x0,y0,zf),(x1,y0,zf),(x0,y1,zb),(x1,y1,zb),(x0,y0,zb),(x1,y0,zb))]; cen=(.165,.35,.2)
    f1=planar('bagf',lambda p:(p[0],p[1])); f2=planar('bags',lambda p:(p[2],p[1])); M.f(q[:4],f1(q[:4]),BROWN,'bag',cen,False)
    for a in([4,5,6,7],): M.f([q[i] for i in a],None,(96,54,40),'bag',cen,False)
    for a in([0,4,2,6],[1,5,3,7]): w=[q[i] for i in a]; M.f(w,f2(w),BROWN,'bag',cen,False)
    M.f([q[0],q[1],q[4],q[5]],None,(158,96,68),'bag',cen,False); M.f([q[2],q[3],q[6],q[7]],None,(70,40,32),'bag',cen,False)
    fl=[M.v(p,'bag') for p in((x0-.004,y1+.004,zf-.010),(x1+.004,y1+.004,zf-.010),(x0-.004,.352,zf+.022),(x1+.004,.352,zf+.022))]; M.f(fl,f1(fl),BROWN,'bag',cen,False)
    return M
def finish(M,ao=True):
    """corner list: position, normal, colour with soft shading, uv"""
    import psx
    V=np.array(M.V); B=np.array(M.B); tris=[]; 
    for f in M.F: i=f['ix']; tris+=[i[:3]] if len(i)==3 else [i[:3],[i[1],i[3],i[2]]]
    R=psx.Rays(V,np.array(tris)); TT=np.array(tris); TN=np.cross(V[TT[:,1]]-V[TT[:,0]],V[TT[:,2]]-V[TT[:,0]]); FN=[]
    for f in M.F: a,b,c=[V[i] for i in f['ix'][:3]]; n=np.cross(b-a,c-a); n2=np.cross(V[f['ix'][1]]-V[f['ix'][3]],V[f['ix'][2]]-V[f['ix'][3]])*-1 if len(f['ix'])==4 else 0; n=n+n2; FN.append(n)
    acc={}
    for f,n in zip(M.F,FN):
        for i in f['ix']: k=(tuple(np.round(M.V[i],4)),f['piece']); acc.setdefault(k,[]).append(n)
    rng=np.random.RandomState(1); d=rng.normal(size=(200,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); out=[]; cache={}
    for f,n in zip(M.F,FN):
        fn=n/max(np.linalg.norm(n),1e-9); cor=[]
        for i in f['ix']:
            k=(tuple(np.round(M.V[i],4)),f['piece']); s=sum(x for x in acc[k] if np.dot(x,fn)/max(np.linalg.norm(x),1e-9)>(.35 if f['smooth'] else .95)); s=s/max(np.linalg.norm(s),1e-9)
            kk=(k,tuple(np.round(s,2)))
            if kk not in cache:
                e=np.where((d@s)[:,None]<0,-d,d); e=e+s*.15; e/=np.linalg.norm(e,axis=1,keepdims=True); t,h,_=R(np.array(M.V[i])+s*.012,e,1e-3,.45); w=(e@s)*(.75+.25*e[:,1]); hit=(t>0)&((TN[h]*e).sum(1)<0); cache[kk]=(w*np.where(hit,np.clip(t/.45,0,1)**.6,1)).sum()/w.sum()
            cor.append((s,cache[kk]))
        out.append(cor)
    return FN,out
def arrays():
    M=build(); FN,cor=finish(M); return M,cor
def count(M): return sum(len(f['ix'])-2 for f in M.F)
def share():
    """for the neighbour: one list of corners, rest pose. picture x colour / 128 is the colour on the screen; a soft light from the upper left front is in the colours"""
    M,cor=arrays(); tex=paint_all(); pos=[];uv=[];col=[];tri=[];bone=[]; L=np.array([-.45,.62,.64]); L/=np.linalg.norm(L)
    for f,c in zip(M.F,cor):
        i0=len(pos)
        for k,i in enumerate(f['ix']):
            q=np.array(f['c'][k] if isinstance(f['c'],list) else f['c'],float); g=(.42+.58*c[k][1])*(.72+.42*max(0,float(np.dot(c[k][0],L))))
            pos.append(M.V[i]); bone.append(M.B[i]); uv.append(((f['uv'][k][0]+.5)/128,(f['uv'][k][1]+.5)/128) if f['uv'] else (28/128,122/128)); col.append(np.clip((np.full(3,128.) if f['uv'] else q*128/255)*g,0,255))
        tri.append((i0,i0+1,i0+2)); 
        if len(f['ix'])==4: tri.append((i0+1,i0+3,i0+2))
    d=dict(pos=np.array(pos,np.float32),uv=np.array(uv,np.float32),col=np.rint(col).astype(np.uint8),tri=np.array(tri,np.int32),bone=np.array(bone,np.int32),tex=tex)
    o=H+'/../shared/data/pip95.npz'; np.savez_compressed(o+'.tmp.npz',**d); os.replace(o+'.tmp.npz',o); return d
if __name__=='__main__':
    M,cor=arrays(); by={}
    for f in M.F: by[f['piece']]=by.get(f['piece'],0)+len(f['ix'])-2
    print(count(M),'triangles',by); d=share(); print({k:v.shape for k,v in d.items()}, len(np.unique(M.B)),'stiff pieces')
