"""Sky, far hills, trees, plants, the waterfall and everything small that moves."""
import math, numpy as np
from game import *
D2R=math.pi/180
def _plants():
    """kind, place and height of every tree and plant, read back out of the game's own card list"""
    A=world.D['AT']; o=[]; seen=set()
    for c in world.D['chunks']:
        b=c['hi'].get('plants') or dict(p=[],u=[])
        for q in range(len(b['p'])//12):
            p=[b['p'][q*12+3*i:q*12+3*i+3] for i in range(4)]; u,v=b['u'][q*8:q*8+2]; n=next(n for n,r in A.items() if abs(r['u0']-u)<1e-4 and abs(r['v0']-v)<1e-4); x=sum(a[0] for a in p)/4; z=sum(a[2] for a in p)/4; y=p[0][1]; h=p[2][1]-y if abs(p[0][1]-p[2][1])>1e-6 else 2*abs(p[0][0]-x); k=(n,round(x,2),round(z,2))
            if k not in seen: seen.add(k); o.append((n,round(x,2),round(y,2),round(z,2),round(h,2)))
    return o
PL=_plants()
def smooth(t): t=max(0.,min(1.,t)); return t*t*(3-2*t)
def lerp(a,b,t): return np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
def ramp(x,pts):
    for (a,ca),(b,cb) in zip(pts,pts[1:]):
        if x<=b: return lerp(ca,cb,max(0,(x-a)/(b-a)))
    return np.array(pts[-1][1],float)
def skycol(az,el):
    """az: degrees, 0 north, -90 west where the sun stands"""
    c=ramp(el,[(-46,(196,142,140)),(-22,(220,164,146)),(-8,(236,190,160)),(0,(255,214,146)),(5,(255,200,140)),(10,(252,200,160)),(15,(214,200,208)),(21,(134,178,230)),(32,(86,144,220)),(52,(62,118,200)),(90,(40,82,170))])
    d=math.hypot(((az+100+180)%360-180)*.9,(el-20)); g=math.exp(-(d/46)**2); c=lerp(c,(255,214,140),.75*g)
    w=world.noise(az*.055+9,el*.32+3)*world.noise(az*.02+4,el*.13+7); k=smooth((w-.30)*3.2)*smooth((el-6)/6)*smooth((44-el)/16)*.6; return lerp(c,(255,226,206),k)      # thin evening cloud
AZ=np.arange(-180,181,15.); EL=[-46,-22,-8,0,4,9,15,23,34,52,90]
class Scene(Console):
    def __init__(s):
        super().__init__(); G=s.surface; L=s.light; s.rng=np.random.RandomState(12)
        s.dome={(i,j):(np.array([math.sin(a*D2R)*math.cos(e*D2R),math.sin(e*D2R),-math.cos(a*D2R)*math.cos(e*D2R)])*90,skycol(a,e)) for i,a in enumerate(AZ) for j,e in enumerate(EL)}
        s.trees=[];s.plants=[]; s.nosun=np.array([.60,.68,1.02]); s.sunny=np.array([1.22,1.04,.80])
        for n,x,y,z,h in PL:
            if n=='fence': continue
            p=np.array([x,y+h*.6,z]); v=L.sun(p) if y>4 else L.sun(p); lamp=L.lamps(np.array([x,y+.4,z]),None); hi=lerp(s.nosun,s.sunny,v*.92)+lamp*.6; lo=hi*np.array([.66,.68,.80])+lamp*.3
            if n=='lilypad': hi=lo=hi
            q=dict(n=n,p=np.array([x,y,z]),h=h,hi=np.clip(hi*128,0,255),lo=np.clip(lo*128,0,255),v=v,rot=s.rng.uniform(-.45,.45),r2=s.rng.rand())
            (s.trees if n.startswith('tree') else s.plants).append(q)
        gl=[dict(q) for q in world.valley()['water'].p if max(q.get('sv',[0]))>.3 or q['pts'][:,2].max()<0]
        for q in gl: sv=q.get('sv') or [0]*len(q['pts']); q['col']=np.array([[150*(.22+.78*v),140*(.24+.76*v),118*(.35+.65*v)] for v in sv]); q['tex']='glint'; q['fl']=SEMI; q['cls']=420; q['uv']=q['uv']*1.0
        psx.gp0(0x80000000,(EYE<<16)|576,((128)<<16)|(576+32),(20<<16)|32); s.mem.keep_eyes(EYE); s.mem.far_eyes(EYE); s.blinked='open'      # his open eyes, kept for after a blink
        s.glint=mesh_of(gl,s.T); s.hills=s.make_hills(); s.leaves=[s.rng.uniform(0,1,6) for _ in range(26)]; s.sails=0.
    # ---- the backdrop
    def sky(s,band=(-.5,10.5),mount=(214,196,206),clouds=True,drift=0.):
        s.skyn=0; yaw=math.degrees(math.atan2(s.R[2][0],-s.R[2][2])); M=psx.mat(s.R,[0,0,0]); keep=s.M; s.M=M; eye=ORG
        for i in range(len(AZ)-1):
            if abs((AZ[i]+7.5-yaw+180)%360-180)>75: continue
            for j in range(len(EL)-1):
                q=[s.dome[(i,j+1)],s.dome[(i+1,j+1)],s.dome[(i,j)],s.dome[(i+1,j)]]; s.skyn+=s.quad([ORG+a[0] for a in q],None,None,[a[1] for a in q],otz=SKY+60)
        def ring(a,e,r=80): return ORG+np.array([math.sin(a*D2R)*math.cos(e*D2R),math.sin(e*D2R),-math.cos(a*D2R)*math.cos(e*D2R)])*r
        if clouds:
            for n,a,e,w,h in(('cloud_1',-19,11.5,15,7.2),('cloud_2',13,14.5,17,4.6),('cloud_2',-52,31,17,4.6),('cloud_1',46,20,14,7),('cloud_2',78,29,20,5.4),('cloud_1',-86,24,15,7.4),('cloud_2',-120,22,17,4.6),('cloud_1',130,24,16,8)):
                a=a+drift; x,y,bw,bh=s.spr[n]; c=lerp((150,132,122),(136,128,136),smooth(abs(a+60)/80)); s.skyn+=s.quad([ring(a-w/2,e+h),ring(a+w/2,e+h),ring(a-w/2,e),ring(a+w/2,e)],[(x,y),(x+bw-1,y),(x,y+bh-1),(x+bw-1,y+bh-1)],n,[c*1.06,c*1.06,c*np.array([1.0,.88,.94]),c*np.array([1.0,.88,.94])],otz=SKY+50)
        for k in range(-6,6):                                                    # his mountains, 60 degrees to a picture, cut into four
            a=k*30; 
            if abs((a+15-yaw+180)%360-180)>70: continue
            for h in(0,1): a0=a+h*15; u=(k%2)*128+h*64; hi=np.array(mount)*.66; lo=lerp(mount,(250,214,186),.45)*.62; s.quad([ring(a0,band[1]),ring(a0+15,band[1]),ring(a0,band[0]),ring(a0+15,band[0])],[(u,0),(u+63,0),(u,63),(u+63,63)],'mountains',[hi,hi,lo,lo],otz=SKY+40)
        s.M=keep; s.skyvis=s.skyn
    def make_hills(s):
        """stand-ins beyond the cliffs: rolling land in plain colours, two rows of simple pines"""
        P=world.Part(); hz=np.array([250,208,160.])
        def strip(pts0,pts1,c0,c1):
            for a,b,c,d,ca,cb,cc,cd in zip(pts1,pts1[1:],pts0,pts0[1:],c1,c1[1:],c0,c0[1:]): P.add([a,b,c,d],None,None,[ca,cb,cc,cd],0,0,TWO,None,'hill')
        for side in(0,1,2):
            row=[]; n=13 if side==0 else 9
            for r,(d,h0,h1) in enumerate(((1,-7,0),(3,2,3),(24,10,6),(52,17,8),(82,20,12))):
                ps=[];cs=[]
                for k in range(n):
                    t=k/(n-1)*2-1
                    if side==0: x=t*(58+d*.75); z=-161-d
                    else: x=(50+d*.55)*(-1 if side==1 else 1); z=-111-t*(56+d*.5)
                    nn=world.noise(x*.05+r*3.1,z*.05+8); y=h0+nn*h1-(8*math.exp(-(x/12)**2)*(r in(1,2)) if side==0 else 0); y=min(y,30); ps.append((np.clip(x,-120,120),y,max(z,-236)))
                    g=lerp((92,128,62),(150,158,84),world.noise(x*.07,z*.07+r)); lit=(1.0,.96,.84) if side!=1 else (.62,.70,.98); cs.append(lerp(g*np.array(lit),hz,(0.0,.0,.10,.26,.46)[r]) if r else np.array((84,68,58.)))
                row.append((ps,cs))
            for a,b in zip(row,row[1:]): strip(a[0],b[0],a[1],b[1])
            for r in(2,3):                                                       # pines as three-cornered shapes with a light and a dark half
                ps,cs=row[r]
                for k in range(20 if side==0 else 10):
                    f=s.rng.uniform(0,n-1.01); i=int(f); q=lerp(ps[i],ps[i+1],f-i)+np.array([0,-.3,.3]); h=s.rng.uniform(5,8.5)*(.9+.1*r); w=h*.21; k_=(.0,.0,.10,.26)[r]; a=lerp((60,104,52),hz,k_); b=lerp((30,62,54),hz,k_); t=lerp((128,150,62),hz,k_); ax=(1,0) if side==0 else (0,1); lft=q-np.array([ax[0]*w,0,ax[1]*w]); rgt=q+np.array([ax[0]*w,0,ax[1]*w]); tp=q+[0,h,0]
                    P.add([tp,q,lft],None,None,[t,a*.8,a],-150,0,TWO,None,'pine'); P.add([tp,rgt,q],None,None,[t*.7,b,b*.9],-150,0,TWO,None,'pine')
        # the hill the windmill stands on
        cx,cz=15.,-206.; R=[(0,24.6),(9,22.6),(18,16.5),(30,7.0)]; A=[k*math.pi/5-math.pi/2 for k in range(6)]; ring=[]
        for r,y in R: ring.append([((cx+math.sin(a)*r*1.35,y+(world.noise(a*3,r)-.5)*1.5*(r>0),cz+math.cos(a)*r),lerp(np.array((150,160,78))*(1.02-.30*max(0,math.sin(a))),hz,.16-.002*r)) for a in A])
        for a,b in zip(ring,ring[1:]):
            for p,q,u,v in zip(a,a[1:],b,b[1:]): P.add([p[0],q[0],u[0],v[0]],None,None,[p[1],q[1],u[1],v[1]],0,0,TWO,None,'millhill')
        s.mill=np.array([cx,24.4,cz]); return mesh_of([q for q in P.p if min(abs(q['pts'][0]-q['pts'][1]).sum(),1)>1e-6 or len(q['pts'])>2],s.T)
    def far(s,mill=True):
        d=psx.draw(near_z=300,bias=200); psx.mesh(s.M,s.hills.V,s.hills.F,d)
        if mill:
            p=s.mill; hz=np.array([128,120,122]); s.sprite(p+[0,-.4,0],10.2,16.,'mill',hz*1.05,bias=100,anchor=0.); s.sprite(p+[0,11.0,1.5],14.,14.,'blades',hz*1.1,bias=80,rot=s.sails)
    # ---- the valley with everything that grows in it
    def trees_(s,near=15,mid=62,skip=()):
        E=s.eye; f=s.R[2]
        for i,q in enumerate(s.trees):
            if i in skip: continue
            p=q['p']; d=(p-E)@f
            if d<1: continue
            h=q['h']; n=q['n']; rim=p[1]>3
            if d>mid*(1.0 if not rim else .9): x,y,a,b=s.spr[n+'_far']; tex=n+'_far'
            else: x,y,a,b=s.spr[n]; tex=n
            w=h*s.spr[n][2]/s.spr[n][3]/2; uv=[(x,y),(x+a-1,y),(x,y+b-1),(x+a-1,y+b-1)]; col=[q['hi'],q['hi'],q['lo'],q['lo']]
            yaws=(q['rot']+.6,q['rot']+.6-math.pi/2) if d<near and not rim else (q['rot']+math.atan2(-(E[0]-p[0])*0,1)*0,)
            for r in yaws:
                if len(yaws)>1:                                                  # a card seen on its edge is only a line: leave it out
                    v=p-E; 
                    if abs(math.sin(r)*v[0]+math.cos(r)*v[2])<.30*math.hypot(v[0],v[2]): continue
                c,sn=math.cos(r)*w,math.sin(r)*w; s.quad([p+[-c,h,sn],p+[c,h,-sn],p+[-c,0,sn],p+[c,0,-sn]],uv,tex,col,fade=(46,130))
    def plants_(s,reach=34,only=None):
        E=s.eye; f=s.R[2]
        for q in s.plants:
            p=q['p']; d=(p-E)@f; n=q['n']; r=reach*(1.7 if n in('reeds','bush','torch_post','signpost') else 1.)
            if d<.6 or d>r or (only and n not in only): continue
            x,y,a,b=s.spr[n]; h=q['h']; w=h*a/b/2; uv=[(x,y),(x+a-1,y),(x,y+b-1),(x+a-1,y+b-1)]
            if n=='lilypad': k=h*.5; c,sn=math.cos(q['r2']*6)*k,math.sin(q['r2']*6)*k; s.quad([p+[-c+sn,.02,-sn-c],p+[c+sn,.02,sn-c],p+[-c-sn,.02,-sn+c],p+[c-sn,.02,sn+c]],uv,n,q['hi'],bias=60,fade=(26,70)); continue
            rr=q['rot']; c,sn=math.cos(rr)*w,math.sin(rr)*w; s.quad([p+[-c,h,sn],p+[c,h,-sn],p+[-c,-.04,sn],p+[c,-.04,-sn]],uv,n,[q['hi'],q['hi'],q['lo'],q['lo']],fade=(26,70),bias=-2)
    def tree_shadows(s,reach=60):
        sd=-world.SUN[[0,2]]; sd=sd/np.linalg.norm(sd); pr=np.array([-sd[1],sd[0]])
        for q in s.trees:
            p=q['p']; d=(p-s.eye)@s.R[2]
            if p[1]>3 or q['v']<.35 or d>reach or d<2: continue
            h=q['h']; a=p[[0,2]]-sd*h*.16; b=p[[0,2]]+sd*h*1.05; w=h*.24; c=[a-pr*w*.7,b-pr*w,a+pr*w*.7,b+pr*w]; ys=[s.surface(*t)+.05 for t in c]
            if max(abs(y-p[1]) for y in ys)>.8: continue
            c=[(t[0],y,t[1]) for t,y in zip(c,ys)]; s.quad([c[0],c[1],c[2],c[3]],[(0,0),(31,0),(0,31),(31,31)],'blob',np.array([92,92,70]),36,2)
    def creek(s,t,**k):
        """the water picture slides one way, the bright ripples another"""
        def slide(m,du,dv,w=64): F=m.F.copy(); F['uv'][...,0]=np.clip(F['uv'][...,0].astype(int)+int(du)%w,0,255); F['uv'][...,1]=np.clip(F['uv'][...,1].astype(int)+int(dv)%w,0,255); return F
        d=psx.draw(fade0=30*U,fade1=60*U,nfade=4,zflat=76*U,errpx=6,near_z=190); psx.mesh(s.M,s.water.V,slide(s.water,t*5,t*3),d)
        d=psx.draw(errpx=8,near_z=190,zoff=58*U); psx.mesh(s.M,s.glint.V,slide(s.glint,-t*6+13,t*8+5),d)
    def waterfall(s,t):
        prof=[(5.30,-151.),(4.7,-150.5),(1.6,-150.),(-2.4,-149.75),(-5.85,-149.6)]; xs=(-20.1,-18.4,-16.6,-14.9)
        for lay in(0,1):
            for (y0,z0),(y1,z1) in zip(prof,prof[1:]):
                for a,b in zip(xs,xs[1:]):
                    v0=(5.3-y0)*7; v1=(5.3-y1)*7; o=(64-(t*(34 if not lay else 58))%64); u0=(a+20.1)*12+lay*17; u1=(b+20.1)*12+lay*17; base=math.floor((min(v0,v1)+o)/64)*64; uv=[(u0,v0+o-base),(u1,v0+o-base),(u0,v1+o-base),(u1,v1+o-base)]; k=lambda y,x:(np.array([.98,1.04,1.06])*(1.12 if y>4 else .90 if y>-4 else 1.16)*(1-.05*abs(x+17.5)) if not lay else np.array([.8,.84,.84])*(.35 if y>4.5 else .9))*128
                    s.quad([(a,y0,z0+lay*.1),(b,y0,z0+lay*.1),(a,y1,z1+lay*.1),(b,y1,z1+lay*.1)],uv,'fall' if not lay else 'streak',[k(y0,a),k(y0,b),k(y1,a),k(y1,b)],-3*lay-2,None if not lay else 1,win=True)
        for k in range(9):
            r=np.random.RandomState(k*7+int(t*2.6+k*.37)*131); f=(t*2.6+k*.37)%1; x=-17.5+r.uniform(-2.5,2.5); z=-149.2+r.uniform(-.2,1.0); h=r.uniform(.8,1.5)*(.6+.5*f); s.sprite((x,WL_+.05+f*.45,z),h*1.1,h,f'splash{r.randint(2)}',np.array([190,196,200]),mode=0,bias=-40,anchor=0.)
        for k in range(5): f=(t/2.4+k/5)%1; a=math.sin(f*math.pi)*70; r=np.random.RandomState(k+int(t/2.4+k/5)*17); s.sprite((-17.5+r.uniform(-2.4,2.4),WL_+.3+f*2.8,-148.8+f),2.2+f*2.4,2.0+f*2,'mist',(a,a,a*1.05),mode=1,bias=-60)
    def lamps_(s,t,boost=1.,only=None,sz=1.,halo=None):
        """torches: posts are cards, flames add light to the picture, three pictures and a wavering size"""
        for i,q in enumerate(world.LIGHTS):
            if only and i not in only: continue
            fire=q['c'][0]>1.5; r=np.random.RandomState(i*97+int(t*12)); wob=r.uniform(.85,1.1)
            if fire:
                p=q['p']+[0,.02,0]; f=(int(t*9+i*1.7))%3; s.sprite(p+[0,-.10,0],.72*sz*wob,1.05*sz*r.uniform(.92,1.12),f'flame{f}',np.array([150,140,132]),mode=1,bias=-14,flip=bool(int(t*6+i)%2),anchor=0.); g=halo or 3.3*wob*boost; s.sprite(p+[0,.25,0],g,g,'glow',np.array([92,48,16])*boost,mode=1,bias=-24)
    def crystals(s,t,only=(2,3,6,7)):
        for i in only:
            q=world.LIGHTS[i]; c=q['c']/max(q['c']); p=q['p']; k=.92+.12*math.sin(t*2.2+i); size=q['r']/4.4*1.0; y0=p[1]-size*.75
            for m in range(3 if i!=6 else 1):
                a=m*2.1+i; ox,oz=math.sin(a)*.42*size,math.cos(a)*.42*size; h=size*(1.75,1.15,.85)[m]; r=size*(.34,.26,.2)[m]; b=np.array([p[0]+ox,y0+h*.36,p[2]+oz]); top=b+[ox*.45,h*.64,oz*.45]; bot=b-[0,h*.40,0]; ring=[b+[math.cos(n*math.pi/2+m)*r,0,math.sin(n*math.pi/2+m)*r] for n in range(4)]
                hi=np.clip((c*.45+.62)*255*k,0,255); mid_=np.clip((c*.85+.22)*235*k,0,255); lo=np.clip((c*.95+.04)*165*k,0,255)
                for n in range(4):
                    u,v=ring[n],ring[(n+1)%4]; nn=np.cross(u-top,v-top); fac=nn@(s.eye-top); 
                    if fac>0: s.quad([top,u,v],None,None,[hi,mid_ if n%2 else lo,mid_],-4); 
                    if np.cross(v-bot,u-bot)@(s.eye-bot)>0: s.quad([bot,v,u],None,None,[lo*.7,mid_*.8,lo],-3)
            g=3.0*size*(1+.05*math.sin(t*3+i)); s.sprite(p+[0,.15,0],g,g,'glow',c*np.array([70,70,80])*k,mode=1,bias=-20)
    def leaves_(s,t,box):
        """leaves that spin down through a box in the air"""
        (x0,x1),(y0,y1),(z0,z1)=box
        for a,b,c,d,e,f in s.leaves: k=(t*(.10+.06*d)+a)%1; y=y1+(y0-y1)*k; x=x0+(x1-x0)*b+math.sin(t*1.6+e*6)*.6+t*.25*0; z=z0+(z1-z0)*c+math.cos(t*1.3+f*6)*.5; w=math.sin(t*5+e*9); s.sprite((x,y,z),.17*max(.25,abs(w)),.17,'leaf',(150,140,120) if d>.4 else (90,150,70),rot=t*2+e*6)
    def birds(s,t,at,n=4,size=1.):
        """six triangles each: two wings of two, a body"""
        for i in range(n):
            p=np.array(at,float)+[-(i*1.9)+t*3.0,(0,.7,-.4,.5)[i%4]+.25*math.sin(t*1.1+i*2),-(i%3)*1.1]; w=math.sin(t*8.5+i*1.3); a=np.array([.42,0,0])*size; dk=np.array((196,170,176.)); lt=np.array((255,246,230.))
            for sg in(-1,1):
                e=p+np.array([.05+sg*.30,.10+w*.34,sg*.45])*size; g=p+np.array([-.30+sg*.85,w*.55,sg*.85])*size; s.quad([p+a*.45,e+a*.3,p-a*.45,e-a*.25],None,None,[lt,lt,dk,dk]); s.quad([e+a*.3,g,e-a*.25],None,None,[lt,dk,dk])
            s.quad([p+a*1.25,p+[0,.10*size,0],p-a*1.4],None,None,dk*.8)
    def bug_at(s,t,a,b,ph=0.,L=None):
        """a Thornbug on patrol between two places: 1.6 units a second, 2.4 strides, poses stored fifteen a second"""
        a,b=np.array(a,float),np.array(b,float); l=np.linalg.norm(b-a); d=(t*1.6+ph)%(2*l); go=d<l; q=a+(b-a)*(d/l if go else 2-d/l); e=(b-a)/l*(1 if go else -1); yaw=math.atan2(e[0],e[1]); near=min(d%l,l-d%l); 
        if near<.35: k=(.35-near)/.35*.5; yaw+=math.pi*(k if (d%l)>l/2 else -k)
        p=np.array([q[0],s.surface(*q),q[1]]); s.shadow(p,.55,.9); s.character(s.bug,units(pose('bug',(math.floor(t*15)/15*2.4)%1)),p,yaw,L or s.light_on(p),scale=1.2); return p
    def blink(s,closed,far=False):
        """the console copies a small strip over his face inside video memory"""
        want='shut' if closed else 'far' if far else 'open'      # far: two plain dark eyes that stay clear when he is small
        if want!=s.blinked: psx.gp0(0x80000000,dict(shut=(54<<16)|576,open=(128<<16)|(576+32),far=(148<<16)|(576+32))[want],(EYE<<16)|576,(20<<16)|32); s.blinked=want
    def light_on(s,p,k=1.,indoor=False,vis=None):
        """three lamps and the soft rest, worked out where he stands"""
        p=np.array(p,float); 
        if indoor:
            i=min(1,max(0,(-34.8-p[0])/6.5)); D=[];C=[]; amb=np.array([.50,.55,.86])*(1-i)+np.array([.20,.19,.34])
            L=[]
            for l in world.LIGHTS:
                d=l['p']-(p+[0,.7,0]); r=np.linalg.norm(d)
                if r<l['r']*3: c=1-r/(l['r']*3); L.append((c*c/(1+r*r/l['r']**2*1.4),d/r,l['c']*(1. if l['c'][0]>1.5 else 2.1)))
            L.sort(key=lambda q:-q[0]*max(q[2])); 
            for w,d,c in L[:3]: D.append(d); C.append(c*w*1.15)
            for w,d,c in L: amb=amb+c*w*.22
            while len(D)<3: D.append((0,1,0)); C.append((0,0,0))
            return dict(dir=D,col=C,amb=amb*k)
        v=s.light.sun(p+[0,.7,0]) if vis is None else vis; return dict(dir=[world.SUN,(.55,.25,-.80),(0,1,0)],col=[np.array([.74,.58,.32])*v,np.array([.16,.18,.26]),np.array([.10,.12,.16])],amb=np.array([.62,.60,.70])*k)
WL_=world.WL; EYE=int(round((1.235-1.032)/.5*54))                           # the row of his face where the eyes begin
