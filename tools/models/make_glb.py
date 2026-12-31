#!/usr/bin/env python3
"""Writes the game's models as GLB files, with their pictures, skeletons and movements inside.
node take_out.js FOLDER          takes them out of the running game
python3 make_glb.py FOLDER OUT   writes OUT/*.glb
GLB: metres, y up, everybody looks along +z and stands on y = 0."""
import io, json, math, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); GAME=HERE+'/../../game/assets/sw/'
IN,OUT=sys.argv[1],sys.argv[2]; os.makedirs(OUT,exist_ok=True)
META=json.load(open(IN+'/parts.json')); _b=np.fromfile(IN+'/parts.bin',np.uint8); T={'float32':np.float32,'uint8':np.uint8,'uint32':np.uint32}; A={}
for k,v in META.items():
    if isinstance(v,dict) and 'shape' in v: A[k]=_b[v['offset']:v['offset']+v['length']*T[v['type']]().nbytes].view(T[v['type']]).reshape(v['shape'])
s2l=lambda c: np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4)
unit=lambda n: n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-12)

class Glb:
    """a small writer for binary glTF 2.0"""
    def __init__(s,name): s.name=name; s.bin=bytearray(); s.j=dict(asset=dict(version='2.0',generator='Clover Hill, tools/models/make_glb.py',copyright='noiz, NOIZY STUDIO PRODUCTIONS'),scene=0,scenes=[dict(name=name,nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[]); s.tris=0
    def view(s,data,target=None):
        while len(s.bin)%4: s.bin.append(0)
        v=dict(buffer=0,byteOffset=len(s.bin),byteLength=len(data)); s.bin+=data
        if target: v['target']=target
        s.j['bufferViews'].append(v); return len(s.j['bufferViews'])-1
    def acc(s,a,kind,target=None,norm=False,span=False):
        a=np.ascontiguousarray(a); ct={'float32':5126,'uint8':5121,'uint16':5123,'uint32':5125}[a.dtype.name]; q=dict(bufferView=s.view(a.tobytes(),target),componentType=ct,count=len(a),type=kind)
        if norm: q['normalized']=True
        if span: q['min']=np.atleast_1d(a.min(0)).astype(float).tolist(); q['max']=np.atleast_1d(a.max(0)).astype(float).tolist()
        s.j['accessors'].append(q); return len(s.j['accessors'])-1
    def image(s,src,name,wrap=10497):
        """src: a file (kept byte for byte) or a picture"""
        if isinstance(src,str): data=open(src,'rb').read(); mime='image/jpeg' if src.endswith('jpg') else 'image/png'
        else:
            f=io.BytesIO(); jpg=src.mode in('RGB','L'); src.convert('RGB' if jpg else src.mode).save(f,'JPEG' if jpg else 'PNG',**(dict(quality=93,subsampling=0) if jpg else dict(optimize=True))); data=f.getvalue(); mime='image/jpeg' if jpg else 'image/png'
        s.j.setdefault('images',[]).append(dict(bufferView=s.view(data),mimeType=mime,name=name)); S=s.j.setdefault('samplers',[]); q=dict(magFilter=9729,minFilter=9987,wrapS=wrap,wrapT=wrap)
        if q not in S: S.append(q)
        s.j.setdefault('textures',[]).append(dict(source=len(s.j['images'])-1,sampler=S.index(q),name=name)); return len(s.j['textures'])-1
    def material(s,name,color=None,normal=None,orm=None,factor=(1,1,1,1),rough=1.,metal=0.,**more):
        p=dict(baseColorFactor=list(factor),roughnessFactor=rough,metallicFactor=metal); m=dict(name=name,pbrMetallicRoughness=p)
        if color is not None: p['baseColorTexture']=dict(index=color)
        if normal is not None: m['normalTexture']=dict(index=normal)
        if orm is not None: p['metallicRoughnessTexture']=dict(index=orm); m['occlusionTexture']=dict(index=orm)
        for e in more.get('extensions',{}): s.j.setdefault('extensionsUsed',[]); e in s.j['extensionsUsed'] or s.j['extensionsUsed'].append(e)
        m.update(more); s.j['materials'].append(m); return len(s.j['materials'])-1
    def part(s,mat,pos,nrm,uv=None,tri=None,col=None,joint=None,weight=None):
        """one group of triangles with one material. equal corners are stored once. uv as in the game (v up)"""
        if tri is None:
            P=pos.reshape(-1,3,3); k=(np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-10).repeat(3); pos,nrm,uv,col,joint,weight=[x if x is None else x[k] for x in(pos,nrm,uv,col,joint,weight)]
        if 'baseColorTexture' not in s.j['materials'][mat]['pbrMetallicRoughness']: uv=None
        pos=pos.astype(np.float32); nrm=unit(nrm.astype(float)).astype(np.float32); at=dict(POSITION=pos,NORMAL=nrm)
        if uv is not None: at['TEXCOORD_0']=np.stack([uv[:,0],1-uv[:,1]],1).astype(np.float32)
        if col is not None: at['COLOR_0']=np.concatenate([np.round(np.clip(col,0,1)*65535),np.full((len(col),1),65535)],1).astype(np.uint16)
        if joint is not None:
            w=np.round(weight*255).astype(int); w[np.arange(len(w)),w.argmax(1)]+=255-w.sum(1); at['JOINTS_0']=np.where(w>0,joint,0).astype(np.uint8); at['WEIGHTS_0']=w.astype(np.uint8)
        if tri is None:
            raw=np.concatenate([a.reshape(len(pos),-1).view(np.uint8).reshape(len(pos),-1) for a in at.values()],1); _,first,inv=np.unique(raw,axis=0,return_index=True,return_inverse=True); order=np.argsort(first); back=np.empty(len(order),int); back[order]=np.arange(len(order)); tri=back[inv.ravel()].reshape(-1,3); at={k:a[first[order]] for k,a in at.items()}
        n=len(at['POSITION']); s.tris+=len(tri)
        q=dict(attributes={k:s.acc(a,{2:'VEC2',3:'VEC3',4:'VEC4'}[a.shape[1]],34962,k in('COLOR_0','WEIGHTS_0'),k=='POSITION') for k,a in at.items()},material=mat); q['indices']=s.acc(tri.ravel().astype(np.uint16 if n<65535 else np.uint32),'SCALAR',34963); return q
    def mesh(s,name,parts): s.j['meshes'].append(dict(name=name,primitives=parts)); return len(s.j['meshes'])-1
    def node(s,name,parent=None,**k):
        s.j['nodes'].append(dict(name=name,**k)); i=len(s.j['nodes'])-1; (s.j['scenes'][0]['nodes'] if parent is None else s.j['nodes'][parent].setdefault('children',[])).append(i); return i
    def bones(s,names,parent,rest,under):
        ids=[]
        for i,n in enumerate(names): p=parent[i]; ids.append(s.node(n[:-1]+'_'+n[-1] if n[-1] in 'LR' else n,under if p<0 else ids[p],translation=(rest[i]-(rest[p] if p>=0 else 0)).astype(float).round(6).tolist()))
        ib=np.tile(np.eye(4,dtype=np.float32),(len(names),1,1)); ib[:,3,:3]=-rest; s.j['skins']=[dict(name=s.name+' skeleton',joints=ids,skeleton=ids[0],inverseBindMatrices=s.acc(ib.reshape(-1,16),'MAT4'))]; return ids
    def clip(s,name,times,tracks,step=False):
        """tracks: [(node, 'rotation'|'translation'|'scale', one value for each time)]"""
        t=s.acc(np.asarray(times,np.float32),'SCALAR',span=True); a=dict(name=name,samplers=[],channels=[])
        for node,path,v in tracks:
            v=np.asarray(v,np.float32); a['samplers'].append(dict(input=t,output=s.acc(v,'VEC4' if v.shape[1]==4 else 'VEC3'),interpolation='STEP' if step else 'LINEAR')); a['channels'].append(dict(sampler=len(a['samplers'])-1,target=dict(node=node,path=path)))
        s.j.setdefault('animations',[]).append(a)
    def save(s):
        while len(s.bin)%4: s.bin.append(0)
        s.j['buffers']=[dict(byteLength=len(s.bin))]; j=json.dumps({k:v for k,v in s.j.items() if v!=[]},separators=(',',':')).encode(); j+=b' '*(-len(j)%4); f=f'{OUT}/{s.name}.glb'
        open(f,'wb').write(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(s.bin))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(s.bin),b'BIN\0')+bytes(s.bin)); print(f'{s.name}.glb  {os.path.getsize(f)/1e6:.2f} MB  {s.tris:,} triangles  '+', '.join(a['name'] for a in s.j.get('animations',[])))

