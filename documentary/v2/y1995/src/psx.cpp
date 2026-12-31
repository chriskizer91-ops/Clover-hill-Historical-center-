// A software copy of the two graphics chips of the first PlayStation.
//   GTE  the geometry chip: 16-bit corners, 1.3.12 matrices, the UNR division table, whole-pixel results
//   GPU  the drawing chip: 1 MB of video memory, GP0 command words, straight-line texture mapping, 4x4 dither, no depth
// Between them stands the ordering table: a linked list in main memory, sorted by average depth, sent far to near.
// Everything the picture shows went through GP0 words. Formulas and tables: psx-spx (see SPEC.md).
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <algorithm>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef int16_t s16; typedef int32_t s32; typedef int64_t s64; typedef uint64_t u64;
#define API extern "C" __attribute__((visibility("default")))

// ------------------------------------------------------------------ GPU
static u16 VR[512][1024];                                   // 1 MB: 1024 x 512 half-words
struct Stats { s32 tris,quads,packets,words,px,pxtex,pxsemi,textris,flattris,semitris,sprites,toobig,nclip,clipped,split,otmax,cycles; };
static Stats ST;
static struct { int ax0,ay0,ax1,ay1,ox,oy; int tpx,tpy,abr,tp; bool dith; int twmx,twmy,twox,twoy; bool setm,chkm; } G;
static const int DITH[4][4]={{-4,0,-3,1},{2,-2,3,-1},{-3,1,-4,0},{3,-1,2,-2}};
static inline int clamp8(int v){return v<0?0:v>255?255:v;}
struct Vtx{int x,y,u,v,r,g,b;};
static inline s64 fdiv(s64 a,s64 b){s64 q=a/b,r=a%b;return (r&&((r<0)!=(b<0)))?q-1:q;}
static inline int cdiv(s64 a,s64 b){return (int)-fdiv(-a,b);}
static inline void blend_store(int X,int Y,int r,int g,int b,bool semi,bool stp){
  u16&D=VR[Y][X]; if(G.chkm&&(D&0x8000))return;
  if(semi){int br=D&31,bg=(D>>5)&31,bb=(D>>10)&31;ST.pxsemi++;
    switch(G.abr){case 0:r=(br+r)>>1;g=(bg+g)>>1;b=(bb+b)>>1;break;
      case 1:r=std::min(31,br+r);g=std::min(31,bg+g);b=std::min(31,bb+b);break;
      case 2:r=std::max(0,br-r);g=std::max(0,bg-g);b=std::max(0,bb-b);break;
      default:r=std::min(31,br+(r>>2));g=std::min(31,bg+(g>>2));b=std::min(31,bb+(b>>2));}}
  D=(u16)(r|(g<<5)|(b<<10)|((stp||G.setm)?0x8000:0));ST.px++;}
static inline u16 texel(int u,int v,int clx,int cly){
  u&=255;v&=255;u=(u&~(G.twmx*8))|((G.twox&G.twmx)*8);v=(v&~(G.twmy*8))|((G.twoy&G.twmy)*8);
  int y=(G.tpy+v)&511;
  if(G.tp==0){u16 w=VR[y][(G.tpx+(u>>2))&1023];return VR[cly][(clx+((w>>((u&3)*4))&15))&1023];}
  if(G.tp==1){u16 w=VR[y][(G.tpx+(u>>1))&1023];return VR[cly][(clx+((w>>((u&1)*8))&255))&1023];}
  return VR[y][(G.tpx+u)&1023];}
