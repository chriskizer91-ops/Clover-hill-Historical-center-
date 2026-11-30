# Sculpted rocks (three kinds) + ruin stonework, baked into one 2048 atlas: colour, normal, ambient occlusion.
import numpy as np,time,sys,json
from common import *
import stone
ROCK=load('sw/sw_rock');CLIFF=load('tex_cliff');GRASS=stone.GRASS
OUT='/home/claude/clover/work4/sculpt/out/';R=2048;N=1024
t0=time.time()
def octdir(s,t):
    u=s*2-1;v=t*2-1;y=1-np.abs(u)-np.abs(v);x=u.copy();z=v.copy();m=y<0
    x[m]=(1-np.abs(v[m]))*np.sign(u[m]);z[m]=(1-np.abs(u[m]))*np.sign(v[m]);return nrm(np.stack([x,y,z],-1).astype(F))
def planes(kind,rng):
    if kind=='A':
        n=nrm(rng.normal(size=(13,3)));h=rng.uniform(.62,1.0,13);n=np.r_[n,[[0,-1,0]]];h=np.r_[h,.42];return n,h,20.,(1.1,.8,.95)
    if kind=='B':
        a=np.linspace(0,2*np.pi,10,endpoint=False)+rng.uniform(-.25,.25,10);n=np.stack([np.cos(a),rng.uniform(-.1,.28,10),np.sin(a)],1);n=nrm(n);h=rng.uniform(.8,1.0,10)
        n=np.r_[n,[[0,1,0],[0,-1,0]]];h=np.r_[h,.5,.5];return n,h,26.,(1.,1.,1.)
    a=np.linspace(0,2*np.pi,8,endpoint=False)+rng.uniform(-.3,.3,8);n=np.stack([np.cos(a),rng.uniform(-.05,.2,8),np.sin(a)],1)
    n[:,1]=rng.uniform(.12,.42,8);n=np.r_[n,nrm(rng.normal(size=(4,3))*np.array([1,.3,1])+np.array([0,1.,0])),[[0,-1,0]]];n=nrm(n);h=np.r_[rng.uniform(.62,1.0,8),rng.uniform(.8,1.,4),.5];return n,h,18.,(.62,1.7,.56)
def shape(d,kind,seed,detail=True):
    rng=np.random.default_rng(seed);n,h,p,sc=planes(kind,rng);n=n.astype(F);h=h.astype(F)
    dw=nrm(d+.22*np.stack([fbm(d*F(1.7)+F(seed),2),fbm(d*F(1.7)+F(seed+9),2),fbm(d*F(1.7)+F(seed+5),2)],-1));c=np.maximum(dw@n.T,1e-3);rk=h/c;r=(rk**-p).sum(-1)**(-1/p)        # a block cut by flat planes, edges slightly rounded
    P0=d*r[...,None]*np.array(sc,F)+F(seed*3.1)
    r=r*(1+.10*(fbm(P0*F(.9),3)))                                      # big lumps
    r=r*(1+.05*(ridged(P0*F(1.6),4)-.6))
    if kind!='A':
        s=P0[...,1]*(4.2 if kind=='B' else 1.9)+1.5*fbm(P0*F(.8),3)+.3*P0[...,0];fr=s-np.floor(s);lay=np.floor(s)
        r=r*(1+(.05 if kind=='B' else .03)*(vnoise(np.stack([lay,lay*0,lay*0],-1).astype(F)*F(7.3))-.5)-.03*sst(.82,1.,fr)-.03*sst(.14,0.,fr))   # strata: thick uneven layers, undercut where they meet
    if detail:
        A1=np.array([1.3,.4,1.3],F);gate=sst(.45,.62,vnoise(P0*F(1.3)+F(4)))
        ck=np.abs(fbm(P0*A1+F(3),3));r=r*(1-gate*(.035*sst(.012,.0,ck)+.02*sst(.06,.012,ck)))                  # a few long fractures that come and go
        r=r*(1+.035*fbm(P0*F(3.5),4)+.008*fbm(P0*F(22),3)+.002*(vnoise(P0*F(90))-.5))
        fc=vnoise(P0*F(2.6)+F(1));r=r*(1-.02*np.abs(fc-np.round(fc*4)/4)*8)                                    # chipped, stepped faces
    P=d*r[...,None]*np.array(sc,F)
    if kind=='B':P[...,1]=np.minimum(P[...,1],.5+(.012*fbm(P0*F(4),3) if detail else 0))   # a flat top to stand on
    P[...,1]=np.maximum(P[...,1],-.5 if kind!='A' else -.42)
    return P.astype(F)
def weld_normals(V,Fc):
    key=np.round(V*4000).astype(np.int64);_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    fn=np.cross(V[Fc[:,1]]-V[Fc[:,0]],V[Fc[:,2]]-V[Fc[:,0]]);acc=np.zeros((len(first),3),np.float64)
    for k in range(3):np.add.at(acc,inv[Fc[:,k]],fn)
    return nrm(acc)[inv].astype(F)