# ---- the movements: the game's own formulas (pipPose and bugPose in game/index.html), written down moment by moment
PIP='root hips spine chest head earL earR armL handL armR handR legL shinL footL legR shinR footR tail0 tail1 tail2 tail3 tail4 scarf bag'.split()
BUG='root body head pinL pinR legFL shinFL legFR shinFR legBL shinBL legBR shinBR'.split()
def quat(e):
    """turned about x, then y, then z, as three.js does it"""
    (a,b,c),(x,y,z)=np.cos(np.asarray(e)/2),np.sin(np.asarray(e)/2); return np.array([x*b*c+a*y*z,a*y*c-x*b*z,a*b*z+x*y*c,a*b*c-x*y*z])
def pip_pose(run,air,ph,w,twitch=0.):
    """run, air 0..1; ph: where in the stride; w(k): the angle of the slow sway number k. -> angles of the bones, height of the hips"""
    r,a,i=run*(1-air),air,(1-run)*(1-air); s,c=math.sin(ph),math.cos(ph); S=lambda k,d=0.: math.sin(w(k)+d); br=S('breath'); E={}
    E['hips']=(0,r*s*.12,0); E['spine']=(r*.1+i*br*.015-a*.05,-r*s*.08,0); E['chest']=(r*.12+i*br*.02-a*.1,-r*s*.1,0); E['head']=(-r*.14+i*S('nod')*.04-a*.1,r*s*.12+i*S('look')*.12,i*S('tilt')*.05)
    E['earL']=(-r*.35-a*.25+i*twitch*.3,0,i*twitch*.25-a*.1); E['earR']=(-r*.35-a*.25,0,a*.1)
    E['armL']=(r*s*.9+i*br*.03-a*.55,0,.12*i+r*.25+a*1.95); E['armR']=(-r*s*.9-i*br*.03-a*.55,0,-.12*i-r*.25-a*1.95); E['handL']=(-r*.3-a*.2,0,a*.3); E['handR']=(-r*.3-a*.2,0,-a*.3)
    kL,kR=max(0,c)*1.25,max(0,-c)*1.25; tL,tR=max(0,-s),max(0,s);      # the knee bends while the leg swings forward (in the game: while it goes back), and the foot behind him turns up from the floor
    E['legL']=(-r*s*.95-a,0,0); E['shinL']=(r*kL+a*1.4,0,0); E['footL']=(-r*(kL+tL)*.6-a*.4,0,0); E['legR']=(r*s*.95-a*.35,0,0); E['shinR']=(r*kR+a*.7,0,0); E['footR']=(-r*(kR+tR)*.6-a*.2,0,0)
    for k in range(5): E[f'tail{k}']=((-.08*r-.25*a)*(1 if k else .6),i*S('tail',-k*.6)*.16+r*math.sin(ph-k*.7)*.22,0)
    E['scarf']=SCARF(r,a,i,S); E['bag']=(r*math.sin(ph*2)*.18-a*.25,0,r*.08-a*.12)
    return E,.3+r*(abs(c)*.035-.015)+i*br*.003-a*.02
