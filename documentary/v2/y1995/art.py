"""Shrinks his paintings into the video memory of the console. 4-bit pictures have 15 colours (and see-through), 8-bit ones 255."""
import os, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance
import vram, pip, bug
H=os.path.dirname(os.path.abspath(__file__)); TEX=H+'/../shared/data/tex/'
def load(n): return Image.open(TEX+n+'.png').convert('RGBA')
def small(im,w,h,sharp=70,sat=1.,con=1.,wrap=False):
    """area-shrunk, then sharpened, the way a texture artist cleans a small picture"""
    a=np.asarray(im).astype(float); a[...,:3]*=a[...,3:]/255; im2=Image.fromarray(a.astype(np.uint8),'RGBA').resize((w,h),Image.BOX if not wrap else Image.BOX); b=np.asarray(im2).astype(float); al=b[...,3:]; b[...,:3]=np.where(al>0,b[...,:3]*255/np.maximum(al,1),0); al8=al[...,0]
    q=Image.fromarray(np.clip(b[...,:3],0,255).astype(np.uint8),'RGB')
    if wrap:                                                                   # tiles: sharpen across the seam
        t=np.tile(np.asarray(q),(3,3,1)); q=Image.fromarray(t).filter(ImageFilter.UnsharpMask(1.2,sharp,1)).crop((w,h,2*w,2*h))
    elif sharp: q=q.filter(ImageFilter.UnsharpMask(1.0,sharp,1))
    if sat!=1: q=ImageEnhance.Color(q).enhance(sat)
    if con!=1: q=ImageEnhance.Contrast(q).enhance(con)
    return np.dstack([np.asarray(q),np.where(al8>120,255,0).astype(np.uint8)])
def fit(n,w,h,**k):
    """a cut-out painting, as large as fits, standing on the lower edge; returns picture and how much of it is used"""
    im=load(n); s=min(w/im.width,h/im.height); a,b=max(1,int(im.width*s)),max(1,int(im.height*s)); p=small(im,a,b,**k); o=np.zeros((h,w,4),np.uint8); x=(w-a)//2; o[h-b:,x:x+a]=p; return o,(x,h-b,a,b)
def grade(a,f): b=a.astype(float); r,g,bl=b[...,0],b[...,1],b[...,2]; b[...,0],b[...,1],b[...,2]=f(r,g,bl); return np.clip(b,0,255).astype(np.uint8)
def warm(a,k): return a[a[...,3]>127][:,:3].mean(0)*(1-k)+np.array([214,190,158])*k     # what a picture melts into far away: itself and the evening haze
def glow(n,f):                                                                 # a soft round picture for adding light
    y,x=np.mgrid[0:n,0:n]; r=np.hypot(x-(n-1)/2,y-(n-1)/2)/(n/2); v=np.clip(f(r),0,1); return np.dstack([v*255]*3+[(v>.01)*255.]).astype(np.uint8)
