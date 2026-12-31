"""Billboard Meadow as a DOOM map: flat areas ("sectors"), each with a floor height, a floor picture and one light level, bounded by upright walls.
Areas are given as polygons, later ones lie on top of earlier ones; this cuts them into the lines a DOOM map is made of.
Units are DOOM's: Pip is about 60 high, x runs east, y north. The path leads north to the mill, as it does in the game."""
import math,struct,random
SKY=512; EYE=41                                      # EYE: the height of the player's eyes in DOOM
MILL=(0,1000); TOP=108; PINES=[(sx*122,y) for y in (404,504,604,704) for sx in (-1,1)]
def ring(cx,cy,rx,ry,n,seed,wob=.08,rot=0):
    r=random.Random(seed); return [(round(cx+math.cos(a)*rx*(q:=1+r.uniform(-wob,wob))),round(cy+math.sin(a)*ry*q)) for a in (rot+2*math.pi*k/n for k in range(n))]
def ribbon(spine,half):
    L,R=[],[]
    for i,(x,y) in enumerate(spine):
        a=spine[max(0,i-1)]; b=spine[min(len(spine)-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); h=half[i] if isinstance(half,(list,tuple)) else half; L.append((round(x-dy/n*h),round(y+dx/n*h))); R.append((round(x+dy/n*h),round(y-dx/n*h)))
    return R+L[::-1]
PATH=[(-58,-330),(-14,-200),(24,-70),(26,60),(2,190),(-4,320),(0,430),(0,560),(0,690),(0,752)]
FORK=[(20,736),(130,736),(236,780),(318,880),(338,1040),(330,1180),(322,1300),(322,1400)]
AREAS=[]
def area(name,poly,floor=0,ff='GRASS1',light=0,ceil=SKY,cf='F_SKY1',side='CLIFG',up='STONE'): AREAS.append(dict(name=name,poly=[(int(x),int(y)) for x,y in poly],floor=floor,ceil=ceil,ff=ff,cf=cf,light=light,side=side,up=up))
def meadow():
    AREAS.clear(); B=(-900,-640,900,1900); box=lambda m:[(B[0]+m,B[1]+m),(B[2]-m,B[1]+m),(B[2]-m,B[3]-m),(B[0]+m,B[3]-m)]
    area('rim',box(0),96,ceil=96); area('bank',box(24),96)
    area('high',[(-876,1100),(-560,1330),(-420,1500),(-160,1540),(120,1500),(228,1470),(228,1876),(-876,1876)],190); area('high2',[(420,1470),(560,1430),(700,1240),(876,1130),(876,1876),(420,1876)],190)
    area('meadow',[(-420,-400),(-150,-440),(170,-430),(430,-370),(610,-230),(640,20),(600,260),(660,480),(640,760),(560,1010),(590,1190),(500,1330),(412,1400),(412,1420),(232,1420),(232,1400),(110,1440),(-120,1470),(-330,1390),(-520,1230),(-590,1000),(-560,800),(-650,560),(-690,300),(-640,40),(-600,-220)],0)
    # darker turf under the trees, flowers where the sun gets in
    area('d1',[(-230,370),(-78,350),(-80,770),(-250,790)],ff='GRASS2'); area('d2',[(80,350),(244,390),(268,560),(230,740),(86,740)],ff='GRASS2')
    area('d3',ring(-480,560,120,170,7,3),ff='GRASS2'); area('d5',ring(-330,-150,190,110,7,5),ff='GRASS2'); area('d7',ring(-430,1130,130,140,6,16),ff='GRASS2')
    area('f1',ring(176,30,80,120,7,7),ff='GRASS3'); area('f4',ring(246,540,44,170,7,10),ff='GRASS3'); area('f3',ring(-150,-30,70,90,6,9),ff='GRASS3')
    # the raised bank on the right
    area('step1',[(300,110),(420,60),(560,50),(700,110),(700,330),(540,360),(390,330),(310,240)],40)
    # the pond
    area('shore',ring(-350,215,206,150,10,11,.05),-8,'SAND1',side='BANK'); area('pond',ring(-352,215,172,120,10,12,.05),-20,'WATER1',side='BANK')
    area('path',ribbon(PATH,[52,50,48,46,46,46,46,46,46,48]),0,'DIRT1'); area('fork',ribbon(FORK,[30,34,36,38,38,38,40,42]),0,'DIRT1')
    # the hill of the mill: three terraces and a stair of seven steps, twelve high each
    x,y=MILL; area('t1',ring(x,y,236,232,11,13,.03,math.pi/16),36); area('t2',ring(x,y,184,180,10,14,.03,math.pi/14),72); area('t3',ring(x,y,134,130,10,15,.02,math.pi/12),TOP,side='STONG')
    for k in range(9): a=752+k*17; area('stair%d'%k,[(-46,a),(46,a),(46,930),(-46,930)],12*(k+1),'STONE1',side='STONE')
    area('yard',[(-46,905),(46,905),(54,945),(48,990),(-48,990),(-54,945)],TOP,'DIRT1')
    # the gate, by the mapper's trick: a beam cannot hang over an opening, but an area can have a low ceiling. Between the posts it is 104 high, before and behind it
    # the sky begins at 136, so the wall between those two heights is the beam
    area('court',[(236,1396),(408,1396),(408,1560),(236,1560)],0,ceil=136); area('lane',[(284,1396),(360,1396),(360,1560),(284,1560)],0,'DIRT1',ceil=136)
    area('postL',[(236,1424),(276,1424),(276,1464),(236,1464)],136,'STONE1',side='STONE',ceil=136); area('postR',[(368,1424),(408,1424),(408,1464),(368,1464)],136,'STONE1',side='STONE',ceil=136)
    area('arch',[(276,1424),(368,1424),(368,1464),(276,1464)],0,'STONE1',ceil=104,cf='STONE1',up='STONE')
    area('beyond',[(240,1560),(404,1560),(620,1850),(60,1850)],0,'GRASS1',light=16,ceil=136); area('beyond2',[(284,1560),(360,1560),(420,1800),(300,1800)],0,'DIRT1',light=16,ceil=136)
FENCE=[[(88,-190),(98,-60),(96,70),(74,200),(68,290)]]
def inside(p,poly):
    x,y=p; c=False; n=len(poly)
    for i in range(n):
        (x1,y1),(x2,y2)=poly[i],poly[(i+1)%n]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def cut(polys): # put every crossing in as a corner, on whole units, until nothing crosses any more
    polys=[list(p) for p in polys]
    for _ in range(20):
        E=[(i,k,polys[i][k],polys[i][(k+1)%len(polys[i])]) for i in range(len(polys)) for k in range(len(polys[i]))]; add={}
        for a in range(len(E)):
            i,k,p,q=E[a]; x0,x1=sorted((p[0],q[0])); y0,y1=sorted((p[1],q[1])); d=(q[0]-p[0],q[1]-p[1]); L=math.hypot(*d)
            for b in range(len(E)):
                if a==b: continue
                j,m,r,s=E[b]
                if max(r[0],s[0])<x0 or min(r[0],s[0])>x1 or max(r[1],s[1])<y0 or min(r[1],s[1])>y1: continue
                new=[]
                for v in (r,s):
                    if v in (p,q): continue
                    t=((v[0]-p[0])*d[0]+(v[1]-p[1])*d[1])/L; h=abs((v[0]-p[0])*d[1]-(v[1]-p[1])*d[0])/L
                    if .5<t<L-.5 and h<.71: new.append(v)
                e=(s[0]-r[0],s[1]-r[1]); D=d[0]*e[1]-d[1]*e[0]
                if D:
                    t=((r[0]-p[0])*e[1]-(r[1]-p[1])*e[0])/D; u=((r[0]-p[0])*d[1]-(r[1]-p[1])*d[0])/D
                    if 0<t<1 and 0<u<1:
                        v=(round(p[0]+t*d[0]),round(p[1]+t*d[1]))
                        if v not in(p,q): new.append(v)
                for v in new: add.setdefault((i,k),set()).add(v)
        if not add: return polys
        out=[]
        for i,P in enumerate(polys):
            o=[]
            for k,p in enumerate(P):
                o.append(p); q=P[(k+1)%len(P)]; o+=sorted((v for v in add.get((i,k),()) if v!=p and v!=q),key=lambda v:(v[0]-p[0])**2+(v[1]-p[1])**2)
            out.append([p for k,p in enumerate(o) if p!=o[k-1]])
        polys=out
    raise SystemExit('the areas could not be cut cleanly')
def lines(walls):
    """-> vertices, lines (a,b,front,back,middle picture,row), sides"""
    polys=cut([a['poly'] for a in AREAS]); S=set()
    for P in polys:
        for k in range(len(P)): S.add(tuple(sorted((P[k],P[(k+1)%len(P)]))))
    boxes=[(min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P)) for P in polys]
    def owner(x,y):
        for i in range(len(polys)-1,-1,-1):
            b=boxes[i]
            if b[0]<=x<=b[2] and b[1]<=y<=b[3] and inside((x,y),polys[i]): return i
        return -1
    run=[]
    for P in polys: # how far round its area every corner lies, so that wall pictures run on
        A=sum(P[k][0]*P[(k+1)%len(P)][1]-P[(k+1)%len(P)][0]*P[k][1] for k in range(len(P))); Q=P if A>0 else P[::-1]; d={}; s=0
        for k,p in enumerate(Q): d.setdefault(p,s); s+=math.hypot(Q[(k+1)%len(Q)][0]-p[0],Q[(k+1)%len(Q)][1]-p[1])
        run.append((d,s))
    out=[]
    def off(o,a,ccw): d,s=run[o]; return int(round(d.get(a,0) if ccw else s-d.get(a,0)))%128
    for a,b in sorted(S):
        dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; e=.4 if L>2 else .2; R=owner(mx+dy/L*e,my-dx/L*e); F=owner(mx-dy/L*e,my+dx/L*e)
        if R==F: continue
        if R<0 or (F>=0 and AREAS[F]['floor']<AREAS[R]['floor']): a,b=b,a; R,F=F,R
        def side(me,ot,p,ccw):
            m=AREAS[me]
            if ot<0: return dict(off=off(me,p,not ccw),top='-',bot='-',mid='CLIFF',sec=me,row=0)
            o=AREAS[ot]; return dict(off=off(ot,p,ccw),top=o['up'] if o['ceil']<m['ceil'] and not(o['cf']==m['cf']=='F_SKY1') else '-',bot=o['side'] if o['floor']>m['floor'] else '-',mid='-',sec=me,row=0)
        out.append(dict(a=a,b=b,flags=4 if F>=0 else 1,s=[side(R,F,a,True)]+([side(F,R,b,True)] if F>=0 else [])))
    for w in walls: # see-through walls: the area is the same on both sides
        a,b,t1,t2,o,row=w; m=((a[0]+b[0])/2,(a[1]+b[1])/2); q={owner(a[0]+(b[0]-a[0])*k/8,a[1]+(b[1]-a[1])*k/8) for k in range(1,8)}; assert len(q)==1 or t1!='FENCE' ,('a see-through wall crosses areas',w,[AREAS[i]['name'] for i in q]); o1=owner(*m)
        out.append(dict(a=a,b=b,flags=4|16,s=[dict(off=o%128,top='-',bot='-',mid=t1,sec=o1,row=row),dict(off=0,top='-',bot='-',mid=t2,sec=o1,row=row)]))
    return out,owner