static void tri(const Vtx&A,const Vtx&B,const Vtx&C,bool tex,bool raw,bool semi,bool gour,int clx,int cly){
  int xmin=std::min({A.x,B.x,C.x}),xmax=std::max({A.x,B.x,C.x}),ymin=std::min({A.y,B.y,C.y}),ymax=std::max({A.y,B.y,C.y});
  ST.tris++;if(tex)ST.textris++;else ST.flattris++;if(semi)ST.semitris++;
  if(xmax-xmin>1023||ymax-ymin>511){ST.toobig++;return;}   // the chip refuses bigger ones
  s64 det=(s64)(B.x-A.x)*(C.y-A.y)-(s64)(C.x-A.x)*(B.y-A.y);if(!det)return;
  auto dx=[&](int a,int b,int c){return (s64)(((s64)(b-a)*(C.y-A.y)-(s64)(c-a)*(B.y-A.y))*4096/det);};
  auto dy=[&](int a,int b,int c){return (s64)(((s64)(B.x-A.x)*(c-a)-(s64)(C.x-A.x)*(b-a))*4096/det);};
  s64 ux=dx(A.u,B.u,C.u),uy=dy(A.u,B.u,C.u),vx=dx(A.v,B.v,C.v),vy=dy(A.v,B.v,C.v);
  s64 rx=0,ry=0,gx=0,gy=0,bx=0,by=0;if(gour){rx=dx(A.r,B.r,C.r);ry=dy(A.r,B.r,C.r);gx=dx(A.g,B.g,C.g);gy=dy(A.g,B.g,C.g);bx=dx(A.b,B.b,C.b);by=dy(A.b,B.b,C.b);}
  const Vtx*p[3]={&A,&B,&C};std::sort(p,p+3,[](const Vtx*a,const Vtx*b){return a->y<b->y;});
  bool dith=G.dith&&(gour||(tex&&!raw));int px0=ST.px;
  for(int y=std::max(ymin,G.ay0);y<ymax&&y<=G.ay1;y++){
    // long side p0-p2, short sides p0-p1 or p1-p2
    s64 n1=(s64)(p[2]->x-p[0]->x)*(y-p[0]->y),d1=p[2]->y-p[0]->y;
    const Vtx*a=y<p[1]->y?p[0]:p[1],*b=y<p[1]->y?p[1]:p[2];if(b->y==a->y)continue;
    s64 n2=(s64)(b->x-a->x)*(y-a->y),d2=b->y-a->y;
    int xa=p[0]->x+cdiv(n1,d1),xb=a->x+cdiv(n2,d2);if(xa>xb)std::swap(xa,xb);   // left dot in, right dot out
    int x0=std::max(xa,G.ax0),x1=std::min(xb,G.ax1+1);if(x0>=x1)continue;
    s64 Dx=x0-A.x,Dy=y-A.y,u=((s64)A.u<<12)+2048+ux*Dx+uy*Dy,v=((s64)A.v<<12)+2048+vx*Dx+vy*Dy;
    s64 r=((s64)A.r<<12)+2048+rx*Dx+ry*Dy,g=((s64)A.g<<12)+2048+gx*Dx+gy*Dy,bl=((s64)A.b<<12)+2048+bx*Dx+by*Dy;
    const int*dt=DITH[y&3];
    for(int x=x0;x<x1;x++,u+=ux,v+=vx,r+=rx,g+=gx,bl+=bx){
      int R=clamp8((int)(r>>12)),Gn=clamp8((int)(g>>12)),Bl=clamp8((int)(bl>>12));bool sm=semi,stp=false;
      if(tex){u16 t=texel((int)(u>>12),(int)(v>>12),clx,cly);if(!t)continue;stp=t&0x8000;sm=semi&&stp;int tr=t&31,tg=(t>>5)&31,tb=(t>>10)&31;
        if(raw){blend_store(x,y,tr,tg,tb,sm,stp);continue;}
        R=(tr*R)>>4;Gn=(tg*Gn)>>4;Bl=(tb*Bl)>>4;}               // 128 is neutral
      int o=dith?dt[x&3]:0;blend_store(x,y,clamp8(R+o)>>3,clamp8(Gn+o)>>3,clamp8(Bl+o)>>3,sm,stp);}}
  if(tex)ST.pxtex+=ST.px-px0;}
