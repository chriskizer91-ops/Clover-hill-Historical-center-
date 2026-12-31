"""the light tracer, from python"""
import ctypes as ct,numpy as np,math,os,cv2,time
HERE=os.path.dirname(os.path.abspath(__file__));D=ct.CDLL(HERE+'/build/hill.so');D.hill_new.restype=ct.c_void_p
p=lambda a:None if a is None else a.ctypes.data_as(ct.c_void_p)
f32=lambda a:np.ascontiguousarray(a,np.float32);u32=lambda a:np.ascontiguousarray(a,np.uint32);F=ct.c_float
cv2.setNumThreads(3)
PLAIN,GROUND,GRASS,LEAF,NEEDLE,BARK,STONE,FERN,FLOWER,CARD,WATER,FALL,FUR,SKIN,EYE,BUG,CUT,TOON,GLOW,INK,SEED=range(21)
class Set(ct.Structure):_fields_=[('sun',F*3),('sunc',F*3),('sunr',F),('zen',F*3),('mid',F*3),('hor',F*3),('glow',F*3),('gnd',F*3),('glowp',F),('sig',F),('fogk',F),('fogy',F),('sig2',F),('g',F),('fognoise',F),('fogc',F*3),('time',F),('clampi',F),('lens',F),('clouds',ct.c_int),('cloudc',F*3),('cloudd',F*3),('mist',F*4),('mount',F*3),('mountk',F),('hillk',F),('wet',F),('ring',F*4),('ringc',F*3),('lid',F*2),('gaze',F*4),('eyec',F*12),('skyk',F),('cloudsh',F),('pad',F*8)]
class Mat(ct.Structure):_fields_=[('kind',ct.c_int),('map',ct.c_int),('nrm',ct.c_int),('orm',ct.c_int),('col',F*3),('rough',F),('spec',F),('trans',F),('coat',F),('bump',F),('uvd',F),('x',F*4)]
assert D.hill_setsize()==ct.sizeof(Set) and D.hill_matsize()==ct.sizeof(Mat)
def look(eye,to,fov=50,W=1920,H=1080,lens=0.,focus=None,roll=0.,up=(0,1,0),vel=(0,0,0)):
    """fov: how many degrees the picture is high"""
    eye=np.array(eye,float);to=np.array(to,float);z=to-eye;L=np.linalg.norm(z);z/=L;x=np.cross(z,up);x/=np.linalg.norm(x);y=np.cross(x,z);r=math.radians(roll);x,y=x*math.cos(r)+y*math.sin(r),y*math.cos(r)-x*math.sin(r)
    return f32([*eye,*x,*y,*z,math.tan(math.radians(fov)/2)*W/H,lens,focus or L,0,0,*vel])
