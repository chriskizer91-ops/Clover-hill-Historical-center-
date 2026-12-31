// Clover Hill followed by light: a path tracer for the hilltop. Embree finds what a ray meets, Open Image Denoise takes the grain away.
// What the newest games do, only with more time: few rays per dot, light bounced from thing to thing, a trained network against the grain,
// light worked out on a smaller picture and put onto sharp first looks at full size, mist in a grid of little boxes in front of the camera.
#include <embree4/rtcore.h>
#include <OpenImageDenoise/oidn.h>
#include <immintrin.h>
#include <cmath>
#include <cstring>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <thread>
#include <atomic>
#include <functional>
#include <algorithm>
#include <chrono>
using std::vector;using std::min;using std::max;
struct V{float x,y,z;V(){}V(float a,float b,float c):x(a),y(b),z(c){}explicit V(float a):x(a),y(a),z(a){}explicit V(const float*p):x(p[0]),y(p[1]),z(p[2]){}};
#define OP(o) static inline V operator o(V a,V b){return V(a.x o b.x,a.y o b.y,a.z o b.z);} static inline V operator o(V a,float k){return V(a.x o k,a.y o k,a.z o k);}
OP(+)OP(-)OP(*)OP(/)
static inline V&operator+=(V&a,V b){a=a+b;return a;}
static inline V operator-(V a){return V(-a.x,-a.y,-a.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(V a){return sqrtf(dot(a,a));}
static inline V unit(V a){return a*(1.f/(len(a)+1e-20f));}
static inline V mix(V a,V b,float k){return a*(1-k)+b*k;}static inline float mix(float a,float b,float k){return a*(1-k)+b*k;}
static inline float cl(float x){return min(max(x,0.f),1.f);}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float mx(V a){return max(a.x,max(a.y,a.z));}static inline float lum(V a){return .2126f*a.x+.7152f*a.y+.0722f*a.z;}
static inline V vexp(V a){return V(expf(a.x),expf(a.y),expf(a.z));}static inline V vpow(V a,float p){return V(powf(max(a.x,0.f),p),powf(max(a.y,0.f),p),powf(max(a.z,0.f),p));}
static inline uint32_t hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=0x7feb352du;return h^(h>>15);}
static inline float h01(uint32_t h){return (h&0xffffff)*(1.f/16777216.f);}
static inline float gr(uint32_t h,float x,float y,float z){h&=15;float u=h<8?x:y,v=h<4?y:(h==12||h==14)?x:z;return((h&1)?-u:u)+((h&2)?-v:v);}
static float noise(V p){int X=(int)floorf(p.x),Y=(int)floorf(p.y),Z=(int)floorf(p.z);float x=p.x-X,y=p.y-Y,z=p.z-Z,u=x*x*x*(x*(x*6-15)+10),v=y*y*y*(y*(y*6-15)+10),w=z*z*z*(z*(z*6-15)+10);
    #define G(i,j,k) gr(hs(X+i,Y+j,Z+k),x-i,y-j,z-k)
    float a=G(0,0,0)+(G(1,0,0)-G(0,0,0))*u,b=G(0,1,0)+(G(1,1,0)-G(0,1,0))*u,c=G(0,0,1)+(G(1,0,1)-G(0,0,1))*u,d=G(0,1,1)+(G(1,1,1)-G(0,1,1))*u;
    #undef G
    a+=(b-a)*v;c+=(d-c)*v;return a+(c-a)*w;}
static float fbm(V p,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*noise(p);p=p*2.03f+V(17.1f,3.7f,9.2f);a*=.5f;}return s;}
static inline uint64_t mixs(uint64_t z){z=(z^(z>>30))*0xBF58476D1CE4E5B9ull;z=(z^(z>>27))*0x94D049BB133111EBull;return z^(z>>31);}
struct Rng{uint64_t s;uint32_t n(){s=s*6364136223846793005ull+1442695040888963407ull;uint32_t x=((s>>18)^s)>>27,r=s>>59;return(x>>r)|(x<<((-r)&31));}float f(){return (n()>>8)*(1.f/16777216.f);}};
static inline void frame(V n,V&u,V&v){V t=fabsf(n.x)>.5f?V(0,1,0):V(1,0,0);u=unit(cross(t,n));v=cross(n,u);}
static inline V around(V n,float r1,float r2){float a=6.2831853f*r1,r=sqrtf(r2);V u,v;frame(n,u,v);return unit(u*(cosf(a)*r)+v*(sinf(a)*r)+n*sqrtf(max(0.f,1-r2)));}
static inline float hg(float c,float g){float q=1+g*g-2*g*c;return (1-g*g)/(12.566f*q*sqrtf(q));}
static inline V refl(V d,V n){return d-n*(2*dot(d,n));}
static inline bool refr(V d,V n,float eta,V&o){float c=-dot(d,n),k=1-eta*eta*(1-c*c);if(k<0)return false;o=unit(d*eta+n*(eta*c-sqrtf(k)));return true;}
static inline float fres(float c,float f0){float q=1-cl(c),q2=q*q;return f0+(1-f0)*q2*q2*q;}
// ------------------------------------------------------------------ paintings
static float LIN[256];
struct Tex{int w=0,h=0,n=0;vector<vector<uint8_t>>m;
    void make(int W,int H,const uint8_t*p){w=W;h=H;m.clear();m.emplace_back(p,p+(size_t)W*H*4);int a=W,b=H;while(a>4&&b>4){const vector<uint8_t>&s=m.back();int c=a/2,d=b/2;vector<uint8_t>o((size_t)c*d*4);for(int y=0;y<d;y++)for(int x=0;x<c;x++){const uint8_t*q[4]={&s[((size_t)(2*y)*a+2*x)*4],&s[((size_t)(2*y)*a+2*x+1)*4],&s[((size_t)(2*y+1)*a+2*x)*4],&s[((size_t)(2*y+1)*a+2*x+1)*4]};int A=q[0][3]+q[1][3]+q[2][3]+q[3][3];for(int k=0;k<3;k++)o[(size_t)(y*c+x)*4+k]=A?(q[0][k]*q[0][3]+q[1][k]*q[1][3]+q[2][k]*q[2][3]+q[3][k]*q[3][3]+A/2)/A:(q[0][k]+q[1][k]+q[2][k]+q[3][k]+2)/4;o[(size_t)(y*c+x)*4+3]=(A+2)/4;}m.push_back(std::move(o));a=c;b=d;}n=m.size();}
    void one(float u,float v,int L,bool lin,float*o,bool clampv)const{int W=max(w>>L,1),H=max(h>>L,1);u=(u-floorf(u))*W-.5f;v=clampv?min(max(v,0.f),.99999f)*H-.5f:(v-floorf(v))*H-.5f;int x=(int)floorf(u),y=(int)floorf(v);float a=u-x,b=v-y;int x0=(x+W)%W,x1=(x+1)%W,y0,y1;if(clampv){y0=min(max(y,0),H-1);y1=min(max(y+1,0),H-1);}else{y0=(y+H)%H;y1=(y+1)%H;}const uint8_t*d=m[L].data(),*p=d+4*((size_t)y0*W+x0),*q=d+4*((size_t)y0*W+x1),*r=d+4*((size_t)y1*W+x0),*s=d+4*((size_t)y1*W+x1);float A=(1-a)*(1-b),B=a*(1-b),C=(1-a)*b,D=a*b;if(lin)for(int k=0;k<3;k++)o[k]=LIN[p[k]]*A+LIN[q[k]]*B+LIN[r[k]]*C+LIN[s[k]]*D;else for(int k=0;k<3;k++)o[k]=(p[k]*A+q[k]*B+r[k]*C+s[k]*D)*(1/255.f);o[3]=(p[3]*A+q[3]*B+r[3]*C+s[3]*D)*(1/255.f);}
    void at(float u,float v,float lod,bool lin,float*o,bool clampv=false)const{lod=min(max(lod,0.f),n-1.f);int L=(int)lod;float k=lod-L;one(u,v,L,lin,o,clampv);if(k>.05f&&L+1<n){float q[4];one(u,v,L+1,lin,q,clampv);for(int i=0;i<4;i++)o[i]=o[i]*(1-k)+q[i]*k;}}
    float alpha(float u,float v)const{if(u<0||v<0||u>=1||v>=1)return 0;u=u*w-.5f;v=v*h-.5f;int x=(int)floorf(u),y=(int)floorf(v);float a=u-x,b=v-y;int x0=max(x,0),x1=min(x+1,w-1),y0=max(y,0),y1=min(y+1,h-1);const uint8_t*d=m[0].data()+3;return ((d[4*((size_t)y0*w+x0)]*(1-a)+d[4*((size_t)y0*w+x1)]*a)*(1-b)+(d[4*((size_t)y1*w+x0)]*(1-a)+d[4*((size_t)y1*w+x1)]*a)*b)*(1/255.f);}};
