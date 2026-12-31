"""The console, for Python: builds and loads src/psx.cpp and src/bake.cpp."""
import ctypes as C, os, subprocess, numpy as np
H=os.path.dirname(os.path.abspath(__file__))
def _lib(n,o):
    s=f'{H}/src/{n}.cpp'; d=f'{H}/build'; os.makedirs(d,exist_ok=True); t=f'{d}/{n}.so'
    if not os.path.exists(t) or os.path.getmtime(t)<os.path.getmtime(s):
        subprocess.check_call(['g++',o,'-shared','-fPIC','-o',t+f'.{os.getpid()}',s]); os.replace(t+f'.{os.getpid()}',t)
    return C.CDLL(t)
L=_lib('psx','-O2')
class Mat(C.Structure): _fields_=[('r',C.c_int16*9),('pad',C.c_int16),('t',C.c_int32*3)]
class Draw(C.Structure): _fields_=[(n,C.c_int32) for n in('fade0','fade1','nfade','zflat','bias','errpx','near_z','semi_add')]+[('tint',C.c_int32*4),('L',C.c_int16*9),('LC',C.c_int16*9),('BK',C.c_int32*3),('lit',C.c_int32),('zoff',C.c_int32),('cullback',C.c_int32)]
STAT='tris quads packets words px pxtex pxsemi textris flattris semitris sprites toobig nclip clipped split otmax cycles'.split()
class Stats(C.Structure): _fields_=[(n,C.c_int32) for n in STAT]
L.vram.restype=C.POINTER(C.c_uint16); L.stats.restype=C.POINTER(Stats)
VRAM=np.ctypeslib.as_array(L.vram(),(512,1024))          # 1 MB, half-words
FACE=np.dtype([('v','<i2',4),('uv','u1',(4,2)),('c','u1',(4,4)),('mean','u1',4),('mean2','u1',4),('clut','<u2'),('tpage','<u2'),('tw','<u4'),('bias','<i2'),('fl','u1'),('sub','u1')]); assert FACE.itemsize==52
TEX,SEMI,TWO,RAW,FLAT,NOFADE,QUAD,LIT=1,2,4,8,16,32,64,128
def p(a): return a.ctypes.data_as(C.c_void_p)
def stats(): s=L.stats().contents; return {n:getattr(s,n) for n in STAT}
def gp0(*w): a=np.array(w,np.uint32); L.gp0_send(p(a),len(a))
def ot_clear(): L.ot_clear()
def ot_add(z,w): a=np.array([int(x)&0xFFFFFFFF for x in w],np.uint32); return L.ot_add(int(z),p(a),len(a))
def ot_draw(limit=-1): return L.ot_draw(int(limit))
def lot_begin(b): L.lot_begin(int(b))
def lot_end(z): L.lot_end(int(z))
def packet_bytes(): return L.packet_bytes()
def mat(R,t):                                            # numbers to 1.3.12 and whole units
    m=Mat(); r=np.clip(np.rint(np.asarray(R,float)*4096),-32768,32767).astype(int).ravel()
    for i in range(9): m.r[i]=int(r[i])
    for i in range(3): m.t[i]=int(np.rint(t[i]))
    return m
def comp(a,b): o=Mat(); L.gte_comp(C.byref(a),C.byref(b),C.byref(o)); return o
def rtps(m,v): v=np.asarray(np.rint(v),np.int16).reshape(-1,3).copy(); o=np.zeros((len(v),4),np.int32); L.gte_rtps(C.byref(m),p(v),len(v),p(o)); return o
def ctl(H,cx,cy,dqa,dqb,far,zn): L.gte_ctl(int(H),int(cx),int(cy),int(dqa),int(dqb),*[int(x) for x in far],int(zn))
def mesh(m,v,f,d,nrm=None,obj=None): L.draw_mesh(C.byref(m),p(v),len(v),p(f),len(f),C.byref(d),p(nrm) if nrm is not None else None,C.byref(obj) if obj is not None else None)
def draw(**k):
    d=Draw(); d.fade0=1<<30;d.fade1=(1<<30)+1;d.nfade=1;d.zflat=1<<30;d.errpx=5;d.near_z=200;d.semi_add=-1
    for a,b in k.items():
        if isinstance(b,(list,tuple,np.ndarray)):
            for i,x in enumerate(np.asarray(b).ravel()): getattr(d,a)[i]=int(x)
        else: setattr(d,a,int(b))
    return d
class Rays:                                              # the studio computer
    B=None
    def __init__(s,v,ix):
        if Rays.B is None: Rays.B=_lib('bake','-O3'); Rays.B.scene.restype=C.c_void_p
        s.v=np.ascontiguousarray(v,np.float32); s.ix=np.ascontiguousarray(ix,np.int32); s.h=C.c_void_p(Rays.B.scene(p(s.v),len(s.v),p(s.ix),len(s.ix)))
    def __call__(s,o,d,tmin=1e-4,tmax=1e9,far=False):
        d=np.ascontiguousarray(d,np.float32).reshape(-1,3); o=np.ascontiguousarray(np.broadcast_to(np.asarray(o,np.float32),d.shape)); n=len(d); t=np.zeros(n,np.float32); q=np.zeros(n,np.int32); uv=np.zeros((n,2),np.float32)
        Rays.B.rays(s.h,p(o),p(d),n,C.c_float(tmin),C.c_float(tmax),int(far),p(t),p(q),p(uv)); return t,q,uv
def frame(x=0,y=0,w=320,h=240):                          # what the television shows: 5 bits a colour
    a=VRAM[y:y+h,x:x+w]; c=np.stack([a&31,(a>>5)&31,(a>>10)&31],-1).astype(np.uint8); return (c<<3)|(c>>2)
