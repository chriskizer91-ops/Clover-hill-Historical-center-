"""The five shots of 2002. Every move and event is a share of the shot (0 to 1) unless it says seconds."""
import numpy as np
from scene import *
import hero as H
ease=lambda a,b,x:float(sm(a,b,x))
def ease2(a,b,x):t=float(np.clip((x-a)/(b-a),0,1));return t*t*t*(t*(6*t-15)+10)
def pop(x):   # springs up, a little too big, settles
    x=np.clip(x,0,1);return 1+2.2*(x-1)**3+1.2*(x-1)**2
deg=np.radians
def curve(K,u):
    """a smooth line through (share, values...) points"""
    from scipy.interpolate import PchipInterpolator;K=np.array(K,float);return PchipInterpolator(K[:,0],K[:,1:])(np.clip(u,K[0,0],K[-1,0]))
def dirs(az,el=0.):return np.array([np.sin(az)*np.cos(el),np.sin(el),-np.cos(az)*np.cos(el)])     # az: from north over east
def blink(sec,at,eyes='open',half=True):
    """half shut, shut, half shut, as the game did it: 0.05, 0.09, 0.06 seconds"""
    for a in at:
        d=sec-a
        if 0<=d<.0667:return 'half'
        if .0667<=d<.1667:return 'shut'
        if .1667<=d<.2334:return 'half'
    return eyes
class Shot:
    clear=()
    def __init__(s,S,secs,n):s.S=S;s.secs=secs;s.n=n;s.setup()
    def u(s,k):return k/max(1,s.n-1)
    def common(s,t,sea_mid,sea_amp=1.,stars=(200,6,90,1.),**k):
        S=s.S;S.clear();S.sky(t);S.land();S.sea(t,sea_mid,sea_amp);S.decals()
        S.meadow(t,**k);s.st=stars
    def gullset(s,t,L):
        """L: centre x,z, radius, height, turns a second, phase, size"""
        G=[]
        for cx,cz,r,y,sp,ph,z in L:
            a=t*sp*2*np.pi+ph;p=(cx+np.cos(a)*r,y+.5*np.sin(a*2+ph),cz+np.sin(a)*r*.7);d=np.array([-np.sin(a)*r,np.cos(a)*r*.7])*np.sign(sp);w=(t*.9+ph)%3.2;f=np.sin(t*2*np.pi*1.5+ph*3)*(1 if w<1.9 else .18);G.append((p,np.arctan2(d[0],d[1]),f,z))
        s.S.gulls(G)
class Who(Shot):
    """the portrait of the four ages: he stands and looks at us"""
    def setup(s):
        s.p=np.array([18.2,0,-169.4]);s.p[1]=s.S.W.sand.at(s.p[0],s.p[2])[0];s.az=1.03;s.M=[]
        for k in range(s.n):t=k/30+.9;o=lerp(17,22,s.u(k));f=np.arctan2(*(-dirs(s.az))[[0,2]])-deg(19.5);r,q=H.stand(t,look=deg(o)*.86,nod=-.03,tilt=.05);s.M.append(H.place(r,q,s.p,f))
        s.f=f;s.sc=H.Scarf(s.M,wind=lambda k,X:np.array([-.6+.5*np.sin(k*.21),.25*np.sin(k*.33),.5*np.sin(k*.27+X[0,0])])*1.1)
    def draw(s,k):
        S=s.S;u=s.u(k);t=k/30+.9;o=s.f+deg(lerp(17,22,u));c=np.array([np.sin(o),0,np.cos(o)]);eye=s.p+c*2.6+[0,.72,0];S.begin(eye,s.p+[0,.70,0],36,t);P=S.pd.bend(s.M[k],(s.sc.C[k],s.sc.F[k]));S.hero_shadow_make(P[0],LIGHT,s.p);s.common(t,(S.eye+S.fwd*22)[[0,2]],avoid=[(eye[0],eye[2],s.p[0],s.p[2],.9)]);s.gullset(t,[(34,-196,9,7.4,.05,1.9,1.25),(37,-190,12,9.6,-.04,4.2,1.1)])
        S.hero_shadow_lay(s.p[1]+.045);S.soften(16,75);S.sparkle(t,*s.st);S.hero(P,s.M[k][4],S.right*.56+S.up*.60-S.fwd*.70,eyes=blink(k/30,[s.secs*.52]));S.glow()