// ------------------------------------------------------------------ things
enum{M_PLAIN,M_GROUND,M_GRASS,M_LEAF,M_NEEDLE,M_BARK,M_STONE,M_FERN,M_FLOWER,M_CARD,M_WATER,M_FALL,M_FUR,M_SKIN,M_EYE,M_BUG,M_CUT,M_TOON,M_GLOW,M_INK,M_SEED,M_YARN,M_LID,M_TOONCUT};
struct Mat{int kind,map,nrm,orm;float col[3];float rough,spec,trans,coat,bump,uvd;float x[4];};
struct Mesh{int type,mat,id=0;size_t nv=0,nf=0;vector<float>P,N,C,U;vector<uint32_t>F;int nu=0,nw=0;vector<uint8_t>G;vector<int16_t>GN;RTCGeometry g=0;RTCGeometry gfilter=0;vector<uint32_t>gb;};   // type 0 triangles, 1 a grid of corners, 2 hairs
struct Blas{RTCScene s;vector<int>mesh;};
struct Group{int n=0;vector<float>M;vector<uint32_t>ix;vector<float>tint;RTCGeometry g=0;int id=-1;int kind=0;vector<float>base,btint;vector<RTCScene>sc;float amp=0;int bl0=0,nd=0,nb=0,ns=0;float bstep=0;};   // tint: colour and one number of its own (4)
struct Set{float sun[3],sunc[3];float sunr;float zen[3],mid[3],hor[3],glow[3],gnd[3];float glowp;float sig,fogk,fogy,sig2,g,fognoise;float fogc[3];float time;float clampi;float lens;int clouds;float cloudc[3],cloudd[3];float mist[4];float mount[3];float mountk;float hillk;float wet;float ring[4];float ringc[3];float lid[2];float gaze[4];float eyec[12];float skyk;float cloudsh;float pad[8];};
struct Hit{float t;V p,ng,n;float u,v;int mat;int mesh;uint32_t prim;const float*tint;V col;float uv[2];float rough;V T,B;float ts;int inst;V lp;const float*X;};
struct World{RTCDevice dev;RTCScene top;vector<Mesh*>me;vector<Blas>bl;vector<Group*>gr;vector<Tex>tx;vector<Mat>mt;Set s;int T=3;OIDNDevice od=0;
    int gw=0,gh=0;float gx0=0,gz0=0,gst=.5f;vector<float>gcol,gspl,gdp,gwl; // the ground's own maps
    struct Cl{float az,el,w,h;int tx;float flip,far;};vector<Cl>cl;int tsky=-1,tmount=-1,thill=-1;
    vector<float>fr;int fx=0,fy=0,fz=0;float fnear=.4f,ffar=420.f;                                                                  // the mist boxes
};
static World*WW=0;
struct Ctx{RTCRayQueryContext c;V T[16];};
static void ident(float*M){memset(M,0,48);M[0]=M[4]=M[8]=1;}
static inline V xp(const float*M,V p){return V(M[0]*p.x+M[3]*p.y+M[6]*p.z+M[9],M[1]*p.x+M[4]*p.y+M[7]*p.z+M[10],M[2]*p.x+M[5]*p.y+M[8]*p.z+M[11]);}     // columns
static inline V xv(const float*M,V p){return V(M[0]*p.x+M[3]*p.y+M[6]*p.z,M[1]*p.x+M[4]*p.y+M[7]*p.z,M[2]*p.x+M[5]*p.y+M[8]*p.z);}
static inline V xn(const float*M,V n){V a(M[0],M[1],M[2]),b(M[3],M[4],M[5]),c(M[6],M[7],M[8]);V r=cross(b,c)*n.x+cross(c,a)*n.y+cross(a,b)*n.z;return dot(a,cross(b,c))<0?-r:r;}
// pictures with holes: a ray flies through where the painting is empty
static void f_cut(const RTCFilterFunctionNArguments*a){World*w=WW;const Mesh*m=(const Mesh*)a->geometryUserPtr;const Mat&q=w->mt[m->mat];unsigned N=a->N;for(unsigned i=0;i<N;i++){if(!a->valid[i])continue;const uint32_t*f=&m->F[(size_t)RTCHitN_primID(a->hit,N,i)*3];float u=RTCHitN_u(a->hit,N,i),v=RTCHitN_v(a->hit,N,i),k=1-u-v;const float*A=&m->U[f[0]*2],*B=&m->U[f[1]*2],*C=&m->U[f[2]*2];if(w->tx[q.map].alpha(A[0]*k+B[0]*u+C[0]*v,A[1]*k+B[1]*u+C[1]*v)<.5f)a->valid[i]=0;}}
// light on its way through fur loses a little at every hair
static void f_fur(const RTCFilterFunctionNArguments*a){Ctx*c=(Ctx*)a->context;const Mesh*m=(const Mesh*)a->geometryUserPtr;unsigned N=a->N;for(unsigned i=0;i<N;i++){if(!a->valid[i])continue;const float*C=&m->C[(size_t)RTCHitN_primID(a->hit,N,i)*3];V&T=c->T[RTCRayN_id(a->ray,N,i)&15];T=T*V(.42f+.50f*sqrtf(C[0]),.38f+.50f*sqrtf(C[1]),.34f+.50f*sqrtf(C[2]));if(mx(T)>.05f)a->valid[i]=0;}}
// Pip changes: under the rising line he is the new one, above it still the drawing
static inline float cutline(const Set&s,V p){float a=atan2f(p.x-s.pad[2],p.z-s.pad[3]);return s.pad[1]+.010f*sinf(a*7.f+s.time*9.f)+.007f*sinf(a*13.f-s.time*13.f);}
static inline V where(const RTCFilterFunctionNArguments*a,unsigned i){unsigned N=a->N;float t=RTCRayN_tfar(a->ray,N,i);return V(RTCRayN_org_x(a->ray,N,i)+RTCRayN_dir_x(a->ray,N,i)*t,RTCRayN_org_y(a->ray,N,i)+RTCRayN_dir_y(a->ray,N,i)*t,RTCRayN_org_z(a->ray,N,i)+RTCRayN_dir_z(a->ray,N,i)*t);}
static void f_new(const RTCFilterFunctionNArguments*a){const Set&s=WW->s;if(s.pad[0]<=0)return;for(unsigned i=0;i<a->N;i++)if(a->valid[i]){V p=where(a,i);if(p.y>cutline(s,p))a->valid[i]=0;}}
static void f_newfur(const RTCFilterFunctionNArguments*a){if(WW->s.pad[0]>0)f_new(a);f_fur(a);}
static void f_old(const RTCFilterFunctionNArguments*a){const Set&s=WW->s;for(unsigned i=0;i<a->N;i++)if(a->valid[i]){V p=where(a,i);if(p.y<cutline(s,p))a->valid[i]=0;}}
static void f_oldcut(const RTCFilterFunctionNArguments*a){f_cut(a);f_old(a);}
static void f_ink(const RTCFilterFunctionNArguments*a){unsigned N=a->N;for(unsigned i=0;i<N;i++)if(a->valid[i]&&RTCHitN_Ng_x(a->hit,N,i)*RTCRayN_dir_x(a->ray,N,i)+RTCHitN_Ng_y(a->hit,N,i)*RTCRayN_dir_y(a->ray,N,i)+RTCHitN_Ng_z(a->hit,N,i)*RTCRayN_dir_z(a->ray,N,i)<0)a->valid[i]=0;f_old(a);}
extern "C"{
int hill_setsize(){return sizeof(Set);}int hill_matsize(){return sizeof(Mat);}
World*hill_new(int threads){for(int i=0;i<256;i++){float x=i/255.f;LIN[i]=x<=.04045f?x/12.92f:powf((x+.055f)/1.055f,2.4f);}World*w=new World;char c[64];snprintf(c,64,"threads=%d,set_affinity=0",threads);w->T=threads;w->dev=rtcNewDevice(c);w->top=rtcNewScene(w->dev);rtcSetSceneFlags(w->top,RTC_SCENE_FLAG_NONE);memset(&w->s,0,sizeof(Set));WW=w;return w;}
int hill_tex(World*w,int W,int H,const uint8_t*p){w->tx.emplace_back();w->tx.back().make(W,H,p);return w->tx.size()-1;}
int hill_mat(World*w,const Mat*m){w->mt.push_back(*m);return w->mt.size()-1;}
void hill_setmat(World*w,int i,const Mat*m){w->mt[i]=*m;}
void hill_set(World*w,const Set*s){w->s=*s;}
static int addmesh(World*w,Mesh*m){m->id=w->me.size();w->me.push_back(m);return m->id;}
int hill_mesh(World*w,int mat,int nv,const float*P,const float*N,const float*C,const float*U,int nf,const uint32_t*F){Mesh*m=new Mesh;m->type=0;m->mat=mat;m->nv=nv;m->nf=nf;m->P.assign(P,P+(size_t)nv*3);m->P.resize((size_t)nv*3+4);if(N)m->N.assign(N,N+(size_t)nv*3);if(C)m->C.assign(C,C+(size_t)nv*3);if(U)m->U.assign(U,U+(size_t)nv*2);m->F.assign(F,F+(size_t)nf*3);return addmesh(w,m);}
// a sculpt: rows x columns corners, one colour and shine for each
int hill_grid(World*w,int mat,int nw,int nu,const float*P,const uint8_t*G,int flip){Mesh*m=new Mesh;m->type=1;m->mat=mat;m->nu=nu;m->nw=nw;m->nv=(size_t)nu*nw;m->P.assign(P,P+m->nv*3);m->P.resize(m->nv*3+4);if(G)m->G.assign(G,G+m->nv*4);m->GN.resize(m->nv*3);
    auto at=[&](int j,int i){return V(&m->P[((size_t)j*nu+i)*3]);};bool wr=len(at(nw/2,0)-at(nw/2,nu-1))<1e-6f;
    for(int j=0;j<nw;j++)for(int i=0;i<nu;i++){V a=i?at(j,i-1):wr?at(j,nu-2):at(j,0),b=i<nu-1?at(j,i+1):wr?at(j,1):at(j,nu-1),c=at(max(j-1,0),i),d=at(min(j+1,nw-1),i);V n=unit(cross(b-a,d-c))*(flip?-32700.f:32700.f);int16_t*q=&m->GN[((size_t)j*nu+i)*3];q[0]=n.x;q[1]=n.y;q[2]=n.z;}
    return addmesh(w,m);}
void hill_gridnormals(World*w,int id,int16_t*o){memcpy(o,w->me[id]->GN.data(),w->me[id]->GN.size()*2);}
// hairs: 4 control points (x y z half-width) each, one colour each, and the way the skin under them faces
int hill_hairs(World*w,int mat,int n){Mesh*m=new Mesh;m->type=2;m->mat=mat;m->nf=n;m->P.resize((size_t)n*16+16);m->N.resize((size_t)n*3);m->C.resize((size_t)n*3);m->F.resize(n);for(int i=0;i<n;i++)m->F[i]=i*4;return addmesh(w,m);}
void hill_sethairs(World*w,int id,const float*P,const float*N,const float*C){Mesh*m=w->me[id];memcpy(m->P.data(),P,m->nf*64);memcpy(m->N.data(),N,m->nf*12);if(C)memcpy(m->C.data(),C,m->nf*12);if(m->g){rtcUpdateGeometryBuffer(m->g,RTC_BUFFER_TYPE_VERTEX,0);rtcCommitGeometry(m->g);}}
void hill_setmesh(World*w,int id,const float*P,const float*N){Mesh*m=w->me[id];memcpy(m->P.data(),P,m->nv*12);if(N&&m->N.size())memcpy(m->N.data(),N,m->nv*12);if(m->g){rtcUpdateGeometryBuffer(m->g,RTC_BUFFER_TYPE_VERTEX,0);rtcCommitGeometry(m->g);}}
// every hair follows the bit of skin it grows from: its bends are kept in the frame of that triangle: along its first edge, across it, and out of the skin
void hill_fur(World*w,int id,int n,const float*P,const float*N,const uint32_t*T,const uint32_t*tri,const float*b,const float*p0,const float*p1,const float*p2,const float*p3,const float*wd,const float*ph,const float*L,const float*col,float t,float breeze,float k){Mesh*m=w->me[id];memcpy(m->C.data(),col,(size_t)n*12);vector<std::thread>th;for(int q=0;q<w->T;q++)th.emplace_back([&,q]{for(size_t i=(size_t)n*q/w->T;i<(size_t)n*(q+1)/w->T;i++){const uint32_t*f=T+(size_t)tri[i]*3;V a(P+f[0]*3),e1=V(P+f[1]*3)-a,e2=V(P+f[2]*3)-a;float u=b[i*2],v=b[i*2+1];V nn=unit(V(N+f[0]*3)*(1-u-v)+V(N+f[1]*3)*u+V(N+f[2]*3)*v),r=a+e1*u+e2*v;V tx=unit(e1-nn*dot(e1,nn)),ty=cross(nn,tx);auto at=[&](const float*c){return tx*c[0]+ty*c[1]+nn*c[2];};V A=p0?r+at(p0+i*3):r-nn*.0015f,B=at(p1+i*3)*k,C=at(p2+i*3)*k,E=at(p3+i*3)*k;
        if(breeze>0){float g=.6f*sinf(r.x*9.f+r.y*7.f-t*3.1f+r.z*5.f)+.4f*sinf(r.x*23.f-r.y*17.f-t*5.3f+ph[i]*2.f)+.35f*sinf(t*7.7f+ph[i]*6.28f);V D(.85f,.10f,.40f);D=D-nn*min(dot(D,nn),0.f);float s=L[i]*breeze*(.10f+.13f*g);C+=D*(s*.35f);E+=D*s;}
        B=r+B;C=r+C;E=r+E;float*o=&m->P[i*16];const float*z=wd+i*4;V q4[4]={A,B,C,E};for(int e=0;e<4;e++){o[e*4]=q4[e].x;o[e*4+1]=q4[e].y;o[e*4+2]=q4[e].z;o[e*4+3]=z[e];}float*nq=&m->N[i*3];nq[0]=nn.x;nq[1]=nn.y;nq[2]=nn.z;}});for(auto&x:th)x.join();if(m->g){rtcUpdateGeometryBuffer(m->g,RTC_BUFFER_TYPE_VERTEX,0);rtcCommitGeometry(m->g);}}
int hill_blas(World*w,int n,const int*mesh,int moves){Blas b;b.s=rtcNewScene(w->dev);if(moves&&moves!=3)rtcSetSceneFlags(b.s,RTC_SCENE_FLAG_DYNAMIC);rtcSetSceneBuildQuality(b.s,moves==2?RTC_BUILD_QUALITY_LOW:moves?RTC_BUILD_QUALITY_MEDIUM:RTC_BUILD_QUALITY_MEDIUM);
    for(int i=0;i<n;i++){Mesh*m=w->me[mesh[i]];int kind=w->mt[m->mat].kind;RTCGeometry g;
        if(m->type==0){g=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,m->P.data(),0,12,m->nv);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,m->F.data(),0,12,m->nf);if(kind==M_CARD||kind==M_CUT){rtcSetGeometryIntersectFilterFunction(g,f_cut);rtcSetGeometryOccludedFilterFunction(g,f_cut);}}
        else if(m->type==1){g=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_GRID);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,m->P.data(),0,12,m->nv);struct GR{unsigned a,b;unsigned short c,d;};GR*q=(GR*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_GRID,0,RTC_FORMAT_GRID,sizeof(GR),1);q->a=0;q->b=m->nu;q->c=m->nu;q->d=m->nw;}
        else{g=rtcNewGeometry(w->dev,kind==M_YARN?RTC_GEOMETRY_TYPE_ROUND_BEZIER_CURVE:RTC_GEOMETRY_TYPE_FLAT_BEZIER_CURVE);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT4,m->P.data(),0,16,m->nf*4);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT,m->F.data(),0,4,m->nf);if(kind!=M_YARN){rtcSetGeometryTessellationRate(g,3);rtcSetGeometryOccludedFilterFunction(g,f_fur);}}
        if(moves){if(kind==M_FUR){rtcSetGeometryIntersectFilterFunction(g,f_new);rtcSetGeometryOccludedFilterFunction(g,f_newfur);}else{auto q=kind==M_TOON?f_old:kind==M_TOONCUT?f_oldcut:kind==M_INK?f_ink:f_new;rtcSetGeometryIntersectFilterFunction(g,q);rtcSetGeometryOccludedFilterFunction(g,q);}}rtcSetGeometryUserData(g,m);if(moves)rtcSetGeometryBuildQuality(g,moves==3?RTC_BUILD_QUALITY_MEDIUM:moves==2?RTC_BUILD_QUALITY_LOW:RTC_BUILD_QUALITY_REFIT);rtcSetGeometryMask(g,kind==M_WATER||kind==M_FALL?2:kind==M_FUR?4:kind==M_GLOW||kind==M_INK||kind==M_SEED?8:1);rtcCommitGeometry(g);rtcAttachGeometryByID(b.s,g,i);m->g=g;b.mesh.push_back(mesh[i]);}
    rtcCommitScene(b.s);w->bl.push_back(b);return w->bl.size()-1;}