def bug_pose(run,ph,w):
    E={}
    for n,sx,o in(('FL',1,0),('FR',-1,math.pi),('BL',1,math.pi),('BR',-1,0)): s,up=math.sin(ph+o),max(0,math.cos(ph+o)); E['leg'+n]=(0,-sx*s*.5*run,sx*up*.42*run); E['shin'+n]=(0,0,sx*up*.34*run)
    E['body']=(math.cos(ph*2)*.025*run,0,math.sin(ph)*.045*run); E['head']=(math.sin(w('nod'))*.05,math.sin(w('look'))*.12,0); pn=.22+.2*math.sin(w('snap'))*math.sin(w('bite')); E['pinL']=(0,pn,0); E['pinR']=(0,-pn,0); return E,(abs(math.sin(ph))*.014-.006)*run
SCARF=lambda r,a,i,S: (-r*(.13+S('flap')*.07)-a*.24+i*S('hang')*.015,r*S('flutter')*.05,0)              # in the game the loose end swings back into the belly, hidden by fur; here it lifts off a little
STRIDE=2*math.pi/2.25; SPEED=6.4      # the ground one stride covers, and how fast he runs
def turns(T,**k): return lambda t: (lambda n: 2*math.pi*k.get(n,0)*t/T)          # whole turns only, so that a clip can go round without a seam
whole=lambda t: round(t*24)/24      # whole pictures at 24 a second, Blender's measure: a clip saved from there still closes
def pip_clips():
    """name -> times, poses"""
    C={}; T=9.; w=turns(T,breath=3,nod=2,look=1,tilt=1,tail=2,hang=3); t=np.linspace(0,T,136); C['Stand']=(t,[pip_pose(0,0,0,w(x),max(0,1-5*(x-3.2)) if x>=3.2 else 0) for x in t])
    T=whole(2*STRIDE/SPEED); w=turns(T,flap=2,flutter=1); t=np.linspace(0,T,49); C['Run']=(t,[pip_pose(1,0,4*math.pi*x/T,w(x)) for x in t])
    v=1.9; T=whole(2*STRIDE/v); w=turns(T,breath=1,nod=1,look=1,tilt=1,tail=1,hang=1,flap=6,flutter=3); t=np.linspace(0,T,65); C['Walk']=(t,[pip_pose(v/4.5,0,4*math.pi*x/T,w(x)) for x in t])
    fly=2*9.3/GRAV; T=whole(fly+.45); t=np.linspace(0,T,round(T*24)+1); w=turns(T); air=lambda x: 1-math.exp(-8*x) if x<fly else (1-math.exp(-8*fly))*math.exp(-14*(x-fly))*(T-x)/(T-fly); C['Jump']=(t,[pip_pose(0,air(x),0,w(x)) for x in t]); return C
