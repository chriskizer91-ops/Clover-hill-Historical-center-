"""small pictures of many places and hours on one sheet: python3 scout.py out.jpg "dict(hour=..,eye=..,to=..,...)" ..."""
from shots import *
from fox import bend
def sheet(f,L,W=640,cols=3,pip=None):
    F_=scout_film();I=[]
    for q in L:
        q=dict(q);F_.hour(q.pop('hour','golden'),**q.pop('set',{}));pp=q.pop('pip',None)
        if pp:x,z,yaw=pp[:3];F_.P.place((x,F_.ground(x,z),z),yaw,bend(pose('stand',1.),**(pp[3] if len(pp)>3 else {})),0.,1.)
        F_.shot__=lambda u,t,s,q=q,pp=pp:dict(dict(fov=46,pip=bool(pp)),**q);x,k=F_.frame('_',.5,8,W,W*9//16,spp=2,sspp=2,more=1);im=film(x,k.get('ex',.62));I.append(im)
    while len(I)%cols:I.append(I[0]*0)
    save(f,np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]),92)
_F=None
def scout_film():
    global _F
    if _F is None:Film.shot__=None;_F=Film(verbose=False)
    return _F
if __name__=='__main__':L=[eval(a) for a in sys.argv[2:]];sheet(sys.argv[1],L)
