"""Makes data/meadow.wad: palette, 32 light copies, floor pictures, wall pictures, sprites, two skies and the maps, in the file format DOOM used.
   python3 build.py            also writes palette.png and sheet.png"""
import os,struct,json,numpy as np
from PIL import Image
from scipy import ndimage as ndi
import art,level
from art import load,crop,shrink,index
HERE=os.path.dirname(os.path.abspath(__file__)); P=art.Pal(); MAPS=art.colormaps(P); rng=np.random.default_rng(1993)
WHITE=int(P.nearest(np.array([[1.,1,1]]))[0]); BLACK=int(P.nearest(np.array([[0.,0,0]]))[0])
LUMPS=[]
def lump(n,d=b''): assert len(n)<=8,n; LUMPS.append((n,bytes(d)))
def patch(i,left=0,top=0):
    """DOOM's picture format: column after column, each a list of posts (start, length, dots). i: palette numbers, -1 = hole"""
    h,w=i.shape; head=struct.pack('<hhhh',w,h,left,top); off=[]; body=b''; base=8+4*w
    for x in range(w):
        off.append(base+len(body)); c=i[:,x]; y=0
        while y<h:
            if c[y]<0: y+=1; continue
            e=y
            while e<h and c[e]>=0 and e-y<128: e+=1
            d=c[y:e].astype(np.uint8).tobytes(); body+=bytes([y,e-y,d[0]])+d+bytes([d[-1]]); y=e
        body+=b'\xff'
    return head+struct.pack('<%di'%w,*off)+body
def tidy(i): # smallest frame that holds the picture; returns it and how much was cut
    m=i>=0; y=np.where(m.any(1))[0]; x=np.where(m.any(0))[0]; return i[y[0]:y[-1]+1,x[0]:x[-1]+1],x[0],y[0]
SPR={}  # name -> picture, for the notebook and the test
def sprite(name,i,axis=None,foot=None):
    """axis: column of the thing's middle, foot: row of its feet, in the uncropped picture"""
    h,w=i.shape; j,x,y=tidy(i); axis=w/2 if axis is None else axis; foot=h if foot is None else foot; assert j.shape[0]<=128 and j.shape[1]<=160,(name,j.shape); SPR[name]=j; lump(name,patch(j,int(round(axis-x)),int(round(foot-y))))
def small(n,h,fam=None,among=None,a=None,**k):
    a=crop(load(n)) if a is None else a; w=max(1,round(a.shape[1]/a.shape[0]*h*1.2)); c,m=shrink(a,w,h,**k); i=P.nearest(c,among if among is not None else P.family(*fam) if fam else None).astype(np.int16); i[~m]=-1; return i
def tile(a,x,y,n,m=.2): # a square cut out of a painting whose edges meet: the last fifth is melted into what lies before the first
    q=int(n*m); b=a[...,:3].take(np.arange(y,y+n+q),0,mode='wrap').take(np.arange(x,x+n+q),1,mode='wrap'); t=np.linspace(0,1,q)
    b[:q]=b[:q]*t[:,None,None]+b[n:n+q]*(1-t)[:,None,None]; b[:,:q]=b[:,:q]*t[None,:,None]+b[:,n:n+q]*(1-t)[None,:,None]; return b[:n,:n]
