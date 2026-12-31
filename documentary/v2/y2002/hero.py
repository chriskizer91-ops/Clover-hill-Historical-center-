"""How the cartoon Pip moves: the shared movements (stand, run, jump), taken apart into the turn of every joint, pushed a little further, put together again; and a scarf end that is a small chain of points."""
import numpy as np
from scipy.spatial.transform import Rotation as Ro
from actors import A,META,pose
BN={b['name']:i for i,b in enumerate(META['pip_bones'])};PAR=[b['parent'] for b in META['pip_bones']]
def h4(M):o=np.zeros(M.shape[:-2]+(4,4));o[...,:3,:]=M;o[...,3,3]=1;return o
def _joints():
    S=h4(np.concatenate([A['pip_stand'][::10],A['pip_run'],A['pip_jump']]).astype(float));J=np.zeros((24,3))
    for i in range(24):
        L=S[:,i] if PAR[i]<0 else np.linalg.inv(S[:,PAR[i]])@S[:,i];J[i]=np.linalg.lstsq((L[:,:3,:3]-np.eye(3)).reshape(-1,3),-L[:,:3,3].reshape(-1),rcond=1e-4)[0]
    J[1]=(0,.28,0);J[11,0]=J[12,0]=J[13,0]=.12;J[14,0]=J[15,0]=J[16,0]=-.12;return J
J=_joints()
def apart(M):
    """24 world matrices -> turn (as a vector) of every joint against its parent, and what is left over as a shift"""
    G=h4(M.astype(float));r=np.zeros((24,3));t=np.zeros((24,3))
    for i in range(24):L=G[i] if PAR[i]<0 else np.linalg.inv(G[PAR[i]])@G[i];r[i]=Ro.from_matrix(L[:3,:3]).as_rotvec();t[i]=L[:3,3]+L[:3,:3]@J[i]-J[i]
    return r,t
def together(r,t):
    G=np.zeros((24,4,4));R=Ro.from_rotvec(r).as_matrix()
    for i in range(24):L=np.eye(4);L[:3,:3]=R[i];L[:3,3]=J[i]-R[i]@J[i]+t[i];G[i]=L if PAR[i]<0 else G[PAR[i]]@L
    return G[:,:3]
def ypr(yaw=0,pitch=0,roll=0):return Ro.from_euler('YXZ',[yaw,pitch,roll]).as_rotvec()
def add(r,name,yaw=0,pitch=0,roll=0):i=BN[name];r[i]=(Ro.from_rotvec(r[i])*Ro.from_euler('YXZ',[yaw,pitch,roll])).as_rotvec()
def stand(sec,look=0.,nod=0.,tilt=0.,wag=1.,perk=0.):
    """breathing, a slow swing of the tail, the head turned to look (radians to his left)"""
    r,t=apart(pose('stand',.4));w=sec*2*np.pi/2.6
    b=np.sin(w);t[1]+=(.012*np.sin(w*.5),.006*b,0);add(r,'hips',0,0,.030*np.sin(w*.5));add(r,'spine',look*.12,-.02*b,-.022*np.sin(w*.5));add(r,'chest',look*.18,-.025*b,-.015*np.sin(w*.5));add(r,'head',look*.70,nod+.02*np.sin(w-.6),tilt+.02*np.sin(w*.5+.8))
    for s,k in(('L',1),('R',-1)):add(r,'arm'+s,0,.05*np.sin(w-.4),k*(.10+.035*b));add(r,'hand'+s,0,-.08+.03*np.sin(w-.9),k*.06);add(r,'ear'+s,0,-.05*perk,-k*(.10*perk)+k*.03*np.sin(w-1.))
    for i in range(5):add(r,'tail%d'%i,wag*.20*np.sin(w*.5*2-.75*i),0,wag*.05*np.sin(w-.7*i))
    return r,t