# ---- things: name of the sprite, x, y, height above the floor
def things():
    r=random.Random(1993); T=[]; put=lambda n,*xy:[T.append((n,x,y,0)) for x,y in xy]
    put('OAKT',(-190,-120),(236,-240),(-470,-60),(420,-20),(-520,420),(500,790),(-300,840),(-420,1090),(470,1150),(-150,1330),(-60,-390)); put('BRCH',(190,150),(-196,95),(330,-90),(-560,150),(-470,660),(430,890),(-330,1260),(120,1340),(264,742),(-250,470),(560,-60))
    put('OAKT',(470,290),(400,210),(740,420),(-740,430),(-700,720),(720,760),(-680,1010),(560,1360),(-740,-120),(-450,-520),(480,-500),(720,-330)); put('PINE',(560,150),(344,170),(-690,600),(-790,290),(-640,860),(660,600),(620,1160),(-560,1420),(-300,1600),(150,1580),(-700,1300),(740,1300),(620,-440),(-200,1540))
    put('BUSH',(-86,800),(88,802),(240,300),(-240,-300),(190,-120),(-420,790),(560,430)); put('BUSS',(-84,846),(86,848),(-176,930),(178,950),(-120,1140),(124,1130),(-216,860),(222,900))
    put('ROCK',(-206,330),(-470,330),(300,30),(200,860),(-330,1000)); put('RCKS',(-180,250),(-500,130),(152,240),(-120,330),(90,-250),(420,1290),(214,1380),(-250,560))
    put('REED',(-232,300),(-252,325),(-214,150),(-330,362),(-300,352),(-490,270),(-478,160),(-420,98),(-260,112)); put('SIGN',(-74,318))
    put('FLBL',(-96,64),(150,-10),(-110,660),(94,570),(-118,-120)); put('FLYL',(130,60),(-84,480),(108,690),(188,60),(-150,10)); put('FLBS',(120,110),(-100,150),(170,-60),(-92,930),(-150,1050),(160,1010)); put('FLYS',(-92,220),(150,130),(-88,560),(98,440),(94,926),(-158,985))
    free=lambda x,y:abs(x-pathx(y))>66 and not inside((x,y),ring(-350,215,206,150,10,11,.05)) and math.hypot(x,y-1000)>262 and not(280<x<700 and 40<y<370) and not(200<x<620 and 400<y<720) and all(math.hypot(x-a,y-b)>26 for _,a,b,_ in T)
    n=0
    while n<30:
        x,y=r.randint(-430,430),r.randint(-300,1330)
        if r.random()<abs(x)/520: continue
        if free(x,y): T.append((r.choice(('GRAS','GRAS','GRSS','GRSS','GRSS','FLBS','FLYS')),x,y,0)); n+=1
    return T