def down(a,w,h,sharp=.6): c=art.box(a,w,h); b=ndi.gaussian_filter(c,(1,1,0),mode='wrap'); return np.clip(c+sharp*(c-b),0,1)
def tone(c,contrast=1.,gain=1.,sat=1.,hue=(0,0)): l=art.lab(np.clip(c,0,1)); m=l.reshape(-1,3).mean(0); l=(l-m)*np.array([contrast,1,1])+m; l[...,0]*=gain; l[...,1:]=l[...,1:]*sat+np.array(hue); return art.rgb(l)
def dither(c,among,amount=.8): # error diffusion, as DeluxePaint and its friends did for skies
    c=art.lab(c).copy(); ix=np.asarray(among); q=P.lab[ix]; h,w=c.shape[:2]; out=np.zeros((h,w),np.uint8); W=np.array([1.,1.5,1.5])
    for y in range(h):
        r=range(w) if y%2 else range(w-1,-1,-1); s=1 if y%2 else -1
        for x in r:
            k=((((q-c[y,x])*W)**2).sum(1)).argmin(); out[y,x]=ix[k]; e=(c[y,x]-q[k])*amount; c[y,(x+s)%w]+=e*7/16
            if y+1<h: c[y+1,(x-s)%w]+=e*3/16; c[y+1,x]+=e*5/16; c[y+1,(x+s)%w]+=e/16
    return out
# ================= sprites
VIEWS=('front','frontside','side','backside','back'); ROT={'front':'1','frontside':'2{f}8','side':'3{f}7','backside':'4{f}6','back':'5'}
PIPC=P.family('fox','cream','leather','teal','red')+[WHITE,BLACK]
HEAD=P.family('fox','cream','leather','red')+[WHITE,BLACK]
def pips():
    k=60/365.
    def one(v,act): a=load(f'player_{v}_{act}'); w,h=round(a.shape[1]*k*1.2),round(a.shape[0]*k); c,m=shrink(a,w,h); i=P.nearest(c,PIPC); f=P.nearest(c,HEAD); t=round(h*.37); i[:t]=f[:t]; i=i.astype(np.int16); i[~m]=-1; return i
    # walk: step A, stand, step B, stand. The letters A B C D are DOOM's frames. E is the standing picture breathing out: everything above the belt one dot lower
    for f,act in (('A','runA'),('B','idle'),('C','runB'),('D','idle'),('E','breath'),('F','blink')):
        for v in VIEWS:
            i=one(v,act if act in('runA','runB') else 'idle')
            if act not in('runA','runB') and v in HAND: i=hand(i,HAND[v])
            if act in('breath','blink'):
                j=i.copy(); cut=round(i.shape[0]*.655); j[1:cut+1]=i[:cut]; j[0]=-1; i=j
            if act=='blink' and v in ('front','frontside','side'): i=blink(i,v)
            sprite('PIPF'+f+(ROT[v].format(f=f)),i,axis=i.shape[1]/2,foot=round(371*k))
# what no average can do, set by hand dot by dot, as anybody at id would have: the light in the eyes and the smile. (row, column, colour) in the cropped picture of the standing pose
HAND={'front':[(16,14,WHITE),(16,25,WHITE)]+[(22,x,75) for x in (18,19,20,21)]+[(21,17,75),(21,22,75),(22,17,33),(22,22,33)],
 'frontside':[(17,16,WHITE),(18,5,81),(19,5,79),(16,7,33),(17,7,32),(18,7,32),(19,7,33),(22,7,75),(23,8,75),(23,9,75),(23,10,75),(22,11,75)],
 'side':[(23,2,76),(23,3,75),(22,4,75)]}
def hand(i,l): _,x,y=tidy(i); i=i.copy(); [i.__setitem__((y+r,x+c),v) for r,c,v in l]; return i
def blink(i,v): # eyes shut for a moment; only ever seen from the front
    if v!='front': return i
    l=[(r,c,42 if c<20 else 43) for r in range(16,21) for c in (*range(10,16),*range(24,30))]+[(21,c,34) for c in (*range(10,16),*range(24,30))]+[(20,c,80) for c in (*range(11,15),*range(25,29))]+[(19,c,77) for c in (10,15,24,29)]
    return hand(i,[(r-1,c,v) for r,c,v in l])
