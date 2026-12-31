# Shared tools for the zone 4 sculpts: noise, his textures, displaced-grid meshes, baking (normal + ambient occlusion), proof renders, packing.
import numpy as np, struct
from PIL import Image
from scipy import ndimage as ndi
F=np.float32
import os
HERE=os.path.dirname(os.path.abspath(__file__));TEX=os.path.join(HERE,'..','..','shared','data','tex')+'/';OUT=os.path.join(HERE,'..','data','sculpt')+'/';os.makedirs(OUT,exist_ok=True)
def load(n):return np.asarray(Image.open(TEX+os.path.basename(n)+'.png').convert('RGB'),F)/255
def keep(name,P,col,rough=.9,metal=0.):
    """the full sculpt, not baked: corners (rows, columns, 3), colour and shine (bytes) for the light tracer"""
    np.save(OUT+name+'_p.npy',np.asarray(P,F));q=np.zeros(np.shape(P)[:2]+(4,),np.uint8);q[...,:3]=np.clip(col,0,1)*255+.5;q[...,3]=np.clip(np.broadcast_to(rough,q.shape[:2]),0,1)*255;np.save(OUT+name+'_c.npy',q)
def nrm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def _h(ix,iy,iz):
    n=(ix*73856093)^(iy*19349663)^(iz*83492791);n=(n^(n>>13))*1274126177;n=n^(n>>16);return (n&0xffff).astype(F)/F(65535)
def vnoise(q):
    sh=q.shape[:-1];q=q.reshape(-1,3);i=np.floor(q).astype(np.int64);f=(q-i).astype(F);u=f*f*(3-2*f)
    x,y,z=i[:,0],i[:,1],i[:,2];ux,uy,uz=u[:,0],u[:,1],u[:,2]
    a=_h(x,y,z);b=_h(x+1,y,z);c=_h(x,y+1,z);d=_h(x+1,y+1,z);e=_h(x,y,z+1);g=_h(x+1,y,z+1);hh=_h(x,y+1,z+1);k=_h(x+1,y+1,z+1)
    l1=a+(b-a)*ux;l2=c+(d-c)*ux;l3=e+(g-e)*ux;l4=hh+(k-hh)*ux;m1=l1+(l2-l1)*uy;m2=l3+(l4-l3)*uy;return (m1+(m2-m1)*uz).reshape(sh)
def fbm(q,o=5,lac=2.03,gain=.5):
    s=0;a=1;t=0
    for k in range(o):s=s+a*(vnoise(q*F(lac**k)+F(k*17.3))-.5);t+=a;a*=gain
    return s/t
def ridged(q,o=5,gain=.5):
    s=0;a=1;t=0
    for k in range(o):s=s+a*(1-np.abs(vnoise(q*F(2.07**k)+F(k*31.7))*2-1));t+=a;a*=gain
    return s/t
def rnd_cell(ix,iy,k=0):return _h(ix.astype(np.int64),iy.astype(np.int64),np.int64(k)+np.zeros_like(ix,dtype=np.int64))
def bil(img,u,v):
    H,W=img.shape[:2];x=u*W-.5;y=v*H-.5;x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=(x-x0)[...,None];fy=(y-y0)[...,None]
    X0,X1,Y0,Y1=x0%W,(x0+1)%W,y0%H,(y0+1)%H
    return (img[Y0,X0]*(1-fx)+img[Y0,X1]*fx)*(1-fy)+(img[Y1,X0]*(1-fx)+img[Y1,X1]*fx)*fy
def tri(img,p,n,tile):
    w=np.abs(n)**4;w=w/w.sum(-1,keepdims=True);q=p/tile
    return bil(img,q[...,2],q[...,1])*w[...,:1]+bil(img,q[...,0],q[...,2])*w[...,1:2]+bil(img,q[...,0],q[...,1])*w[...,2:3]
def lum(c):return c[...,0]*.3+c[...,1]*.59+c[...,2]*.11
def grid_tris(nv,nu,wrapu=False):
    j,i=np.meshgrid(np.arange(nv-1),np.arange(nu if wrapu else nu-1),indexing='ij');i1=(i+1)%nu
    a=j*nu+i;b=j*nu+i1;c=(j+1)*nu+i;d=(j+1)*nu+i1
    return np.stack([np.stack([a,b,c],-1),np.stack([b,d,c],-1)],2).reshape(-1,3)
def grid_normals(P,wrapu=False,flip=False):
    if wrapu:du=np.roll(P,-1,1)-np.roll(P,1,1)
    else:du=np.gradient(P,axis=1)
    dv=np.gradient(P,axis=0);n=nrm(np.cross(du,dv));return -n if flip else n