def bug_clips():
    C={}; T=10/2.4; k=dict(nod=1,look=1,snap=5,bite=1); w=turns(T,**k); t=np.linspace(0,T,161); C['Trot']=(t,[bug_pose(1,20*math.pi*x/T,w(x)) for x in t]); t=np.linspace(0,T,64); C['Stand']=(t,[bug_pose(0,0,w(x)) for x in t]); return C
GRAV=24.
def lowest(rest,parent,names,E,lift,at,skin):
    """how high the lowest corner of the skin is in this pose"""
    M=[]
    for i,n in enumerate(names):
        a=np.eye(4); x,y,z,w=quat(E.get(n,(0,0,0))); a[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]; a[:3,3]=rest[i]-(rest[parent[i]] if parent[i]>=0 else 0)
        if n==lift: a[1,3]=at
        M.append(M[parent[i]]@a if parent[i]>=0 else a)
    M=np.array(M); d=M[:,1,3]-(M[:,1,:3]*rest).sum(1); P,J,W=skin; return (((M[J,1,:3]*P[:,None]).sum(2)+d[J])*W).sum(1).min()
def write_clips(g,ids,names,clips,rest,parent,lift,scale=1.,skin=None):
    """skin: corners, bones, weights. With it the hips rise where a boot would go through the floor"""
    for n,(t,P) in clips.items():
        tr=[]
        for b in names:
            if b not in P[0][0]: continue
            q=np.array([quat(p[0][b]) for p in P]); q[1:]*=np.where(np.cumprod(np.sign((q[1:]*q[:-1]).sum(1)))<0,-1,1)[:,None]; tr.append((ids[names.index(b)],'rotation',q))
        i=names.index(lift); base=rest[i]-rest[parent[i]]; y=np.array([p[1] for p in P])*scale; v=np.tile(base,(len(t),1)); v[:,1]=y if lift=='hips' else base[1]+y
        if skin: lo=np.array([lowest(rest,parent,names,p[0],lift,h,skin) for p,h in zip(P,v[:,1])]); v[:,1]+=np.maximum(-lo,0)-max(0,lo.min())
        tr.append((ids[i],'translation',v)); g.clip(n,t,tr)