def bugs():
    fam=P.family('pine','leaf','grass','fox','leather','gold','dirt')+[WHITE,BLACK]
    def one(v,s): a=load(f'enemy_{v}_walk{s}'); k=44/245.; c,m=shrink(a,round(a.shape[1]*k*1.2),round(a.shape[0]*k)); i=P.nearest(c,fam).astype(np.int16); i[~m]=-1; return i
    for f,s in (('A','A'),('B','B')):
        for v in VIEWS: i=one(v,s); sprite('THRN'+f+ROT[v].format(f=f),i,axis=i.shape[1]/2,foot=tidy(i)[2]+tidy(i)[0].shape[0])
def mill():
    fam=P.family('stone','red','leather','dirt','gold','greys','cream')+P.family('sky')[6:20:2]+P.family('leaf')[4:14:2]
    for ang,r in ((0,'1'),(45,'8{f}2'),(90,'7{f}3'),(135,'6{f}4'),(180,'5')):
        a=load(f'windmill_{ang}'); h=128; w=round(a.shape[1]/a.shape[0]*h*1.2); c,m=shrink(a,w,h,sharp=.6); i=P.nearest(c,fam).astype(np.int16); i[~m]=-1; sprite('MILLA'+r.format(f='A'),i,axis=w/2,foot=128)
def props():
    G=('leaf','pine','grass'); B=('leather','dirt','fox')
    sprite('PINEA0',small('tree_pine',126,G+B)); sprite('OAKTA0',small('tree_oak',112,G+B+('gold',))); sprite('BRCHA0',small('tree_birch',124,G+('greys','stone','cream','leather')))
    sprite('OAKSA0',small('tree_oak',88,G+B+('gold',)))
    sprite('BUSHA0',small('bush',44,G+('red','cream','gold')+B)); sprite('BUSSA0',small('bush',30,G+('red','cream','gold')+B))
    for n,h in (('GRASA0',30),('GRSSA0',20)): sprite(n,small('grass_tuft',h,G))
    for n,h in (('FLBLA0',30),('FLBSA0',21)): sprite(n,small('flowers_blue',h,G+('flower','sky','greys','gold','lilac')))
    for n,h in (('FLYLA0',30),('FLYSA0',21)): sprite(n,small('flowers_yellow',h,G+('gold',)))
    sprite('ROCKA0',small('rock_big',44,('greys','lilac','leaf','grass','stone'))); sprite('RCKSA0',small('rock_small',24,('greys','stone','leaf','grass','leather')))
    sprite('SIGNA0',small('signpost',58,B+G+('gold',))); sprite('REEDA0',small('reeds',50,G+B))
    # coin: face, turned, edge, turned mirrored. Always bright, as DOOM's bonuses were
    f=small('coin_front',22,('gold','dirt','leather')); t=small('coin_turn',22,('gold','dirt','leather')); e=small('coin_edge',22,('gold','dirt','leather'))
    for l,i in (('A',f),('B',t),('C',e),('D',t[:,::-1])): sprite('COIN'+l+'0',i)
    k=20/273.; F=P.family('fox','cream','gold','leather','red')+[WHITE,BLACK]
    for l,n in (('A','butterfly_up'),('B','butterfly_down')): a=load(n); c,m=shrink(a,round(a.shape[1]*k*1.2),round(a.shape[0]*k)); i=P.nearest(c,F).astype(np.int16); i[~m]=-1; sprite('FLUT'+l+'0',i)