def low_mesh(kind,seed,n):
    s,t=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n));V=shape(octdir(s,t),kind,seed,False).reshape(-1,3);Fc=grid_tris(n,n)
    if np.einsum('ij,ij->i',np.cross(V[Fc[:,1]]-V[Fc[:,0]],V[Fc[:,2]]-V[Fc[:,0]]),V[Fc].mean(1)).sum()<0:Fc=Fc[:,::-1]
    return V,weld_normals(V,Fc),np.stack([s.ravel(),t.ravel()],1).astype(F),Fc
def bake_rock(kind,seed,AT,x0,y0,nl=33):
    s,t=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N);d=octdir(s,t);P=shape(d,kind,seed);Nh=grid_normals(P)
    if (Nh*P).sum()<0:Nh=-Nh
    rad=np.linalg.norm(P,axis=-1);ao=cavity(rad,290,(.012,.04,.1,.25),(.55,.4,.35,.3))
    # the game model and its surface frame under every texel
    V,Nl,ST,Fc=low_mesh(kind,seed,nl);nc=nl-1;Vg=V.reshape(nl,nl,3);Ng=Nl.reshape(nl,nl,3)
    ci=np.minimum((s*nc).astype(int),nc-1);cj=np.minimum((t*nc).astype(int),nc-1);a=(s*nc-ci)[...,None];b=(t*nc-cj)[...,None]
    P00,P10,P01,P11=Vg[cj,ci],Vg[cj,ci+1],Vg[cj+1,ci],Vg[cj+1,ci+1];N00,N10,N01,N11=Ng[cj,ci],Ng[cj,ci+1],Ng[cj+1,ci],Ng[cj+1,ci+1]
    lo=(a+b)<=1;Pa=np.where(lo,P10-P00,P11-P01);Pb=np.where(lo,P01-P00,P11-P10)
    n=nrm(np.where(lo,N00*(1-a-b)+N10*a+N01*b,N11*(a+b-1)+N01*(1-a)+N10*(1-b)))
    Nf=np.cross(Pa,Pb);ga=np.cross(Pb,Nf);ga=ga/np.maximum(np.abs((Pa*ga).sum(-1,keepdims=True)),1e-12)*np.sign((Pa*ga).sum(-1,keepdims=True))
    gb=np.cross(Nf,Pa);gb=gb/np.maximum(np.abs((Pb*gb).sum(-1,keepdims=True)),1e-12)*np.sign((Pb*gb).sum(-1,keepdims=True))
    gu=ga;gv=-gb                                   # u grows with s; v (three.js) grows as rows go UP, and t grows down the picture
    T=gu-n*(gu*n).sum(-1,keepdims=True);B=gv-n*(gv*n).sum(-1,keepdims=True);sc=1/np.sqrt(np.maximum((T*T).sum(-1),(B*B).sum(-1)))[...,None]
    Mx=np.stack([T*sc,B*sc,n],-1);m=np.linalg.solve(Mx.reshape(-1,3,3),Nh.reshape(-1,3,1))[:,:,0].reshape(N,N,3);m=nrm(m);m[...,2]=np.maximum(m[...,2],.08);m=nrm(m)
    # paint: his rock and cliff pictures laid on from three sides, moss where it faces the sky
    c1=tri(ROCK,P,Nh,1.3);c1=c1*(.66+.5*lum(tri(ROCK,P,Nh,.37))[...,None])
    if kind=='B':
        ang=np.arctan2(P[...,2],P[...,0])/(2*np.pi);cl=bil(CLIFF,ang*3,-P[...,1]*.9)*np.array([.92,.9,.92],F);w=np.clip(1-np.abs(Nh[...,1])*1.4,0,1)[...,None];c1=c1*(1-.6*w)+cl*.6*w
    col=c1*(.55+.5*ao)[...,None]
    edge=np.clip((rad-ndi.gaussian_filter(rad,5))/.01,0,1);col=col+(.07*edge)[...,None]
    g=tri(GRASS,P,Nh,1.1)*np.array([.36,.42,.2],F);Nmac=grid_normals(ndi.gaussian_filter(P,(9,9,0)));Nmac=Nmac if (Nmac*P).sum()>0 else -Nmac
    mm=sst(.45,.85,Nmac[...,1])*sst(.44,.6,fbm(P*F(1.7)+F(seed),4)+.5)*(.8 if kind!='C' else .5)
    col=col*(1-.35*(1-ao))[...,None]*np.array([1.,.97,.93],F)
    col=col*(1-mm[...,None])+g*(.7+.5*ao)[...,None]*mm[...,None]
    lich=sst(.74,.8,vnoise(P*F(9)+F(4)))*sst(.2,.7,Nmac[...,1])*.3;col=col*(1-lich[...,None])+np.array([.72,.74,.5],F)*lich[...,None]
    AT.put(x0,y0,np.clip(col,0,1),m,ao,.93+.05*mm)
    return dict(P=P,N=Nh,col=col,ao=ao,low=(V,Nl,ST,Fc),tris=2*(N-1)*(N-1))