static void set_tpage(u32 w){G.tpx=(w&15)*64;G.tpy=((w>>4)&1)*256;G.abr=(w>>5)&3;G.tp=(w>>7)&3;}
static inline int sx11(u32 v){return ((s32)(v<<21))>>21;}
// one packet of GP0 words
static void gp0(const u32*w,int n){int i=0;
  while(i<n){u32 c=w[i];int op=c>>24;
    if(op==0||op==1){i++;}
    else if(op==2){int x=w[i+1]&0x3F0,y=(w[i+1]>>16)&511,wd=((w[i+2]&0x3FF)+15)&~15,h=(w[i+2]>>16)&511;u16 k=((c>>3)&31)|(((c>>11)&31)<<5)|(((c>>19)&31)<<10);
      for(int b=0;b<h;b++)for(int a=0;a<wd;a++)VR[(y+b)&511][(x+a)&1023]=k;i+=3;}
    else if((op>>5)==1){bool g=op&16,q=op&8,t=op&4,s=op&2,raw=op&1;int nv=q?4:3;Vtx V[4];u32 col=c;i++;int clx=0,cly=0;
      for(int k=0;k<nv;k++){if(g&&k)col=w[i++];V[k].r=col&255;V[k].g=(col>>8)&255;V[k].b=(col>>16)&255;u32 p=w[i++];V[k].x=sx11(p)+G.ox;V[k].y=sx11(p>>16)+G.oy;V[k].u=V[k].v=0;
        if(t){u32 q2=w[i++];V[k].u=q2&255;V[k].v=(q2>>8)&255;if(k==0){clx=((q2>>16)&63)*16;cly=(q2>>22)&511;}if(k==1)set_tpage(q2>>16);}}
      tri(V[0],V[1],V[2],t,raw,s,g,clx,cly);if(q){tri(V[1],V[2],V[3],t,raw,s,g,clx,cly);ST.quads++;}}
    else if((op>>5)==3){bool t=op&4,s=op&2,raw=op&1;int sz=(op>>3)&3,r=c&255,g=(c>>8)&255,b=(c>>16)&255;i++;int X=sx11(w[i])+G.ox,Y=sx11(w[i]>>16)+G.oy;i++;int u=0,v=0,clx=0,cly=0,W=sz==1?1:sz==2?8:16,H=W;
      if(t){u=w[i]&255;v=(w[i]>>8)&255;clx=((w[i]>>16)&63)*16;cly=(w[i]>>22)&511;i++;}if(!sz){W=w[i]&1023;H=(w[i]>>16)&511;i++;}ST.sprites++;
      for(int y=0;y<H;y++)for(int x=0;x<W;x++){int xx=X+x,yy=Y+y;if(xx<G.ax0||xx>G.ax1||yy<G.ay0||yy>G.ay1)continue;int R=r,Gn=g,B=b;bool sm=s,stp=false;   // never dithered
        if(t){u16 k=texel(u+x,v+y,clx,cly);if(!k)continue;stp=k&0x8000;sm=s&&stp;if(raw){blend_store(xx,yy,k&31,(k>>5)&31,(k>>10)&31,sm,stp);continue;}R=((k&31)*r)>>4;Gn=(((k>>5)&31)*g)>>4;B=(((k>>10)&31)*b)>>4;}
        blend_store(xx,yy,clamp8(R)>>3,clamp8(Gn)>>3,clamp8(B)>>3,sm,stp);}}
    else if((op>>5)==4){int sx=w[i+1]&1023,sy=(w[i+1]>>16)&511,dx=w[i+2]&1023,dy=(w[i+2]>>16)&511,W=w[i+3]&1023,H=(w[i+3]>>16)&511;static u16 tmp[512][1024];   // video memory to video memory
      for(int y=0;y<H;y++)for(int x=0;x<W;x++)tmp[y][x]=VR[(sy+y)&511][(sx+x)&1023];for(int y=0;y<H;y++)for(int x=0;x<W;x++)VR[(dy+y)&511][(dx+x)&1023]=tmp[y][x];i+=4;}
    else if(op==0xE1){set_tpage(c);G.dith=(c>>9)&1;i++;}
    else if(op==0xE2){G.twmx=c&31;G.twmy=(c>>5)&31;G.twox=(c>>10)&31;G.twoy=(c>>15)&31;i++;}
    else if(op==0xE3){G.ax0=c&1023;G.ay0=(c>>10)&511;i++;}
    else if(op==0xE4){G.ax1=c&1023;G.ay1=(c>>10)&511;i++;}
    else if(op==0xE5){G.ox=sx11(c);G.oy=sx11(c>>11);i++;}
    else if(op==0xE6){G.setm=c&1;G.chkm=c&2;i++;}
    else i++;}}