# ---- Pip
def sewn(pos,joint,weight,tri,n,rounds=3):
    """Where the picture is cut, two corners lie at one place. In the game they follow the bones a little differently and the skin opens there (seven layers of fur hide it).
    Here all corners of one place get the same weights, evened out a little along the cuts. -> joint, weight"""
    key=np.round(pos*20000).astype(np.int64); _,inv,cnt=np.unique(key,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); W=np.zeros((len(pos),n)); np.add.at(W,(np.arange(len(pos))[:,None],joint),weight); M=len(cnt); w=np.zeros((M,n)); np.add.at(w,inv,W); w/=cnt[:,None]
    f=inv[tri]; e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); e=np.concatenate([e,e[:,::-1]]); e=np.unique(e[e[:,0]!=e[:,1]],axis=0); deg=np.bincount(e[:,0],minlength=M)[:,None]; near=(cnt>1).astype(float)
    for _ in range(2): q=np.zeros(M); np.maximum.at(q,e[:,0],near[e[:,1]]); near=np.maximum(near,q*.6)
    for _ in range(rounds): a=np.zeros_like(w); np.add.at(a,e[:,0],w[e[:,1]]); k=(near*.5)[:,None]; w=w*(1-k)+k*a/np.maximum(deg,1)
    W=w[inv]; J=np.argsort(-W,1)[:,:4]; V=np.take_along_axis(W,J,1); return J,V/V.sum(1,keepdims=True)
def straight(P,N,F,uv,pic):
    """corners that look away from one of their own triangles (black marks in some programs) take the mean direction of their triangles. The bump picture was painted against the old direction, so it is made flat there"""
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); off=(N[F]*n[:,None]).sum(2)<0; M=np.zeros_like(P,float)
    for i in range(3): np.add.at(M,F[:,i],n)
    bad=np.zeros(len(P),bool); bad[F[off]]=True; im=Image.open(pic).convert('RGB'); d=ImageDraw.Draw(im); w,h=im.size
    for t in F[bad[F].any(1)]: d.polygon([(u*w,(1-v)*h) for u,v in uv[t]],fill=(128,128,255),outline=(128,128,255))
    return np.where(bad[:,None],unit(M),N),im
def pip_modern():
    g=Glb('pip-modern'); top=g.node('Pip skeleton'); N,bumps=straight(A['pip.position'],A['pip.normal'],A['pip.tri'],A['pip.uv'],GAME+'pip4_normal.jpg'); m=g.material('Pip',g.image(GAME+'pip4_color.jpg','Pip colour'),g.image(bumps,'Pip bumps'),g.image(GAME+'pip4_orm.jpg','Pip shade, roughness, metal'),rough=1.,metal=1.)
    rest=A['pip.rest']; J,W=sewn(A['pip.position'],A['pip.skinIndex'],A['pip.skinWeight'],A['pip.tri'],24); me=g.mesh('Pip',[g.part(m,A['pip.position'],N,A['pip.uv'],A['pip.tri'],None,J,W)]); g.node('Pip body',mesh=me,skin=0); ids=g.bones(PIP,META['pip.parent'],rest,top); write_clips(g,ids,PIP,pip_clips(),rest,META['pip.parent'],'hips',skin=(A['pip.position'],J,W)); g.save()