void hill_reblas(World*w,int b){rtcCommitScene(w->bl[b].s);}
// a crowd: n copies, each with its own place (3 columns and a position), model and tint (colour, own number)
int hill_group(World*w){Group*g=new Group;g->id=w->gr.size();w->gr.push_back(g);return g->id;}
void hill_crowd(World*w,int id,int n,const float*M,const uint32_t*ix,const float*tint){Group*g=w->gr[id];if(g->g){rtcDetachGeometry(w->top,id);rtcReleaseGeometry(g->g);g->g=0;}g->n=n;if(!n)return;g->M.assign(M,M+(size_t)n*12);g->ix.assign(ix,ix+n);if(tint)g->tint.assign(tint,tint+(size_t)n*4);else if(g->tint.size()!=(size_t)n*4)g->tint.assign((size_t)n*4,1.f);
    g->sc.clear();for(auto&b:w->bl)g->sc.push_back(b.s);bool fresh=!g->g;if(fresh)g->g=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_INSTANCE_ARRAY);rtcSetGeometryInstancedScenes(g->g,g->sc.data(),g->sc.size());rtcSetGeometryTimeStepCount(g->g,1);g->M.resize((size_t)n*12+4);g->ix.resize(n+4);
    rtcSetSharedGeometryBuffer(g->g,RTC_BUFFER_TYPE_TRANSFORM,0,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,g->M.data(),0,48,n);rtcSetSharedGeometryBuffer(g->g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT,g->ix.data(),0,4,n);rtcUpdateGeometryBuffer(g->g,RTC_BUFFER_TYPE_TRANSFORM,0);rtcUpdateGeometryBuffer(g->g,RTC_BUFFER_TYPE_INDEX,0);rtcCommitGeometry(g->g);if(fresh)rtcAttachGeometryByID(w->top,g->g,id);}