# ================= floors, 64 x 64
def flats():
    G=P.family('grass','leaf','pine'); D=P.family('dirt','leather','stone'); S=P.family('greys','stone')
    g,m=load('tex_grass')[...,:3],load('tex_m_grass')[...,:3]; mix=g*.62+m*.38
    a=tone(down(tile(mix,40,60,256),64,64,1.),1.7,.93,.92); lump('GRASS1',index(P,a,np.ones((64,64),bool),('grass',)).astype(np.uint8))
    b=tone(down(tile(mix,200,150,256),64,64,1.),1.7,.84,.95); lump('GRASS2',index(P,b,np.ones((64,64),bool),('grass','leaf','pine')).astype(np.uint8))
    q=index(P,a,np.ones((64,64),bool),('grass',)); dots=[int(P.nearest(np.array([c]))[0]) for c in ((1,1,1),(1,.93,.55),(1.,.82,.2))]
    for _ in range(13): # a meadow floor with little flowers, for patches
        x,y=rng.integers(0,64,2); c=dots[rng.integers(3)]
        for dx,dy in ((0,0),(1,0),(-1,0),(0,1)): q[(y+dy)%64,(x+dx)%64]=c
        q[y,x]=dots[2] if c!=dots[2] else int(P.nearest(np.array([[.8,.45,.05]]))[0])
    lump('GRASS3',q.astype(np.uint8))
    d=load('tex_dirt')[...,:3]*.7+load('tex_m_dirt')[...,:3]*.3; lump('DIRT1',index(P,tone(down(tile(d,90,60,256),64,64,.9),1.7,1.02,.85),np.ones((64,64),bool),('dirt','stone')).astype(np.uint8))
    lump('STONE1',P.nearest(tone(down(tile(load('tex_stone_top'),300,60,150),64,64,.9),1.4,1.,.25),S).astype(np.uint8))
    s=load('tex_sand')[...,:3]; lump('SAND1',P.nearest(tone(down(tile(s,90,60,256),64,64,.9),1.5,.93,.8),D+P.family('gold','cream')).astype(np.uint8))
    # water: four pictures shown in turn, as DOOM's nukage: the same painting pushed about by a wave that has come round after the fourth
    w=art.box(tile(load('tex_water'),60,40,320),128,128); y,x=np.mgrid[0:128,0:128]; u=2*np.pi/128
    for k in range(4):
        t=k*np.pi/2; X=x+3.2*np.sin(u*2*y+t)+1.5*np.sin(u*3*(x+y)-t); Y=y+3.2*np.cos(u*2*x-t)+1.5*np.sin(u*(2*x-3*y)+t)
        c=np.stack([ndi.map_coordinates(w[...,j],[Y%128,X%128],order=1,mode='grid-wrap') for j in range(3)],-1); lump('WATER%d'%(k+1),P.nearest(tone(down(c,64,64,.5),1.25,1.,.95),P.family('water','sky')).astype(np.uint8))
    lump('F_SKY1',b'')