def decal(png,cell=None):
    im=Image.open(f'{IN}/{png}.png').convert('RGBA'); im=im.crop(cell) if cell else im; a=np.asarray(im).copy(); from scipy import ndimage as nd      # colour runs on under the see-through part, so that no pale rim shows
    ix=nd.distance_transform_edt(a[...,3]<128,return_distances=False,return_indices=True); a[...,:3]=a[...,:3][tuple(ix)]; a[0,:,3]=a[-1,:,3]=0; a[:,0,3]=a[:,-1,3]=0; return Image.fromarray(a,'RGBA')
def onto(P,U,hb,bone,out):
    """the drawn face: a second skin in front of the facets, held by the head"""
    p=P+hb; mid=hb+np.array([0,.12 if out<.01 else 0,-.02]); p=p+unit(p-mid)*out; n=np.cross(p[1::3]-p[::3],p[2::3]-p[::3]).repeat(3,0); i=np.unique(np.round(P*20000).astype(int),axis=0,return_inverse=True)[1].ravel(); m=np.zeros((i.max()+1,3)); np.add.at(m,i,n); n=unit(m[i]); return dict(pos=p,nrm=n,uv=U,joint=np.tile([bone,0,0,0],(len(p),1)),weight=np.tile([1.,0,0,0],(len(p),1)))
def pip_facets():
    g=Glb('pip-facets'); top=g.node('Pip skeleton'); q=META['pipfacet.groups']; names=['Fur','Scarf','Leather','Gold','Sole']; tx=[g.image(Image.open(f'{IN}/{k}.png').convert('RGB'),k[2:]+' grain') for k in('g_fur','g_scarf','g_boot')]+[None,None]; ps=[]
    for m in range(5):
        r=np.concatenate([np.arange(a*3,(a+n)*3) for a,n,mm in q if mm==m]); mt=g.material(names[m],tx[m],rough=.85 if m!=3 else .35,metal=0. if m!=3 else .6); ps.append(g.part(mt,A['pipfacet.position'][r],A['pipfacet.normal'][r],A['pipfacet.uv'][r],None,A['pipfacet.color'][r],A['pipfacet.skinIndex'][r],A['pipfacet.skinWeight'][r]))
    rest=A['pip.rest']; hb=rest[4]
    for n,png,cell,geo in(('Eyes','pip_eyes',(0,0,128,128),'pipeyes'),('Mouth','pip_mouth',None,'pipmouth')): mt=g.material(n,g.image(decal(png,cell),n,33071),rough=.7,alphaMode='MASK',alphaCutoff=.5); ps.append(g.part(mt,**onto(A[geo+'.position'],A[geo+'.uv'],hb,4,.004 if n=='Eyes' else .0035)))
    me=g.mesh('Pip',ps); g.node('Pip body',mesh=me,skin=0); ids=g.bones(PIP,META['pip.parent'],rest,top); write_clips(g,ids,PIP,pip_clips(),rest,META['pip.parent'],'hips',skin=[A['pipfacet.'+k] for k in('position','skinIndex','skinWeight')]); g.save()
def flip(g,ids,clips):
    """a flip book: every pose is a model of its own, and only one of them has a size. clips: name -> (seconds a pose, [pose…])"""
    for n,(d,L) in clips.items(): t=np.arange(len(L)+1)*d; L=L+L[:1]; g.clip(n,t,[(i,'scale',[[1,1,1] if k==p else [0,0,0] for p in L]) for k,i in ids.items()],step=True)
def pip_blocks():
    g=Glb('pip-blocks'); top=g.node('Pip'); m=g.material('Blocks',rough=1.); ids={}
    for p,n in(('idle','Stand'),('runA','Run A'),('runB','Run B'),('jump','Jump')): k='pipblock_'+p; ids[p]=g.node(n,top,mesh=g.mesh(n,[g.part(m,A[k+'.position']-[0,A['pipblock_idle.position'][:,1].min(),0],A[k+'.normal'],col=s2l(A[k+'.color']))]),**({} if p=='idle' else dict(scale=[0,0,0])))
    d=1/1.5/SPEED; flip(g,ids,dict(Stand=(1.,['idle']),Run=(d,['runA','runB']),Jump=(2*9.3/GRAV,['jump']))); g.save()