class Hill:
    def __init__(s,threads=3):s.threads=threads;s.w=ct.c_void_p(D.hill_new(threads));s.S=Set();s.T={};s.timing={};s.mt={};s.bt={};s.gn={}
    def tex(s,a,name=None):
        a=np.ascontiguousarray(a,np.uint8)
        if a.shape[2]==3:a=np.dstack([a,np.full(a.shape[:2],255,np.uint8)])
        i=D.hill_tex(s.w,a.shape[1],a.shape[0],p(np.ascontiguousarray(a)));s.T[name]=i;return i
    def matrec(s,kind,map=-1,nrm=-1,orm=-1,col=(1,1,1),rough=.8,spec=.04,trans=0.,coat=0.,bump=0.,uvd=1.,x=(0,0,0,0)):
        m=Mat(kind,map,nrm,orm);m.col[:]=col;m.rough=rough;m.spec=spec;m.trans=trans;m.coat=coat;m.bump=bump;m.uvd=uvd;m.x[:]=x;return m
    def mat(s,kind,**k):return D.hill_mat(s.w,ct.byref(s.matrec(kind,**k)))
    def mesh(s,mat,P,Fc,N=None,C=None,U=None):P=f32(P);Fc=u32(Fc);N,C,U=[None if a is None else f32(a) for a in(N,C,U)];i=D.hill_mesh(s.w,mat,len(P),p(P),p(N),p(C),p(U),len(Fc),p(Fc));s.mt[i]=len(Fc);return i
    def grid(s,mat,P,G=None,flip=0):P=f32(P);G=None if G is None else np.ascontiguousarray(G,np.uint8);i=D.hill_grid(s.w,mat,P.shape[0],P.shape[1],p(P),p(G),flip);s.mt[i]=2*(P.shape[0]-1)*(P.shape[1]-1);return i
    def blas(s,meshes,moves=0):a=np.array(meshes,np.int32);i=D.hill_blas(s.w,len(a),p(a),moves);s.bt[i]=sum(s.mt.get(int(q),0) for q in a);return i
    def group(s):return D.hill_group(s.w)
    def crowd(s,g,M,ix,tint=None):
        """M (n,12): three columns and a place"""
        M=f32(M);ix=u32(ix);tint=None if tint is None else f32(tint);s.gn[g]=ix;D.hill_crowd(s.w,g,len(M),p(M),p(ix),p(tint))
    def census(s):
        """how many triangles there are to be met: those held once, and what they would be if every copy were written out"""
        t=np.zeros(max(s.bt)+1,np.int64)
        for k,v in s.bt.items():t[k]=v
        return int(sum(s.mt.values())),{g:int(t[ix].sum()) for g,ix in s.gn.items()}
    def setmesh(s,i,P,N=None):P=f32(P);N=None if N is None else f32(N);D.hill_setmesh(s.w,i,p(P),p(N))
    def commit(s):D.hill_commit(s.w)
    def put(s):D.hill_set(s.w,ct.byref(s.S))
    def probe(s,O,d):q=f32(np.concatenate(np.broadcast_arrays(np.atleast_2d(O),np.atleast_2d(d)),-1));o=np.zeros((len(q),8),np.float32);D.hill_probe(s.w,len(q),p(q),p(o));return o
    def look(s,cam,W,H,spp=3,small=2,sspp=4,bounces=2,seed=7,fog=1,clean=2,raw=False,lowclean=2,more=2,calm=1.35):
        """small: the bounced light is worked out on a picture this many times smaller (0: every dot follows its own light)"""
        clock=lambda:time.process_time()/s.threads;s.put();t=clock();T=s.timing;T.clear();cam=f32(cam);lo=la=None;lw=lh=0
        if fog:D.hill_mist(s.w,p(cam),W,H,3);T['mist']=clock()-t;t=clock()
        if small:
            lw,lh=W//small,H//small;lo=np.zeros((lh,lw,3),np.float32);la=np.zeros((lh,lw,7),np.float32);D.hill_bounced(s.w,p(cam),lw,lh,sspp,seed,bounces,p(lo),p(la));T['bounced']=clock()-t;t=clock();D.hill_calm(s.w,lw,lh,p(lo),F(1.5),None)
            D.hill_clean(s.w,lw,lh,p(lo),p(la),lowclean);T['clean small']=clock()-t;t=clock()
        c=np.zeros((H,W,3),np.float32);a=np.zeros((H,W,7),np.float32);sb=np.zeros((H,W,4),np.float32);D.hill_look(s.w,p(cam),W,H,spp,seed,p(lo),p(la),lw,lh,bounces,fog,more,p(c),p(a),p(sb));T['look']=clock()-t;t=clock()
        if clean is not None:D.hill_soft(s.w,W,H,p(c),p(a),p(sb),3)
        coc=s.calm(a,cam,W,c) if cam[13]>0 or np.any(cam[17:]) else None
        if clean is not None and calm:D.hill_calm(s.w,W,H,p(c),F(calm),p(a))
        if clean is not None:D.hill_clean(s.w,W,H,p(c),p(a),clean);coc is None or s.melt(c,coc);T['clean']=clock()-t
        return (c,a) if raw else c
    def raw(s,cam,W,H,seed=7,bounces=2):
        """one path of light for every dot and nothing done to it"""
        s.put();cam=f32(cam);c=np.zeros((H,W,3),np.float32);D.hill_raw(s.w,p(cam),W,H,seed,bounces,1,p(c));return np.nan_to_num(c)
    def calm(s,a,cam,W,col):
        """where the lens blurs, the guides for the cleaner are blurred as well, or it would take their unrest for detail"""
        fx=W*.5/cam[12];z=np.maximum(cv2.erode(a[...,6],np.ones((3,3))),.05);coc=np.minimum(cam[13]*np.abs(1/z-1/cam[14])*fx+np.linalg.norm(cam[17:20])*.35*fx/z,40);w=cv2.min(cv2.max((coc-1.2)/2.,0),1);q=a[...,:6];o=q
        for r in(2,5,11):
            k=(coc>r*.55).astype(np.float32);n=cv2.boxFilter(k,-1,(2*r+1,2*r+1))+1e-4;b=np.dstack([cv2.boxFilter(q[...,c]*k,-1,(2*r+1,2*r+1))/n for c in range(6)]);m=(k*w)[...,None];o=o*(1-m)+b*m
        a[...,:6]=o
        coc=cv2.GaussianBlur(coc.astype(np.float32),(0,0),2.2);s.melt(col,coc);return coc      # the edge of the blur itself is soft
    @staticmethod
    def melt(col,coc):
        """what the lens has blurred holds no detail, so its light may be spread a little further, never as far as the lens did"""
        H,W=col.shape[:2]
        for r,h in((9,4),(5,2),(2,1)):                  # the widest first, worked out on smaller pictures
            k=np.clip((coc/(r*2.3)-.85)/.3,0,1).astype(np.float32)
            if k.max()==0:continue
            q=np.dstack([col*k[...,None],k]);q=cv2.resize(q,(W//h,H//h),interpolation=cv2.INTER_AREA) if h>1 else q;q=cv2.GaussianBlur(q,(0,0),r*.75/h);b=q[...,:3]/(q[...,3:]+1e-4);b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR) if h>1 else b;up=np.clip((coc/((5 if r==2 else 9 if r==5 else 1e9)*2.3)-.85)/.3,0,1).astype(np.float32);col+=(b-col)*(k*(1-up))[...,None]
def bloom(x,amt=.06,s0=.0028):
    H,W=x.shape[:2];q=cv2.resize(np.minimum(x,40),(W//4,H//4),interpolation=cv2.INTER_AREA);o=np.zeros_like(q);tot=0
    for k,w in((1,.45),(3,.28),(9,.17),(26,.10)):
        sg=max(s0*k*W/4,.6);r=q
        if sg>6:f=int(min(8,max(2,sg//4)));r=cv2.resize(q,(W//4//f,H//4//f),interpolation=cv2.INTER_AREA);r=cv2.resize(cv2.GaussianBlur(r,(0,0),sg/f),(W//4,H//4),interpolation=cv2.INTER_LINEAR)
        else:r=cv2.GaussianBlur(q,(0,0),sg)
        o+=w*r;tot+=w
    return x*(1-amt)+cv2.resize(o/tot,(W,H),interpolation=cv2.INTER_LINEAR)*amt
def film(x,ex=1.,bl=.06,sat=1.06,vig=.18,tint=(1,1,1),lift=0.,con=1.,seed=0,grain=.0):
    """from light to a picture: bright colours melt softly, darks keep their colour, the leaves stay green"""
    x=bloom(np.maximum(x,0),bl)*np.float32(tint)*ex;H,W=x.shape[:2]
    if vig:yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r=((xx/W-.5)**2+((yy/H-.5)*H/W)**2)*4;x=x*(1-vig*.5*np.minimum(r,1.4))[...,None]
    A=np.float32([[.875,.085,.040],[.075,.865,.060],[.050,.095,.855]]);x=x@A.T              # neighbouring colours touch a little, as in film
    y=x**con;y=(y*(2.51*y+.03))/(y*(2.43*y+.59)+.14);y=np.clip(y,0,1);l=(y@np.float32([.2126,.7152,.0722]))[...,None];y=np.clip(l+(y-l)*sat*1.10,0,1)
    y=np.where(y<=.0031308,y*12.92,1.055*np.maximum(y,1e-6)**(1/2.4)-.055)
    if lift:y=lift+y*(1-lift)
    if grain:y=y+np.random.default_rng(seed).normal(size=(H,W,1)).astype(np.float32)*grain
    return (np.clip(y,0,1)*255+.5).astype(np.uint8)
def save(f,im,q=95):
    if f.endswith('png'):cv2.imwrite(f,im[...,::-1])
    else:cv2.imwrite(f,im[...,::-1],[1,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
