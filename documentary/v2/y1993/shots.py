"""The five shots of 1993. Every camera move and event is a share of the shot (0 to 1); what lives moves by time, on DOOM's clock of 35 steps a second."""
import math
from doom import Engine,still
TICS=35; EYE=41
def tics(t): return int(math.floor(t*TICS+1e-6))
def clamp(x,a=0.,b=1.): return a if x<a else b if x>b else x
def ease(x): x=clamp(x); return x*x*(3-2*x)
def soft(x): x=clamp(x); return x*x*x*(x*(6*x-15)+10)
def mix(a,b,k): return a+(b-a)*k
def knots(ks,x): # a smooth road through (x,value) pairs
    if x<=ks[0][0]: return ks[0][1]
    for i in range(len(ks)-1):
        (a,p),(b,q)=ks[i],ks[i+1]
        if x<=b:
            m=lambda j: 0. if j<=0 or j>=len(ks)-1 else (ks[j+1][1]-ks[j-1][1])/(ks[j+1][0]-ks[j-1][0]); h=b-a; t=(x-a)/h; t2,t3=t*t,t*t*t
            return (2*t3-3*t2+1)*p+(t3-2*t2+t)*h*m(i)+(-2*t3+3*t2)*q+(t3-t2)*h*m(i+1)
    return ks[-1][1]