API u16*vram(){return &VR[0][0];}
API Stats*stats(){return &ST;}
API void gp0_send(const u32*w,int n){gp0(w,n);}

// ------------------------------------------------------------------ ordering table, in 2 MB of main memory
static const int OTN=4096+64;                               // 4096 depths, and 64 slots behind them for sky and backdrop
static const int LOTN=1024;                                  // a small table of its own for a figure: finer steps, hung into the big one as a whole
static u32 RAM[512*1024];static u32 PK;static const u32 PBASE=OTN+16,PMAX=512*1024;static u32 LP=0;static int L_on=0,L_base=0;
API void ot_clear(){for(int i=0;i<OTN;i++)RAM[i]=i?(u32)(i-1)*4:0xFFFFFF;PK=PBASE;ST.nclip=ST.clipped=ST.split=0;}
API int ot_add(int z,const u32*w,int n){if(z<0)z=0;if(z>=OTN)z=OTN-1;if(PK+n+1>PMAX)return 0;
  RAM[PK]=((u32)n<<24)|(RAM[z]&0xFFFFFF);memcpy(&RAM[PK+1],w,n*4);RAM[z]=(RAM[z]&0xFF000000)|(PK*4);PK+=n+1;return 1;}
// a figure's own table: open it, draw into it (2 depth steps to a slot), then hang the whole chain into slot z of the big one
API void lot_begin(int base){L_on=1;L_base=base;LP=PK;PK+=LOTN;for(int i=0;i<LOTN;i++)RAM[LP+i]=i?(LP+i-1)*4:0xFFFFFF;}
API void lot_end(int z){L_on=0;if(z<1)z=1;if(z>4095)z=4095;u32 keep=RAM[z]&0xFFFFFF,p=LP;   // walk to the end of the chain, let it go on where slot z went on
  while((RAM[p]&0xFFFFFF)!=0xFFFFFF)p=(RAM[p]&0xFFFFFF)/4;RAM[p]=(RAM[p]&0xFF000000)|keep;RAM[z]=(RAM[z]&0xFF000000)|((LP+LOTN-1)*4);}
static int lot_add(int zz,const u32*w,int n){int z=(zz-L_base)>>1;z=z<0?0:z>=LOTN?LOTN-1:z;if(PK+n+1>PMAX)return 0;u32*t=RAM+LP+z;RAM[PK]=((u32)n<<24)|(*t&0xFFFFFF);memcpy(&RAM[PK+1],w,n*4);*t=PK*4;PK+=n+1;return 1;}
API int packet_bytes(){return (PK-PBASE)*4;}
// sends the list to the GPU, far to near. limit>=0: stop after so many triangles (for the slowed-down painting)
API int ot_draw(int limit){ST.tris=ST.quads=ST.packets=ST.words=ST.px=ST.pxtex=ST.pxsemi=ST.textris=ST.flattris=ST.semitris=ST.sprites=ST.toobig=0;
  u32 a=(OTN-1)*4;while(a!=0xFFFFFF){u32 h=RAM[a/4];int n=h>>24;if(n){if(limit>=0&&ST.tris+ST.sprites>=limit)break;gp0(&RAM[a/4+1],n);ST.packets++;ST.words+=n;}a=h&0xFFFFFF;}return ST.tris+ST.sprites;}

// ------------------------------------------------------------------ GTE
struct Mat{s16 r[9];s16 pad;s32 t[3];};
static struct{s32 ofx,ofy;int H;s32 dqa,dqb;int fc[3];int zn;} CT;
static u8 UNR[257];static bool unr_ok=false;
static void unr_init(){for(int i=0;i<=256;i++)UNR[i]=(u8)std::max(0,(0x40000/(i+0x100)+1)/2-0x101);unr_ok=true;}
static inline u32 gdiv(u32 H,u32 sz){if(!(H<sz*2))return 0x1FFFF;int z=__builtin_clz(sz)-16;u32 n=H<<z,d=sz<<z;u32 u=UNR[(d-0x7FC0)>>7]+0x101;
  d=(0x2000080-d*u)>>8;d=(0x80+d*u)>>8;return std::min<u32>(0x1FFFF,(u32)(((u64)n*d+0x8000)>>16));}