void hill_show(World*w,int id,int on){Group*g=w->gr[id];if(!g->g)return;if(on)rtcEnableGeometry(g->g);else rtcDisableGeometry(g->g);rtcCommitGeometry(g->g);}
void hill_commit(World*w){rtcCommitScene(w->top);}
// the meadow: base holds for every clump its game matrix (12), shape number, wind strength. models: ns shapes x nd directions x nb bends, from blas bl0
void hill_meadow(World*w,int id,int n,const float*base,const float*tint,int bl0,int ns,int nd,int nb,float bstep){Group*g=w->gr[id];g->kind=1;g->n=0;g->base.assign(base,base+(size_t)n*14);g->btint.assign(tint,tint+(size_t)n*4);g->bl0=bl0;g->ns=ns;g->nd=nd;g->nb=nb;g->bstep=bstep;g->amp=n;}
static inline float gust(float x,float z,float t){return sinf(x*.21f+z*.13f-t*1.4f)*.6f+sinf(-x*.37f+z*.52f+t*2.1f)*.28f+sinf(x*1.9f+z*2.3f+t*3.7f)*.1f;}
// near the camera (closer than nr) every blade is put into one common mesh instead of being a copy: rays that skim through grass find their way three times as fast
int hill_wind(World*w,int id,float t,float ampl,const float*eye,float nr,int nearmesh,int nearblas,const float*press){Group*g=w->gr[id];int n=(int)g->amp;vector<float>M((size_t)n*12),TT((size_t)n*4);vector<uint32_t>ix(n);vector<vector<int>>nearl(w->T);vector<int>cnt(w->T,0);vector<std::thread>th;Mesh*nm=nearmesh>=0?w->me[nearmesh]:0;
    for(int q=0;q<w->T;q++)th.emplace_back([&,q]{int i0=(size_t)n*q/w->T,o=i0;for(int i=i0;i<(int)((size_t)n*(q+1)/w->T);i++){const float*b=&g->base[(size_t)i*14];if(nm){float dx=b[9]-eye[0],dz=b[11]-eye[2],dy=b[10]-eye[1];if(dx*dx+dz*dz+dy*dy<nr*nr){nearl[q].push_back(i);continue;}}float*m=&M[(size_t)o*12];memcpy(m,b,48);memcpy(&TT[(size_t)o*4],&g->btint[(size_t)i*4],16);float s=(gust(b[9],b[11],t)+.35f)*b[13]*ampl;V D(.85f*s,0,.4f*s);   // the same wind as in the game
            // that push seen from inside the clump
            V a(b),c(b+3),e(b+6);float det=dot(a,cross(c,e));float lx=dot(D,cross(c,e))/det,lz=dot(D,cross(a,c))/det;
            float L=sqrtf(lx*lx+lz*lz),an=atan2f(lz,lx);int di=(int)floorf(an/6.2831853f*g->nd+.5f+g->nd)%g->nd;int bi=min((int)(L/g->bstep+.5f),g->nb-1);float qa=di*6.2831853f/g->nd,ql=bi*g->bstep;float rx=(lx-cosf(qa)*ql)*.82f,rz=(lz-sinf(qa)*ql)*.82f;   // what the ready-made bends miss is added as a lean
            for(int k=0;k<3;k++)m[3+k]+=m[k]*rx+m[6+k]*rz;ix[o]=g->bl0+((int)b[12]*g->nd+di)*g->nb+bi;o++;}cnt[q]=o-i0;});for(auto&x:th)x.join();th.clear();
    int o=0;for(int q=0;q<w->T;q++){int i0=(size_t)n*q/w->T;if(o!=i0){memmove(&M[(size_t)o*12],&M[(size_t)i0*12],(size_t)cnt[q]*48);memmove(&TT[(size_t)o*4],&TT[(size_t)i0*4],(size_t)cnt[q]*16);memmove(&ix[o],&ix[i0],(size_t)cnt[q]*4);}o+=cnt[q];}
    if(nm){vector<int>L;for(auto&l:nearl)L.insert(L.end(),l.begin(),l.end());const Mesh*z=w->me[w->bl[g->bl0].mesh[0]];size_t nv=z->nv,nf=z->nf,m=L.size();nm->nv=m*nv;nm->nf=m*nf;nm->P.resize(nm->nv*3+4);nm->N.resize(nm->nv*3+4);nm->C.resize(nm->nv*3+4);nm->U.resize(nm->nv*2+4);nm->F.resize(nm->nf*3+4);
        for(int q=0;q<w->T;q++)th.emplace_back([&,q]{for(size_t j=m*q/w->T;j<m*(q+1)/w->T;j++){int i=L[j];const float*b=&g->base[(size_t)i*14],*c=&g->btint[(size_t)i*4];const Mesh*z=w->me[w->bl[g->bl0+(int)b[12]*g->nd*g->nb].mesh[0]];float*P=&nm->P[j*nv*3],*N=&nm->N[j*nv*3],*C=&nm->C[j*nv*3],*U=&nm->U[j*nv*2];uint32_t*F=&nm->F[j*nf*3];
                for(size_t k=0;k<nv;k++){V p(&z->P[k*3]);V x=xp(b,p);float s=(gust(x.x,x.z,t)+.35f)*b[13]*ampl*p.y*p.y;V nn=unit(xn(b,V(&z->N[k*3])));x.x+=.85f*s;x.z+=.4f*s;x.y-=.35f*s*s/max(p.y*b[4],.05f);if(press&&press[2]>0){float dx=x.x-press[0],dz=x.z-press[1],r=sqrtf(dx*dx+dz*dz)+1e-4f,q=r/press[2];if(q<1.3f){float e=ss(1.3f,.55f,q),h=x.y-b[10];x.x+=dx/r*h*.75f*e;x.z+=dz/r*h*.75f*e;x.y=b[10]+h*(1-.78f*e);}}   // where he stands the grass is pressed down
P[k*3]=x.x;P[k*3+1]=x.y;P[k*3+2]=x.z;N[k*3]=nn.x;N[k*3+1]=nn.y;N[k*3+2]=nn.z;for(int e=0;e<3;e++)C[k*3+e]=z->C[k*3+e]*c[e];U[k*2]=z->U[k*2];U[k*2+1]=z->U[k*2+1];}
                for(size_t k=0;k<nf*3;k++)F[k]=z->F[k]+j*nv;}});for(auto&x:th)x.join();
        Blas&B=w->bl[nearblas];if(nm->g){rtcDetachGeometry(B.s,0);nm->g=0;}if(nm->nf){RTCGeometry G=rtcNewGeometry(w->dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,nm->P.data(),0,12,nm->nv);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,nm->F.data(),0,12,nm->nf);rtcSetGeometryUserData(G,nm);rtcSetGeometryMask(G,1);rtcCommitGeometry(G);rtcAttachGeometryByID(B.s,G,0);rtcReleaseGeometry(G);nm->g=G;}rtcCommitScene(B.s);}
    hill_crowd(w,id,o,M.data(),ix.data(),TT.data());size_t mm=nm?nm->nv/w->me[w->bl[g->bl0].mesh[0]]->nv:0;return o+(int)mm;}