class Drawn(Shot):
    """the PlayStation Pip is drawn over from the feet up: first ink, then colour. Then the sea"""
    P0=np.array([0,0,-164.])
    def setup(s):
        s.az=1.70;s.f=np.arctan2(*(-dirs(s.az))[[0,2]])-deg(17);s.M=[];s.J=[]
        for k in range(s.n):
            u=s.u(k);t=k/30;sec=k/30;joy=ease(.385,.43,u)*(1-ease(.60,.66,u));hop=0.;tj=(u-.395)*s.secs
            if 0<tj<.42:hop=.11*np.sin(tj/.42*np.pi)
            st=-.03*np.sin((tj+.10)/.10*np.pi) if -.1<tj<0 else .025*np.sin(tj/.42*np.pi) if 0<=tj<.42 else -.04*np.sin((tj-.42)/.18*np.pi) if .42<=tj<.6 else 0.
            r,q=H.stand(t+.4,look=deg(15),nod=-.02,tilt=.05*np.sin(t*2.2)+.06*joy,wag=1+1.6*joy,perk=joy)
            if joy>0:
                for S_,m in(('L',1),('R',-1)):H.add(r,'arm'+S_,0,-.35*joy,m*.75*joy);H.add(r,'hand'+S_,0,-.5*joy,m*.35*joy)
            s.M.append(H.place(r,q,s.P0+[0,hop+.025,0],s.f,st));s.J.append(joy)
        s.sc=H.Scarf(s.M,wind=lambda k,X:np.array([-.5+.5*np.sin(k*.17),.2*np.sin(k*.31),.4*np.sin(k*.23)]))
    def draw(s,k):
        S=s.S;u=s.u(k);t=k/30;c=-dirs(s.az);w=ease2(.545,.93,u)
        eye=curve([(0,*(s.P0+c*2.75+[0,.78,0])),(.50,*(s.P0+c*2.45+[0,.90,0])),(.565,*(s.P0+c*2.35+[0,1.05,-.15])),(.70,-1.7,3.6,-168.4),(.84,1.2,5.8,-173.2),(1.,4.2,6.3,-176.2)],u)
        az,pt,fv=curve([(0,s.az,deg(-1.8),36),(.52,s.az+.01,deg(-3.),36),(.62,1.62,deg(-6.),38),(.73,1.34,deg(-10.),42),(.88,1.21,deg(-7.6),43),(1.,1.19,deg(-6.0),43)],u);d=dirs(az,pt);S.begin(eye,eye+d,fv,t)
        GU=[(21,-181.5,6,8.0,.085,3.9,1.5),(25,-189,7,8.9,-.075,5.6,1.6),(33,-196,11,8.8,-.045,.6,1.3),(41,-201,10,11.0,.05,4.0,1.5),(18.5,-185,4.5,6.9,-.10,2.7,1.2),(50,-184,12,12.5,-.04,2.2,1.5),(22,-176,6,9.6,.055,3.6,1.1)];M=s.M[k];P=S.pd.bend(M,(s.sc.C[k],s.sc.F[k]));L=norm(S.right*.55+S.up*.62-S.fwd*.66)*(1-ease(.54,.68,u))+norm(LIGHT+[-.3,.2,0])*ease(.54,.68,u);S.hero_shadow_make(P[0],LIGHT,s.P0)
        s.common(t,(S.eye+S.fwd*lerp(26,34,w))[[0,2]],stars=(420,14,120,1.15),avoid=[(-3.2,-164.9,0,-164,1.15)],far=34);S.hero_shadow_lay(.055)
        s.gullset(t,GU);S.soften(lerp(16,40,w),lerp(75,135,w));S.sparkle(t,*s.st)
        # the line rises from .07 to .33 of the shot; ink runs ahead of the paint
        a=np.clip((u-.07)/.27,0,1);h=lerp(-.12,1.75,a);hi=h+.30;up=0<a<1
        if a<=0:S.hero95(np.round(s.M[(k//2)*2]*1024)/1024)
        elif up:S.hero95(np.round(s.M[(k//2)*2]*1024)/1024,above=hi+.025)
        lt=(u-.395)*s.secs-.42                                          # he lands from his hop: a ring of puffs
        if 0<lt<.45:
            q=lt/.45;S.sprites([((s.P0[0]+np.cos(a)*(.28+.55*q),.07+.16*q,s.P0[2]+np.sin(a)*(.28+.55*q)),.10*np.sin(np.pi*min(1,q*.86+.14)),0 if i%2 else 1,(255,255,255,255),a+q) for i,a in enumerate(np.arange(8)/8*6.283+.3)],'puffs')
        joy=s.J[k];sec=u*s.secs;face=dict(eyes='open',brows='calm',mouth='smile')
        if u>.355:face['eyes']=blink(sec,[.362*s.secs],'open')
        if joy>.5:face=dict(eyes='happy' if u>.425 else 'wide',brows='up',mouth='open')
        if .53<u:face=dict(eyes='left' if u<.60 else 'open',brows='up',mouth='open')
        if a>0:S.hero(P,M[4],L,clip=h+.025 if up else None,inkclip=hi+.025 if up else None,**face)
        if up:
            f=ease(0,.06,a)*(1-ease(.93,1,a));S.ring(s.P0,h+.03,.50+.05*np.sin(t*9),f,t);r=np.random.default_rng(5);L_=[]
            for i in range(26):
                a0=r.uniform(0,.95);q=(a-a0)*4.2;an=r.uniform(0,6.28);rr=.50+.16*r.random()
                if 0<q<1 and np.cos(an+q)*c[0]+np.sin(an+q)*c[2]<.45:L_.append(((s.P0[0]+np.cos(an+q)*rr,lerp(-.1,1.75,a0)+.05+q*.55,s.P0[2]+np.sin(an+q)*rr),.055*np.sin(q*np.pi)*(1+r.random()),4 if i%3 else 3,(255,250,210,255),q*2+an))
            S.sprites(L_,'sparks')
        S.glow()
class Ink(Shot):
    """the lamp goes round him; then the black copy comes out from behind, stands beside him, and slips back"""
    p=np.array([12.6,0,-189.2])
    def setup(s):
        s.az=1.02;s.f=np.arctan2(*(-dirs(s.az))[[0,2]])-deg(16);s.M=[]
        for k in range(s.n):t=k/30;u=s.u(k);r,q=H.stand(t,look=deg(13)*(1-.9*ease(.47,.54,u)*(1-ease(.80,.86,u)))+deg(-34)*0,nod=-.02,tilt=.03);s.M.append(H.place(r,q,s.p,s.f))
        s.sc=H.Scarf(s.M,wind=lambda k,X:np.array([-.5+.5*np.sin(k*.17),.2*np.sin(k*.31),.4*np.sin(k*.23)]))
    def draw(s,k):
        S=s.S;u=s.u(k);t=k/30;out=ease2(.44,.60,u)*(1-ease2(.80,.955,u));vd=dirs(s.az);rt=np.array([-vd[2],0,vd[0]]);side=.50*out;eye=s.p-vd*lerp(2.32,2.62,out)+rt*side+[0,.86,0];S.begin(eye,s.p+rt*side+[0,.72,0],36,t)
        M=s.M[k];P=S.pd.bend(M,(s.sc.C[k],s.sc.F[k]));a=ease2(.015,.415,u)*2*np.pi;base=.72                      # the lamp: once round him
        key=lambda a:norm(rt*np.sin(a)*.86-vd*np.cos(a)*.86+np.array([0,.52,0]));L=key(base+a);S.hero_shadow_make(P[0],norm(L*[1,1,1]+[0,.12,0]),s.p)
        s.common(t,(S.eye+S.fwd*22)[[0,2]],avoid=[(eye[0]-rt[0]*.4,eye[2]-rt[2]*.4,s.p[0]+rt[0]*.5,s.p[2]+rt[2]*.5,1.75)],far=30);s.gullset(t,[(36,-192,10,6.4,.05,1.9,1.3),(42,-186,12,10.6,-.045,4.2,1.4)]);S.hero_shadow_lay(.035);S.soften(15,70);S.sparkle(t,*s.st)
        eyes=blink(t,[.05*s.secs,.70*s.secs],'open')
        if .50<u<.80 and eyes=='open':eyes='left'
        if out>0:
            sh=rt*(1.04*out)+vd*(.46*ease(0,.30,out)-.16*ease(.6,1.,out))+np.array([0,.05*ease(0,.3,out),0]);q=s.p+sh*[1,0,1];n=16;D=np.array([q+[0,.012,0]]+[q+[np.cos(i/n*6.283)*.34,.012,np.sin(i/n*6.283)*.25] for i in range(n)]);S.g.draw(S.MV,D,[(0,i+1,(i+1)%n+1) for i in range(n)],C_COL,col=[np.tile(np.array((24,50,60,int(110*out)),np.uint8),(n+1,1))],cull='none',blend='alpha',zwrite=False,zoffset=-60,name='copy shadow')
            S.hero(P,M[4],L,ink=False,eyes=eyes);S.hero(P,M[4],L,colour=False,face=False,inkshift=sh,inkscale=1.25)
        else:S.hero(P,M[4],L,eyes=eyes)
        f=ease(.0,.04,u)*(1-ease(.385,.425,u))
        if f>.01:S.star(s.p+np.array([0,.80,0])+(rt*np.sin(base+a)*.84-vd*np.cos(base+a)*.70)+[0,.42+(.55 if np.cos(base+a)>0 else -.30)*np.cos(base+a),0],.080*f,t)
        S.glow()
class Sea(Shot):
    """low over the waves, between the rock and the lighthouse, towards the sun"""
    amp=2.5
    def setup(s):pass
    def draw(s,k):
        S=s.S;u=s.u(k);t=k/30+3.;x,z,y,az,pt=curve([(0,27.2,-183.2,1.5,.99,deg(-3.)),(.3,29.3,-183.0,1.2,1.03,deg(-3.)),(.65,33.0,-182.8,1.0,1.09,deg(-3.)),(1,36.6,-182.8,1.1,1.17,deg(-3.))],u);h=float(S.swell(np.array([x]),np.array([z]),t,s.amp)[0][0]);y+=.45*h;d=dirs(az,pt);S.begin((x,y,z),np.array((x,y,z))+d,50,t,roll=.022*np.sin(t*1.15))
        S.clear();S.sky(t);S.land();S.sea(t,(S.eye+S.fwd*17)[[0,2]],s.amp,step=.6);S.decals();net=ease(.10,.22,u)*(1-ease(.60,.74,u))
        if net>.01:S.net(net)
        S.meadow(t,far=30);s.st=(320,5,90,1.15);s.gullset(t,[(46,-190,8,6.6,.07,3.3,1.25),(52,-186,9,8.6,-.06,1.0,1.4),(40,-186,7,5.4,.065,5.4,1.1),(58,-196,10,10.0,.05,2.2,1.6)]);S.soften(28,120);S.sparkle(t,*s.st);S.glow()
class Trail(Shot):
    """he runs through the meadow; flowers come up where he has stepped"""
    z0=-190.
    def setup(s):
        s.v=5.2;s.x0=13.0-s.v*s.secs;s.M=[];s.yaw=np.pi/2
        for k in range(-1,s.n):sec=k/30;d=s.v*sec;ph=d/2.7925;r,q=H.run(ph,sec);b=.028*np.sin(4*np.pi*ph+.4);s.M.append(H.place(r,q,s.at(sec),s.yaw+.05*np.sin(sec*1.7),b))
        s.M=s.M[1:];s.sc=H.Scarf(s.M,wind=lambda k,X:np.array([3.2+.5*np.sin(k*.31),4.6+.6*np.sin(k*.43+.5),-6.4+.6*np.sin(k*.27)]),anchor=(.200,.70,.06),length=.46,start=(-1,.3,-.6),drag=3.4,grav=5.,flutter=(.065,2.4,.95),face=(1.,.35,-.2),before=(-s.v,0,0))
        # footfalls: twice a stride, a little to the left and right of his line
        r=np.random.default_rng(12);s.F=[];s.G=[];s.steps=[];half=2.7925/2;x=s.x0-half*9;i=0
        while x<14.:
            sec=(x-s.x0)/s.v;sd=(1 if i%2 else -1)*.17;z=s.at(sec)[2]+sd;s.steps.append((sec,x,z))
            for q in range(13):s.F.append((sec+.08+.05*q+r.uniform(0,.05),x-.1+r.uniform(-.70,.70),z+sd*.9+np.clip(r.normal(0,.32),-.8,.8),r.uniform(1.05,1.6),r.uniform(0,6.28),r.integers(0,4)))
            for q in range(2):a=r.uniform(0,6.28);s.G.append((sec+.06+.08*q,x+np.cos(a)*.3,z+np.sin(a)*.35+sd,r.uniform(.45,.75),r.uniform(0,6.28)))
            x+=half;i+=1
        s.F=np.array(s.F);s.G=np.array(s.G)
    def at(s,sec):x=s.x0+s.v*sec;return np.array([x,0.,s.z0+.5*np.sin((x-3)*.16)])
    def draw(s,k):
        S=s.S;u=s.u(k);t=k/30;p=s.at(t);ah,sd,h,ly,lx,fv=curve([(0,3.0,-.55,.46,.90,-.1,38),(.33,2.75,-.95,.50,.88,-.1,38),(.45,1.55,-2.25,.95,.74,.0,40),(.57,-1.6,-2.7,1.65,.62,.3,42),(.70,-4.4,-2.2,2.15,.80,.9,45),(1,-5.6,-2.2,2.45,1.10,1.3,47)],1-u);eye=p+[ah,h,-sd*1.];S.begin(eye,p+[lx,ly,0],fv,t);M=s.M[k];P=S.pd.bend(M,(s.sc.C[k],s.sc.F[k]));bk=1-ease(.38,.55,u);L=norm(LIGHT*1.0-S.fwd*lerp(.45,.55,bk)+S.right*lerp(.2,.35,bk)+[0,.25,0])
        S.hero_shadow_make(P[0],LIGHT,p);B=[(p[0]-.1,p[2],1.,1.5),(p[0]-1.0,p[2],.7,1.3),(p[0]-2.,p[2],.4,1.1)];a=s.at(t-2);b=s.at(t+1.2)
        F=s.F;g=(t-F[:,0])/.42;m=g>0;Fx=np.stack([F[m,1],np.zeros(m.sum()),F[m,2],F[m,3]*pop(g[m]),F[m,4],F[m,5]],1);G=s.G;g=(t-G[:,0])/.42;m=g>0;Gx=np.stack([G[m,1],np.zeros(m.sum()),G[m,2],G[m,3]*pop(g[m]),G[m,4]],1)
        s.common(t,(S.eye+S.fwd*24)[[0,2]],avoid=[(a[0]-6,s.z0,b[0]+9,s.z0,1.05)]+([(eye[0]-.6,eye[2],eye[0]+.6,eye[2],1.5)]),bend=B,far=32,fextra=Fx,extra=Gx,most=1300);S.hero_shadow_lay(.035);s.gullset(t,[(30,-187,9,6.5,.06,.8,1.3),(37,-196,10,9.0,-.05,2.6,1.4)]);S.soften(20,85);S.sparkle(t,*s.st)
        S.hero(P,M[4],L,eyes='open' if u<.62 else 'left' if u<.69 else 'half' if u<.70 else 'shut' if u<.72 else 'right' if u<.79 else 'wide' if u<.85 else 'happy' if u<.93 else 'open',brows='up',mouth='open')
        L_=[]
        for sec,x,z in s.steps:
            q=(t-sec)/.45
            if 0<q<1:
                for i,(dx,dz) in enumerate(((-.12,.08),(-.2,-.1))):L_.append(((x+dx-q*.25,.06+q*.16,z+dz*(1+q)),(.05+.10*np.sin(q*np.pi*.9))*(1-.25*i),0 if i else 1,(255,255,255,255),q*1.4+i*2+x))
        S.sprites(L_,'puffs');S.glow()
SHOTS=dict(who02=Who,drawn=Drawn,ink=Ink,sea=Sea,trail=Trail)