# ---- the Thornbug
def bug_modern():
    g=Glb('thornbug-modern'); top=g.node('Thornbug skeleton'); k=META['bug_scale']; orm=Image.open(GAME+'bug4_orm.jpg').convert('RGB'); o=np.asarray(orm).copy(); coat=Image.fromarray(o[...,2]).resize((512,512),Image.LANCZOS); o[...,2]=0
    m=g.material('Thornbug',g.image(GAME+'bug4_color.jpg','Thornbug colour'),g.image(GAME+'bug4_normal.jpg','Thornbug bumps'),g.image(Image.fromarray(o),'Thornbug shade, roughness'),rough=1.,metal=0.,extensions=dict(KHR_materials_clearcoat=dict(clearcoatFactor=1.,clearcoatRoughnessFactor=.09,clearcoatTexture=dict(index=g.image(coat,'Thornbug varnish')))))
    rest=A['bug.rest']*k; g.node('Thornbug body',mesh=g.mesh('Thornbug',[g.part(m,A['bug.position']*k,A['bug.normal'],A['bug.uv'],A['bug.tri'],None,A['bug.skinIndex'],A['bug.skinWeight'])]),skin=0); ids=g.bones(BUG,META['bug.parent'],rest,top); write_clips(g,ids,BUG,bug_clips(),rest,META['bug.parent'],'body',k); g.save()
def bug_facets():
    g=Glb('thornbug-facets'); top=g.node('Thornbug skeleton'); k=META['bug_scale']; ps=[]
    for (a,n,_),nm,r in zip(META['bugfacet.groups'],('Body','Shell'),(.85,.45)): q=np.arange(a*3,(a+n)*3); ps.append(g.part(g.material(nm,rough=r),A['bugfacet.position'][q]*k,A['bugfacet.normal'][q],None,None,A['bugfacet.color'][q],A['bugfacet.skinIndex'][q],A['bugfacet.skinWeight'][q]))
    t=A['bugeyes.tri'].ravel(); rest=A['bug.rest']*k; mt=g.material('Eyes',g.image(decal('bug_eyes',(0,0,256,128)),'Eyes',33071),rough=.7,alphaMode='MASK',alphaCutoff=.5); ps.append(g.part(mt,**onto(A['bugeyes.position'][t]*k,A['bugeyes.uv'][t],rest[2],2,.0055)))
    g.node('Thornbug body',mesh=g.mesh('Thornbug',ps),skin=0); ids=g.bones(BUG,META['bug.parent'],rest,top); write_clips(g,ids,BUG,bug_clips(),rest,META['bug.parent'],'body',k); g.save()
def bug_blocks():
    from scipy import ndimage as nd
    g=Glb('thornbug-blocks'); top=g.node('Thornbug'); m=g.material('Blocks',rough=1.); ids={}; s=META['bugblock_size']
    for p,n in(('walkA','Walk A'),('walkB','Walk B')):
        q=A['bugblock_'+p]; c=np.round(q[:,:3]/s).astype(int); lo=c.min(0)-1; F=np.zeros(c.max(0)-lo+2,bool); F[tuple((c-lo).T)]=True; F=nd.binary_fill_holes(F); P,N,C=[],[],[]      # the game keeps only blocks with an open side; the inside is filled again, then only open faces are written
        for ax in range(3):
            for sd in(0,1):
                d=np.zeros(3,int); d[ax]=1 if sd else -1; e=~F[tuple((c-lo+d).T)]; b,cc=(ax+1)%3,(ax+2)%3
                for w in([(0,0),(1,0),(1,1)],[(0,0),(1,1),(0,1)]):
                    for (x,y) in(w if sd else w[::-1]): v=c[e].astype(float); v[:,ax]+=sd; v[:,b]+=x; v[:,cc]+=y; P.append(v*s); N.append(q[e,6:9]*.7+d*.3); C.append(q[e,3:6])
        # corners were made list by list: put the three of a triangle next to each other
        o=np.concatenate([np.stack([np.arange(len(P[i]))+sum(len(x) for x in P[:i]) for i in range(j,j+3)],1).ravel() for j in range(0,len(P),3)]); P,N,C=[np.concatenate(x)[o] for x in(P,N,C)]
        ids[p]=g.node(n,top,mesh=g.mesh(n,[g.part(m,P*META['bug_scale'],N,col=s2l(C))]),**({} if p=='walkA' else dict(scale=[0,0,0])))
    flip(g,ids,dict(Walk=(5/24,['walkA','walkB']))); g.save()