static inline int s16sat(s64 v){return v<-32768?-32768:v>32767?32767:(int)v;}
struct TV{s16 x,y,z;s16 sx,sy;int cx,cy,cz;int sz;int p;};
static inline void rtps(const Mat&M,TV&t){
  s64 m1=((s64)M.t[0]*4096+M.r[0]*t.x+M.r[1]*t.y+M.r[2]*t.z)>>12,m2=((s64)M.t[1]*4096+M.r[3]*t.x+M.r[4]*t.y+M.r[5]*t.z)>>12,m3=((s64)M.t[2]*4096+M.r[6]*t.x+M.r[7]*t.y+M.r[8]*t.z)>>12;
  t.cx=s16sat(m1);t.cy=s16sat(m2);t.cz=(int)m3;t.sz=m3<0?0:m3>65535?65535:(int)m3;u32 q=gdiv(CT.H,t.sz);
  s64 X=((s64)q*t.cx+CT.ofx)>>16,Y=((s64)q*t.cy+CT.ofy)>>16;t.sx=(s16)(X<-1024?-1024:X>1023?1023:X);t.sy=(s16)(Y<-1024?-1024:Y>1023?1023:Y);
  s64 p=((s64)q*CT.dqa+CT.dqb)>>12;t.p=p<0?0:p>4096?4096:(int)p;}
API void gte_ctl(int H,int cx,int cy,int dqa,int dqb,int fr,int fg,int fb,int zn){if(!unr_ok)unr_init();CT.H=H;CT.ofx=cx<<16;CT.ofy=cy<<16;CT.dqa=dqa;CT.dqb=dqb;CT.fc[0]=fr;CT.fc[1]=fg;CT.fc[2]=fb;CT.zn=zn;}
API void gte_rtps(const Mat*M,const s16*v,int n,s32*out){for(int i=0;i<n;i++){TV t;t.x=v[i*3];t.y=v[i*3+1];t.z=v[i*3+2];rtps(*M,t);out[i*4]=t.sx;out[i*4+1]=t.sy;out[i*4+2]=t.sz;out[i*4+3]=t.p;}}
// matrix times matrix with the GTE's own 16-bit steps (MVMVA per column); T goes through as well
API void gte_comp(const Mat*A,const Mat*B,Mat*O){for(int c=0;c<3;c++)for(int r=0;r<3;r++)O->r[r*3+c]=(s16)s16sat(((s64)A->r[r*3]*B->r[c]+A->r[r*3+1]*B->r[3+c]+A->r[r*3+2]*B->r[6+c])>>12);
  for(int r=0;r<3;r++)O->t[r]=(s32)(((s64)A->t[r]*4096+(s64)A->r[r*3]*B->t[0]+(s64)A->r[r*3+1]*B->t[1]+(s64)A->r[r*3+2]*B->t[2])>>12);}

// ------------------------------------------------------------------ meshes
enum{F_TEX=1,F_SEMI=2,F_TWO=4,F_RAW=8,F_FLAT=16,F_NOFADE=32,F_QUAD=64,F_LIT=128};
// v: corners (v[3]<0: triangle)  uv, c: per corner  clut: its fades lie in the lines below  tw: texture window word (0: none)
// mean: the picture's average colour, used when the face is too far away for its picture   bias: moves it in the ordering table
// sub: how often it may be cut into smaller ones near the camera
struct Face{s16 v[4];u8 uv[4][2];u8 c[4][4];u8 mean[4];u8 mean2[4];u16 clut,tpage;u32 tw;s16 bias;u8 fl,sub;};   // 52 bytes; c[k][3]=1: this corner takes mean2
// what a mesh is drawn with
struct Draw{ s32 fade0,fade1,nfade;                          // depths between which pictures melt into their average colour; number of palettes
  s32 zflat;                                                 // beyond this depth no picture at all
  s32 bias,errpx,near_z,semi_add;                            // ordering-table bias; allowed stretch error in dots before a face is cut; near plane; tpage override of blend mode (-1 none)
  s32 tint[4];                                               // 128 = neutral
  s16 L[9];s16 LC[9];s32 BK[3]; s32 lit;                     // GTE light: 3 directions, 3 colours, ambient (1.3.12)
  s32 zoff; s32 cullback; };
