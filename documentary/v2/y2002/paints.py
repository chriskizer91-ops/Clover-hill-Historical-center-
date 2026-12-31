"""His paintings, boiled down for 2002: smaller (64 to 256 dots), a few flat tones, soft blotches instead of fine strokes. All pictures of the seaside come from here."""
import os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__));SRC=HERE+'/../shared/data/tex/'
def load(n):return np.asarray(Image.open(SRC+n+'.png').convert('RGBA'),float)
lum=lambda c:c[...,0]*.3+c[...,1]*.59+c[...,2]*.11
def shrink(a,w,h):
    H,W=a.shape[:2];al=a[...,3:]/255 if a.shape[2]==4 else np.ones(a.shape[:2]+(1,));c=a[...,:3]*al;im=[np.asarray(Image.fromarray(x.astype(np.float32)).resize((w,h),Image.BOX)) for x in(c[...,0],c[...,1],c[...,2],al[...,0])];q=np.maximum(im[3],1e-4);return np.dstack([im[0]/q,im[1]/q,im[2]/q,im[3]*255])
def tones(src,size,cols,blur,cuts=None,crop=None,up=1):
    """flatten: blur (round the edge, so that it still tiles), sort into len(cols) equal parts by brightness, give each part one colour, make it small"""
    a=load(src)[...,:3] if isinstance(src,str) else src
    if crop:a=a[crop[1]:crop[3],crop[0]:crop[2]]
    if up>1:a=np.repeat(np.repeat(a,up,0),up,1)
    L=nd.gaussian_filter(lum(a),blur,mode='wrap');n=len(cols);q=cuts or [k/n for k in range(1,n)];th=np.quantile(L,q);b=np.searchsorted(th,L)
    if cols[0] is None or any(c is None for c in cols):cols=[a[b==k].mean(0) for k in range(n)]
    o=np.array([c for c in cols],float)[b];w,h=(size,size) if np.isscalar(size) else size
    return shrink(np.dstack([o,np.full(b.shape,255.)]),w,h).round().clip(0,255).astype(np.uint8)
def own(src,n,blur,mul=(1,1,1),add=(0,0,0),sat=1.,q=None):
    a=load(src)[...,:3];L=nd.gaussian_filter(lum(a),blur,mode='wrap');th=np.quantile(L,q or [k/n for k in range(1,n)]);b=np.searchsorted(th,L);C=[]
    for k in range(n):c=a[b==k].mean(0);g=lum(c[None])[0];c=g+(c-g)*sat;C.append(c*np.array(mul)+np.array(add))
    return C
def cut(src,w,h,n,fn=lambda c:c,blur=1.2,ink=None,pad=0):
    """a cut-out painting in n flat tones with a crisp edge, optionally with a new ink line"""
    a=load(src);
    if pad:a=np.pad(a,((pad,pad),(pad,pad),(0,0)))
    m=a[...,3]>128;al=m.astype(float);f=lambda x:nd.gaussian_filter(np.where(m,x,0.),blur)/np.maximum(nd.gaussian_filter(al,blur),1e-3);L=f(lum(a));th=np.quantile(L[m],[k/n for k in range(1,n)]);b=np.searchsorted(th,L);o=np.zeros_like(a)
    for k in range(n):q=(b==k)&m;o[b==k,:3]=fn(a[q][:,:3].mean(0)) if q.any() else 0
    o[...,3]=al*255
    if ink:d=nd.distance_transform_edt(m);q=m&(d<ink);o[q,:3]=(44,28,24)
    return shrink(o,w,h).round().clip(0,255).astype(np.uint8)
def pil(w,h,fn,K=4,bg=(0,0,0,0)):
    im=Image.new('RGBA',(w*K,h*K),bg);fn(ImageDraw.Draw(im),K);return shrink(np.asarray(im,float),w,h).round().astype(np.uint8)