def cavity(H,px_per_m,scales=(.01,.03,.08,.2),w=(.5,.35,.3,.25),wrapu=False):
    """soft shade in the dents of a height map (metres): how far below its blurred surroundings each spot sits"""
    ao=np.ones_like(H)
    for s,wt in zip(scales,w):
        sg=s*px_per_m;b=ndi.gaussian_filter(H,sg,mode=('nearest','wrap') if wrapu else 'nearest');ao-=wt*np.clip((b-H)/(s*.6),0,1)
    return np.clip(ao,0,1)
def h2n(H,px_u,px_v,wrapu=False):
    """tangent-space normal from a height map in metres; px_u, px_v = texels per metre (v up = row index DOWN, so rows are flipped)"""
    hu=(np.roll(H,-1,1)-np.roll(H,1,1))*.5*px_u if wrapu else np.gradient(H,axis=1)*px_u
    hv=-np.gradient(H,axis=0)*px_v      # image row 0 is the top (v=1)
    n=np.stack([-hu,-hv,np.ones_like(H)],-1);return nrm(n)
def s2l(c):return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
class Atlas:
    def __init__(s,R):s.R=R;s.c=np.zeros((R,R,3),F);s.n=np.zeros((R,R,3),F);s.n[...]=(.5,.5,1);s.o=np.ones((R,R,3),F);s.o[...,2]=0;s.used=np.zeros((R,R),bool)
    def put(s,x0,y0,col,nt,ao,rough,metal=0):
        h,w=col.shape[:2];sl=(slice(y0,y0+h),slice(x0,x0+w));s.c[sl]=col;s.n[sl]=nt*.5+.5;s.o[sl+(0,)]=ao;s.o[sl+(1,)]=rough;s.o[sl+(2,)]=metal;s.used[sl]=True
    def save(s,base,q=(88,90,88)):
        for arr,nm,qq,ss in((s.c,'c',q[0],1),(s.n,'n',q[1],0),(s.o,'o',q[2],1)):
            Image.fromarray((np.clip(arr,0,1)*255+.5).astype(np.uint8)).save(f'{base}_{nm}.jpg',quality=qq,subsampling=ss)
def splat(P,N,col,ao,size=1400,yaw=.6,pitch=.25,light=(.5,.7,.5),bg=(26,28,34),zoom=None,center=None):
    """proof picture of a sculpt: every corner of the mesh drawn as a lit dot, nearest dot wins"""
    P=P.reshape(-1,3);N=N.reshape(-1,3);col=np.asarray(col,F);col=col.reshape(-1,3) if col.ndim>1 else np.broadcast_to(col,P.shape);ao=np.broadcast_to(ao,P.shape[:1]) if np.ndim(ao)<1 else ao.reshape(-1)
    cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch)
    R=np.array([[cy,0,-sy],[-sy*sp,cp,-cy*sp],[sy*cp,sp,cy*cp]],F)
    c=(P.min(0)+P.max(0))/2 if center is None else np.array(center,F);q=(P-c)@R.T
    ext=np.abs(q[:,:2]).max()*1.04 if zoom is None else zoom
    px=((q[:,0]/ext*.5+.5)*size).astype(int);py=((.5-q[:,1]/ext*.5)*size).astype(int);ok=(px>=0)&(px<size)&(py>=0)&(py<size)
    L=nrm(np.array(light,F));nl=np.clip(N@L,0,1);nv=(N@R[2])
    sh=(.28+.2*np.clip(N[:,1],-1,1)*.5+.1+.9*nl)*(.35+.65*ao);rgb=np.clip(col*sh[:,None],0,1)
    ok&=nv>-.2;idx=(py*size+px)[ok];z=q[:,2][ok];rgb=rgb[ok];o=np.argsort(z,kind='stable')
    img=np.zeros((size*size,3),F);img[:]=np.array(bg,F)/255;img[idx[o]]=rgb[o];cov=np.zeros(size*size,bool);cov[idx]=True
    img=img.reshape(size,size,3);cov=cov.reshape(size,size)
    for _ in range(2):   # fill pin-holes between dots
        m=ndi.maximum_filter(img,size=(3,3,1));cv2_=ndi.binary_dilation(cov);fill=cv2_&~cov;img[fill]=m[fill];cov=cv2_
    return Image.fromarray((img**(1/1.0)*255).astype(np.uint8))
def pack_png(path,manifest,blobs):
    import json
    mj=json.dumps(manifest,separators=(',',':')).encode();body=b'PIPZ4'+struct.pack('<I',len(mj))+mj+b''.join(blobs)
    ck=sum(body)&0xffffffff;data=body+struct.pack('<I',ck);data=struct.pack('<I',len(data))+data
    W_=1024;rows=(len(data)+W_*3-1)//(W_*3);buf=np.zeros(rows*W_*3,np.uint8);buf[:len(data)]=np.frombuffer(data,np.uint8)
    img=np.concatenate([buf.reshape(rows,W_,3),np.full((rows,W_,1),255,np.uint8)],2);Image.fromarray(img,'RGBA').save(path,optimize=True);return len(data)