def pathx(y):
    P=PATH
    for a,b in zip(P,P[1:]):
        if a[1]<=y<=b[1]: return a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
    return 0
TYPES={n:5000+i for i,n in enumerate('OAKT OAKS BRCH PINE BUSH BUSS GRAS GRSS FLBL FLBS FLYL FLYS ROCK RCKS SIGN REED COIN MILL PIPF THRN FLUT'.split())}
LIGHT={'day':dict(base=232,sky='SKY1'),'dusk':dict(base=160,sky='SKY2',glow={'yard':216,'t3':224,'t2':176,'stair8':200,'stair7':200,'stair6':192,'stair5':184,'stair4':176,'pond':168})}
def write(lump,META):
    meadow(); META['maps']={}
    for name,when,pinewalls in (('E1M1','day',False),('E1M2','dusk',False),('E1M3','day',True)):
        W=[]; pw=META['pine'][0]
        for f in FENCE:
            s=0
            for a,b in zip(f,f[1:]): W.append((a,b,'FENCE','FENCE',s,0)); s+=round(math.hypot(b[0]-a[0],b[1]-a[1]))
        W.append(((MILL[0]-64,MILL[1]-36),(MILL[0]+64,MILL[1]-36),'SAIL0','SAIR0',0,14)); base=len(W)
        if pinewalls:
            for x,y in PINES: W.append(((x-pw//2,y),(x-pw//2+pw,y+1),'PINES','PINES',0,0)) # one unit askew, so that DOOM's darker shade for walls running due east does not fall on them
        L,owner=lines(W); V={}; vx=lambda p:V.setdefault(p,len(V)); ld=b'';sd=b'';ns=0; b8=lambda s:s.encode().ljust(8,b'\0'); lt=LIGHT[when]
        for l in L:
            n=[]
            for s in l['s']: sd+=struct.pack('<hh',s['off'],s['row'])+b8(s['top'])+b8(s['bot'])+b8(s['mid'])+struct.pack('<h',s['sec']); n.append(ns); ns+=1
            ld+=struct.pack('<hhhhhhh',vx(l['a']),vx(l['b']),l['flags'],0,0,n[0],n[1] if len(n)>1 else -1)
        se=b''.join(struct.pack('<hh',a['floor'],a['ceil'])+b8(a['ff'])+b8(a['cf'])+struct.pack('<hhh',min(255,lt.get('glow',{}).get(a['name'],lt['base']+a['light'])),0,0) for a in AREAS)
        T=[t for t in things()]+([] if pinewalls else [('PINE',x,y,0) for x,y in PINES])+[('MILL',*MILL,0)]
        th=b''.join(struct.pack('<hhhhh',int(x),int(y),270,TYPES[n],7) for n,x,y,z in T)
        lump(name); lump('THINGS',th); lump('LINEDEFS',ld); lump('SIDEDEFS',sd); lump('VERTEXES',b''.join(struct.pack('<hh',*p) for p in V)); lump('SECTORS',se)
        META['maps'][name]=dict(sky=lt['sky'],things=T,lines=len(L),sides=ns,vertices=len(V),sectors=len(AREAS),sails=len(L)-(len(PINES) if pinewalls else 0)-1,pines=[len(L)-len(PINES)+i for i in range(len(PINES))] if pinewalls else [])