struct TC{TV t;u8 u,v,r,g,b,q;};
static int g_y0=0;                                           // top of the drawing area, for rejecting only
static inline bool need_cut(const TC&a,const TC&b,const Draw&D){
  if(a.t.cz<D.near_z&&b.t.cz<D.near_z)return false;
  if(a.t.cz<D.near_z||b.t.cz<D.near_z)return true;
  int dx=abs(a.t.sx-b.t.sx),dy=abs(a.t.sy-b.t.sy),L=std::max(dx,dy)+std::min(dx,dy)/2;if(L<10)return false;
  if((abs(a.t.sx)>900||abs(b.t.sx)>900||abs(a.t.sy)>900||abs(b.t.sy)>900)&&L>300)return true;
  s64 e=(s64)L*abs(a.t.cz-b.t.cz)/(2*(s64)(a.t.cz+b.t.cz));return e>D.errpx;}   // how far the straight stretching slides the picture in the middle of this edge
static void mid(const TC&a,const TC&b,TC&o,const Mat&M){o.t.x=(s16)((a.t.x+b.t.x)>>1);o.t.y=(s16)((a.t.y+b.t.y)>>1);o.t.z=(s16)((a.t.z+b.t.z)>>1);
  o.u=(a.u+b.u)>>1;o.v=(a.v+b.v)>>1;o.r=(a.r+b.r)>>1;o.g=(a.g+b.g)>>1;o.b=(a.b+b.b)>>1;o.q=(a.q+b.q)>>1;rtps(M,o.t);}
static inline u32 xy(const TV&t){return ((u32)(u16)t.sy<<16)|(u16)t.sx;}
static inline bool off(const TC*const*v,int n){int l=1,r=1,u=1,d=1;for(int i=0;i<n;i++){l&=v[i]->t.sx<0;r&=v[i]->t.sx>=320;u&=v[i]->t.sy<0;d&=v[i]->t.sy>=240;}return l|r|u|d;}
static u32 col_of(const TC&c,const Face&f,const Draw&D,bool flat){int r=c.r,g=c.g,b=c.b;
  if(flat){int q=c.q;r=r*(f.mean[0]*(255-q)+f.mean2[0]*q)/255>>7;g=g*(f.mean[1]*(255-q)+f.mean2[1]*q)/255>>7;b=b*(f.mean[2]*(255-q)+f.mean2[2]*q)/255>>7;r=std::min(r,255);g=std::min(g,255);b=std::min(b,255);
    int p=c.t.p;r+=(CT.fc[0]-r)*p>>12;g+=(CT.fc[1]-g)*p>>12;b+=(CT.fc[2]-b)*p>>12;}                                                 // depth cueing (DPCS)
  return clamp8(r)|(clamp8(g)<<8)|(clamp8(b)<<16);}
