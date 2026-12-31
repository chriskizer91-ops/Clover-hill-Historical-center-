"""Pip for the light tracer: the shared 30,000 triangle body, real hairs that grow out of his bent skin, a knitted scarf, eyes with a clear layer and lids"""
import sys;from valley import *
sys.path.insert(0,HERE+'/../shared');from actors import A,META,pose,mix as pmix,skin
from scipy.spatial import cKDTree
YARN=21;LID=22
def tang(v,n):return v-n*(v*n).sum(-1,keepdims=True)
# ---- his joints, one by one (the way of the 2002 engine next door: ../y2002/hero.py), so that he can look, wonder and flick an ear
from scipy.spatial.transform import Rotation as Ro
BN={b['name']:i for i,b in enumerate(META['pip_bones'])};PAR=[b['parent'] for b in META['pip_bones']]
def _h4(M):o=np.zeros(M.shape[:-2]+(4,4));o[...,:3,:]=M;o[...,3,3]=1;return o
def _joints():
    S=_h4(np.concatenate([A['pip_stand'][::10],A['pip_run'],A['pip_jump']]).astype(float));J=np.zeros((24,3))
    for i in range(24):L=S[:,i] if PAR[i]<0 else np.linalg.inv(S[:,PAR[i]])@S[:,i];J[i]=np.linalg.lstsq((L[:,:3,:3]-np.eye(3)).reshape(-1,3),-L[:,:3,3].reshape(-1),rcond=1e-4)[0]
    J[1]=(0,.28,0);J[11,0]=J[12,0]=J[13,0]=.12;J[14,0]=J[15,0]=J[16,0]=-.12;return J
JO=_joints()
def bend(M,**turn):
    """turn joints of a pose: bend(M, head=(to his left, down, tilt), armL=(..), ...) in radians"""
    G=_h4(np.asarray(M,float));O=np.zeros((24,4,4))
    for i in range(24):
        L=G[i] if PAR[i]<0 else np.linalg.inv(G[PAR[i]])@G[i];n=META['pip_bones'][i]['name']
        if n in turn:R=np.eye(4);R[:3,:3]=Ro.from_euler('YXZ',turn[n]).as_matrix();R[:3,3]=JO[i]-R[:3,:3]@JO[i];L=L@R
        O[i]=L if PAR[i]<0 else O[PAR[i]]@L
    return O[:,:3]
class Toon:
    """the Pip of 2002 from the engine next door, drawn flat in two tones with his black shell; only for the moment of change"""
    def __init__(s,V):
        s.V=V;f=HERE+'/../shared/data/pip02.npz'
        if not os.path.exists(f):import subprocess;subprocess.run([sys.executable,HERE+'/../y2002/build_pip.py'],check=True)
        s.d=d=np.load(f);K=.57;t=V.tex(d['tex']);s.k=[(V.mesh(V.mat(TOON,map=t,x=(K,0,0,0)),d['pos'],d['tri'],d['nrm'],None,d['uv']),d['pos'],d['nrm'],d['bone'],d['weight'])];ik=d['pos']+d['inkn']*d['inkw'][:,None];s.k.append((V.mesh(V.mat(INK),ik,d['tri'],d['nrm']),ik,d['nrm'],d['bone'],d['weight']))
        for n,q in(('eyes',0),('brows',0),('mouths',0)):P=d[f'face_{n}_pos']+d[f'face_{n}_nrm']*.004;b=np.full((len(P),4),4,np.uint8);w=np.zeros((len(P),4),f4);w[:,0]=1;s.k.append((V.mesh(V.mat(23,map=V.tex(d['face_'+n][q]),x=(K,0,0,0)),P,d[f'face_{n}_tri'],d[f'face_{n}_nrm'],None,d[f'face_{n}_uv']),P,d[f'face_{n}_nrm'],b,w))
        th,ph=np.meshgrid(np.linspace(0,2*np.pi,97),np.linspace(0,2*np.pi,13));q=np.stack([np.cos(th)*(1+.011*np.cos(ph)),.011*np.sin(ph),np.sin(th)*(1+.011*np.cos(ph))],-1);j,i=np.meshgrid(np.arange(12),np.arange(96),indexing='ij');a=(j*97+i).ravel();s.gR=V.group();s.br=V.blas([V.mesh(V.mat(GLOW,col=(1.,.60,.20),x=(11,0,0,0)),q.reshape(-1,3),np.concatenate([np.stack([a,a+1,a+97],1),np.stack([a+1,a+98,a+97],1)]))]);s.bl=V.blas([k[0] for k in s.k],2);s.g=V.group();s.hide()
    def hide(s):V=s.V;S=V.S;S.pad[0]=0;S.mist[3]=0;[V.crowd(g,[place((0,-3000,0))]*2,[b]*2) for g,b in((s.g,s.bl),(s.gR,s.br))]
    def place(s,pos,yaw,M,L,R):
        """L: how high the line of change stands over his feet; R: how wide the ring is there"""
        V=s.V;S=V.S;c,q=math.cos(yaw),math.sin(yaw);Ry=np.array([[c,0,q],[0,1,0],[-q,0,c]]);pos=np.asarray(pos,float)
        for i,P,N,b,w in s.k:m=np.einsum('nk,nkij->nij',w,np.asarray(M)[b]);P2=(np.einsum('nij,nj->ni',m[:,:,:3],P)+m[:,:,3])@Ry.T+pos;N2=nrm(np.einsum('nij,nj->ni',m[:,:,:3],N)@Ry.T);D.hill_setmesh(V.w,i,p(f32(P2)),p(f32(N2)))
        D.hill_reblas(V.w,s.bl);S.pad[0]=1.;S.pad[1]=pos[1]+L;S.pad[2]=pos[0];S.pad[3]=pos[2];S.pad[4]=R;S.mist[:]=[pos[0],pos[1]+L,pos[2],0.];V.crowd(s.g,[place(),place((0,-3000,0))],[s.bl]*2);on=0<L<1.55
        if on:S.mist[3]=1.1;V.crowd(s.gR,[place((pos[0],pos[1]+L,pos[2]),0,(R,1,R)),place((0,-3000,0))],[s.br]*2)
        else:V.crowd(s.gR,[place((0,-3000,0))]*2,[s.br]*2)
