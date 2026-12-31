"""Pip and the Thornbug for Python.   from actors import A, pose, skin
A['pip_pos'] ...  every list of data/actors.json as a numpy array
pose('run', phase 0..1) or pose('stand', seconds) or pose('jump')  -> 24 matrices;  pose('bug', phase)
skin('pip', matrices) -> corners and normals bent by the skeleton (Pip stands at 0,0,0 and looks at +z; 1.38 high)"""
import json, os, numpy as np
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data'); META=json.load(open(D+'/actors.json')); _b=np.fromfile(D+'/actors.bin',np.uint8)
T={'float32':np.float32,'uint8':np.uint8,'uint32':np.uint32}; A={}
for k,v in META.items():
    if isinstance(v,dict) and 'shape' in v: n=v['length']*T[v['type']]().nbytes; A[k]=_b[v['offset']:v['offset']+n].view(T[v['type']]).reshape(v['shape'])
def pose(what,u=0.):
    a=A[{'run':'pip_run','stand':'pip_stand','jump':'pip_jump','bug':'bug_walk'}[what]]; n=len(a)
    x=(u*30 if what=='stand' else u*n)%n; i=int(x); f=x-i; return a[i]*(1-f)+a[(i+1)%n]*f
def mix(a,b,k): return a*(1-k)+b*k
def skin(who,M):
    P=A[who+'_pos']; N=A[who+'_nrm']; W=A[who+'_weight']; m=np.einsum('nk,nkij->nij',W,M[A[who+'_bone']])
    p=np.einsum('nij,nj->ni',m[:,:,:3],P)+m[:,:,3]; q=np.einsum('nij,nj->ni',m[:,:,:3],N); return p,q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9)
if __name__=='__main__':
    for w,a in (('run',.25),('stand',1.),('jump',0)): p,_=skin('pip',pose(w,a)); print(w,p.min(0).round(2),p.max(0).round(2))
    p,_=skin('bug',pose('bug',.2)); print('bug',p.min(0).round(2),p.max(0).round(2))