def heading(cx,cy,x,y): return math.degrees(math.atan2(y-cy,x-cx))
# ---- what lives in the meadow. Frames change every so many steps of the clock, as DOOM's "states" do
WALK='ABCD' # step, stand, other step, stand: four steps of the clock each, like DOOM's running marine
def pip(x,y,a,g,run=False,blink=False):
    if run: f=WALK[tics(g)//4%4]
    else: f='F' if blink else 'BE'[tics(g)//18%2]
    return ('PIPF',f,x,y,0,a,0)
def coin(x,y,g,k=0): return ('COIN','ABCD'[(tics(g)//4+k)%4],x,y,14,0,1)
def bug(x,y,a,g): return ('THRN','AB'[tics(g)//7%2],x,y,0,a,0)
def flutter(cx,cy,r,g,p): return ('FLUT','AB'[(tics(g)//5+int(p*3))%2],cx+r*math.sin(g*.9+p)+r*.3*math.sin(g*2.3+p*2),cy+r*.7*math.cos(g*.7+p*1.7),44+9*math.sin(g*1.7+p),0,0)
class Shot:
    level='E1M1'
    def __init__(s,e,secs): s.e=e; s.secs=secs; e.level(s.level); s.base=still([t for t in e.map['things'] if s.keep(t)])
    def keep(s,t): return True
    def frame(s,k,n): # k: share of the shot, n: number of the picture
        g=k*s.secs; cam,things=s.scene(k,g); s.e.scene(tics(g),cam,s.base+things); return s.e.draw()
class Who(Shot):
    """Portrait. Pip on the path, the mill far behind him"""
    X,Y,A=2,352,285.
    def keep(s,t): return math.hypot(t[1]-s.X,t[2]-s.Y)>120 or t[0] in('PINE','MILL')
    def scene(s,k,g):
        o=math.radians(s.A+mix(16,21,soft(k))); d=58.; c=(s.X+d*math.cos(o),s.Y+d*math.sin(o)); b=.56<k<.56+.12/max(s.secs,.1)
        return (*c,30.,heading(*c,s.X,s.Y)),[pip(s.X,s.Y,s.A,g,blink=b),coin(-30,560,g),coin(-30,630,g,1),flutter(70,520,22,g,.4)]
class Strips(Shot):
    """The walk, the stop, and the picture drawn again stroke by stroke in the order the engine really draws it"""
    STOP,GO=.17,.88; GHOST=27
    def walk(s,g,T): # game time -> where we are
        return knots([(0,-150),(T*.6,300),(T,520)],g)
    def scene(s,k,g):
        import level
        T=s.secs*(s.STOP+1-s.GO); t=g if k<s.STOP else s.secs*s.STOP if k<s.GO else g-s.secs*(s.GO-s.STOP); y=s.walk(t,T); x=level.pathx(y)+18; v=clamp((T-t)/.4)*clamp(t/.3+.4)
        z=EYE+2.4*math.sin(t*2*math.pi*35/20)*v; a=90+knots([(0,3),(T*.25,1),(T*.5,2.5),(T*.8,1.5),(T,2)],t); L=[]
        for i in range(9): cy=40+i*62; L.append(coin(level.pathx(cy)-32,cy,t,i+5))
        bx=-150+t*62; L.append(bug(bx,654,0,t)); L+=[flutter(-66,480,16,t,.3),flutter(70,600,18,t,2.1),flutter(-96,190,18,t,4.2)]
        s.t=t; return (x,y,z,a),L
    def frame(s,k,n):
        g=k*s.secs; cam,things=s.scene(k,g); s.e.scene(tics(s.t),cam,s.base+things)
        if not s.STOP<=k<s.GO: return s.e.draw()
        u=(k-s.STOP)/(s.GO-s.STOP); a,st=s.e.draw(); R=st['runs']; dim=.09
        if u<dim: return s.e.draw(0,int(round(s.GHOST*ease(u/dim))))
        # three acts: walls; floors and sky; then what stands on them. Each begins slowly enough to be followed and quickens
        w=sum(c for q,c in R if q=='W'); p=sum(c for q,c in R if q in 'FS'); m=sum(c for q,c in R if q in 'TM'); v=(u-dim)/(1-dim-.03); q=0
        for a0,a1,N,h in ((0,.48,w,2.6),(.48,.79,p,1.7),(.79,1.,m,3.0)):
            x=clamp((v-a0)/(a1-a0)); q+=N*(math.exp(h*x)-1)/(math.exp(h)-1)
        s.acts=(w,p,m); return s.e.draw(int(math.ceil(q)),s.GHOST)
class Cutouts(Shot):
    """The avenue with its trees nailed down, seen from the front, from the side, and turned back to us"""
    level='E1M3'
    def keep(s,t): # an open lawn where the camera goes, and nothing right behind the rows that would fill the gap a vanished tree leaves
        n,x,y=t[:3]; return n!='SIGN' and (n=='MILL' or not(190<x<520 and 370<y<780)) and not(-420<x<-128 and 380<y<800) and not(n in('FLYL','FLBL','GRAS','FLYS','FLBS','GRSS') and 40<x<200 and 380<y<740)
    front=[(n,'A',x,y,0,0,0) for n,x,y in (('FLBS',232,428),('GRSS',246,456),('FLBL',244,524),('GRAS',214,560),('FLYS',250,604),('GRSS',250,664),('FLYL',236,690),('FLBS',214,400))]
    def cam(s,k):
        x=knots([(0,0),(.22,3),(.33,52),(.44,170),(.56,294),(.66,322),(1,326)],k); y=knots([(0,236),(.22,396),(.33,448),(.44,457),(.57,488),(.74,602),(1,604)],k); a=knots([(0,90),(.17,91),(.32,136),(.42,169),(.56,180),(.72,189),(1,189)],k); z=knots([(0,EYE),(.4,EYE),(.66,50),(1,52)],k); return x,y,z,a
    def scene(s,k,g):
        import level
        from doom import META
        c=s.cam(k); w=META['pine'][0]; order=sorted(range(8),key=lambda i:level.PINES[i][1]-level.PINES[i][0]*1.3) # the near row from left to right, then the far one
        for r,i in enumerate(order):
            px,py=level.PINES[i]; f=ease((k-.755-(r%4)*.036-(r//4)*.02)/.07); want=heading(px,py,c[0],c[1])+90; a=math.radians(mix(0.6,want,f)); ax=w/2 # 0 = the picture faces south, towards the beginning of the path
            s.e.say('line %d %.5f %.5f %.5f %.5f'%(s.e.map['pines'][i],px-ax*math.cos(a),py-ax*math.sin(a),px+(w-ax)*math.cos(a),py+(w-ax)*math.sin(a)))
        return c,[coin(-20,470+i*62,g,i) for i in range(4)]+[flutter(-40,640,18,g,1.)]+s.front
class Eight(Shot):
    """Round Pip, then round the mill. The drawing changes at every eighth of a turn"""
    CUT=.70; PX,PY=392,560
    def keep(s,t): return not(t[0]!='MILL' and math.hypot(t[1]-s.PX,t[2]-s.PY)<150)
    def __init__(s,e,secs): super().__init__(e,secs); import level; s.lawn=s.base; s.mill=still([t for t in e.map['things'] if math.hypot(t[1]-level.MILL[0],t[2]-level.MILL[1])>215 or t[0] in('MILL','BUSS')])
    def scene(s,k,g):
        import level
        if k<s.CUT:
            u=k/s.CUT; o=math.radians(270-12+u*340); d=74.; c=(s.PX+d*math.cos(o),s.PY+d*math.sin(o)); s.base=s.lawn; return (*c,33.,heading(*c,s.PX,s.PY)),[pip(s.PX,s.PY,270,g)]
        u=(k-s.CUT)/(1-s.CUT); o=math.radians(270-34+u*216); d=168.; x,y=level.MILL; c=(x+d*math.cos(o),y+d*math.sin(o)); s.base=s.mill; return (*c,level.TOP+62.,heading(*c,x,y)),[]
class Dim(Shot):
    """Evening. We run close behind him, then stand still, and he runs off into the dark"""
    level='E1M2'
    def keep(s,t): return t[0]!='SIGN'
    def pipy(s,g): return -40+745*g/s.secs # he reaches the foot of the stair with the last picture
    def scene(s,k,g):
        import level
        T=s.secs; y=s.pipy(g); c=knots([(0,-106),(.3,s.pipy(.3*T)-70),(.52,s.pipy(.52*T)-130),(.7,s.pipy(.6*T)-120),(1,s.pipy(.62*T)-112)],k); x=level.pathx(c); a=level.pathx(y+8)-level.pathx(y-8)
        L=[pip(level.pathx(y)-10,y,90-math.degrees(math.atan2(a,16)),g,run=True)]
        for i in range(11):
            cy=76+i*62
            if cy>y-2: L.append(coin(level.pathx(cy)+30,cy,g,i)) # what he has passed he has picked up
        return (x+12,c,37+1.6*math.sin(g*2*math.pi*35/20)*(1-ease((k-.6)/.3)),90+knots([(0,8),(.35,5),(1,4)],k)),L
SHOTS={'who93':Who,'strips':Strips,'cutouts':Cutouts,'eight':Eight,'dim':Dim}
