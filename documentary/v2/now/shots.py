"""The nine shots of the hilltop. Every camera and every event is a share u (0..1) of the shot; t is seconds."""
from valley import *
from fox import Pip,Toon,Bug,bend,pose,pmix,A
def v3(*a):return np.array(a,float)
def ease(a,b,u):return float(sst(a,b,u))
def glide(keys,u,name):
    """a smooth path through marks [(share, {eye:..,to:..,fov:..}), ...]"""
    ts=[k[0] for k in keys];vs=[np.atleast_1d(np.asarray(k[1][name],float)) for k in keys]
    if len(vs)==1:return vs[0]
    i=0
    while i<len(ts)-2 and u>ts[i+1]:i+=1
    a,b=ts[i],ts[i+1];d=b-a;x=min(max((u-a)/d,0),1);A_,B_=vs[i],vs[i+1];ma=(B_-vs[i-1])/(b-ts[i-1])*d if i>0 else (B_-A_)*.0;mb=(vs[i+2]-A_)/(ts[i+2]-a)*d if i+2<len(vs) else (B_-A_)*.0;x2,x3=x*x,x*x*x;return (2*x3-3*x2+1)*A_+(x3-2*x2+x)*ma+(3*x2-2*x3)*B_+(x3-x2)*mb
def aim(az,el):
    """where the sun stands: az 0 north (away from the gate), 90 east; el degrees over the horizon"""
    a,e=math.radians(az),math.radians(el);return (math.sin(a)*math.cos(e),math.sin(e),-math.cos(a)*math.cos(e))
HOUR=dict(
 dawn=dict(sun=aim(56,17),sunc=(12.0,6.6,3.0),sunr=.018,zen=(.13,.30,.68),mid=(.58,.60,.78),hor=(1.50,.98,.64),glow=(3.0,1.5,.62),gnd=(.06,.06,.035),glowp=6,skyk=1.05,sig=.028,fogk=.40,fogy=7.6,sig2=.0007,g=.80,fognoise=.9,fogc=(.34,.35,.45),cloudc=(1.9,1.25,.98),cloudd=(.70,.58,.72),mount=(.70,.64,.84),mountk=.45,hillk=.66),
 forenoon=dict(sun=aim(118,33),sunc=(8.6,7.3,5.3),sunr=.010,zen=(.060,.20,.62),mid=(.20,.45,.95),hor=(.75,.90,1.05),glow=(.55,.48,.36),gnd=(.09,.12,.05),glowp=8,skyk=.95,sig=.0065,fogk=.16,fogy=8,sig2=.0004,g=.72,fognoise=.4,fogc=(.34,.45,.60),cloudc=(1.6,1.55,1.45),cloudd=(.62,.74,.98),mount=(.80,.86,1.0),mountk=.30,hillk=.42),
 golden=dict(sun=aim(118,17),sunc=(9.6,6.3,3.3),sunr=.013,zen=(.055,.17,.52),mid=(.20,.42,.84),hor=(.98,.86,.72),glow=(1.3,.82,.42),gnd=(.08,.085,.04),glowp=7,skyk=1.,sig=.010,fogk=.16,fogy=8,sig2=.0005,g=.76,fognoise=.4,fogc=(.33,.38,.46),cloudc=(1.9,1.55,1.20),cloudd=(.66,.70,.92),mount=(.78,.76,.92),mountk=.34,hillk=.48),
 sunset=dict(sun=aim(-62,7.0),sunc=(10.5,4.9,1.8),sunr=.018,zen=(.085,.15,.40),mid=(.50,.40,.56),hor=(1.75,.90,.48),glow=(2.8,1.15,.38),gnd=(.055,.05,.03),glowp=6,skyk=1.,sig=.012,fogk=.13,fogy=8,sig2=.0008,g=.78,fognoise=.4,fogc=(.40,.32,.40),cloudc=(2.3,1.05,.66),cloudd=(.62,.42,.58),mount=(.72,.56,.76),mountk=.40,hillk=.52))