def run(ph,sec=0.,gleeful=0.):
    """one stride = 1. More bounce, more tail than the shared run"""
    r,t=apart(pose('run',ph%1));c=2*np.pi*ph
    mean=getattr(run,'mean',None)
    if mean is None:q=[apart(pose('run',k/12)) for k in range(12)];run.mean=mean=(np.mean([a for a,_ in q],0),np.mean([b for _,b in q],0))
    r=r.copy();t=t.copy();t[1]=mean[1][1]+(t[1]-mean[1][1])*1.35+np.array([.018*np.sin(c),.052*abs(np.sin(c+.5))**.8,0])
    for n,k in dict(armL=1.45,armR=1.45,legL=1.28,legR=1.28,shinL=1.22,shinR=1.22,spine=1.4,chest=1.4).items():i=BN[n];r[i]=mean[0][i]+(r[i]-mean[0][i])*k
    add(r,'hips',.10*np.sin(c),0,.05*np.sin(c));add(r,'spine',-.10*np.sin(c),.13,-.03*np.sin(c));add(r,'chest',-.10*np.sin(c),.05,0);add(r,'head',.08*np.sin(c),-.24-.07*np.sin(2*c+.6),.05*np.sin(c))
    for s_,k in(('L',1),('R',-1)):add(r,'arm'+s_,0,0,k*.42);add(r,'hand'+s_,0,-1.15,k*-.15)      # elbows bent, arms a little out: from in front one sees that he runs
    for i in range(5):add(r,'tail%d'%i,.13*np.sin(c-.6*i),(.10 if i else .02)*np.sin(2*c-.7*i)*.8,0)
    for s_,k in(('L',1),('R',-1)):add(r,'ear'+s_,0,-.14-.16*np.sin(2*c-.8),k*.08)
    return r,t
def place(r,t,at,yaw,stretch=0.):
    """into the world: turned, set down, with a hair of squash and stretch that keeps his bulk"""
    M=h4(together(r,t));s=1+stretch;q=1/np.sqrt(s);c,n=np.cos(yaw),np.sin(yaw);W=np.array([[c*q,0,n*q,at[0]],[0,s,0,at[1]],[-n*q,0,c*q,at[2]],[0,0,0,1.]]);return (W@M)[:,:3]
class Scarf:
    """six points on a string: gravity, wind, a push away from his body. Worked out for the whole shot beforehand, so that any picture can be drawn alone"""
    def __init__(s,Ms,dt=1/30,wind=lambda k,p:np.zeros(3),anchor=(.128,.668,.200),length=.215,start=(0,-1,0),side=0.,drag=3.2,grav=7.,flutter=None,face=None,before=(0,0,0)):
        n=6;a=np.array(anchor);seg=length/(n-1);M=Ms[0][3];X=np.array([M[:,:3]@a+M[:,3]+np.array(start)*seg*i for i in range(n)]);old=X.copy();s.C=[];s.F=[];sub=6
        warm=30
        for k in range(-warm,len(Ms)):
            M=Ms[max(k,0)][3];B=M;R=B[:,:3];Rn=R/np.linalg.norm(R,axis=0);root=R@a+B[:,3]
            if k>0:prev=Ms[k-1][3];pr=prev[:,:3]@a+prev[:,3]
            else:pr=root
            for q in range(sub):
                h=dt/sub;rt=pr+(root-pr)*(q+1)/sub;V=(X-old)/h;W=wind(k+q/sub,X)+(np.array(before,float) if k<=0 else 0.);ac=np.array([0,-grav,0])+(W-V)*drag;new=X+V*h*.995+ac*h*h;old=X;X=new;X[0]=rt;X[1]=rt+(X[1]-rt)
                for _ in range(8):
                    X[0]=rt
                    for i in range(n-1):d=X[i+1]-X[i];l=np.linalg.norm(d)+1e-9;c=d*(1-seg/l);X[i+1]-=c*(1. if i==0 else .5);X[i]+=c*(0 if i==0 else .5)
                    # stay outside his chest (an egg) and outside his shoulder
                    L=(X-B[:,3])@np.linalg.inv(R).T;e=(L-np.array([0,.50,.0]))/np.array([.285,.36,.262]);g=np.linalg.norm(e,axis=1);m=(g<1)&(np.arange(n)>0);
                    if m.any():L[m]=(e[m]/g[m][:,None])*np.array([.285,.36,.262])+np.array([0,.50,0]);X[m]=L[m]@R.T+B[:,3]
            if k<0:continue
            d=np.gradient(X,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);x=np.broadcast_to(Rn[:,0]*(1-side)+(Rn[:,1]*side),(n,3)) if face is None else np.cross(-d,np.broadcast_to(np.array(face,float),(n,3)))
            if flutter is not None:   # a wave that runs down the cloth
                q=np.arange(n)/(n-1);w=flutter[0]*q**.8*np.sin(2*np.pi*(flutter[1]*k*dt-flutter[2]*q));z0=np.cross(x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-6),-d);Y=X+z0*w[:,None]+np.array([0,1,0])*(w*.35)[:,None];d=np.gradient(Y,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)
            else:Y=X
            x=x-d*np.einsum('ij,ij->i',x,d)[:,None];x/=np.linalg.norm(x,axis=1,keepdims=True);z=np.cross(x,-d);s.C.append(Y.copy());s.F.append(np.stack([x,-d,z],-1))
def body(M):
    """what the camera and the shadow need: the head's place in the world"""
    H=M[4];return H[:,:3]@np.array([0,.95,.0])+H[:,3]
