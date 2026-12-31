"""The PlayStation Thornbug: 13 stiff pieces, one 64 x 64 picture. Built by hand over the shared beetle."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from pip import Model, finish, ART, INK
BB={n:i for i,n in enumerate('root body head pinL pinR legFL shinFL legFR shinFR legBL shinBL legBR shinBR'.split())}
GREEN=(46,116,58); LEG=(150,96,64); LEGD=(96,58,42); BEL=(118,84,50)
CZ=-.058; RX,RZ=.336,.342
def shelluv(p):                                                                # seen from above, the steep sides pulled outwards
    x,z=p[0]/RX,(p[2]-CZ)/RZ; r=math.hypot(x,z); h=max(0.,min(1.,(p[1]-.175)/.41)); k=(1-h)**.62 if r>1e-6 else 0; r=max(r,1e-6); return (31.5+x/r*k*31,23.5-z/r*k*23)
def paint():
    S=8; im=Image.new('RGBA',(64*S,64*S),(0,0,0,0)); d=ImageDraw.Draw(im); d.rectangle([0,0,64*S,48*S],fill=GREEN+(255,)); a=np.asarray(im).astype(float).copy(); y,x=np.mgrid[0:48*S,0:64*S]; u=(x/S-31.5)/31; v=(23.5-y/S)/23; r=np.hypot(u,v)
    base=np.array(GREEN)[None,None]*(1.18-.50*np.clip(r,0,1)[...,None]); g=np.exp(-(((u+.30)/.26)**2+((v-.05)/.30)**2))[...,None]; base=base*(1-g*.75)+np.array([168,214,96])*g*.75; g=np.exp(-(((u-.35)/.2)**2+((v+.2)/.25)**2))[...,None]; base=base*(1-g*.3)+np.array([110,180,84])*g*.3
    rim=np.clip((r-.80)/.04,0,1)[...,None]; base=base*(1-rim)+np.array([96,152,58])*rim; n=np.random.RandomState(2).normal(0,1,(48,64)); base+=np.asarray(Image.fromarray(n).resize((64*S,48*S),Image.BICUBIC))[...,None]*5; a[:48*S,:,:3]=np.clip(base,0,255); im=Image.fromarray(a.astype(np.uint8),'RGBA'); d=ImageDraw.Draw(im); P=lambda u,v:((31.5+u*31)*S,(23.5-v*23)*S)
    dk=(16,54,30,255); lt=(116,176,84,255)
    for w,c,o in((13,dk,0),(5,lt,.045)):
        d.line([P(o,-1),P(o,.62)],fill=c,width=w); d.line([P(-.80,.50+o),P(-.45,.62+o),P(0,.66+o),P(.45,.62+o),P(.80,.50+o)],fill=c,width=w,joint='curve'); d.line([P(-.86,-.28+o),P(-.4,-.36+o),P(0,-.38+o),P(.4,-.36+o),P(.86,-.28+o)],fill=c,width=w,joint='curve')
    d.ellipse([*P(-.80,.80),*P(.80,-.80)],outline=dk,width=11)
    # face, from his painting: brow, yellow eyes
    d.rectangle([0,48*S,32*S,64*S],fill=(70,92,58,255)); Q=lambda x,y:(x*S,(48+y)*S)
    d.polygon([Q(0,0),Q(32,0),Q(32,4),Q(16,8),Q(0,4)],fill=(44,80,46,255))
    for sg in(-1,1): c=16+sg*8; d.polygon([Q(c-sg*7,8.2),Q(c+sg*6,2.6),Q(c+sg*7,8),Q(c+sg*3,12.5),Q(c-sg*4,12)],fill=INK+(255,)); d.polygon([Q(c-sg*5.4,8.6),Q(c+sg*5.2,4.2),Q(c+sg*5.6,8),Q(c+sg*2.4,11.3),Q(c-sg*3.4,11)],fill=(250,212,52,255)); d.ellipse([*Q(c-sg*1.2-2,6.4),*Q(c-sg*1.2+2,11)],fill=(24,16,16,255))
    d.rectangle([32*S,48*S,48*S,64*S],fill=LEG+(255,)); d.rectangle([32*S,59*S,48*S,64*S],fill=LEGD+(255,)); d.line([(32*S,51*S),(48*S,51*S)],fill=(182,124,84,255),width=10)
    d.rectangle([48*S,48*S,64*S,64*S],fill=BEL+(255,)); [d.line([(48*S,k*S),(64*S,k*S)],fill=(80,54,34,255),width=9) for k in(51,55,59,63)]
    o=np.asarray(im.resize((64,64),Image.LANCZOS)).copy(); o[...,3]=np.where(o[...,3]>127,255,0); return o
def build():
    M=Model(BB); V=lambda i:M.V[i]; m=10; c=(0,.2,CZ)
    R=[[M.v((math.sin(2*math.pi*(k+.5)/m)*RX*a,y,CZ+math.cos(2*math.pi*(k+.5)/m)*RZ*a),'body') for k in range(m)] for y,a in((.52,.56),(.40,.835),(.245,.965),(.175,1.02))]
    su=lambda q:[shelluv(V(i)) for i in q]; tp=M.v((0,.587,CZ),'body'); M.cap(R[0],tp,lambda k,q:su(q),GREEN,'shell',c); M.loft(R,lambda r,k,q:su(q),GREEN,'shell',c)
    lo=M.v((0,.085,CZ),'body'); M.cap(R[-1],lo,lambda k,q:[(49+(V(i)[0]/RX+1)*6.5,49+(1-V(i)[2])*6) for i in q],BEL,'belly',(0,.3,CZ))
    def spike(b,t,w,n=3):
        b,t=np.array(b,float),np.array(t,float); d=t-b; d/=np.linalg.norm(d); s=np.cross(d,(.1,1,.2)); s/=np.linalg.norm(s); u=np.cross(s,d); q=[M.v(b+(s*math.cos(a)+u*math.sin(a))*w,'body') for a in(2*math.pi*k/n+.5 for k in range(n))]; e=M.v(t,'body')
        for k in range(n): M.f([q[k],q[(k+1)%n],e],None,[(206,74,20),(206,74,20),(255,196,74)],'spike',tuple(b-d*.03))
    spike((0,.555,.005),(0,.715,.030),.066,4)
    for sg in(-1,1):
        for b,t in(((.115,.475,.150),(.150,.585,.205)),((.215,.465,-.050),(.290,.560,-.050)),((.120,.480,-.245),(.155,.580,-.305)),((.262,.285,.135),(.355,.310,.195)),((.315,.280,-.075),(.410,.300,-.075)),((.205,.285,-.310),(.268,.310,-.395))): spike((sg*b[0],b[1],b[2]),(sg*t[0],t[1],t[2]),.050)
    spike((0,.285,-.370),(0,.310,-.462),.050)
    # head
    n=8; hc=(0,.212,.262); H=[[M.v((math.sin(2*math.pi*(k+.5)/n)*.155*a,y,hc[2]+math.cos(2*math.pi*(k+.5)/n)*.128*a),'head') for k in range(n)] for y,a in((.300,.62),(.235,1.),(.160,.95),(.112,.55))]
    fu=lambda q:[(1+np.clip((V(i)[0]+.155)/.31,0,1)*29,49+np.clip((.300-V(i)[1])/.14,0,1)*14) for i in q]; M.loft(H,lambda r,k,q:fu(q) if k in(0,7,1,6) and r<2 else None,(64,88,54),'head',hc); M.lid(H[0],(52,92,52),'head',hc); M.lid(H[-1],BEL,'head',hc)
    def limb(path,rad,b,cols,k=4,tip=None,uv=None,rot=.78):
        path=[np.array(p,float) for p in path]; Rr=[]; ins=sum(path)/len(path)
        for i,p in enumerate(path):
            t=path[min(i+1,len(path)-1)]-path[max(i-1,0)]; t/=np.linalg.norm(t); a=np.cross(t,(0,0,1.) if abs(t[2])<.9 else (1.,0,0)); a/=np.linalg.norm(a); e=np.cross(t,a); Rr.append([M.v(p+(a*math.cos(rot+2*math.pi*j/k)+e*math.sin(rot+2*math.pi*j/k))*rad[i],b) for j in range(k)])
        M.loft(Rr,uv,lambda r,j:cols[r],'limb',lambda r:(path[r]+path[r+1])/2)
        if tip is not None: M.cap(Rr[-1],M.v(tip,b),None,cols[-1],'limb',ins)
        else: M.lid(Rr[-1],cols[-1],'limb',ins)
        return Rr
    for sg,s in((1,'L'),(-1,'R')):
        P=lambda x,y,z:(sg*x,y,z); limb([P(.060,.182,.355),P(.092,.135,.410)],[.032,.026],'pin'+s,[(196,96,58)],3); limb([P(.090,.140,.400),P(.038,.078,.470)],[.027,.012],'pin'+s,[(214,120,76)],3)
        for fz,z0,z1,z2 in(('F',.14,.215,.275),('B',-.17,-.235,-.285)):
            limb([P(.150,.150,z0),P(.252,.180,z1)],[.040,.046],f'leg{fz}{s}',[LEGD],4)
            luv=lambda r,j,q:[(33+13*((j+i%2)/4),49+13*(r+i//2)/2) for i in range(4)]; limb([P(.248,.198,z1),P(.272,.075,z2-.012*(1 if fz=='F' else -1)),P(.282,.0,z2)],[.048,.044,.056],f'shin{fz}{s}',[LEG,LEGD],4,uv=luv)
    return M
def arrays(): M=build(); _,c=finish(M); return M,c
if __name__=='__main__':
    M,_=arrays(); by={}
    for f in M.F: by[f['piece']]=by.get(f['piece'],0)+len(f['ix'])-2
    print(sum(by.values()),'triangles',by,len(set(M.B)),'pieces')