def fill(mem):
    T=mem.T; SPR={}
    def tile(name,src,page,u,v,w=64,h=64,f=None,**k):
        a=small(load(src) if isinstance(src,str) else src,w,h,wrap=True,**{kk:vv for kk,vv in k.items() if kk in('sharp','sat','con')}); a=grade(a,f) if f else a; return mem.put(name,a,4,page,u,v,fades=k.get('fades',4),semi=k.get('semi',False),abr=k.get('abr',0))
    # ---- page 0: the ground of the valley
    gr=lambda r,g,b:(r*.78+22,g*.69+8,b*.9+26)
    tile('grass','tex_grass',(0,0),0,0,128,128,f=gr,sharp=120,con=1.25)
    tile('dirt','tex_dirt',(0,0),128,0,128,128,f=lambda r,g,b:(r*.94,g*.94+6,b*.95+14),sharp=100,con=1.1)
    tile('cliff','tex_cliff',(0,0),0,128,128,128,sharp=130,con=1.1,sat=1.05)
    # the upper edge of a cliff: his grass hangs over his rock
    c=load('tex_cliff').crop((0,0,512,256)).resize((1024,512)); g=load('tex_grass').resize((1024,1024)).crop((0,0,1024,512)); ga=np.asarray(g).astype(float); ca=np.asarray(c).astype(float); X=np.arange(1024); rng=np.random.RandomState(5); edge=np.zeros(1024)
    for k in range(16): x0=k*64+rng.randint(-10,10); w=rng.randint(40,60); d=rng.randint(90,230); dd=np.minimum(abs(X-x0),1024-abs(X-x0)); edge=np.maximum(edge,d*np.sqrt(np.clip(1-(dd/w)**2,0,1)))
    edge=np.maximum(edge,64); yy=np.arange(512)[:,None]; m=yy<edge[None]; sh=np.clip((yy-edge[None])/60,0,1)*.55+.45; ga[...,:3]=ga[...,:3]*[.78,.69,.9]+[22,8,26]; ga[...,:3]*=(1.12-.45*np.clip(yy/np.maximum(edge[None],1),0,1))[...,None]; ca[...,:3]*=sh[...,None]; two=(T['grass'].mean,T['cliff'].mean); ca[m]=ga[m]
    lip=small(Image.fromarray(np.clip(ca,0,255).astype(np.uint8),'RGBA'),128,64,sharp=110,con=1.08); mem.put('lip',lip,4,(0,0),128,128,fades=4,two=two)
    tile('rock','sw_rock',(0,0),192,192,64,64,sharp=120,con=1.25,f=lambda r,g,b:(r*1.08+8,g*1.06+6,b*1.04+4)); tile('bank','tex_creekbank',(0,0),128,192,64,64,sharp=110)
    # ---- page 0, lower row: what was built or dug
    tile('planks','tex_planks',(0,1),0,0,128,128,sharp=120,con=1.1,f=lambda r,g,b:(r,np.minimum(g,r*.66),np.minimum(b,r*.40)))
    tile('cave','tex_ps_cave',(0,1),128,0,128,128,sharp=140,con=1.2,f=lambda r,g,b:(r*1.12+10,g*1.05+6,b*1.05+6))
    tile('stone','tex_stone_side',(0,1),0,128,64,64,sharp=150,con=1.15); tile('stonetop','tex_stone_top',(0,1),64,128,64,64,sharp=130,con=1.1); tile('roof','sw_roof',(0,1),128,128,64,64,sharp=100); tile('bark','sw_bark',(0,1),192,128,32,64,sharp=100)
    # ---- page 1: trees
    for n,(u,v,w) in dict(tree_pine=(0,0,84),tree_oak=(84,0,124),tree_birch=(0,128,76)).items(): a,b=fit(n,w,128,sharp=90,con=1.05,sat=1.05); mem.put(n,a,4,(1,0),u,v,fades=4,fadeto=warm(a,.55)); SPR[n]=b
    a,b=fit('windmill_0',56,88,sharp=90); mem.put('mill',a,4,(1,0),80,128,fades=1); SPR['mill']=b
    a,b=fit('windmill_blades',64,64,sharp=60); mem.put('blades',a,4,(1,0),140,128); SPR['blades']=b
    a,b=fit('windmill_blades',64,64,sharp=60)
    # small far trees, drawn for the distance as a picture of their own
    for k,n in enumerate(('tree_pine','tree_oak','tree_birch')): a,b=fit(n,32,40,sharp=60,con=1.05); mem.put(n+'_far',a,4,(1,0),208,k*40,fades=4,fadeto=warm(a,.55)); SPR[n+'_far']=b
    # ---- page 2: plants and small things
    for n,(u,v,w,h) in dict(bush=(0,0,64,48),grass_tuft=(64,0,48,48),flowers_yellow=(112,0,40,48),flowers_blue=(152,0,48,48),reeds=(200,0,56,64),fence=(0,48,64,44),lilypad=(64,48,48,48),signpost=(112,48,48,64),torch_post=(160,48,40,72),rock_big=(0,96,64,60),butterfly_up=(64,96,40,32),butterfly_down=(64,128,40,32)).items(): a,b=fit(n,w,h,sharp=90); mem.put(n,a,4,(2,0),u,v,fades=4,fadeto=warm(a,.3)); SPR[n]=b
    for k,n in enumerate(('coin_front','coin_turn','coin_edge')): a,b=fit(n,32,32,sharp=60); mem.put(n,a,4,(2,0),104+k*32,112 if k<0 else 120); SPR[n]=b
    # ---- page 3: light, smoke, water. Bit 15 of the palette marks what may be mixed with the picture behind it
    fl=[]
    for k in range(3):
        im=load(f'flame_{k+1}'); a=np.asarray(im).astype(float); a[...,:3]*=a[...,3:]/255; a[...,3]=255; a=np.asarray(Image.fromarray(a.astype(np.uint8),'RGBA').resize((48,64),Image.BOX)).copy(); a=grade(a,lambda r,g,b:(r*.95,g*.72,b*.5)); a[...,3]=(a[...,:3].max(-1)>14)*255; mem.put(f'flame{k}',a,4,(3,0),k*48,0,semi=True,abr=1)
    mem.put('glow',glow(64,lambda r:np.clip(1-r,0,1)**1.7),4,(3,0),144,0,semi=True,abr=1)
    mem.put('blob',glow(32,lambda r:np.clip(1.25-r*1.25,0,1)**.8*.62),4,(3,0),208,0,semi=True,abr=2)
    mem.put('sparkle',glow(16,lambda r:np.clip(1-r,0,1)),4,(3,0),240,0,semi=True,abr=1)
    y,x=np.mgrid[0:16,0:16]-7.5; st=np.clip(1-(np.abs(x)*np.abs(y)*.9+np.hypot(x,y)*.11),0,1); mem.put('star',np.dstack([st*255]*3+[(st>.05)*255.]).astype(np.uint8),4,(3,0),240,16,semi=True,abr=1)
    for k in(0,1): a,b=fit(f'splash_{k+1}',48,40,sharp=60); a=grade(a,lambda r,g,b:(r*.6+60,g*.6+80,b*.6+90)); mem.put(f'splash{k}',a,4,(3,0),k*48,64,semi=True,abr=0); SPR[f'splash{k}']=b
    im=load('dust_2'); a,b=fit('dust_2',48,40,sharp=30); v=a[...,:3].mean(-1)*(a[...,3]>0); a[...,:3]=np.clip(v[...,None]*.75,0,255); mem.put('mist',a,4,(3,0),96,64,semi=True,abr=1); SPR['mist']=b
    a,b=fit('dust_1',40,40,sharp=30); mem.put('dust',a,4,(3,0),144,64,semi=True,abr=0); SPR['dust']=b
    tile('water','tex_water',(3,0),0,128,64,64,sharp=130,con=1.2,sat=1.1,f=lambda r,g,b:(r*.95+4,g*.95,b*.95))
    w=np.asarray(load('tex_water').resize((64,64),Image.BOX)).astype(float); l=w[...,0]*.3+w[...,1]*.59+w[...,2]*.11; q=np.clip((l-np.percentile(l,80))/(l.max()-np.percentile(l,80)),0,1)*.8; mem.put('glint',np.dstack([q*255,q*250,q*225,(q>.04)*255.]).astype(np.uint8),4,(3,0),64,128,semi=True,abr=1)
    # the waterfall: his water picture pulled into streaks
    s=np.asarray(load('tex_water').resize((64,6),Image.BOX)).astype(float); s=np.asarray(Image.fromarray(s.astype(np.uint8)).resize((64,64),Image.BICUBIC)).astype(float).copy(); rng=np.random.RandomState(4); st=np.zeros((64,64))
    for x in range(64):
        y=rng.randint(64); 
        while y<64+rng.randint(64): l=rng.randint(8,30); st[np.arange(y,y+l)%64,x]=rng.rand()*.8+.2; y+=l+rng.randint(3,16)
    k=(.30+.55*st)[...,None]; s[...,:3]=s[...,:3]*(1-k)+np.array([235,250,250])*k; s[...,3]=255; mem.put('fall',s.astype(np.uint8),4,(3,0),128,128,semi=True,abr=0)
    q=np.clip(st-.45,0,1)*1.5; mem.put('streak',np.dstack([q*200,q*215,q*220,(q>.04)*255.]).astype(np.uint8),4,(3,0),192,128,semi=True,abr=1)
    y,x=np.mgrid[0:32,0:64]; r=np.hypot((x-31.5)/32,(y-15.5)/16); q=np.exp(-((r-.78)/.13)**2); mem.put('ring',np.dstack([q*255,q*235,q*170,(q>.05)*255.]).astype(np.uint8),4,(3,0),0,192,semi=True,abr=1)
    y,x=np.mgrid[0:32,0:32]; q=np.sin((x+.5)/32*np.pi)**1.5*(1-np.clip(y/32,0,1))**1.3; mem.put('beam',np.dstack([q*255,q*225,q*150,(q>.04)*255.]).astype(np.uint8),4,(3,0),64,192,semi=True,abr=1)
    lf=Image.new('RGBA',(128,128),(0,0,0,0)); d=ImageDraw.Draw(lf); d.polygon([(10,64),(40,28),(90,30),(120,64),(88,96),(40,98)],fill=(222,150,40,255)); d.line([(6,64),(122,64)],fill=(150,80,20,255),width=10); mem.put('leaf',np.asarray(lf.resize((16,16),Image.BOX)),4,(3,0),96,192)
    # ---- page 4: Pip (8 bits, 256 colours), and the flat drawing of 1993 as a card
    P=pip.paint_all(); mem.put('pip',P,8,(4,0),0,0)
    g=Image.open(H+'/../y1993/sheet.png'); i=np.asarray(g); a=np.asarray(g.convert('RGB')); m=i!=i[0,0]; x1=8+int(np.argmin(m[:,8:].any(0))); r=np.where(m[:,:x1].any(1))[0]; c=np.where(m[:,:x1].any(0))[0]; a,m=[q[r[0]:r[-1]+1,c[0]:c[-1]+1] for q in(a,m)]; o=np.zeros((60,44,4),np.uint8); o[:len(a),1:1+a.shape[1]]=np.dstack([a,m*255]); mem.put('card93',o,8,(4,0),0,128)   # the front drawing of the 1993 engine, dot for dot
    mem.put('bug',bug.paint(),8,(5,0),0,0)
    # ---- page 6: the sky's pictures
    m=load('far_mountains'); a=np.asarray(m); ys=np.where(a[...,3].max(1)>128)[0]; m=m.crop((0,ys[0]-4,m.width,min(m.height,ys[0]-4+256))); a=small(m,256,64,sharp=60,con=1.05); 
    mem.put('mountains',a,4,(6,0),0,0,fades=1)
    for k,n in enumerate(('cloud_1','cloud_2')): a,b=fit(n,128,72 if k==0 else 40,sharp=40); mem.put(n,a,4,(6,0),k*128,64,fades=1); SPR[n]=b
    return SPR