class Pip:
    HAIRS=300000
    def __init__(s,V,hairs=None):
        s.V=V;hairs=hairs or s.HAIRS;s.T=T=A['pip_tri'];P,N=A['pip_pos'],A['pip_nrm'];U=A['pip_uv'];s.weld(P);rgbc=rgb(SW+'pip4_color.jpg');n=V.tex(rgb(SW+'pip4_normal.jpg'));orm=rgb(SW+'pip4_orm.jpg');s.P0=P.copy();s.repaint(rgbc,orm,U);c=V.tex(rgbc);o=V.tex(orm)
        ms=V.mat(SKIN,map=c,nrm=n,orm=o,col=(.86,.80,.76),bump=.8,uvd=1.0);s.body=V.mesh(ms,P,T,N,None,U);col=lin(rgbc[...,:3]/255.);om=orm.astype(f4)/255
        f=CACHE+f'pipfur_{hairs}.npz'
        if not os.path.exists(f):np.savez(f,**s.grow(s.P0,N,U,T,col,om,hairs))
        z=np.load(f);s.H={k:z[k] for k in z.files};mf=V.mat(FUR,rough=.35,spec=.04);s.nh=len(s.H['tri']);s.hair=D.hill_hairs(V.w,mf,s.nh);my=V.mat(YARN,rough=.9,spec=.02);s.ny=len(s.H['ytri']);s.yarn=D.hill_hairs(V.w,my,s.ny)
        # eyes: a clear dome over a painted ball, in the frame of his head
        me=V.mat(EYE,rough=.10,spec=.04,coat=1.);ml=V.mat(LID,col=(.80,.225,.030),rough=.8,spec=.03);s.eye=[];s.lid=[];s.K,s.L=33,41
        for sd in(-1,1):
            E,EN,EU,ET=s.dome(sd,0,1.,None);s.eye.append(V.mesh(me,E,ET,EN,None,EU));E,EN,EU,ET=s.dome(sd,.0,1.075,.2);s.lid.append(V.mesh(ml,E,ET,EN,None,EU))
        mr=V.mat(PLAIN,col=(1,1,1),rough=.85,spec=.03);s.rim=[]
        for sd in(-1,1):E,EN,EC,ET=s.collar(sd);s.rim.append(V.mesh(mr,E,ET,EN,EC))
        th,ph=np.meshgrid(np.linspace(0,2*np.pi,41),np.linspace(0,np.pi,25));q=np.stack([np.sin(ph)*np.cos(th),np.cos(ph),np.sin(ph)*np.sin(th)],-1);wide=1+.22*q[...,1:2]*np.array([1,0,0]);Pn=q*np.array([.0325,.0225,.0215])*wide+np.array([0,.9225,.2415]);j,i=np.meshgrid(np.arange(24),np.arange(40),indexing='ij');a_=(j*41+i).ravel();Tn=np.concatenate([np.stack([a_,a_+1,a_+41],1),np.stack([a_+1,a_+42,a_+41],1)]);s.nose0=(f4(Pn.reshape(-1,3)),f4(nrm(q/np.array([.0325,.0225,.0215])).reshape(-1,3)));s.nose=V.mesh(V.mat(PLAIN,col=(.050,.019,.012),rough=.30,spec=.05,coat=.75),s.nose0[0],Tn,s.nose0[1])
        x=np.linspace(-1,1,34);mx,my,mz=x*.060,.8400+.0285*np.abs(x)**2.1,0*x;tr=cKDTree(P[:,:2][(P[:,2]>.12)&(P[:,1]>.8)&(P[:,1]<.92)]);mz=P[(P[:,2]>.12)&(P[:,1]>.8)&(P[:,1]<.92)][tr.query(np.stack([mx,my],1),k=6)[1]][:,:,2].mean(1);mz=np.polyval(np.polyfit(x,mz,4),x)+.0058;t8=np.linspace(0,2*np.pi,13);rr=.0036*(1-np.abs(x)**6*.55);Pm=np.stack([mx[:,None]+0*t8,my[:,None]+rr[:,None]*np.cos(t8),mz[:,None]+rr[:,None]*np.sin(t8)],-1);Nm=np.stack([0*t8+0*mx[:,None],0*mx[:,None]+np.cos(t8),0*mx[:,None]+np.sin(t8)],-1);j,i=np.meshgrid(np.arange(33),np.arange(12),indexing='ij');a_=(j*13+i).ravel();s.mouth0=(f4(Pm.reshape(-1,3)),f4(Nm.reshape(-1,3)));s.mouth=V.mesh(V.mat(PLAIN,col=(.055,.022,.014),rough=.8),s.mouth0[0],np.concatenate([np.stack([a_,a_+1,a_+13],1),np.stack([a_+1,a_+14,a_+13],1)]),s.mouth0[1])
        s.M=pose('stand',0.);s.place((0,0,0),0);s.bl=V.blas([s.body,s.hair,s.yarn,s.nose,s.mouth]+s.eye+s.lid+s.rim,3);s.g=V.group();V.crowd(s.g,[place(),place((0,-3000,0))],[s.bl]*2);V.count['hairs']=s.nh;V.count['yarn strands']=s.ny
    def weld(s,P):
        """corners that lie on the same spot must bend the same way, or his skin would tear open at the seams"""
        k=np.round(P*2500).astype(np.int64);_,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.ravel();n=inv.max()+1;W=np.zeros((n,24));np.add.at(W,(np.repeat(inv,4),A['pip_bone'].ravel().astype(int)),A['pip_weight'].ravel());W/=W.sum(1,keepdims=True);s.W=W[inv].astype(f4);Nn=np.zeros((n,3));np.add.at(Nn,inv,A['pip_nrm']);same=(nrm(Nn)[inv]*A['pip_nrm']).sum(1)>.55;s.N0=np.where(same[:,None],nrm(Nn)[inv],A['pip_nrm']).astype(f4)
    def skin(s,M):m=np.einsum('nk,kij->nij',s.W,M);return np.einsum('nij,nj->ni',m[:,:,:3],s.P0)+m[:,:,3],nrm(np.einsum('nij,nj->ni',m[:,:,:3],s.N0))
    EY=dict(c=np.array([.1455,.935,.1890]),a=.0565,b=.0795,d=.0310,n=nrm(np.array([.375,.035,.93])))
    def repaint(s,c,o,U):
        """the painted eyes of the light model make room for real ones: the skin under them is pressed in and painted like the fur around it, with his dark rim"""
        P=s.P0;ey=s.eyecoord(P);sd=np.where(P[:,0]>0,1,-1)[:,None];P-=np.array([.375,.035,.93])*np.c_[sd,sd*0+1,sd*0+1]*(.034*sst(1.06,.90,ey))[:,None];
        # his old nose goes: the skin runs on smoothly under the new one
        nd=np.hypot(P[:,0]/.050,(P[:,1]-.910)/.042);B=lambda x,y:np.stack([x*0+1,y,y*y,x*x,x*x*y,x**4,y**3,x*0],1);fr=(P[:,2]>.10)&(np.abs(P[:,0])<.30)&(P[:,1]>.80)&(P[:,1]<1.06)&(ey>1.25);rg_=fr&(nd>1.25)&(nd<3.2);yy=lambda q:q[:,1]-.93;co=np.linalg.lstsq(B(P[rg_,0],yy(P[rg_])),P[rg_,2],rcond=1e-8)[0];m_=(nd<1.35)&(P[:,2]>.15);X_=P[m_];fz=B(X_[:,0],yy(X_))@co;k_=sst(1.35,1.05,nd[m_]);P[m_,2]=X_[:,2]*(1-k_)+np.minimum(X_[:,2],fz)*k_;h_=1e-3;gx=(B(X_[:,0]+h_,yy(X_))-B(X_[:,0]-h_,yy(X_)))@co/(2*h_);gy=(B(X_[:,0],yy(X_)+h_)-B(X_[:,0],yy(X_)-h_))@co/(2*h_);s.N0[m_]=nrm(s.N0[m_]*(1-k_[:,None])+nrm(np.stack([-gx,-gy,gx*0+1],1))*k_[:,None])
        T=A['pip_tri'];Q=A['pip_pos'];H,W=c.shape[:2];near=np.where(((s.eyecoord(Q)[T].min(1)<1.6)|(np.hypot(Q[T][:,:,0]/.12,(Q[T][:,:,1]-.885)/.09).min(1)<1))&(Q[T][:,:,1].mean(1)>.78)&(Q[T][:,:,2].mean(1)>.08))[0]
        for t in near:
            q=U[T[t]]*[W,-H]+[0,H];x0,y0=np.floor(q.min(0)-1).astype(int);x1,y1=np.ceil(q.max(0)+1).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W-1),min(y1,H-1)
            if x1<x0 or y1<y0:continue
            X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);d=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])
            if abs(d)<1e-9:continue
            b1=((X-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(Y-q[0,1]))/d;b2=((q[1,0]-q[0,0])*(Y-q[0,1])-(X-q[0,0])*(q[1,1]-q[0,1]))/d;b0=1-b1-b2;m=(b0>-.2)&(b1>-.2)&(b2>-.2);pt=b0[...,None]*Q[T[t,0]]+b1[...,None]*Q[T[t,1]]+b2[...,None]*Q[T[t,2]];e=s.eyecoord(pt.reshape(-1,3)).reshape(X.shape);k=sst(1.45,1.22,e)*m;line=sst(.925,.909,pt[...,1]+np.abs(pt[...,0])*.15)[...,None];fur=np.array([236,122,40])*(1-line)+np.array([250,226,196])*line;rim=sst(.80,.70,e)[...,None];mz=np.hypot(pt[...,0]/.105,(pt[...,1]-.885)/.078);k=np.maximum(k,sst(1.05,.9,mz)*m*(pt[...,2]>.1));fur=np.array([236,122,40])*(1-line)+np.array([250,226,196])*line;fur=fur*(1-rim)+np.array([44,24,16])*rim;R=c[y0:y1+1,x0:x1+1,:3];R[:]=(R*(1-k[...,None])+fur*k[...,None]).astype(np.uint8);G=o[y0:y1+1,x0:x1+1];G[...,1]=np.where(k>.2,200,G[...,1]);G[...,2]=np.where(k>.2,0,G[...,2])
    def dome(s,sd,lid,k,edge):
        """edge None: the ball. else a lid that has come down so far (0..1)"""
        e=s.EY;c=e['c']*[sd,1,1];z=e['n']*[sd,1,1];x=nrm(np.cross([0,1,0],z));y=np.cross(z,x);K,L=s.K,s.L
        if edge is None:r=np.linspace(0,1,K)[:,None]*np.pi*.5;a=np.linspace(0,2*np.pi,L)[None];q=np.stack([np.sin(r)*np.cos(a),np.sin(r)*np.sin(a),np.cos(r)*np.ones_like(a)],-1);U=q[...,:2]
        else:
            a=np.linspace(0,np.pi,L)[None];t1=np.pi*.5+.02;t0=mixf(np.pi*.5,-np.pi*.42,edge);t=np.linspace(0,1,K)[:,None];el=t1+(t0-t1)*t;q=np.stack([np.cos(a)*np.ones_like(t),np.sin(a)*np.sin(el),np.sin(a)*np.cos(el)],-1);U=np.stack([np.cos(a)*np.ones_like(t),t*np.ones_like(a)],-1)
        P=c+(x*q[...,:1]*e['a']+y*q[...,1:2]*e['b']+z*q[...,2:]*e['d'])*k;N=nrm(x*q[...,:1]/e['a']+y*q[...,1:2]/e['b']+z*q[...,2:]/e['d']);j,i=np.meshgrid(np.arange(K-1),np.arange(L-1),indexing='ij');a_=(j*L+i).ravel();T=np.concatenate([np.stack([a_,a_+1,a_+L],1),np.stack([a_+1,a_+L+1,a_+L],1)]);return P.reshape(-1,3).astype(f4),N.reshape(-1,3).astype(f4),U.reshape(-1,2).astype(f4),T
    def collar(s,sd):
        """the rim of an eye: a dark edge at the ball, then fur colour, running back into his head so that no gap shows from any side"""
        e=s.EY;c=e['c']*[sd,1,1];z=e['n']*[sd,1,1];x=nrm(np.cross([0,1,0],z));y=np.cross(z,x);r=np.array([.95,.985,1.015,1.04,1.06,1.10,1.17,1.28]);h=np.array([-.004,.0020,.0038,.0030,.0,-.010,-.026,-.052]);dark=np.array([1,1,1,.7,.15,0,0,0]);L=81;a=np.linspace(0,2*np.pi,L)[None];R=r[:,None];P=c+(x*(np.cos(a)*e['a']*R)[...,None]+y*(np.sin(a)*e['b']*R)[...,None]+z*(h[:,None]*np.ones_like(a))[...,None]);dr=np.gradient(P,axis=0);da=np.gradient(P,axis=1);da[:,0]=da[:,-1]=P[:,1]-P[:,-2];N=nrm(np.cross(dr,da));N*=np.sign((N@z).mean())
        line=sst(.925,.909,P[...,1]+np.abs(P[...,0])*.15)[...,None];C=(lin(np.array([.925,.475,.155]))*(1-line)+lin(np.array([.965,.875,.765]))*line)*[.84,.78,.74];k=dark[:,None,None];C=C*(1-k)+np.array([.030,.014,.009])*k;j,i=np.meshgrid(np.arange(len(r)-1),np.arange(L-1),indexing='ij');q=(j*L+i).ravel();T=np.concatenate([np.stack([q,q+1,q+L],1),np.stack([q+1,q+L+1,q+L],1)]);return P.reshape(-1,3).astype(f4),N.reshape(-1,3).astype(f4),C.reshape(-1,3).astype(f4),T
    def eyecoord(s,X):
        o=np.full(len(X),9.)
        for sd in(-1,1):
            e=s.EY;c=e['c']*[sd,1,1];z=e['n']*[sd,1,1];x=nrm(np.cross([0,1,0],z));y=np.cross(z,x);q=X-c;r=np.hypot((q@x)/e['a'],(q@y)/e['b']);o=np.where((q@z)>-.05,np.minimum(o,r),o)
        return o
    def grow(s,P,N,U,T,col,om,n):
        """where hair stands, how long it is and which way it is combed, all in the pose the model was made in"""
        V=s.V;rg=np.random.default_rng(20);d=V.d;N=s.N0;fp,ft,fl=d['fur.pos'],d['fur.tri'],d['fur.len']
        def sprinkle(P,T,m,w=None):
            ar=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1);ar=ar if w is None else ar*w;k=rg.choice(len(T),m,p=ar/ar.sum());r=rg.random((m,2));r=np.where(r.sum(1,keepdims=True)>1,1-r,r);return k,np.c_[1-r.sum(1),r]
        k,b=sprinkle(fp,ft,240000);fx=np.einsum('nk,nkj->nj',b,fp[ft[k]]);fL=(b*fl[ft[k]]).sum(1);tree=cKDTree(fx)
        W=s.W[T].mean(1);bone=W.argmax(1);cen=P[T].mean(1);face=(bone==4)&(cen[:,2]>.0);w=np.where(face,2.1,np.where(np.isin(bone,[4,5,6]),1.35,1.));k,b=sprinkle(P,T,int(n*2.6),w);X=np.einsum('nk,nkj->nj',b,P[T[k]]);nn=nrm(np.einsum('nk,nkj->nj',b,N[T[k]]));uv=np.einsum('nk,nkj->nj',b,U[T[k]]);dist,i=tree.query(X,distance_upper_bound=.011,workers=2);ok=np.isfinite(dist);L0=np.where(ok,fL[np.minimum(i,len(fL)-1)],0);cc=bil(col,uv[:,0],1-uv[:,1]);ro=bil(om,uv[:,0],1-uv[:,1])[:,1]
        teal=(cc[:,1]>cc[:,0]*1.4);ey=s.eyecoord(X);nose=np.array([0,.921,.247]);dn=np.linalg.norm((X-nose)*[1,1.15,.6],axis=1);hd_=(W[k].argmax(1) if False else bone[k]==4);L0=np.where(hd_&(L0<.45),.62,L0);keep=(ok|hd_)&(L0>.10)&~teal&(ey>1.02)&(np.hypot(X[:,0]/.031,(X[:,1]-.922)/.021)>1.);idx=np.where(keep)[0][:n];k,b,X,nn,cc,L0,ey,dn=[a[idx] for a in(k,b,X,nn,cc,L0,ey,dn)];bn=bone[k];m=len(k);print('hairs',m,flush=True)
        lumc=lum(cc);cream=(cc[:,1]>.45);head=(bn==4);ear=(bn==5)|(bn==6);tail=(bn>=17)&(bn<=21);x,y,z=X.T;ax=np.abs(x)
        # combing
        hc=np.array([0,.985,-.02]);rad=nrm(X-hc);fl_=nrm(tang(X-nose,nn));C=np.zeros_like(X);down=np.array([0,-1.,0]);C[:]=down+.25*nn*0
        C[head]=(tang(rad,nn)*2.6+fl_*.75)[head];up=np.array([0,1.,-.06]);es=np.sign(x)[:,None];C[ear]=(up+es*np.array([.30,0,0])+tang(X-np.stack([np.sign(x)*.225,y,z*0-.05],1),nn)*2.)[ear]
        ch=np.array([(.05,.24,-.13),(.10,.27,-.20),(.18,.33,-.29),(.26,.44,-.37),(.31,.57,-.41),(.335,.70,-.41),(.345,.83,-.40)]);ct=np.linspace(0,1,240);cs=np.stack([np.interp(ct*6,np.arange(7),ch[:,q]) for q in range(3)],1);cs=ndi.gaussian_filter1d(cs,14,axis=0,mode='nearest');cd=nrm(np.gradient(cs,axis=0));_,q=cKDTree(cs).query(X);tq=ct[q];axis=cs[q];C[tail]=(cd[q]+tang(X-axis,nn)*(4.5*sst(.72,1.,tq))[:,None])[tail]
        oe=np.zeros_like(X)
        for sd in(-1,1):e_=s.EY;c_=e_['c']*[sd,1,1];oe=np.where((x*sd>0)[:,None],X-c_,oe)
        kE=(sst(1.75,1.12,ey)*head)[:,None];C=C*(1-kE)+nrm(tang(oe,nn))*np.linalg.norm(C,axis=1,keepdims=True)*kE*1.3
        body=~(head|ear|tail);C[body]=(down+np.stack([x*.7,0*x,z*.35],1))[body];C=nrm(tang(C,nn)+1e-6*nn)
        # length
        Lh=np.full(m,.024);Lh=np.where(body,.024+.010*(cream&(y>.4)),Lh);fr=(z>.05)&head;near=sst(.055,.17,dn);Lh=np.where(head,.024,Lh);Lh=np.where(fr,.0085+.0135*near,Lh);cheek=sst(.22,.30,ax)*sst(1.02,.93,y)*head;Lh=Lh+.024*cheek;Lh=np.where(tail,.044+.014*sst(.25,.75,tq)+.012*sst(.8,1.,tq),Lh);inn=ear&cream;Lh=np.where(ear,.0125,Lh);Lh=np.where(inn,.022+.020*sst(1.33,1.16,y),Lh)
        mouth=np.exp(-((ax/.095)**4+((y-.862)/.035)**4))*(z>.12);Lh=Lh*(1-.50*mouth*fr);Lh=Lh*np.clip((ey-1.08)/.65,.22,1);top=head&(y>1.17);Lh=Lh+.006*top;boot=(y<.235)&body;Lh=np.where(boot,.016,Lh);dark=(lumc<.09);Lh=np.where(dark&body,.013,Lh)
        Lh=Lh*(.72+.28*L0)*(.72+.5*rg.random(m))
        # hairs near each other lean together at their tips
        side=np.cross(nn,C);ln=np.where(fr,.34,np.where(tail,.46,.44));ln=np.where(cheek>.3,.42,ln);j=rg.normal(size=(m,3))*.13;d1=nrm(nn*(ln+.36)[:,None]+C*.72+j);d2=nrm(nn*(ln+.10)[:,None]+C*.92+j*1.2);d3=nrm(nn*(ln-.16)[:,None]+C*1.0+j*1.5-np.array([0,.10,0]))
        p1=d1*(Lh*.34)[:,None];p2=p1+d2*(Lh*.34)[:,None];p3=p2+d3*(Lh*.36)[:,None];nc=m//55;ci=rg.choice(m,nc,replace=False);t2=cKDTree(X[ci]);dc,q=t2.query(X+rg.normal(size=(m,3))*.0025);q=ci[q];samel=(nn*nn[q]).sum(1)>.6;pull=(.42*samel*np.clip(1-dc/.03,0,1)*np.where(fr&(cheek<.3),.45,1))[:,None];tip=X[q]+p3[q];p3=p3+(tip-(X+p3))*pull;tip=X[q]+p2[q];p2=p2+(tip-(X+p2))*pull*.45
        wd=np.where(fr,.00085,.00105)+.010*Lh;wd=np.where(tail,.0011+.0085*Lh,wd);bl=np.exp(-(((ax-.195)/.040)**2+((y-.872)/.024)**2))*(z>.05)*head;cc=cc*(1-.42*bl[:,None])+np.array([.80,.23,.16])*.42*bl[:,None];line=sst(.925,.909,y+ax*.15)[:,None];nm=np.hypot(x/.12,(y-.89)/.09)<1;clean=((ey<1.45)|(nm&(z>.1)&(lum(cc)<.16))|((np.hypot(x/.062,(y-.913)/.050)<1)&(z>.1)))&head;cc=np.where(clean[:,None],lin(np.array([.925,.475,.155]))*(1-line)+lin(np.array([.965,.875,.765]))*line,cc);_,nb=cKDTree(X).query(X,k=9,workers=2);cc=np.median(cc[nb],1);wrong=(lum(cc)<.13)&~ear&~np.isin(bn,[7,8,9,10])&(y>.24)&~((ax<.30)&(np.abs(y-1.05)<.03)&(z>.05));cc=np.where(wrong[:,None],np.where((tail&(tq>.60))[:,None],lin(np.array([.965,.875,.765])),lin(np.array([.925,.475,.155]))),cc);dk=lum(cc)<.10;cc=np.where(dk[:,None],cc*np.array([.80,1.08,1.05]),cc);cv=cc*np.array([.86,.80,.76])*(.86+.30*rg.random((m,1)))*(1+np.array([.05,-.03,-.06])*rg.normal(size=(m,1)));bx=(ax-.140)/.036;by=y-(1.052-.010*bx**2);brow=np.exp(-(bx**6))*np.exp(-(by/.0062)**4)*(z>.05)*head;cv=cv*(1-brow[:,None])+np.array([.075,.030,.014])*brow[:,None]
        e1=P[T[k,1]]-P[T[k,0]];e2=P[T[k,2]]-P[T[k,0]];tn=nn
        def loc(v,k,e1,e2,nn):tx=nrm(tang(e1,nn));ty=np.cross(nn,tx);return np.stack([(v*tx).sum(1),(v*ty).sum(1),(v*nn).sum(1)],1)
        g=lambda v:loc(v,k,e1,e2,nn)
        q=(b,g(p1),g(p2),g(p3));out=dict(tri=k.astype(np.uint32),b=b[:,1:].astype(f4),p1=q[1].astype(f4),p2=q[2].astype(f4),p3=q[3].astype(f4),w=np.stack([wd,wd*.95,wd*.62,wd*.10],1).astype(f4),ph=rg.random(m).astype(f4),L=Lh.astype(f4),col=np.clip(cv,0,1).astype(f4))
        # the scarf: rows of stitches lying on the cloth, each two slanted strands, and fine wool standing off it
        k,b=sprinkle(P,T,900000);X=np.einsum('nk,nkj->nj',b,P[T[k]]);nn=nrm(np.einsum('nk,nkj->nj',b,N[T[k]]));uv=np.einsum('nk,nkj->nj',b,U[T[k]]);cc=bil(col,uv[:,0],1-uv[:,1]);teal=(cc[:,1]>cc[:,0]*1.4)&(cc[:,2]>cc[:,0]*1.3);Bn=s.W[T[k]].mean(1);k,b,X,nn,cc=[a[teal] for a in(k,b,X,nn,cc)];hang=(X[:,1]<.625)&(X[:,2]>.12)&(X[:,0]>.03);ring=~hang&(X[:,1]>.60);R=np.hypot(X[:,0],X[:,2]);rc,yc=np.median(R[ring])-.012,.705;th=np.arctan2(X[:,0],X[:,2]);ph=np.arctan2(X[:,1]-yc,R-rc);YS=[]
        def stitch(sel,u,v,Tu,Tv,wu,hv,nu,nvv,thick,off=0.):
            t=cKDTree(np.stack([u,v],1)[sel]);ids=np.where(sel)[0];gu,gv=np.meshgrid(nu,nvv);q=np.stack([gu.ravel(),gv.ravel()],1);dd,i=t.query(q);good=dd<max(wu,hv)*.55;i=ids[i[good]];q=q[good];x=X[i];n=nn[i];tu=nrm(tang(Tu[i],n));tv=nrm(tang(Tv[i],n));du=(q[:,0]-u[i])[:,None];dv=(q[:,1]-v[i])[:,None]
            for sg in(-1,1):
                def pt(a,c,h):return tu*(du+sg*a*wu)+tv*(dv+c*hv)+n*h
                YS.append((k[i],b[i],pt(.50,-.62,-.002),pt(.52,-.10,thick*1.05),pt(.22,.30,thick*1.25),pt(.02,.72,-.001),x,n,cc[i],thick))
        Tth=np.stack([np.cos(th),0*th,-np.sin(th)],1);Tph=np.stack([-np.sin(ph)*np.sin(th),np.cos(ph),-np.sin(ph)*np.cos(th)],1);rt=.075;wu,hv_=.0215,.0165;stitch(ring,th*(rc+.05),ph*rt,Tth,Tph,wu,hv_,np.arange(-np.pi*(rc+.05),np.pi*(rc+.05),wu),np.arange(-np.pi*rt,np.pi*rt,hv_),.0062)
        fz=hang&(np.abs(nn[:,2])>.45);u=X[:,0]+0*th;v=-X[:,1];stitch(fz&(nn[:,2]>0),u,v,np.tile([1.,0,0],(len(X),1)),np.tile([0,-1.,0],(len(X),1)),.0195,.0165,np.arange(0,.25,.0195),np.arange(-.64,-.43,.0165),.0058)
        Y=[np.concatenate(q) for q in zip(*[(a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7],a[8],np.full(len(a[0]),a[9])) for a in YS])];yk=Y[0];e1=P[T[yk,1]]-P[T[yk,0]];e2=P[T[yk,2]]-P[T[yk,0]];ln=lambda v:loc(v,yk,e1,e2,Y[7]).astype(f4);print('yarn',len(yk),flush=True)
        out.update(ytri=yk.astype(np.uint32),yb=Y[1][:,1:].astype(f4),y0=ln(Y[2]),y1=ln(Y[3]),y2=ln(Y[4]),y3=ln(Y[5]),yw=Y[9].astype(f4),ycol=np.clip(Y[8]*np.array([.9,.95,.95])*(.88+.24*rg.random((len(yk),1))),0,1).astype(f4))
        # wool fuzz joins the hairs
        i=rg.choice(np.where(ring|hang)[0],16000,replace=False);kk=k[i];n_=nn[i];e1=P[T[kk,1]]-P[T[kk,0]];e2=P[T[kk,2]]-P[T[kk,0]];r=nrm(n_*.9+rg.normal(size=(len(i),3))*.75);r2=nrm(r+rg.normal(size=(len(i),3))*.8);LL=(.010+.014*rg.random(len(i))**2)[:,None];o_=n_*.004;l2=lambda v:loc(v,kk,e1,e2,n_).astype(f4);wz=np.full(len(i),.00042)
        for a,z_ in(('tri',kk.astype(np.uint32)),('b',b[i][:,1:].astype(f4)),('p1',l2(o_+r*LL*.4)),('p2',l2(o_+r*LL*.6+r2*LL*.25)),('p3',l2(o_+r*LL*.7+r2*LL*.6)),('w',np.stack([wz,wz,wz*.8,wz*.3],1).astype(f4)),('ph',rg.random(len(i)).astype(f4)),('L',LL[:,0].astype(f4)),('col',np.clip(cc[i]*1.25+.01,0,1).astype(f4))):out[a]=np.concatenate([out[a],z_])
        return out
    def place(s,pos,yaw,M=None,blink=0.,t=0.,breeze=1.,scale=1.,hairk=1.):
        """put him somewhere: bend the skin, let every hair follow the skin under it"""
        V=s.V;M=s.M if M is None else M;p_,n_=s.skin(M);c,q=math.cos(yaw),math.sin(yaw);R=np.array([[c,0,q],[0,1,0],[-q,0,c]]);pos=np.asarray(pos,float);p_=p_@R.T*scale+pos;n_=n_@R.T;s.P,s.Nn=f32(p_),f32(n_);D.hill_setmesh(V.w,s.body,p(s.P),p(s.Nn));H=s.H;D.hill_fur(V.w,s.hair,s.nh,p(s.P),p(s.Nn),p(u32(s.T)),p(H['tri']),p(H['b']),None,p(H['p1']),p(H['p2']),p(H['p3']),p(H['w']),p(H['ph']),p(H['L']),p(H['col']),F(t),F(breeze),F(hairk));yw=f32(np.repeat(H['yw'][:,None],4,1)*[.80,1.,1.,.80]);z=np.zeros(s.ny,f4);D.hill_fur(V.w,s.yarn,s.ny,p(s.P),p(s.Nn),p(u32(s.T)),p(H['ytri']),p(H['yb']),p(H['y0']),p(H['y1']),p(H['y2']),p(H['y3']),p(yw),p(z),p(z),p(H['ycol']),F(t),F(0),F(1.))
        m=M[4];hd=lambda X,N:((X@m[:,:3].T+m[:,3])@R.T*scale+pos,N@m[:,:3].T@R.T);s.head=lambda x:hd(np.atleast_2d(np.asarray(x,float)),np.zeros((1,3)))[0][0]
        for i_,q_ in((s.nose,s.nose0),(s.mouth,s.mouth0)):D.hill_setmesh(V.w,i_,*[p(f32(a)) for a in hd(*q_)])
        for i,sd in enumerate((-1,1)):
            E,N,_,_=s.dome(sd,0,1.,None);D.hill_setmesh(V.w,s.eye[i],*[p(f32(a)) for a in hd(E,N)]);E,N,_,_=s.dome(sd,0,1.075,.20+.80*blink);D.hill_setmesh(V.w,s.lid[i],*[p(f32(a)) for a in hd(E,N)]);E,N,_,_=s.collar(sd);D.hill_setmesh(V.w,s.rim[i],*[p(f32(a)) for a in hd(E,N)])
        if hasattr(s,'bl'):D.hill_reblas(V.w,s.bl)
        s.pos,s.yaw=pos,yaw
    def show(s):s.V.crowd(s.g,[place(),place((0,-3000,0))],[s.bl]*2)
class Bug:
    """the Thornbug: the shared sculpted model with its paintings, under a clear lacquer"""
    def __init__(s,V):s.V=V;t=[V.tex(rgb(SW+f'bug4_{k}.jpg')) for k in('color','normal','orm')];s.m=V.mesh(V.mat(BUG,map=t[0],nrm=t[1],orm=t[2],coat=.9,bump=1.,uvd=1.2),A['bug_pos'],A['bug_tri'],A['bug_nrm'],None,A['bug_uv']);s.bl=V.blas([s.m],2);s.g=V.group();V.crowd(s.g,[place((0,-3000,0))]*2,[s.bl]*2)
    def place(s,pos,yaw,phase):P,N=skin('bug',pose('bug',phase%1));D.hill_setmesh(s.V.w,s.m,p(f32(P)),p(f32(N)));D.hill_reblas(s.V.w,s.bl);s.V.crowd(s.g,[place(pos,yaw,META['bug_scale']),place((0,-3000,0))],[s.bl]*2)
    def hide(s):s.V.crowd(s.g,[place((0,-3000,0))]*2,[s.bl]*2)