def planar(AT,x0,y0,w,h,Hm,col,ao,rough,px_u,px_v,wrapu=False):
    AT.put(x0,y0,col,h2n(Hm,px_u,px_v,wrapu),ao,rough)
if __name__=='__main__':
    AT=Atlas(R);manifest={'meshes':{}};blobs=[];off=0;stats={};SC=[]
    for kind,seed,(x0,y0) in(('A',11,(0,0)),('B',23,(1024,0)),('C',37,(0,1024))):
        r=bake_rock(kind,seed,AT,x0,y0);stats['rock'+kind]=r['tris'];print('rock',kind,r['tris'],round(time.time()-t0),flush=True)
        splat(r['P'],r['N'],np.clip(r['col']/(.55+.5*r['ao'])[...,None],0,1),r['ao'],1100,.7,.35).save(OUT+f'sculpt_rock{kind}.png')
        splat(r['P'],r['N'],np.array([.72,.72,.74],F),r['ao'],1100,.7,.35).save(OUT+f'sculpt_rock{kind}_clay.png')
        for nm,nl in(('0',33),('1',11)):
            V,Nl,ST,Fc=r['low'] if nl==33 else low_mesh(kind,seed,nl)
            uv=np.stack([(x0+ST[:,0]*N)/R,1-(y0+ST[:,1]*N)/R],1)
            b=[V.astype('<f4').tobytes(),np.round(Nl*127).astype(np.int8).tobytes(),np.round(uv*65535).astype('<u2').tobytes(),Fc.astype('<u2').tobytes()]
            manifest['meshes'][f'rock{kind}{nm}']=dict(off=off,nv=len(V),nf=len(Fc));blobs+=b;off+=sum(len(x) for x in b)
    # ruins: a 4 m x 2 m piece of old wall, and a fluted column drum 3 m tall
    w,h=1024,512;X,Y=np.meshgrid((np.arange(w)+.5)/w*4,(h-.5-np.arange(h))/h*2);P3=np.stack([X,Y,X*0+.37],-1).astype(F)
    Hm,prof,mort,rr,ck=stone.masonry(X,Y,P3,4.,course=.4,block=.8,seed=5,ruin=1.,depth=.03);ao=cavity(Hm,256);Nw=np.zeros_like(P3);Nw[...,2]=1
    col=stone.stone_paint(P3,Nw,Hm,prof,mort,rr,ao,warm=(1.,.97,.9),moss=.55);planar(AT,1024,1024,w,h,Hm,col,ao,.9,256,256)
    stats['wall']=2*(w-1)*(h-1);SC.append(('wall',X,Y,Hm,col,ao))
    th=(np.arange(w)+.5)/w*2*np.pi;yy=(h-.5-np.arange(h))/h*3;TH,Y=np.meshgrid(th,yy);rad=.45;P3=np.stack([np.cos(TH)*rad,Y,np.sin(TH)*rad],-1).astype(F)
    fl=np.cos(TH*16);Hc=-.028*sst(.15,.95,fl)                                     # 16 flutes
    drum=Y/.75;fd=drum-np.floor(drum);jt=np.minimum(fd,1-fd)*.75;Hc=Hc*sst(.0,.03,jt)-.012*sst(.012,.0,jt)
    Hc=Hc+.006*fbm(P3*F(9),4)+.0025*fbm(P3*F(40),3)-.02*sst(.56,.8,vnoise(P3*F(4.2)+F(3)))*sst(.6,.0,fl+.4)-.01*sst(.016,0.,np.abs(fbm(P3*F(1.9),3)))
    ao=cavity(Hc,200,wrapu=True);Nw=nrm(P3*np.array([1,0,1],F))
    det=tri(stone.STOP,P3,Nw,1.4);col=det*np.array([1.,.97,.9],F)*(.6+.42*ao)[...,None]
    g=bil(GRASS,TH*.3,Y*.6)*np.array([.5,.62,.34],F);mm=.5*sst(.45,.7,fbm(P3*F(1.5)+F(2),4)+.5+.25*(1-ao))*sst(1.6,.2,Y);col=col*(1-mm[...,None])+g*mm[...,None]
    planar(AT,1024,1536,w,h,Hc,np.clip(col,0,1),ao,.88,w/(2*np.pi*rad),h/3.,True);stats['column']=2*w*(h-1)
    AT.save(OUT+'z4_rock',(86,84,85));json.dump(dict(manifest=manifest,stats=stats),open(OUT+'rocks.json','w'))
    open(OUT+'rocks.bin','wb').write(b''.join(blobs));print('done',stats,sum(stats.values()),round(time.time()-t0))