def picture(mem,path):
    """the whole megabyte as one picture, 2 x 2 dots to a half-word, exactly where things lie. Left: the two picture buffers with the palettes under them.
    4-bit pictures have four dots in a half-word and 8-bit ones two, so they look squeezed, as in any viewer of this memory"""
    from psx import VRAM
    v=VRAM.astype(int); A=np.stack([(v&31)*255//31,((v>>5)&31)*255//31,((v>>10)&31)*255//31],-1).astype(np.uint8); o=np.repeat(np.repeat(A,4,0),4,1).astype(np.uint8); o[:,1280:]=(16,16,22)
    for y0 in(240,496): o[y0*4:(y0+16)*4,:1280]=np.where(o[y0*4:(y0+16)*4,:1280].max(-1,keepdims=True)>0,o[y0*4:(y0+16)*4,:1280],(16,16,22))
    for c in range(1,11): o[:,(320+c*64)*4]=(34,34,44)
    o[1024,1280:]=(34,34,44)
    for x,y,w,h,n,b in mem.rects: t=mem.T[n]; g=np.repeat(np.repeat(t.img,4,0),1 if b==4 else 2,1); reg=o[y*4:(y+h)*4,x*4:(x+w)*4]; reg[:]=np.where(g[...,3:]>0,g[...,:3],(44,44,56))
    Image.fromarray(o).resize((2048,1024),Image.BOX).save(path)
def usage(mem):
    tex=sum(w*h*2 for _,_,w,h,_,_ in mem.rects); pal=len(mem.used)*32; return dict(buffers=2*320*240*2,pictures=tex,palettes=pal,total=2*320*240*2+tex+pal,count=len(mem.rects))