# ---- the windmill and the rocks
def windmill():
    g=Glb('windmill'); top=g.node('Windmill'); t=[g.image(GAME+f'z4_mill_{k}.jpg','Windmill '+n) for k,n in(('c','colour'),('n','bumps'),('o','shade, roughness, metal'))]; m=g.material('Windmill',*t,rough=1.,metal=1.); m2=g.material('Canvas',*t,rough=1.,metal=1.,doubleSided=True); sails=g.node('Sails',top,translation=META['mill'][3]['hub'])
    for i,(q,n) in enumerate(zip(META['mill'],('Tower','Roof','Wood','Arms','Canvas'))):
        M=np.array(q['m']).reshape(4,4).T; P=A[f'mill{i}.position']@M[:3,:3].T+M[:3,3]; N=A[f'mill{i}.normal']@M[:3,:3].T; g.node(n,sails if q['sails'] else top,mesh=g.mesh(n,[g.part(m2 if q['two'] else m,P,N,A[f'mill{i}.uv'],A.get(f'mill{i}.tri'))]))
    T=whole(2*math.pi/.8); g.clip('Turn',np.linspace(0,T,9),[(sails,'rotation',[[0,0,math.sin(-a/2),math.cos(-a/2)] for a in np.linspace(0,2*math.pi,9)])]); g.save()
def rocks():
    d=np.asarray(Image.open(GAME+'z4_mesh.png').convert('RGBA'))[...,:3].tobytes(); n=struct.unpack('<I',d[:4])[0]; d=d[4:4+n]; assert d[:4]==b'PIPZ' and sum(d[:-4])&0xffffffff==struct.unpack('<I',d[-4:])[0]; n=struct.unpack('<I',d[5:9])[0]; man=json.loads(d[9:9+n]); blob=9+n
    pics=[Image.open(GAME+f'z4_rock_{k}.jpg').convert('RGB') for k in 'cno']; R=pics[0].width
    for K in 'ABC':
        q=man['meshes'][f'rock{K}0']; o=blob+q['off']; nv,nf=q['nv'],q['nf']; P=np.frombuffer(d,'<f4',nv*3,o).reshape(-1,3); o+=nv*12; N=np.frombuffer(d,np.int8,nv*3,o).reshape(-1,3)/127; o+=nv*3; U=np.frombuffer(d,'<u2',nv*2,o).reshape(-1,2)/65535; o+=nv*4; F=np.frombuffer(d,'<u2',nf*3,o).reshape(-1,3)
        a,b=np.array([U[:,0].min(),1-U[:,1].max()])*R,np.array([U[:,0].max(),1-U[:,1].min()])*R; S=1024; x0,y0=(int(c//S*S) for c in (a+b)/2); assert b[0]<=x0+S+1 and b[1]<=y0+S+1,(a,b)      # each rock has a quarter of the sheet
        g=Glb('rock-'+K.lower()); t=[g.image(p.crop((x0,y0,x0+S,y0+S)),f'Rock {n}',33071) for p,n in zip(pics,('colour','bumps','shade, roughness, metal'))]; u=np.stack([(U[:,0]*R-x0)/S,1-((1-U[:,1])*R-y0)/S],1)
        g.node('Rock '+K,mesh=g.mesh('Rock '+K,[g.part(g.material('Rock',*t,rough=1.,metal=1.),P,N,u,F)])); g.save()
if __name__=='__main__':
    for f in(pip_modern,pip_facets,pip_blocks,bug_modern,bug_facets,bug_blocks,windmill,rocks): f()