# ================= walls: pictures up to 128 high that repeat sideways
def walls():
    T=[]
    def tex(n,w,h,ps): T.append((n,w,h,ps))
    names=[]
    def pat(n,i,**k): lump(n,patch(i,**k)); names.append(n)
    grass=P.family('grass','leaf','pine')
    def lip(i,deep=7): # turf hanging over the edge, painted into the top rows of the picture
        w=i.shape[1]; n=np.zeros(w)
        for f,a in ((3,2.2),(7,1.8),(13,1.6),(29,1.6)): n+=a*np.sin(2*np.pi*f*np.arange(w)/w+rng.uniform(0,6.3))
        n+=rng.integers(-1,2,w); d=np.clip(deep+n,2,15).astype(int); turf=tone(down(tile(load('tex_grass')[...,:3]*.62+load('tex_m_grass')[...,:3]*.38,100,30,256),64,64,1.),1.7,.93,.92)
        for x in range(w):
            for y in range(d[x]): c=turf[y%64,x%64]*(1.04-.42*(y/max(1,d[x]-1))**2); i[y,x]=P.nearest(c[None],grass)[0]
            for y in range(d[x],min(d[x]+3,i.shape[0])): i[y,x]=MAPS[8+3*(d[x]+2-y),i[y,x]]
        return i
    rock=P.family('dirt','stone','greys','leather','leaf','fox')
    c=load('tex_cliff')[...,:3]; r=P.nearest(tone(down(c,128,128,.9),1.5,1.02,.85),rock).astype(np.int16); pat('PCLIFF',r.copy()); pat('PCLIFG',lip(r.copy()))
    b=load('tex_stone_side')[...,:3]; s=P.nearest(tone(down(c*0+b,128,128,.9),1.35,.93,1.)*np.array([1.,.965,.90]),P.family('greys','stone')).astype(np.int16); pat('PSTONE',s.copy()); pat('PSTONG',lip(s.copy(),5))
    e=load('tex_creekbank')[...,:3]; pat('PBANK',lip(P.nearest(tone(down(e,128,128,.9),1.3,.9,.9),rock+P.family('grass')).astype(np.int16),4))
    # fence: from the first post to just before the second, so that it repeats
    f=crop(load('fence')); H=f.shape[0]; A=f[...,3]>.5; full=np.where(A.sum(0)>H*.9)[0]; gap=np.where(np.diff(full)>20)[0][0]; per=full[gap+1]-full[0]; f=np.concatenate([f[:,full[gap+1]:full[gap+1]+18],f[:,18:per]],1) if False else f[:,full[0]-4:full[0]-4+per]
    c,m=shrink(f,64,34); i=P.nearest(c,P.family('leather','dirt','fox','gold')).astype(np.int16); i[~m]=-1; g=np.full((64,64),-1,np.int16); g[64-34:]=i; pat('PFENCE',g)
    # sails, eight pictures for a quarter turn. 126 dots wide, 105 high: round on a screen whose dots are 1.2 times as tall as wide
    a=load('windmill_blades'); n=max(a.shape[:2]); q=np.zeros((n+8,n+8,4)); oy,ox=(n+8-a.shape[0])//2,(n+8-a.shape[1])//2; q[oy:oy+a.shape[0],ox:ox+a.shape[1]]=a; im=Image.fromarray((q*255).round().astype(np.uint8)); R=im.width/2; fam=P.family('dirt','leather','stone','cream','greys','fox')
    big=Image.new('RGBA',(int(R*2.84),)*2); big.paste(im,((big.width-im.width)//2,)*2); yy,xx=np.where(a[...,3]>.5); reach=np.hypot(yy-a.shape[0]/2,xx-a.shape[1]/2).max()+2
    for k in range(8):
        z=np.asarray(big.rotate(k*11.25,Image.BICUBIC)).astype(float)/255; o=int(big.width/2-reach); z=z[max(o,0):big.height-max(o,0),max(o,0):big.width-max(o,0)]; c,m=shrink(z,126,105,ink=.5); i=P.nearest(c,fam).astype(np.int16); i[~m]=-1; g=np.full((128,128),-1,np.int16); g[12:117,1:127]=i; pat('PSAIL%d'%k,g)
    pine=SPR['PINEA0']; g=np.full((128,128),-1,np.int16); g[128-pine.shape[0]:,:pine.shape[1]]=pine; pat('PPINE',g); META['pine']=[int(pine.shape[1]),int(pine.shape[0])]
    for n in ('CLIFF','CLIFG','STONE','STONG','BANK'): tex(n,128,128,[(0,0,'P'+n)])
    tex('FENCE',64,64,[(0,0,'PFENCE')]); tex('PINES',128,128,[(0,0,'PPINE')])
    for k in range(8): tex('SAIL%d'%k,128,128,[(0,0,'PSAIL%d'%k)])
    for k in range(8): tex('SAIR%d'%k,128,128,[(0,0,'PSAIL%d'%((8-k)%8))]) # the same pictures in the other order, for whoever stands behind the mill
    for n in (1,2):
        for k in range(4): pat('SKY%d_%d'%(n,k),SKY[n][:,k*256:(k+1)*256].astype(np.int16))
        tex('SKY%d'%n,1024,128,[(k*256,0,'SKY%d_%d'%(n,k)) for k in range(4)])
    lump('PNAMES',struct.pack('<i',len(names))+b''.join(n.encode().ljust(8,b'\0') for n in names)); body=b'';off=[]
    for n,w,h,ps in T: off.append(4+4*len(T)+len(body)); body+=n.encode().ljust(8,b'\0')+struct.pack('<ihhih',0,w,h,0,len(ps))+b''.join(struct.pack('<hhhhh',x,y,names.index(p),1,0) for x,y,p in ps)
    lump('TEXTURE1',struct.pack('<i',len(T))+struct.pack('<%di'%len(T),*off)+body); META['textures']={n:[w,h] for n,w,h,_ in T}
# ================= skies: 1024 x 128, once round. Row 100 is the horizon. The engine shows a sky mirrored (columns count anticlockwise), so it is turned over at the end
SKY={}; META={}
def over(c,a,x,y,f=lambda q:q): # paste with holes, round the corner of the picture
    h,w=a.shape[:2]; X=(np.arange(w)+int(x))%c.shape[1]; y=int(y); y0=max(0,-y); y1=min(h,c.shape[0]-y); q=a[y0:y1]; al=q[...,3:4]; c[y+y0:y+y1][:,X]=c[y+y0:y+y1][:,X]*(1-al)+f(q[...,:3])*al
def ring(n,copies,W,H): # a painting several times round, every other one mirrored, so that the edges meet
    a=load(n); w=W//copies; b=[]
    for k in range(copies): u=w+(1 if k<W-w*copies else 0); s=np.concatenate([art.box(np.concatenate([a[...,:3]*a[...,3:],a[...,3:]],-1),u,H)],-1); s[...,:3]/=np.maximum(s[...,3:],1e-4); b.append(s[:,::-1] if k%2 else s)
    return np.concatenate(b,1)
def skies():
    W,Z=1024,2 # worked at double size, then averaged
    def cloud(c,n,x,y,w,f=lambda q:q,flip=False): a=crop(load(n)); a=a[:,::-1] if flip else a; h=round(a.shape[0]/a.shape[1]*w/1.2); s=art.box(np.concatenate([a[...,:3]*a[...,3:],a[...,3:]],-1),w*Z,h*Z); s[...,:3]/=np.maximum(s[...,3:],1e-4); L=s[...,:3]@[.3,.59,.11]; s[...,3]*=np.clip((L-.30)/.22,0,1); over(c,s,x*Z-w*Z/2,y*Z-h*Z,f)
    # azimuth a (degrees, 0 = east, 90 = north) lies at x = (360-a)/360*1024
    X=lambda a:(360-a)/360*W
    CL=[(118,46,88,'cloud_1',0),(66,34,58,'cloud_1',1),(92,63,76,'cloud_2',0),(30,56,70,'cloud_2',0),(8,38,96,'cloud_1',0),(340,60,60,'cloud_2',1),(312,40,70,'cloud_1',1),(284,58,84,'cloud_2',0),(262,33,60,'cloud_1',0),(236,60,66,'cloud_2',1),(214,44,92,'cloud_1',0),(186,60,70,'cloud_2',0),(160,36,60,'cloud_1',1),(140,64,60,'cloud_2',1)]
    def put(name,grad,mount,hill,cl,among,amount):
        c=grad(); 
        for a,y,w,n,fl in CL: cloud(c,n,X(a),y,w,cl,bool(fl))
        m=ring('far_mountains',4,W*Z,round(128*.92)*Z); over(c,m,0,(98-round(128*.92))*Z,mount); h=ring('near_hills',6,W*Z,round(85.3/1.2*1.05)*Z); over(c,h,30*Z,(129-round(85.3/1.2*1.05))*Z,hill)
        c=art.box(np.clip(c,0,1),W,128); b=ndi.gaussian_filter(c,(.8,.8,0),mode=('nearest','wrap','nearest')); c=np.clip(c+.5*(c-b),0,1); SKY[name]=dither(c,among,amount)[:,::-1]
    s=load('sky')[...,:3]; col=np.median(s,1); y=np.clip(np.arange(128*Z)/Z/92,0,1)
    def day(): g=np.stack([np.interp(y,np.linspace(0,1,len(col)),ndi.gaussian_filter1d(col[:,j],12,mode='nearest')) for j in range(3)],-1); return np.repeat(g[:,None],W*Z,1)
    put(1,day,lambda q:np.clip(q*1.02+.03,0,1),lambda q:tone(q,1.15,1.02,1.1),lambda q:q,P.family('sky','lilac','greys','grass','leaf','cream','pine','stone'),.55)
    # evening: the sun has just gone down a little left of the mill
    stops=[(0,(.27,.022,-.085)),(16,(.36,.045,-.080)),(30,(.48,.085,-.045)),(42,(.62,.110,.015)),(53,(.76,.105,.075)),(63,(.87,.060,.110)),(74,(.95,.018,.100)),(128,(.95,.02,.10))]
    def eve():
        yy,xx=np.mgrid[0:128*Z,0:W*Z]; yy=yy/Z; d=np.abs((xx/Z-X(104)+W/2)%W-W/2)/W*2; w=1-np.clip(d*1.35,0,1)**1.2*.62  # colour fades away from the sun
        u=74-(74-yy)/(.55+.45*w); l=np.stack([np.interp(u,[a for a,_ in stops],[b[j] for _,b in stops]) for j in range(3)],-1); l[...,0]*=.74+.26*w; r=np.hypot((xx/Z-X(104)+W/2)%W-W/2,(yy-72)*1.6); l[...,0]+=.11*np.exp(-(r/58)**2); return art.rgb(l)
    mt=lambda q:art.rgb(art.lab(q)*np.array([.50,.3,.3])+np.array([-.005,.045,-.040])); hl=lambda q:art.rgb(art.lab(q)*np.array([.40,.45,.45])+np.array([-.05,.012,-.012]))
    def cl(q): l=art.lab(q); t=np.clip((l[...,0]-.55)/.42,0,1)[...,None]; return art.rgb((1-t)*np.array([.88,.070,.085])+t*np.array([.50,.085,-.035])) # lit from below: his shaded undersides glow, the white tops go violet
    put(2,eve,mt,hl,cl,P.family('dusk','lilac','sky','fox','cream','gold','pine','leaf','red','greys','stone'),.6)
def write():
    skies(); lump('PLAYPAL',P.rgb.tobytes()); lump('COLORMAP',MAPS.tobytes()); lump('S_START'); pips(); bugs(); mill(); props(); lump('S_END'); lump('F_START'); flats(); lump('F_END'); walls()
    level.write(lump,META)
    pos=12; out=b''; d=b''
    for n,b in LUMPS: d+=struct.pack('<ii',pos+len(out),len(b))+n.encode().ljust(8,b'\0'); out+=b
    os.makedirs(HERE+'/data',exist_ok=True); open(HERE+'/data/meadow.wad','wb').write(b'PWAD'+struct.pack('<ii',len(LUMPS),pos+len(out))+out+d); META['sprites']={k:[int(v.shape[1]),int(v.shape[0])] for k,v in SPR.items()}; json.dump(META,open(HERE+'/data/meadow.json','w'))
    art.swatch(P).save(HERE+'/palette.png')
    # the notebook's sheet: Pip's five drawings of the standing pose, one dot for one dot, as they lie in the file
    S=[SPR['PIPF'+x] for x in ('B1','B2B8','B3B7','B4B6','B5')]; h=max(s.shape[0] for s in S)+8; w=sum(s.shape[1]+8 for s in S)+8; bg=int(P.family('lilac')[2]); g=np.full((h,w),bg,np.uint8); x=8
    for s in S: q=g[h-4-s.shape[0]:h-4,x:x+s.shape[1]]; q[s>=0]=s[s>=0]; x+=s.shape[1]+8
    im=Image.fromarray(g); im.putpalette(P.rgb.tobytes()); im.save(HERE+'/sheet.png'); print(len(LUMPS),'lumps',(pos+len(out)+len(d))//1024,'KB')
if __name__=='__main__': write()
