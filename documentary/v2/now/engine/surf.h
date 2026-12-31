// ------------------------------------------------------------------ what a surface is made of at the place where a ray meets it
struct Surf{V alb,n,tr,em;float rough,spec,coat;int kind;V tan;float hv;bool thin;};
static float PIX=0;   // how wide one dot is, per metre of distance
static void meet(const World*w,V o,V d,float t,unsigned inst,unsigned ip,unsigned geom,unsigned prim,float u,float v,V Ng,Hit&h);
static bool trace(const World*w,V o,V d,float tn,float tf,Hit&h,unsigned mask=0xff){
    RTCRayHit r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=tf;r.ray.mask=mask;r.ray.flags=0;r.ray.time=0;r.ray.id=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(w->top,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;meet(w,o,d,r.ray.tfar,r.hit.instID[0],r.hit.instPrimID[0],r.hit.geomID,r.hit.primID,r.hit.u,r.hit.v,V(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z),h);return true;}
static void meet(const World*w,V o,V d,float t,unsigned inst,unsigned ip,unsigned geom,unsigned prim,float hu,float hv,V Ng,Hit&h){
    const Group*g=w->gr[inst];int i=ip;h.inst=i;const float*M=&g->M[(size_t)i*12];const Mesh*m=w->me[w->bl[g->ix[i]].mesh[geom]];h.X=M;
    h.t=t;h.p=o+d*h.t;h.mesh=m->id;h.mat=m->mat;h.prim=prim;h.u=hu;h.v=hv;h.tint=&g->tint[(size_t)i*4];h.ng=unit(xn(M,Ng));h.rough=-1;h.T=h.B=V(0.f);
    if(m->type==0){const uint32_t*f=&m->F[(size_t)h.prim*3];float u=h.u,v=h.v,k=1-u-v;size_t a=f[0],b=f[1],c=f[2];if(m->N.size()){const float*N=m->N.data();V n=V(N+a*3)*k+V(N+b*3)*u+V(N+c*3)*v;h.n=unit(xn(M,n));}else h.n=h.ng;if(m->C.size()){const float*C=m->C.data();h.col=V(C+a*3)*k+V(C+b*3)*u+V(C+c*3)*v;}else h.col=V(1.f);
        if(m->U.size()){const float*U=m->U.data();h.uv[0]=U[a*2]*k+U[b*2]*u+U[c*2]*v;h.uv[1]=U[a*2+1]*k+U[b*2+1]*u+U[c*2+1]*v;}else h.uv[0]=h.uv[1]=0;const float*P=m->P.data();h.lp=V(P+a*3)*k+V(P+b*3)*u+V(P+c*3)*v;}
    else if(m->type==1){float x=h.u*(m->nu-1),y=h.v*(m->nw-1);int a=min((int)x,m->nu-2),b=min((int)y,m->nw-2);x-=a;y-=b;size_t q=(size_t)b*m->nu+a;const int16_t*N=&m->GN[q*3],*N1=N+3,*N2=N+(size_t)m->nu*3,*N3=N2+3;float A=(1-x)*(1-y),B=x*(1-y),C=(1-x)*y,D=x*y;V n(N[0]*A+N1[0]*B+N2[0]*C+N3[0]*D,N[1]*A+N1[1]*B+N2[1]*C+N3[1]*D,N[2]*A+N1[2]*B+N2[2]*C+N3[2]*D);h.n=unit(xn(M,n));
        if(m->G.size()){const uint8_t*G=&m->G[q*4],*G1=G+4,*G2=G+(size_t)m->nu*4,*G3=G2+4;h.col=V(LIN[G[0]]*A+LIN[G1[0]]*B+LIN[G2[0]]*C+LIN[G3[0]]*D,LIN[G[1]]*A+LIN[G1[1]]*B+LIN[G2[1]]*C+LIN[G3[1]]*D,LIN[G[2]]*A+LIN[G1[2]]*B+LIN[G2[2]]*C+LIN[G3[2]]*D);h.rough=(G[3]*A+G1[3]*B+G2[3]*C+G3[3]*D)*(1/255.f);}else h.col=V(1.f);h.uv[0]=h.u;h.uv[1]=h.v;h.lp=V(0.f);}
    else{const float*q=&m->P[(size_t)h.prim*16];float u=h.u,k=1-u;V a(q),b(q+4),c(q+8),e(q+12);h.T=unit(xv(M,(b-a)*(k*k)+(c-b)*(2*u*k)+(e-c)*(u*u)));h.n=unit(xv(M,V(&m->N[(size_t)h.prim*3])));h.col=V(&m->C[(size_t)h.prim*3]);h.uv[0]=u;h.uv[1]=h.v;h.lp=a;}}
static inline void tangents(const World*w,const Hit&h,V&T,V&B){const Mesh*m=w->me[h.mesh];const uint32_t*f=&m->F[(size_t)h.prim*3];V a(&m->P[(size_t)f[0]*3]),b(&m->P[(size_t)f[1]*3]),c(&m->P[(size_t)f[2]*3]);const float*x=&m->U[(size_t)f[0]*2],*y=&m->U[(size_t)f[1]*2],*z=&m->U[(size_t)f[2]*2];float a1=y[0]-x[0],b1=y[1]-x[1],a2=z[0]-x[0],b2=z[1]-x[1],D=a1*b2-a2*b1,k=fabsf(D)>1e-14f?1/D:0.f;T=unit(xv(h.X,(b-a)*b2-(c-a)*b1)*k);B=unit(xv(h.X,(c-a)*a1-(b-a)*a2)*k);}
static inline V sat(V c,float k){float l=lum(c);return V(l)+(c-V(l))*k;}
// the light that the photograph (film() in hill.py) turns into exactly this colour: so the cartoon of 2002 keeps the colours he had there
static inline V unfilm(V t,float ex){float L=lum(t);t=V(L)+(t-V(L))*(1/1.166f);float q[3]={t.x,t.y,t.z};for(float&y:q){y=min(max(y,0.f),.965f);float a=2.51f-2.43f*y,b=.03f-.59f*y;y=(-b+sqrtf(b*b+.56f*a*y))/(2*a);}V r(dot(V(q[0],q[1],q[2]),V(1.15480f,-0.10838f,-0.04642f)),dot(V(q[0],q[1],q[2]),V(-0.09618f,1.17408f,-0.07789f)),dot(V(q[0],q[1],q[2]),V(-0.05685f,-0.12411f,1.18096f)));if(r.z<0)r.y-=r.z*.9f;return V(max(r.x,0.f),max(r.y,0.f),max(r.z,0.f))*(1/ex);}
static Surf stuff(const World*w,const Hit&h,V wo,float ext=0.f){   // ext: how much blurrier the paintings may be (light that has bounced needs no detail)
    const Set&s=w->s;const Mat&m=w->mt[h.mat];Surf S;S.kind=m.kind;S.em=V(0.f);S.tr=V(0.f);S.coat=m.coat;S.rough=h.rough>=0?h.rough:m.rough;S.spec=m.spec;S.n=h.n;S.thin=false;S.hv=0;V tint=m.x[3]==9?V(1.f):V(h.tint);if(m.kind==M_CARD)tint=V(h.tint);S.alb=h.col*V(m.col)*tint;
    V ng=h.ng;if(dot(ng,wo)<0)ng=-ng;if(dot(S.n,ng)<0)S.n=-S.n;float cs=max(fabsf(dot(ng,wo)),.12f);float q[4],r[4],b[4];float px=h.t*PIX/cs;
    auto lod=[&](int t,float per){return log2f(max(px*per*w->tx[t].w,1e-6f))+ext;};
    switch(m.kind){
    case M_GROUND:{ // grass, earth, rock and sand painted into each other, the way the game lays them out
        float x=h.p.x,z=h.p.z,y=h.p.y;V sp,gc;if(m.x[0]>0){float t=cl(noise(V(x/9,1,z/9))*.9f+.5f);sp=V(0,ss(.66f,.5f,S.n.y),0);gc=V(mix(.8f,1.14f,t),mix(.9f,1.06f,t),mix(.86f,.66f,t));}else{sp=V(g1(w,w->gspl,3,0,x,z),g1(w,w->gspl,3,1,x,z),g1(w,w->gspl,3,2,x,z));gc=V(g1(w,w->gcol,3,0,x,z),g1(w,w->gcol,3,1,x,z),g1(w,w->gcol,3,2,x,z));}int tg=m.map,td=tg+1,tr=tg+2,ts=tg+3;
        w->tx[tg].at(x*.25f,z*.25f,lod(tg,.25f),true,q);V cg(q);w->tx[tg].at(x*.0525f+.37f,z*.0525f+.37f,lod(tg,.0525f),true,q);cg=mix(cg,V(q)*V(1.04f,1.f,.9f),.4f);
        w->tx[td].at(x*.3f,z*.3f,lod(td,.3f),true,q);V cd(q);w->tx[td].at(x*.071f+.2f,z*.071f,lod(td,.071f),true,q);cd=sat(mix(cd,V(q),.35f),.62f)*V(1.02f,1.0f,.92f);
        w->tx[ts].at(x*.27f,z*.27f,lod(ts,.27f),true,q);V cs2=V(q)*V(.8f,.8f,.78f);V an(fabsf(S.n.x),0,fabsf(S.n.z));float bz=an.x/(an.x+an.z+1e-4f);w->tx[tr].at(x*.1f,-y*.13f,lod(tr,.13f),true,q);w->tx[tr].at(z*.1f,-y*.13f,lod(tr,.13f),true,r);V cr=mix(V(q),V(r),bz)*V(.95f,.92f,.93f);
        float n1=noise(V(x*1.7f,3,z*1.7f))+.5f*noise(V(x*5.3f,7,z*5.3f));float dl=(cg.x+cg.y+cg.z)*.33f;float wr=ss(.3f,.6f,sp.y+(dl-.2f)*.5f),wd=ss(.30f,.62f,sp.x+(dl-.2f)*.9f+n1*.22f),wsa=ss(.2f,.7f,sp.z);V tc=mix(mix(mix(cg*V(.85f,.85f,.8f),cs2,wsa),cd,wd*(1-wsa)),cr,wr);S.alb=tc*gc;S.rough=mix(.92f,.8f,wd);S.spec=.03f;
        float wl=m.x[0]>0?-99.f:g1(w,w->gwl,1,0,x,z);float wet=ss(wl+.16f,wl+.02f,y);if(wl>-50){S.alb=S.alb*(1-.45f*wet);S.rough=mix(S.rough,.28f,wet);}if(s.wet>0){S.rough=mix(S.rough,.45f,s.wet*wd);S.alb=S.alb*(1-.25f*s.wet*wd);}break;}
    case M_GRASS:{S.thin=true;S.alb=S.alb*(.94f+.12f*h.uv[1]);if(s.wet>0){S.rough=mix(m.rough,.20f,s.wet);S.spec=.05f;}S.tr=S.alb*V(1.45f,1.50f,.50f)*m.trans;break;}
    case M_LEAF:case M_FERN:case M_NEEDLE:{S.thin=true;if(m.map>=0){w->tx[m.map].at(h.uv[0],h.uv[1],3.f+ext,true,q);S.alb=S.alb*V(q);}S.tr=S.alb*V(1.35f,1.40f,.45f)*m.trans;break;}
    case M_FLOWER:{S.thin=true;S.tr=S.alb*m.trans;break;}
    case M_BARK:{w->tx[m.map].at(h.uv[0],h.uv[1],lod(m.map,m.uvd),true,q);S.alb=S.alb*V(q);if(m.bump>0&&ext<=0){V T,B;tangents(w,h,T,B);float e=1.5f/w->tx[m.map].w,L=max(lod(m.map,m.uvd),0.f);e*=powf(2,L);w->tx[m.map].at(h.uv[0]+e,h.uv[1],L,true,r);w->tx[m.map].at(h.uv[0],h.uv[1]+e,L,true,b);float a0=lum(V(q));S.n=unit(S.n+T*((a0-lum(V(r)))*m.bump)+B*((a0-lum(V(b)))*m.bump));}
        float up=ss(.15f,.8f,S.n.y+.35f*noise(h.p*3.1f)+.25f*noise(h.p*9.f));S.alb=mix(S.alb,V(.12f,.17f,.035f),up*m.x[0]);break;}
    case M_STONE:{if(ext<=0&&h.t<14){float f=1-ss(5.f,14.f,h.t);V p=h.p;V g(noise(p*61.f),noise(p*61.f+V(9.1f)),noise(p*61.f+V(3.7f,20.f,1.f)));V g2(noise(p*170.f),noise(p*170.f+V(5.f)),noise(p*170.f+V(8.f)));S.n=unit(S.n+(g*.16f+g2*.13f)*(f*m.bump));S.alb=S.alb*(1+.16f*f*(g2.x+g.y));}if(m.x[0]>0){S.thin=true;S.tr=S.alb*m.trans;}break;}
    case M_PLAIN:{if(m.map>=0){w->tx[m.map].at(h.uv[0],h.uv[1],lod(m.map,m.uvd),true,q);S.alb=S.alb*V(q);}if(m.trans>0){S.thin=true;S.tr=S.alb*m.trans;}break;}
    case M_CUT:{w->tx[m.map].at(h.uv[0],h.uv[1],lod(m.map,m.uvd),true,q,true);S.alb=S.alb*V(q);S.thin=true;S.tr=S.alb*m.trans;break;}
    case M_CARD:{ // a photograph of a tree: its colours, and which way every spot faced when it was taken. tint[3] = how the tree is turned
        w->tx[m.map].at(h.uv[0],h.uv[1],0.f,true,q,true);S.alb=V(q)*tint;w->tx[m.nrm].at(h.uv[0],h.uv[1],0.f,false,b,true);V n(b[0]*2-1,b[1]*2-1,b[2]*2-1);float c=cosf(h.tint[3]),si=sinf(h.tint[3]);S.n=unit(V(n.x*c+n.z*si,n.y,-n.x*si+n.z*c));S.thin=true;S.tr=S.alb*.30f;S.kind=M_CARD;break;}
    case M_SKIN:case M_BUG:{w->tx[m.map].at(h.uv[0],1-h.uv[1],lod(m.map,m.uvd),true,q);S.alb=S.alb*V(q);w->tx[m.orm].at(h.uv[0],1-h.uv[1],lod(m.orm,m.uvd),false,r);S.rough=min(max(r[1],.12f),1.f);float metal=r[2];
        if(m.nrm>=0&&ext<=0){V T,B;tangents(w,h,T,B);w->tx[m.nrm].at(h.uv[0],1-h.uv[1],lod(m.nrm,m.uvd),false,b);S.n=unit(T*((b[0]-.5f)*2*m.bump)+B*((b[1]-.5f)*2*m.bump)+S.n*max(b[2]*2-1,.25f));}
        S.spec=mix(.04f,.6f,metal);break;}
    case M_FUR:{float u=h.uv[0];S.alb=S.alb*mix(V(.80f),V(1.10f),u);S.tan=h.T;S.n=h.n;S.hv=h.v;S.rough=.35f;break;}
    case M_FALL:{float u=h.uv[0],v=h.uv[1],t=s.time;float a=noise(V(u*22.f,v*3.2f-t*2.4f,1))+.6f*noise(V(u*60.f,v*7.f-t*4.2f,5));float k=ss(-.35f,.45f,a);S.alb=mix(V(.30f,.52f,.56f),V(.90f,.95f,.97f),k);S.rough=.5f;S.thin=true;S.tr=S.alb*.4f;break;}
    case M_YARN:{S.n=ng;float a=h.uv[0];V p=h.p;float f=noise(p*V(420.f))*.5f+noise(p*V(900.f))*.35f;S.alb=S.alb*(1+.45f*f)*(.86f+.2f*sinf(a*3.1416f));S.rough=.95f;S.spec=.02f;S.n=unit(S.n+V(noise(p*600.f),noise(p*600.f+V(7.f)),noise(p*600.f+V(13.f)))*.35f);break;}
    case M_LID:{float e=ss(.90f,.955f,h.uv[1]);S.alb=S.alb*(.97f+.10f*noise(V(h.uv[0]*70.f,h.uv[1]*7.f,3)));S.alb=mix(S.alb,V(.020f,.010f,.008f),e);break;}
    case M_EYE:{ // the ball under the clear dome: white, a big dark brown pupil with warm light at its foot, a painted glint; seen a little deeper than the dome, as through glass
        V T,B;tangents(w,h,T,B);V Nn=S.n;float vz=max(dot(wo,Nn),.25f);float x=h.uv[0]-dot(wo,T)/vz*.10f,y=h.uv[1]-dot(wo,B)/vz*.07f;float sd=h.tint[0];(void)sd;x-=s.gaze[0];y-=s.gaze[1];float rx=x/.74f,ry=(y+.03f)/.84f,r=sqrtf(rx*rx+ry*ry);float R0=sqrtf(h.uv[0]*h.uv[0]+h.uv[1]*h.uv[1]);
        V wh=V(.78f,.75f,.71f)*(1-.40f*ss(.62f,1.f,R0))*(1-.45f*ss(.25f,.85f,h.uv[1]));V ir=mix(V(.028f,.0105f,.0060f),V(.125f,.047f,.017f),ss(-.05f,-.75f,ry)*(1-ss(.78f,.98f,r)));float a=atan2f(ry,rx);ir=ir*(1+.22f*noise(V(cosf(a)*7.f,sinf(a)*7.f,r*1.7f))*ss(.3f,.6f,r));float pu=ss(.50f,.42f,sqrtf(rx*rx+(ry-.05f)*(ry-.05f)));ir=mix(ir,V(.0065f,.0035f,.0035f),pu*.85f);ir=ir*(1-.55f*ss(.86f,1.f,r));S.alb=mix(ir,wh,ss(.96f,1.04f,r));
        float gx=(x-.22f)/.175f,gy=(y-.27f)/.175f,g1_=ss(1.12f,.80f,sqrtf(gx*gx+gy*gy));gx=(x+.20f)/.085f;gy=(y+.36f)/.085f;g1_=max(g1_,.55f*ss(1.2f,.7f,sqrtf(gx*gx+gy*gy)));S.alb=mix(S.alb,V(.93f),g1_);S.em=V(s.zen)*(g1_*.25f*s.skyk);S.rough=.5f;S.spec=.02f;S.coat=1.f;break;}
    case M_TOON:case M_TOONCUT:{ // the cartoon of 2002 knows two tones and no other light
        w->tx[m.map].at(h.uv[0],h.uv[1],0.f,true,q,true);float l=dot(h.n,V(s.sun));V c=V(q)*mix(V(.52f,.36f,.60f),V(1.f),ss(-.02f,.03f,l+.12f));S.em=unfilm(c,m.x[0]);S.alb=V(0.f);S.spec=0;S.rough=1;break;}
    case M_INK:{S.alb=V(.012f,.008f,.008f);S.spec=0;S.rough=1;break;}
    case M_GLOW:{S.alb=V(0.f);S.em=V(m.col)*m.x[0];S.spec=0;S.rough=1;break;}
    case M_SEED:{S.thin=true;S.tr=S.alb;S.em=S.alb*(V(s.fogc)*1.3f+V(s.hor)*.12f);break;}
    default:break;}
    if(h.t>22&&(m.kind==M_LEAF||m.kind==M_NEEDLE||m.kind==M_GRASS||m.kind==M_FERN)){float k=ss(22.f,95.f,h.t)*.62f;V u=unit(V(0,1.1f,0)+wo*.75f);if(dot(S.n,wo)<0)S.n=-S.n;S.n=unit(S.n*(1-k)+u*k);S.alb=S.alb*(1-k*.0f);}   // far leaves are smaller than a dot: what counts is how many of them face together
    if(m.kind!=M_FUR&&m.kind!=M_CARD){float c=dot(S.n,wo);if(c<.05f)S.n=unit(S.n+wo*(.06f-c));}
    S.alb=V(cl(S.alb.x),cl(S.alb.y),cl(S.alb.z));return S;}

static inline float ggx(float nh,float al){float a2=al*al,q=nh*nh*(a2-1)+1;return a2/(3.1416f*q*q);}
static inline float gauss(float x,float b){return expf(-x*x/(2*b*b))/(b*2.5066f);}
// one hair: a bright line where it mirrors, a coloured one from its far side, and light that comes through it when the sun is behind
static V hair(const Surf&S,V wo,V wi){V t=S.tan;float si=dot(t,wi),so=dot(t,wo);float ti=asinf(min(max(si,-1.f),1.f)),to=asinf(min(max(so,-1.f),1.f)),th=(ti+to)*.5f;V a=unit(wi-t*si),b=unit(wo-t*so);float cp=min(max(dot(a,b),-1.f),1.f),ch=sqrtf(max((1+cp)*.5f,0.f));float ci=sqrtf(max(1-si*si,0.f));
    float M1=gauss(th+.07f,.13f),M2=gauss(th-.035f,.10f),M3=gauss(th-.10f,.26f);V c=S.alb;V tt=V(sqrtf(c.x),sqrtf(c.y),sqrtf(c.z));V o(0.f);float ph=acosf(cp);
    o+=V(.055f*(.35f+.65f*sqrtf(lum(c))))*(M1*.25f*ch);o+=tt*(M2*.62f*gauss(3.1416f-ph,.50f));o+=tt*c*(M3*.05f*(1+.6f*cp));
    float nl=dot(S.n,wi);float wrap=cl((nl+.45f)/1.45f);o+=c*(.3183f*(.62f*wrap+.10f)*mix(1.f,ci,.35f));return o*1.f;}
static V lobe(const Surf&S,V wo,V wi){if(S.kind==M_FUR)return hair(S,wo,wi);float nl=dot(S.n,wi);if(nl<=0)return S.thin?S.tr*(-nl*.3183f):V(0.f);V d=S.alb*(nl*.3183f);V H=unit(wi+wo);float nh=cl(dot(S.n,H)),vh=cl(dot(wo,H)),nv=max(dot(S.n,wo),.06f),r=max(S.rough,.14f),al=r*r,F=fres(vh,S.spec),k=(r+1)*(r+1)/8,G=1/((nv*(1-k)+k)*(nl*(1-k)+k)*4);V sc=S.spec>.3f?S.alb:V(1.f);d+=sc*(min(ggx(nh,al)*F*G,S.thin?1.6f:40.f)*nl);if(S.coat>0)d+=V(min(ggx(nh,.035f)*fres(vh,.045f)*.25f,30.f)*nl*S.coat);return d;}