void hill_ground(World*w,int W,int H,float x0,float z0,float st,const float*col,const float*spl,const float*dp,const float*wl){w->gw=W;w->gh=H;w->gx0=x0;w->gz0=z0;w->gst=st;size_t n=(size_t)W*H;w->gcol.assign(col,col+n*3);w->gspl.assign(spl,spl+n*3);w->gdp.assign(dp,dp+n);w->gwl.assign(wl,wl+n);}
void hill_sky(World*w,int sky,int mount,int hill,int nc,const float*c){w->tsky=sky;w->tmount=mount;w->thill=hill;w->cl.clear();for(int i=0;i<nc;i++){const float*q=c+i*7;w->cl.push_back({q[0],q[1],q[2],q[3],(int)q[4],q[5],q[6]});}}
}
static inline float g1(const World*w,const vector<float>&A,int c,int k,float x,float z){float u=min(max((x-w->gx0)/w->gst,0.f),w->gw-1.001f),v=min(max((w->gz0-z)/w->gst,0.f),w->gh-1.001f);int i=(int)u,j=(int)v;float a=u-i,b=v-j;size_t o=((size_t)j*w->gw+i);auto g=[&](size_t q){return A[q*c+k];};return (g(o)*(1-a)+g(o+1)*a)*(1-b)+(g(o+w->gw)*(1-a)+g(o+w->gw+1)*a)*b;}
#include "sky.h"
#include "surf.h"
#include "light.h"
