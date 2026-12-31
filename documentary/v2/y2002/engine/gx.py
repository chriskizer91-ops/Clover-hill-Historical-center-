"""The software GameCube, seen from Python. See gx.cpp for what it can do; nothing else can be done."""
import os,ctypes as C,numpy as np,subprocess,hashlib
HERE=os.path.dirname(os.path.abspath(__file__))
def _lib():
    s=os.path.join(HERE,'gx.cpp');h=hashlib.md5(open(s,'rb').read()).hexdigest()[:8];o=os.path.join(HERE,'build','gx-'+h+'.so')
    if not os.path.exists(o):
        os.makedirs(os.path.dirname(o),exist_ok=True);t=o+'.%d'%os.getpid();subprocess.run(['g++','-O3','-march=native','-ffast-math','-std=c++17','-shared','-fPIC','-o',t,s],check=True);os.replace(t,o)
    return C.CDLL(o)
L=_lib();P=C.c_void_p
class Stage(C.Structure):_fields_=[(k,C.c_int) for k in 'ca cb cc cd cop cdst aa ab ac ad aop adst tex coord ras itex icoord isigned swap'.split()]+[('isx',C.c_float),('isy',C.c_float)]
class Draw(C.Structure):_fields_=[('pos',P),('uv',P*8),('col',P*2),('tri',P)]+[(k,C.c_int) for k in 'nv nt nstage ntex ncoord'.split()]+[('mvp',P),('st',P),('tex',C.c_int*8),('wrap',C.c_int*8),('filt',C.c_int*8),('bias',C.c_float*8)]+[(k,C.c_int) for k in 'cull ztest zwrite zfunc blend aref cwrite zoffset affine'.split()]+[('regs',(C.c_int*4)*4),('fogon',C.c_int),('fog0',C.c_float),('fog1',C.c_float),('fogc',C.c_int*3),('konst',(C.c_int*4)*16)]
CI={k:i for i,k in enumerate('prev prevA r0 r0A r1 r1A r2 r2A tex texA ras rasA one half konst zero'.split())};AI={k:i for i,k in enumerate('prev r0 r1 r2 tex ras konst zero'.split())};RI={'prev':0,'r0':1,'r1':2,'r2':3}
def op(sub=0,bias=0,scale=1,clamp=1,cmp=0,eq=0):return (eq<<7)| sub|({0:0,.5:1,-.5:2}[bias]<<1)|({1:0,2:1,4:2,.5:3}[scale]<<3)|(clamp<<5)|(cmp<<6)
class Chain:
    """a chain of colour steps. step(c=(a,b,c,d), a=(a,b,c,d), tex=slot, coord=n, ras=channel, k=(r,g,b,a)): result = d + a*(1-c) + b*c"""
    def __init__(s):s.s=[];s.k=[]
    def step(s,c=('zero','zero','zero','prev'),a=('zero','zero','zero','prev'),tex=-1,coord=None,ras=0,k=(255,255,255,255),to='prev',ato='prev',cop=None,aop=None,shift=None,swap=0):
        """shift=(slot,coord,signed,su,sv): that picture moves the place where tex is read"""
        q=[CI[x] for x in c]+[op(**(cop or {})),RI[to]]+[AI[x] for x in a]+[op(**(aop or {})),RI[ato],tex,(tex if coord is None else coord) if tex>=0 else 0,ras]+([shift[0],shift[1],int(shift[2]),swap,shift[3],shift[4]] if shift else [-1,0,0,swap,0.,0.]);s.s.append(q);s.k.append(tuple(int(v) for v in k)+((255,) if len(k)==3 else ()));return s
    def arr(s):
        if not hasattr(s,'_a'):s._a=(Stage*len(s.s))(*[Stage(*q) for q in s.s])
        return s._a
FMT={'cmpr':0,'rgb5a3':1,'i8':2,'rgba8':3}
class Texture:
    n=0;total=0;all=[]
    def __init__(s,im,fmt='cmpr',mips=True,name=''):
        im=np.asarray(im);im=im if im.ndim==3 else np.repeat(im[...,None],4,2)
        if im.shape[2]==3:im=np.dstack([im,np.full(im.shape[:2],255,np.uint8)])
        im=np.ascontiguousarray(im.astype(np.uint8));s.h,s.w=im.shape[:2];s.id=L.gx_tex(im.ctypes.data_as(P),s.w,s.h,FMT[fmt],int(mips));s.name=name;s.fmt=fmt
        if s.id<0:raise ValueError('this picture cannot be used on that machine: %s %dx%d'%(name,s.w,s.h))
        s.bytes=L.gx_tex_bytes(s.id);Texture.all.append(s)
class Copy:
    def __init__(s,i):s.id=i
