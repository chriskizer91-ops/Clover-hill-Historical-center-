// The studio computer of 1997: light and shapes worked out beforehand, never in the console. A small ray caster.
#include <vector>
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <cfloat>
#define API extern "C" __attribute__((visibility("default")))
struct V3{float x,y,z;};static inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}static inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}static inline V3 operator*(V3 a,float k){return{a.x*k,a.y*k,a.z*k};}
static inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
struct Node{float lo[3],hi[3];int l,r,s,n;};
struct Scene{std::vector<V3>v;std::vector<int>ix,ord;std::vector<Node>nd;};
static int build(Scene&S,int s,int n,std::vector<V3>&c){Node d;for(int k=0;k<3;k++){d.lo[k]=FLT_MAX;d.hi[k]=-FLT_MAX;}
  for(int i=s;i<s+n;i++)for(int k=0;k<3;k++){float*p=&S.v[S.ix[S.ord[i]*3+k]].x;for(int a=0;a<3;a++){d.lo[a]=std::min(d.lo[a],p[a]);d.hi[a]=std::max(d.hi[a],p[a]);}}
  d.s=s;d.n=n;d.l=d.r=-1;int id=S.nd.size();S.nd.push_back(d);if(n>4){int a=0;float e=0;for(int k=0;k<3;k++)if(d.hi[k]-d.lo[k]>e){e=d.hi[k]-d.lo[k];a=k;}int m=s+n/2;
    std::nth_element(S.ord.begin()+s,S.ord.begin()+m,S.ord.begin()+s+n,[&](int p,int q){return (&c[p].x)[a]<(&c[q].x)[a];});int l=build(S,s,m-s,c),r=build(S,m,s+n-m,c);S.nd[id].l=l;S.nd[id].r=r;S.nd[id].n=0;}return id;}
API Scene*scene(const float*v,int nv,const int*ix,int nt){Scene*S=new Scene;S->v.assign((V3*)v,(V3*)v+nv);S->ix.assign(ix,ix+nt*3);S->ord.resize(nt);std::vector<V3>c(nt);for(int i=0;i<nt;i++){S->ord[i]=i;c[i]=(S->v[ix[i*3]]+S->v[ix[i*3+1]]+S->v[ix[i*3+2]])*(1/3.f);}if(nt)build(*S,0,nt,c);return S;}
API void scene_free(Scene*S){delete S;}
// far=0: nearest hit, far=1: farthest hit. returns t (or -1), triangle, two weights
static bool cast(const Scene&S,V3 o,V3 d,float tmin,float tmax,int far,float&T,int&tri,float&bu,float&bv){int st[128],sp=0;st[sp++]=0;bool hit=false;T=far?tmin:tmax;float id[3]={1/d.x,1/d.y,1/d.z};
  while(sp){const Node&n=S.nd[st[--sp]];float t0=tmin,t1=far?tmax:T;for(int a=0;a<3;a++){float x=(n.lo[a]-(&o.x)[a])*id[a],y=(n.hi[a]-(&o.x)[a])*id[a];if(x>y)std::swap(x,y);if(x>t0)t0=x;if(y<t1)t1=y;}if(t0>t1)continue;
    if(n.n){for(int i=n.s;i<n.s+n.n;i++){int q=S.ord[i];V3 a=S.v[S.ix[q*3]],e1=S.v[S.ix[q*3+1]]-a,e2=S.v[S.ix[q*3+2]]-a,p=cross(d,e2);float det=dot(e1,p);if(fabsf(det)<1e-12f)continue;float f=1/det;V3 s=o-a;float u=f*dot(s,p);if(u<-1e-5f||u>1.00001f)continue;V3 r=cross(s,e1);float v=f*dot(d,r);if(v<-1e-5f||u+v>1.00001f)continue;float t=f*dot(e2,r);
        if(t>tmin&&t<tmax&&(far?t>T:t<T)){T=t;tri=q;bu=u;bv=v;hit=true;}}}
    else{st[sp++]=n.l;st[sp++]=n.r;}}return hit;}
API void rays(const Scene*S,const float*o,const float*d,int n,float tmin,float tmax,int far,float*t,int*tri,float*uv){for(int i=0;i<n;i++){float T,u=0,v=0;int q=-1;bool h=cast(*S,*(V3*)(o+i*3),*(V3*)(d+i*3),tmin,tmax,far,T,q,u,v);t[i]=h?T:-1;tri[i]=h?q:-1;uv[i*2]=u;uv[i*2+1]=v;}}