class Film:
    def __init__(s,threads=3,verbose=True):s.V=Valley(threads,verbose);s.P=Pip(s.V);s.verbose=verbose;s.T=s.B=None;s._id=None;s._st={}
    def hour(s,h,**k):
        q={**HOUR[h],**k};S=s.V.S
        for n,v in q.items():
            if np.ndim(v):
                v=np.asarray(v,float);v=nrm(v) if n=='sun' else v;getattr(S,n)[:]=[float(x) for x in v]
            else:setattr(S,n,v)
        S.clampi=6.;S.ring[:]=[.30,.085,.46,.045] if 'ring' not in k else k['ring']
    def ground(s,x,z):
        """what he stands on there: land, stones or planks, not what grows over it"""
        V=s.V;y=V.y(x,z);[D.hill_show(V.w,g,0) for g in(V.gT,V.gB,V.gU,V.gN,V.gP,s.P.g,V.gS,V.gC)];V.commit();o=V.probe([x,y+1.3,z],[0,-1,0])[0];[D.hill_show(V.w,g,1) for g in(V.gT,V.gB,V.gU,V.gN,V.gP,s.P.g,V.gS,V.gC)];return float(o[1])
    def stand(s,x,z):
        if (x,z) not in s._st:s._st[x,z]=s.ground(x,z)
        return s._st[x,z]
    def pathpt(s,v,off=0.):
        P=s.V.d['L4.pathP'];i=np.interp(v,P[:,1],np.arange(len(P)));x=np.interp(i,np.arange(len(P)),P[:,0]);y=np.interp(i,np.arange(len(P)),P[:,1]);j=min(i+1,len(P)-1);dx=np.interp(j,np.arange(len(P)),P[:,0])-x;dy=np.interp(j,np.arange(len(P)),P[:,1])-y;return x,G4-y,math.atan2(dx,-dy)
    def frame(s,id,u,secs,W=1920,H=1080,**q):
        """one picture of a shot, as light (not yet a photograph)"""
        if id!=s._id:s.clear();s._id=id
        s.V.S.gaze[:]=[0,0,0,0];s.V.S.wet=0;k=getattr(s,'shot_'+id)(u,u*secs,secs);V=s.V;eye,to,fov=k['eye'],k['to'],k['fov'];cam=look(eye,to,fov,W,H,k.get('lens',0.),k.get('focus'),k.get('roll',0.),vel=np.asarray(k.get('vel',(0,0,0)),float)/80);t=k.get('time',10.)+u*secs;V.moment(t,cam,k.get('sail',0.),k.get('wind',1.),k.get('press',(s.P.pos[0],s.P.pos[2],.62) if k.get('pip',True) else None));s.P.show() if k.get('pip',True) else V.crowd(s.P.g,[place((0,-3000,0))]*2,[s.P.bl]*2);V.commit();a=dict(spp=k.get('spp',3),small=2,sspp=k.get('sspp',2),more=k.get('more',2));a.update(q);k['cam']=cam;return (V.look(cam,W,H,**a) if k.get('clean',True) else None),k
    def picture(s,id,u,secs,W=1920,H=1080,**q):
        x,k=s.frame(id,u,secs,W,H,**q);fk={**dict(ex=.62),**k.get('film',{})}
        if k.get('raw') is None:return film(x,**fk)
        # the raw look of the machine, and an edge that sweeps over it: behind it stands the cleaned picture
        r=film(s.V.raw(k['cam'],W,H,seed=7+round(u*secs*30)),**{**fk,'bl':0.});e=k['raw']
        if e<=0:return r
        xx=np.linspace(0,1,W,dtype=np.float32)[None]-.06*np.linspace(-1,1,H,dtype=np.float32)[:,None];m=sst(1.,0.,(xx-(e*1.30-.17))/.10)[...,None];return (r*(1-m)+film(x,**fk)*m+.5).astype(np.uint8)
    # ------------------------------------------------------------------ the shots
    def sky(s,*plan,**k):
        """his clouds, where they do not disturb: (direction, height, width in degrees, which, mirrored, strength)"""
        q=(plan,tuple(sorted(k.items())))
        if getattr(s,'_sky',None)!=q:s._sky=q;s.V.clouds(**{**dict(n=0),**k},plan=plan)
    def motes(s,*a,**k):
        if getattr(s,'_mot',None)!=(a,str(k)):s._mot=(a,str(k));s.V.motes(*a,**k)
    def toon(s):
        if s.T is None:s.T=Toon(s.V)
        return s.T
    def bug(s):
        if s.B is None:s.B=Bug(s.V)
        return s.B
    def clear(s):
        """nothing left over from the shot before"""
        s.motes(0,0,0);s.V.S.pad[0]=0;s.V.S.mist[3]=0
        if s.T:s.T.hide()
        if s.B:s.B.hide()
    def flick(s,t,at,side='L',k=1.):
        """an ear twitches: quick away, softer back"""
        x=t-at;a=math.sin(min(max(x/.09,0),1)*math.pi/2)*math.exp(-max(x-.09,0)*7)*math.cos(max(x-.09,0)*16) if x>0 else 0.;return {'ear'+side:(0,.30*a*k,(.42 if side=='L' else -.42)*a*k)}
    @staticmethod
    def blink(t,*at):return max([0.]+[float(sst(0,.07,t-a)*sst(.21,.11,t-a)) for a in at])
    def shot_dawn(s,u,t,secs):
        s.hour('dawn');s.V.S.wet=.8;s.sky((-24,8.5,20,0,1,.55),(38,10,17,2,-1,.5),(12,6.5,11,1,1,.45));s.motes(0,0,0);v=22.5+1.75*t;x,z,f=s.pathpt(v);s.P.place((x,s.V.y(x,z)+.03,z),f,pmix(pose('stand',2.),pose('run',(1.75*t/1.9)%1),.62),0.,t)
        K=[(0,dict(eye=(6.6,8.15,-279.2),to=(5.6,10.6,-318))),(.35,dict(eye=(6.1,8.9,-281.6),to=(5.8,11.6,-322))),(1,dict(eye=(3.4,16.4,-288.5),to=(9.4,16.4,-345)))];e=ease(-.12,1.08,u);return dict(eye=glide(K,e,'eye'),to=glide(K,e,'to'),fov=46,sail=.3,film=dict(ex=.66,tint=(1.04,1.,.94),con=1.08))
    def shot_whoNow(s,u,t,secs):
        x,z=6.,-383.6;y=s.stand(x,z);s.hour('golden',sun=aim(132,24));s.sky(n=11,seed=4);s.V.S.gaze[:]=[.05,.02,0,0];s.P.place((x,y,z),0,bend(pose('stand',1.+t),**s.flick(t,.7)),0.,t,.6);a=math.radians(16+8*u);r=2.6;c=v3(x,y,z);return dict(eye=c+v3(math.sin(a)*r,.95,math.cos(a)*r),to=c+v3(0,.70,0),fov=36,lens=.014,focus=2.5,spp=3,more=1,film=dict(ex=.56))
    def shot_follow(s,u,t,secs):
        x,z=.6,-275.;y=s.V.y(x,z)+.02;s.hour('golden',sun=aim(122,20),sig=.008);s.sky(n=11,seed=2);c=v3(x,y,z);L=mixf(-.03,1.62,ease(.10,.44,u));see=ease(.47,.58,u)*(1-ease(.76,.86,u));up=ease(.80,.92,u);lr=math.sin((u-.50)*secs*1.9)*see
        M=bend(pose('stand',1.+t),head=(.30*lr+.42*up,.50*see-.46*up,.10*lr+.05*up),chest=(.05*lr,.10*see-.06*up,0),armL=(-.38*see,-1.28*see-.10*up,-.10*see+.05*up),handL=(0,-.55*see,-.25*see),armR=(.38*see,-1.22*see+.08*lr*see-.10*up,.10*see-.05*up),handR=(0,-.55*see,.25*see),earL=(0,-.12*up,-.06*see),earR=(0,-.12*up,.06*see),**{k:v for k,v in s.flick(t,secs*.45).items() if u<.60 and k not in('earL',)})
        s.V.S.gaze[:]=[.10*lr+.16*up,-.20*see+.18*up,0,0];s.P.place((x,y,z),0,M,0.,t,.6)
        if u<.47:s.toon().place((x,y,z),0,M,L,float(np.interp(L,[-.05,.1,.35,.6,.9,1.15,1.4,1.65],[.30,.36,.44,.46,.50,.46,.38,.10])));s.V.S.pad[0]=1.
        elif s.T:s.T.hide()
        e=ease(.0,1.,u);K=[(0,dict(eye=c+v3(-.75,1.10,2.75),to=c+v3(.02,.74,0))),(.48,dict(eye=c+v3(-.45,1.10,2.45),to=c+v3(0,.78,0))),(1,dict(eye=c+v3(.10,.98,1.95),to=c+v3(.03,.90,0)))];return dict(eye=glide(K,u,'eye'),to=glide(K,u,'to'),fov=38,lens=.010,focus=float(np.linalg.norm(glide(K,u,'eye')-c-v3(0,.9,.15))),spp=3,more=1,film=dict(ex=.58))
    A_,B_=.47,.76   # when the edge starts and when all is clean
    def shot_noise(s,u,t,secs):
        x,z=-34.0,-341.3;y=s.V.y(x,z)+.03;s.hour('golden',sun=aim(50,36),sunc=(19,12.6,6.6),sig=.026,fogk=.05,fogy=14,fognoise=.7,g=.66,skyk=1.05,fogc=(.13,.15,.15),hor=(1.15,.95,.70));s.sky(n=11,seed=2);s.motes(420,(-38,12.6,-347),(-26,17.5,-336),(.003,.008))
        s.V.S.gaze[:]=[.10,.16,0,0];s.P.place((x,y,z),2.0,bend(pose('stand',1.+t),head=(.25+.10*math.sin(t*.7),-.25,.03),**s.flick(t,secs*.70)),0.,t,.5);e=ease(s.A_,1.1,u);return dict(eye=v3(-37.95,14.0,-338.05)+v3(.40,.02,-.28)*e,to=(-31.0,13.95,-344.0),fov=48,wind=.6,film=dict(ex=.66,sat=1.05),raw=None if u>=s.B_ else max(0.,(u-s.A_)/(s.B_-s.A_)),clean=u>s.A_)
    def shot_blades(s,u,t,secs):
        s.hour('golden',sun=aim(48,25),sunc=(11,7.6,4.2),sig=.008,fognoise=.8);s.sky((-22,13,26,0,1,.75),(20,17,24,1,1,.65),(2,24,18,2,-1,.5));s.motes(900,(1,7.2,-318),(15,10.8,-282),(.004,.011));K=[(0,dict(p=(8.3,-295.2,.47),q=(8.2,-308.5,.72))),(.45,dict(p=(8.05,-298.5,.46),q=(7.6,-314,1.0))),(.78,dict(p=(7.85,-301.3,.64),q=(7.9,-330,4.5))),(1,dict(p=(7.72,-303.3,1.08),q=(9.0,-345,12.)))]      # slow: at twice the speed the blades at the lens flickered five times a second
        def at(e):q=glide(K,e,'p');return v3(q[0],s.V.y(q[0],q[1])+q[2],q[1])
        e=.04+.96*u;eye=at(e);vel=(at(e+.004)-at(e-.004))/(.008/.96*secs)*.7;r=glide(K,e,'q');to=v3(r[0],s.V.y(r[0],max(r[1],-320))+r[2],r[1])
        bx=7.1-.42*t;bz=-301.6+.06*t;s.bug().place((bx,s.V.y(bx,bz)+.22,bz),-1.75,t*1.5);fw=nrm((to-eye)*[1,0,1]);return dict(eye=eye,to=to,vel=vel,fov=48,pip=False,press=(eye[0]+fw[0]*.22,eye[2]+fw[2]*.22,.95),lens=.0035,focus=mixf(1.5,7.,ease(.58,1.,u)),spp=3,film=dict(ex=.56))
    def shot_tower(s,u,t,secs):
        s.hour('golden',sun=aim(197,21),sunc=(10.5,7.0,3.8));s.sky((-14,24,30,0,1,.8),(14,33,24,1,-1,.6),(-34,12,22,2,1,.7));K=[(0,dict(eye=(4.9,37.0,-381.6),to=(8.9,38.3,-388))),(.5,dict(eye=(5.9,37.0,-384.3),to=(8.3,38.4,-389.6))),(1,dict(eye=(6.75,37.05,-386.3),to=(7.32,38.35,-390.2)))];e=ease(-.05,1.02,u);return dict(eye=glide(K,e,'eye'),to=glide(K,e,'to'),fov=44,pip=False,sail=1.1,film=dict(ex=.53))
    def shot_hairs(s,u,t,secs):
        x,z=14.6,-384.5;y=s.stand(x,z);s.hour('golden',sun=aim(80,17),sunc=(14,9.4,5.0),sig=.012,glow=(2.0,1.25,.62));s.sky(n=9,seed=5);s.motes(160,(13.2,35.6,-386.5),(17.5,37.8,-382.5),(.0012,.003));c=v3(x,y,z);k=ease(.60,.70,u);M=bend(pose('stand',1.+t),head=(-.20*(1-k)+.06*k,-.05+.02*math.sin(t*1.1),.05*k),**s.flick(t,secs*.34,'R',1.1));s.V.S.gaze[:]=[mixf(-.26,.10,ease(.58,.655,u)),.05,0,0];s.P.place((x,y,z),-2.05,M,0.,t,1.4)
        K=[(0,dict(eye=c+v3(-.80,1.17,.29),to=c+v3(-.01,1.115,.075))),(.45,dict(eye=c+v3(-.845,1.10,.15),to=c+v3(-.07,1.035,.02))),(1,dict(eye=c+v3(-.86,1.03,.03),to=c+v3(-.09,.975,-.025)))];e=ease(-.12,1.05,u);eye=glide(K,e,'eye');return dict(eye=eye,to=glide(K,e,'to'),fov=31,lens=.0045,focus=.635,spp=3,more=1,film=dict(ex=.90,sat=1.0))
    def shot_paper(s,u,t,secs):
        s.hour('golden',sun=aim(232,21),sunc=(13.5,8.2,3.8),sig=.0048,fogk=.05,fogy=20,hillk=.32,fogc=(.40,.38,.40),hor=(1.15,.95,.74),mid=(.26,.46,.86),mount=(.88,.90,1.0),mountk=.30);s.sky(n=12,seed=7);c=v3(33.1,30.3,-444.6)
        if s.V.gB2 is None:s.V.moregrass(33.1,173.6,60000,62)
        orb=lambda a,r,h:c+v3(math.sin(math.radians(a))*r,h,math.cos(math.radians(a))*r)
        K=[(0,dict(eye=(12.0,50.0,-392),to=(25,37.5,-436))),(.20,dict(eye=(24.0,49.5,-409.5),to=(32.5,34,-444))),(.40,dict(eye=orb(-4,12.2,3.2),to=c+v3(0,-.1,0))),(.52,dict(eye=orb(-30,10.6,1.5),to=c+v3(0,-.1,0)))]
        def at(u):
            if u<.40:return glide(K,u,'eye')+v3(-1.8,.3,-.63)*float(ease(.15,.24,u)*(1-ease(.29,.39,u)))      # a bend to the left, past a pine that would whip across the lens
            q=(u-.40)/.60;z=max(0.,(q-.80)/.20);q=q*.55+.45*q*q if z==0 else .728+.254*(z-.38*z*z);return orb(-4-(26/.12*.6)*q*1.18,mixf(12.2,9.6,ease(.38,.66,u)),mixf(3.2,.5,ease(.36,.66,u)))
        return dict(eye=at(u),to=glide(K,u,'to') if u<.40 else c+v3(0,-.1,0),vel=(at(u+.004)-at(u-.004 if u>.004 else u))/((.008 if u>.004 else .004)*secs)*(1-ease(.25,.40,u)),fov=48,pip=False,film=dict(ex=.60,con=1.07,tint=(1.05,1.,.93)))
    def shot_close(s,u,t,secs):
        x,z=15.2,-381.7;y=s.V.y(x,z)+.03;s.hour('sunset',sun=aim(170,9),sunc=(10.5,5.2,2.0),sig=.0055,fogk=.10,fogc=(.42,.30,.32));s.sky((150,10,20,0,1,.7),(207,12,24,1,1,.65),(182,16.5,15,2,-1,.4));s.V.S.gaze[:]=[0,0,0,0];hd=.45*math.sin(t*.55+.3);s.P.place((x,y,z),.12,bend(pose('stand',1.+t),head=(hd,.02,.05*hd),**s.flick(t,secs*.16,'R')),0.,t,1.5)
        K=[(0,dict(eye=(17.5,37.20,-385.9),to=(14.3,36.30,-377.))),(.22,dict(eye=(17.9,37.7,-387.4),to=(14.0,36.4,-377))),(.62,dict(eye=(20.5,45.0,-399),to=(15.0,37.0,-366))),(1,dict(eye=(21.0,55.0,-416),to=(16.4,47.6,-377)))];e=ease(-.06,1.06,u);return dict(eye=glide(K,e,'eye'),to=glide(K,e,'to'),fov=52,sail=.5,film=dict(ex=.56,con=1.06))
if __name__=='__main__':
    import json,time;ids=sys.argv[1].split(',') if len(sys.argv)>1 else [];U=[float(x) for x in sys.argv[2].split(',')];W=int(sys.argv[3]);out=sys.argv[4];sec={q['id']:q['secs'] for q in json.load(open(HERE+'/../plan.json'))['shots']};f=Film(verbose=False)
    for i in ids:
        for j,u in enumerate(U):t=time.process_time()/3;im=f.picture(i,u,sec[i],W,W*9//16);t+=0;save(f'{out}/{i}-{j+1}.jpg',im);print(i,u,f'{time.process_time()/3-t:.1f}s of three processors',{k:round(v,2) for k,v in f.V.timing.items()},flush=True)