class GX:
    W=640;H=480
    def __init__(s):s.used={};s.copies={};s.log=[]
    def begin(s,sky=(0,0,0)):L.gx_stats_reset();s.used={};s.copied=0;s.log=[];L.gx_clear(*map(int,sky))
    def light(s,nrm,dirs,cols,amb=(0,0,0),signed=False):
        nrm=np.ascontiguousarray(nrm,np.float32);d=np.ascontiguousarray(np.atleast_2d(dirs),np.float32);c=np.ascontiguousarray(np.atleast_2d(cols),np.float32);a=np.array(amb,np.float32);assert len(d)<=8,'eight lamps at most'
        o=np.empty((len(nrm),4),np.uint8);L.gx_light(nrm.ctypes.data_as(P),len(nrm),d.ctypes.data_as(P),c.ctypes.data_as(P),len(d),a.ctypes.data_as(P),int(signed),o.ctypes.data_as(P));return o
    def draw(s,mvp,pos,tri,chain,uv=(),col=(),tex=(),wrap=None,filt=None,bias=None,cull='back',ztest=True,zwrite=True,zfunc='lequal',blend='none',aref=-1,cwrite=True,zoffset=0,regs=None,fog=None,konst=None,affine=False,name=''):
        if len(tri)==0:return
        D=Draw();keep=[]
        def f(a,t):a=np.ascontiguousarray(a,t);keep.append(a);return a.ctypes.data_as(P)
        D.pos=f(pos,np.float32);D.tri=f(tri,np.int32);D.nv=len(pos);D.nt=len(tri);D.mvp=f(mvp,np.float32)
        for i,u in enumerate(uv):assert len(u)==len(pos);D.uv[i]=f(u,np.float32)
        for i,c in enumerate(col):
            if c is not None:assert c.dtype==np.uint8 and c.shape==(len(pos),4);D.col[i]=f(c,np.uint8)
        st=chain.arr();D.st=C.cast(st,P);D.nstage=len(st);D.ntex=len(tex);D.ncoord=len(uv);k=konst or chain.k
        for i,q in enumerate(k):
            for j in range(4):D.konst[i][j]=int(q[j]) if j<len(q) else 255
        for i,t in enumerate(tex):
            D.tex[i]=t.id;D.wrap[i]={'repeat':0,'clamp':1,'mirror':2}[(wrap[i] if wrap else 'repeat')];D.filt[i]=1 if filt is None else int(filt[i]);D.bias[i]=0 if bias is None else bias[i]
            if isinstance(t,Texture):s.used[t.id]=t
        D.cull={'none':0,'back':1,'front':2}[cull];D.ztest=int(ztest);D.zwrite=int(zwrite);D.zfunc={'lequal':0,'greater':1,'always':2,'equal':3,'less':4}[zfunc];D.blend={'none':0,'alpha':1,'add':2,'mul':3,'sub':4}[blend];D.aref=aref;D.cwrite=int(cwrite);D.zoffset=int(zoffset);D.affine=int(affine)
        for i,r in enumerate(('prev','r0','r1','r2')):
            v=(regs or {}).get(r,(0,0,0,0))
            for j in range(4):D.regs[i][j]=int(v[j]) if j<len(v) else 255
        if fog:D.fogon=1;D.fog0,D.fog1=fog[0],fog[1];D.fogc[:]=[int(v) for v in fog[2]]
        if L.gx_draw(C.byref(D)):raise ValueError('more than the machine has: %d steps, %d pictures, %d coordinates'%(D.nstage,D.ntex,D.ncoord))
        s.log.append((name,len(tri)))
    def copy(s,what='color',slot=None):
        k=slot or what;s.copies[k]=L.gx_copy(int(what=='z'),s.copies.get(k,-1));s.copied+=1;return Copy(s.copies[k])
    def shrink(s,src,slot):s.copies[slot]=L.gx_shrink(src.id,s.copies.get(slot,-1));return Copy(s.copies[slot])
    def stats(s):
        o=np.zeros(10,np.int64);L.gx_stats(o.ctypes.data_as(P));k='tris drawn draws verts max_steps max_pictures_at_once max_coords max_texture lights pixels'.split();d={a:int(b) for a,b in zip(k,o)};d['textures']=len(s.used);d['texture_bytes']=sum(t.bytes for t in s.used.values());return d
    def efb(s):o=np.empty((480,640,4),np.uint8);L.gx_efb(o.ctypes.data_as(P));return o[...,:3]
    def z(s):o=np.empty((480,640),np.uint32);L.gx_z(o.ctypes.data_as(P));return o
    def display(s,soft=True,yuv=True):o=np.empty((480,640,3),np.uint8);L.gx_display(o.ctypes.data_as(P),int(soft),int(yuv));return o
def look(eye,to,up=(0,1,0)):
    e,t,u=(np.array(v,float) for v in (eye,to,up));f=t-e;f/=np.linalg.norm(f);r=np.cross(f,u);r/=np.linalg.norm(r);v=np.cross(r,f);M=np.eye(4);M[0,:3]=r;M[1,:3]=v;M[2,:3]=-f;M[:3,3]=-M[:3,:3]@e;return M
def persp(fov,near=.1,far=1500.,aspect=4/3):
    t=1/np.tan(np.radians(fov)/2);M=np.zeros((4,4));M[0,0]=t/aspect;M[1,1]=t;M[2,2]=-far/(far-near);M[2,3]=-far*near/(far-near);M[3,2]=-1;return M