static void emit(const TC*const*v,int n,const Face&f,const Draw&D){
  if(off(v,n))return;
  if(!(f.fl&F_TWO)||D.cullback){s64 a=(s64)(v[1]->t.sx-v[0]->t.sx)*(v[2]->t.sy-v[0]->t.sy)-(s64)(v[2]->t.sx-v[0]->t.sx)*(v[1]->t.sy-v[0]->t.sy);   // NCLIP
    if(n==4&&a==0)a=(s64)(v[3]->t.sx-v[1]->t.sx)*(v[2]->t.sy-v[1]->t.sy)-(s64)(v[2]->t.sx-v[1]->t.sx)*(v[3]->t.sy-v[1]->t.sy);
    if(a>=0&&!(f.fl&F_TWO)){ST.nclip++;return;}}
  int zs=0;for(int i=0;i<n;i++)zs+=v[i]->t.sz;int otz=n==3?(int)((s64)zs*(4096/3)>>16):(int)((s64)zs*1024>>16);             // AVSZ3, AVSZ4: 16 depth steps to a slot
  int zz=n==3?zs/3:zs/4;if(D.zoff&&zz>D.zoff)return;otz+=f.bias+D.bias;if(otz<1)otz=1;if(otz>4095)otz=4095;
  bool tex=f.fl&F_TEX,flat=false;int clut=f.clut;
  if(tex&&!(f.fl&F_NOFADE)){if(zz>D.zflat){tex=false;flat=true;}else if(D.nfade>1&&zz>D.fade0){int k=(int)((s64)(zz-D.fade0)*D.nfade/(D.fade1-D.fade0));clut+=64*std::min(k,D.nfade-1);}}
  else if(tex&&D.nfade>1&&zz>D.fade0){int k=(int)((s64)(zz-D.fade0)*D.nfade/(D.fade1-D.fade0));clut+=64*std::min(k,D.nfade-1);}
  if(!tex)flat=true;
  bool gour=!(f.fl&F_FLAT);u32 op=0x20|(gour?0x10:0)|(n==4?8:0)|(tex?4:0)|((f.fl&F_SEMI)?2:0)|((tex&&(f.fl&F_RAW))?1:0);
  u32 w[16];int k=0;if(tex&&f.tw)w[k++]=f.tw;
  u32 tp=f.tpage;if(D.semi_add>=0)tp=(tp&~0x60)|(D.semi_add<<5);
  if(!tex&&(f.fl&F_SEMI))w[k++]=0xE1000000|0x200|(tp&0x60);
  for(int i=0;i<n;i++){if(gour||!i){u32 c=col_of(*v[i],f,D,flat);w[k++]=i?c:(c|(op<<24));}w[k++]=xy(v[i]->t);
    if(tex)w[k++]=v[i]->u|(v[i]->v<<8)|(i==0?(u32)clut<<16:i==1?tp<<16:0);}
  if(tex&&f.tw)w[k++]=0xE2000000;
  if(L_on)lot_add(zz+f.bias*2,w,k);else ot_add(otz,w,k);}
static void clip_tri(const TC&a,const TC&b,const TC&c,const Face&f,const Draw&D,const Mat&M){   // a face that reaches behind the camera: cut it off at the near plane
  const TC*v[3]={&a,&b,&c};TC o[4];int n=0;ST.clipped++;
  for(int i=0;i<3;i++){const TC&p=*v[i],&q=*v[(i+1)%3];bool pi=p.t.cz>=D.near_z,qi=q.t.cz>=D.near_z;if(pi)o[n++]=p;
    if(pi!=qi){const TC&A=pi?p:q,&B=pi?q:p;s64 t=((s64)(A.t.cz-D.near_z)<<12)/(A.t.cz-B.t.cz);TC m;
      #define LL(F) (m.F=(decltype(m.F))(A.F+(((s64)(B.F-A.F)*t)>>12)))
      LL(t.cx);LL(t.cy);LL(u);LL(v);LL(r);LL(g);LL(b);LL(q);m.t.x=m.t.y=m.t.z=0;m.t.cz=D.near_z;m.t.sz=D.near_z;u32 g=gdiv(CT.H,m.t.sz);
      s64 X=((s64)g*m.t.cx+CT.ofx)>>16,Y=((s64)g*m.t.cy+CT.ofy)>>16;m.t.sx=(s16)std::max<s64>(-1024,std::min<s64>(1023,X));m.t.sy=(s16)std::max<s64>(-1024,std::min<s64>(1023,Y));m.t.p=0;o[n++]=m;}}
  if(n<3)return;const TC*t1[3]={&o[0],&o[1],&o[2]};emit(t1,3,f,D);if(n==4){const TC*t2[3]={&o[0],&o[2],&o[3]};emit(t2,3,f,D);}}
static void rec(const TC&a,const TC&b,const TC&c,const Face&f,const Draw&D,const Mat&M,int lvl){
  const TC*v[3]={&a,&b,&c};bool nr=a.t.cz<D.near_z,ns=b.t.cz<D.near_z,nt=c.t.cz<D.near_z;if(nr&&ns&&nt)return;if(!nr&&!ns&&!nt&&off(v,3))return;
  int m=0;if(lvl>0){if(need_cut(a,b,D))m|=1;if(need_cut(b,c,D))m|=2;if(need_cut(c,a,D))m|=4;}
  if(!m){if(nr||ns||nt)clip_tri(a,b,c,f,D,M);else emit(v,3,f,D);return;}
  ST.split++;TC ab,bc,ca;if(m&1)mid(a,b,ab,M);if(m&2)mid(b,c,bc,M);if(m&4)mid(c,a,ca,M);int l=lvl-1;
  #define R(p,q,r) rec(p,q,r,f,D,M,l)
  switch(m){case 7:R(a,ab,ca);R(ab,b,bc);R(ca,bc,c);R(ab,bc,ca);break;
    case 1:R(a,ab,c);R(ab,b,c);break;case 2:R(b,bc,a);R(bc,c,a);break;case 4:R(c,ca,b);R(ca,a,b);break;
    case 3:R(ab,b,bc);R(a,ab,bc);R(a,bc,c);break;case 6:R(bc,c,ca);R(b,bc,ca);R(b,ca,a);break;case 5:R(ca,a,ab);R(c,ca,ab);R(c,ab,b);break;}}