GR=[(74,170,52),(98,196,58),(124,216,66)]          # grass: three greens, from his grass picture, a little fresher
def build():
    T={};O={}
    def t(n,a,fmt='cmpr',mips=True,wrap='repeat'):T[n]=a;O[n]=(fmt,mips,wrap)
    t('grass',tones('tex_grass',128,GR,7.,[.30,.78],up=1))
    t('cliff',tones('tex_cliff',256,[(150,100,78),(190,134,94),(214,160,112),(234,188,138)],4.6,[.10,.40,.80]))
    t('sand',tones('tex_sand',128,[(240,206,140),(252,226,164),(255,238,186)],6.,[.22,.80]))
    t('brick',tones('tex_stone_side',128,[(150,146,160),(206,202,206),(232,228,224),(248,244,234)],2.4,[.13,.42,.80]))
    t('rock',tones('sw_rock',128,[(158,148,166),(188,178,188),(214,206,208)],7.,[.30,.72]))
    t('slab',tones('tex_stone_top',128,[(184,182,184),(212,210,208),(232,230,224)],9.,[.25,.70]))
    t('leaf',tones('sw_leaves_oak',128,[(56,138,44),(88,176,50),(128,206,58)],3.6,[.32,.74]))
    t('pine',tones('sw_leaves_pine',128,[(26,96,64),(40,126,72),(66,156,80)],3.6,[.34,.76]))
    t('bark',tones('sw_bark',64,[(108,62,44),(140,84,52),(166,104,62)],4.,[.35,.75]))
    t('planks',tones('tex_planks',128,[(110,60,38),(160,94,52),(190,118,64),(208,138,78)],2.6,[.12,.45,.80]))
    t('dirt',tones('tex_dirt',128,[(206,142,84),(226,166,100),(238,184,118)],8.,[.25,.76]))
    # roof: his red with round tiles drawn again, clean
    def roof(d,K):
        for j in range(-1,9):
            for i in range(-1,9):
                x=(i+(j%2)*.5)*16*K;y=j*16*K;c=[(222,78,54),(236,96,66),(214,70,50)][(i*7+j*5)%3];d.ellipse([x+.6*K,y-9*K,x+15.4*K,y+15.*K],fill=(110,34,34));d.ellipse([x+1.8*K,y-9*K,x+14.2*K,y+13.*K],fill=c)
    # drawn from the bottom row up so that each row covers the one below
    def roof2(d,K):
        for j in range(8,-3,-1):
            for i in range(-1,9):
                x=(i+(j%2)*.5)*16*K;y=j*16*K;c=[(222,80,56),(238,100,68),(230,90,60)][((i%8)*7+(j%8)*5)%3];d.rectangle([x,y-16*K,x+16*K,y+4*K],fill=c);d.ellipse([x+.0*K,y-8*K,x+16*K,y+13.6*K],fill=(118,36,36));d.ellipse([x+1.1*K,y-8*K,x+14.9*K,y+12.*K],fill=c)
    t('roof',pil(128,128,roof2,bg=(222,80,56,255)))
    t('cap',pil(128,64,lambda d,K:[d.rectangle([0,0,128*K,64*K],fill=(232,58,48))]+[d.ellipse([(x-r)*K,(y-r*.8)*K,(x+r)*K,(y+r*.8)*K],fill=(255,248,236)) for x,y,r in((16,40,9),(48,22,7),(80,42,10),(112,20,8),(48,56,5),(100,58,5),(8,12,5),(64,4,5))]))
    def door(d,K):
        d.rectangle([0,0,64*K,128*K],fill=(60,36,28));d.pieslice([4*K,4*K,60*K,60*K],180,360,fill=(170,98,54));d.rectangle([4*K,32*K,60*K,124*K],fill=(170,98,54))
        for x in(18,32,46):d.line([x*K,6*K,x*K,124*K],fill=(118,64,40),width=2*K)
        for y in(44,100):d.rectangle([4*K,y*K,60*K,(y+7)*K],fill=(92,84,96))
        d.ellipse([46*K,72*K,54*K,80*K],fill=(255,206,84))
    t('door',pil(64,128,door),wrap='clamp')
    # the scalloped edge of the grass where it hangs over a cliff
    def fringe(d,K):
        for ox in(-256,0,256):
            for k in range(8):
                x=ox+k*32+16;ln=26+((k*5)%8)*4.2;w=17
                for g,c in((2.6,(40,28,24)),(0,(66,156,48)),(-3.5,(98,196,58))):
                    a=np.linspace(0,np.pi,40);p=[(x-w-g,-9)]+[(x-np.cos(q)*(w+g),max(0,ln-w)+np.sin(q)*(w+g)+(0 if g>=0 else -3)) for q in a]+[(x+w+g,-9)];d.polygon([(u*K,v*K) for u,v in p],fill=c+(255,))
    t('fringe',pil(256,64,fringe),wrap='repeat')
    a=load('palm_tree')[int(488*.385):int(488*.66),int(442*.43):int(442*.645)];L=lum(a);m=a[...,3]>128;m[:,:2]=False;lab,_=nd.label(m);big=np.argmax(np.bincount(lab.ravel())[1:])+1;m=lab==big;o=np.zeros_like(a);th=np.quantile(nd.gaussian_filter(L,1.)[m],[.22,.62]);b=np.searchsorted(th,nd.gaussian_filter(L,1.));o[...,:3]=np.array([(46,122,38),(92,178,44),(156,216,62)],float)[b];o[...,3]=m*255
    t('frond',shrink(o,64,128).round().clip(0,255).astype(np.uint8),wrap='clamp')
    a=load('sw_cel_palmtrunk')[...,:3];b=np.searchsorted(np.quantile(nd.gaussian_filter(lum(a),1.5),[.3,.7]),nd.gaussian_filter(lum(a),1.5));t('ptrunk',shrink(np.dstack([np.array([(132,80,46),(184,124,68),(216,160,92)],float)[b],np.full(b.shape,255.)]),64,64).round().astype(np.uint8))
    # clouds: his two, three whites; far land in haze
    def cl(c):v=lum(c[None])[0];return (255,253,246) if v>228 else (232,242,253) if v>205 else (200,222,246)
    t('cloud1',cut('cloud_1',256,128,3,cl,5.,None,10),mips=True,wrap='clamp');t('cloud2',cut('cloud_2',256,64,3,cl,4.,None,8),wrap='clamp')
    hz=lambda tint,k:(lambda c:c*(1-k)+np.array(tint)*k)
    t('mount',cut('far_mountains',256,128,4,hz((164,204,244),.68),2.5),wrap='repeat');t('isle',cut('near_hills',256,128,3,hz((120,186,220),.66),3.),wrap='clamp')
    # sky: bands with a brushed edge, from the horizon (v=1) up (v=0)
    r=np.random.default_rng(606);n=np.zeros((512,512));
    for k in range(900):y,x,l,v=r.integers(0,512),r.integers(0,512),r.integers(40,220),r.uniform(-1,1);n[y:y+r.integers(1,4),np.arange(x,x+l)%512]=v
    n=nd.gaussian_filter(n,(1.2,8),mode='wrap');h=1-(np.arange(512)+.5)[:,None]/512;q=np.clip(h+n*.075,0,1);stops=[(0,(214,244,255)),(.07,(176,230,255)),(.16,(134,212,255)),(.27,(98,190,253)),(.40,(66,164,248)),(.56,(44,138,240)),(.74,(30,112,226)),(.90,(24,94,212))];o=np.zeros((512,512,3))
    for a_,c in stops:o[q>=a_]=c
    t('sky',shrink(np.dstack([o,np.full((512,512),255.)]),256,256).round().astype(np.uint8),fmt='rgb5a3',mips=False)
    # the lines on the sea: long thin crescents that meet, in the manner of the great sea games; white on nothing
    dr=np.random.default_rng(4245);W=256;im=Image.new('L',(W*4,W*4),0);d=ImageDraw.Draw(im)
    for k in range(30):
        cx,cy=dr.uniform(0,W,2);rr=dr.uniform(13,30);a0=dr.uniform(0,6.28);sp=dr.uniform(.7,1.5);sq=dr.uniform(.30,.55)
        for ox in(-W,0,W):
            for oy in(-W,0,W):
                for a in np.linspace(-sp,sp,90):
                    x,y=np.cos(a)*rr,np.sin(a)*rr*1.0;x*=sq*2;X=cx+ox+x*np.cos(a0)-y*np.sin(a0);Y=cy+oy+x*np.sin(a0)+y*np.cos(a0);w=1.9*np.cos(a/sp*1.45)**.7+.15;d.ellipse([(X-w)*4,(Y-w)*4,(X+w)*4,(Y+w)*4],fill=255)
    a=np.asarray(im.resize((W,W),Image.BOX));t('strokes',np.repeat(a[...,None],4,2),'i8')
    # a soft picture of humps that pushes other pictures about
    r=np.random.default_rng(9);a=nd.gaussian_filter(r.normal(size=(64,64,2)),(5,5,0),mode='wrap');a=(a-a.min())/(a.max()-a.min())*255;t('wobble',np.dstack([a[...,0],a[...,1],a[...,1],a[...,0]]).round().astype(np.uint8),'rgba8',False)
    # the shore: how the water looks at every distance from land (left 0, right 8 units), one line for every moment of a 5-second breath
    d=(np.arange(1024)+.5)/1024*8;H=128;o=np.zeros((H,1024,4));deep=(24,112,214,0)
    for j in range(H):
        p=j/H;c=np.zeros((1024,4));c[:]=(34,128,226,0);k=np.clip((8-d)/8,0,1);c[d<5.4]=(46,150,236,150);c[d<2.3+.12*np.sin(p*6.28)]=(96,200,244,235);c[d<1.05+.10*np.sin(p*6.28+1)]=(140,224,248,250)
        for pp in(p,(p+.5)%1):
            r0=.34+pp*1.95;w=.135*(1-pp)**.8;c[np.abs(d-r0)<w]=(255,255,255,255)
        c[d<.30+.06*np.sin(p*6.28)]=(255,255,255,255);o[j]=c
    al=o[...,3:]/255;t('shore',np.dstack([o[...,:3].reshape(H,256,4,3).mean(2),o[...,3].reshape(H,256,4).mean(2)]).round().astype(np.uint8),'rgba8',False,'clamp')
    # small drawings for smoke, dust, sparkle, petals: his poofs with a new line round them, 4 x 2 of 64
    S=np.zeros((128,256,4),np.uint8)
    def put(k,a):S[(k//4)*64:(k//4)*64+64,(k%4)*64:(k%4)*64+64]=a
    pw=lambda c:(255,255,255) if lum(c[None])[0]>225 else (226,232,244) if lum(c[None])[0]>190 else (196,206,228)
    for k,n in enumerate(('poof_1','poof_2')):
        a=load(n);H_,W_=a.shape[:2];s=max(H_,W_)+20;b=np.zeros((s,s,4));b[(s-H_)//2:(s-H_)//2+H_,(s-W_)//2:(s-W_)//2+W_]=a;Image.fromarray(b.astype(np.uint8)).save('/tmp/_p.png') if 0 else None
        m=b[...,3]>120;L=nd.gaussian_filter(np.where(m,lum(b),200),3);th=np.quantile(L[m],[.25,.6]);q=np.searchsorted(th,L);z=np.zeros_like(b);z[...,:3]=np.array([(196,206,228),(228,234,246),(255,255,255)],float)[q];e=nd.binary_dilation(m,iterations=max(2,s//32));z[e&~m,:3]=(48,36,36);z[...,3]=e*255;put(k,shrink(z,64,64).round().astype(np.uint8))
    put(2,pil(64,64,lambda d,K:[d.ellipse([8*K,8*K,56*K,56*K],fill=(60,40,34)),d.ellipse([11*K,11*K,53*K,53*K],fill=(232,206,164)),d.ellipse([13*K,12*K,46*K,44*K],fill=(250,232,198))]))
    st=lambda r1,r0,n,c,o=0:(lambda d,K:d.polygon([((32+np.cos(i*np.pi/n+o)*(r0 if i%2 else r1))*K,(32+np.sin(i*np.pi/n+o)*(r0 if i%2 else r1))*K) for i in range(2*n)],fill=c))
    put(3,pil(64,64,st(30,5,4,(255,255,246,255))));put(4,pil(64,64,st(28,11,5,(255,240,150,255))));put(5,pil(64,64,lambda d,K:d.ellipse([22*K,12*K,42*K,52*K],fill=(255,190,210))))
    put(6,pil(64,64,lambda d,K:d.ellipse([12*K,12*K,52*K,52*K],fill=(255,255,255))))
    t('fx',S,'rgb5a3',True,'clamp')
    yy,xx=np.mgrid[0:64,0:64];r_=np.hypot(xx-31.5,yy-31.5)/31.5;g=np.clip(1-r_,0,1)**1.7*255;t('glow',np.repeat(g[...,None],4,2).round().astype(np.uint8),'i8',False,'clamp')
    # the light strips. Across: how much a corner looks into the light. The hard steps are here and nowhere else
    def ramp(steps,soft):x=(np.arange(256*4)+.5)/1024;v=np.zeros_like(x);[v.__iadd__(h*np.clip((x-a)/soft+.5,0,1)) for a,h in steps];v=v.reshape(256,4).mean(1)*255;return np.repeat(np.repeat(v[None,:,None],8,0),4,2).round().astype(np.uint8)
    t('ramp',ramp([(.53,1.)],.022),'i8',False,'clamp');t('ramp3',ramp([(.40,.50),(.64,.50)],.014),'i8',False,'clamp');t('rampleaf',ramp([(.42,.45),(.66,.55)],.02),'i8',False,'clamp')
    t('blob',pil(64,64,lambda d,K:[d.ellipse([(32+np.cos(i/7*6.28)*17-13)*K,(32+np.sin(i/7*6.28)*17-13)*K,(32+np.cos(i/7*6.28)*17+13)*K,(32+np.sin(i/7*6.28)*17+13)*K],fill=(255,255,255)) for i in range(7)]+[d.ellipse([14*K,14*K,50*K,50*K],fill=(255,255,255))]),'cmpr',False,'clamp')
    return T,O
if __name__=='__main__':
    import sys;T,O=build();n=len(T);c=200;S=Image.new('RGB',(8*c,((n+7)//8)*c),(90,90,120))
    for i,(k,a) in enumerate(T.items()):im=Image.fromarray(a[...,:4]).convert('RGBA');s=c/max(im.size);im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),0);S.paste(im,((i%8)*c,(i//8)*c),im);print(i,k,a.shape,O[k])
    S.save(sys.argv[1])