// n: corner normals (1.3.12, only for lit meshes, one per face corner)
API void draw_mesh(const Mat*M,const s16*vp,int nv,const Face*fc,int nf,const Draw*Dp,const s16*nrm,const Mat*Obj){
  const Draw&D=*Dp;static TV T[32768];for(int i=0;i<nv;i++){T[i].x=vp[i*3];T[i].y=vp[i*3+1];T[i].z=vp[i*3+2];rtps(*M,T[i]);}
  s16 LM[9];if(D.lit){for(int r=0;r<3;r++)for(int c=0;c<3;c++)LM[r*3+c]=(s16)s16sat(((s64)D.L[r*3]*Obj->r[c]+(s64)D.L[r*3+1]*Obj->r[3+c]+(s64)D.L[r*3+2]*Obj->r[6+c])>>12);}   // light turned into the piece's own space
  for(int i=0;i<nf;i++){const Face&f=fc[i];int n=f.v[3]<0?3:4;TC v[4];int all=1;
    for(int k=0;k<n;k++){v[k].t=T[f.v[k]];v[k].u=f.uv[k][0];v[k].v=f.uv[k][1];v[k].q=f.c[k][3];int r=f.c[k][0],g=f.c[k][1],b=f.c[k][2];
      if(D.lit&&nrm&&!(f.fl&F_NOFADE&&0)){const s16*N=nrm+(i*4+k)*3;int I[3];for(int q=0;q<3;q++){s64 m=((s64)LM[q*3]*N[0]+(s64)LM[q*3+1]*N[1]+(s64)LM[q*3+2]*N[2])>>12;I[q]=m<0?0:m>32767?32767:(int)m;}   // NCCS
        int J[3];for(int q=0;q<3;q++){s64 m=(((s64)D.BK[q]<<12)+(s64)D.LC[q*3]*I[0]+(s64)D.LC[q*3+1]*I[1]+(s64)D.LC[q*3+2]*I[2])>>12;J[q]=m<0?0:m>32767?32767:(int)m;}
        r=std::min(255,r*J[0]>>12);g=std::min(255,g*J[1]>>12);b=std::min(255,b*J[2]>>12);}
      if(D.tint[3]){r=std::min(255,r*D.tint[0]>>7);g=std::min(255,g*D.tint[1]>>7);b=std::min(255,b*D.tint[2]>>7);}
      v[k].r=r;v[k].g=g;v[k].b=b;if(v[k].t.cz>=D.near_z)all=0;}
    if(all)continue;
    bool nearc=false,cut=false;for(int k=0;k<n;k++)if(v[k].t.cz<D.near_z)nearc=true;
    if(!nearc){const TC*p[4]={&v[0],&v[1],&v[2],&v[3]};if(off(p,n))continue;}
    int lvl=f.sub;if(lvl||nearc){if(n==4){cut=need_cut(v[0],v[1],D)||need_cut(v[1],v[3],D)||need_cut(v[3],v[2],D)||need_cut(v[2],v[0],D)||need_cut(v[1],v[2],D);}else cut=need_cut(v[0],v[1],D)||need_cut(v[1],v[2],D)||need_cut(v[2],v[0],D);}
    if((cut&&lvl)||nearc){rec(v[0],v[1],v[2],f,D,*M,lvl);if(n==4)rec(v[1],v[3],v[2],f,D,*M,lvl);}
    else{const TC*p[4]={&v[0],&v[1],&v[2],&v[3]};emit(p,n,f,D);}}}
