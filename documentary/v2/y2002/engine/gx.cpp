// A drawing chip of the GameCube kind, in software.
// Everything a picture can do passes through here, and only what is written here can be done:
//  * a picture of 640 x 480 dots, 8 bits each of red, green, blue, and a depth list of 24 bits. One sample a dot: no smoothing of edges.
//  * corners (vertices) carry: place, up to 2 colours of 8 bits a part, up to 8 picture coordinates. Nothing else reaches the dots.
//  * light is worked out here per corner (light()), rounded to 8 bits, and can only reach the dots as a colour or as a picture coordinate.
//  * dots are coloured by a chain of at most 16 small steps ("TEV"): a*(1-c)+b*c, plus or minus d, in 8-bit whole numbers (11 bits with sign between steps).
//  * pictures (textures) of at most 256 x 256 with smaller copies, read with bilinear filtering; paintings are squeezed to 4 bits a dot (S3TC, called CMPR there).
//  * the finished picture can be copied out half-size, colour and depth, and used as a picture again. That is the only way to a full-picture effect.
//  * on its way to the television three lines are blended into one and the colour is kept at half width (4:2:2).
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
typedef uint8_t u8; typedef uint32_t u32; typedef int32_t s32; typedef float f32;
enum{W=640,H=480,MAXTEX=256};
static u8 EFB[H][W][4]; static u32 ZB[H][W];
struct Tex{int w,h,n;bool alpha;std::vector<std::vector<u8>> m;int bytes;int fmt;};
static std::vector<Tex*> TX;
struct Stats{long long tris,drawn,draws,verts;int maxstages,maxtex,maxcoords,maxtexsize,lights;long long pixels;}ST;
extern "C"{
void gx_clear(int r,int g,int b){for(int y=0;y<H;y++)for(int x=0;x<W;x++){EFB[y][x][0]=r;EFB[y][x][1]=g;EFB[y][x][2]=b;EFB[y][x][3]=255;ZB[y][x]=0xffffff;}}
void gx_stats_reset(){memset(&ST,0,sizeof ST);}
void gx_stats(long long*o){o[0]=ST.tris;o[1]=ST.drawn;o[2]=ST.draws;o[3]=ST.verts;o[4]=ST.maxstages;o[5]=ST.maxtex;o[6]=ST.maxcoords;o[7]=ST.maxtexsize;o[8]=ST.lights;o[9]=ST.pixels;}
}
// ---- pictures ----
static inline int q5(int v){return (v*31+127)/255;} static inline int q6(int v){return (v*63+127)/255;}
static inline int e5(int v){return v<<3|v>>2;} static inline int e6(int v){return v<<2|v>>4;}
// squeeze and unsqueeze one block of 4 x 4 dots: two colours of 16 bits, two mixed ones between them (or one mixed and one see-through)
static void cmpr(u8*p,int w,int h){
  for(int by=0;by<h;by+=4)for(int bx=0;bx<w;bx+=4){
    f32 c[16][3];int n=0;bool hole=false;f32 mean[3]={0,0,0};int id[16];
    for(int j=0;j<4;j++)for(int i=0;i<4;i++){int x=std::min(bx+i,w-1),y=std::min(by+j,h-1);u8*q=p+(y*w+x)*4;if(q[3]<128){hole=true;continue;}for(int k=0;k<3;k++){c[n][k]=q[k];mean[k]+=q[k];}id[n++]=j*4+i;}
    int pal[4][4]={{0}};
    if(n){for(int k=0;k<3;k++)mean[k]/=n;f32 cov[6]={0};for(int i=0;i<n;i++){f32 a=c[i][0]-mean[0],b=c[i][1]-mean[1],d=c[i][2]-mean[2];cov[0]+=a*a;cov[1]+=a*b;cov[2]+=a*d;cov[3]+=b*b;cov[4]+=b*d;cov[5]+=d*d;}
      f32 v[3]={.6f,.7f,.4f};for(int it=0;it<8;it++){f32 a=cov[0]*v[0]+cov[1]*v[1]+cov[2]*v[2],b=cov[1]*v[0]+cov[3]*v[1]+cov[4]*v[2],d=cov[2]*v[0]+cov[4]*v[1]+cov[5]*v[2],l=std::sqrt(a*a+b*b+d*d);if(l<1e-6f)break;v[0]=a/l;v[1]=b/l;v[2]=d/l;}
      f32 lo=1e9,hi=-1e9;for(int i=0;i<n;i++){f32 t=(c[i][0]-mean[0])*v[0]+(c[i][1]-mean[1])*v[1]+(c[i][2]-mean[2])*v[2];lo=std::min(lo,t);hi=std::max(hi,t);}
      int e[2][3];for(int k=0;k<3;k++){int a=std::clamp((int)std::lround(mean[k]+v[k]*hi),0,255),b=std::clamp((int)std::lround(mean[k]+v[k]*lo),0,255);if(k==1){e[0][k]=e6(q6(a));e[1][k]=e6(q6(b));}else{e[0][k]=e5(q5(a));e[1][k]=e5(q5(b));}}
      for(int k=0;k<3;k++){pal[0][k]=e[0][k];pal[1][k]=e[1][k];if(hole)pal[2][k]=(e[0][k]+e[1][k])/2;else{pal[2][k]=(5*e[0][k]+3*e[1][k])/8;pal[3][k]=(3*e[0][k]+5*e[1][k])/8;}}}   // the GameCube mixes 5:3, not 2:1
    int np=hole?3:4;
    for(int j=0;j<4;j++)for(int i=0;i<4;i++){int x=bx+i,y=by+j;if(x>=w||y>=h)continue;u8*q=p+(y*w+x)*4;if(q[3]<128){q[3]=0;for(int k=0;k<3;k++)q[k]=n?pal[2][k]:0;continue;}
      int b=0,bd=1<<30;for(int m=0;m<np;m++){int d=0;for(int k=0;k<3;k++){int z=q[k]-pal[m][k];d+=z*z;}if(d<bd){bd=d;b=m;}}for(int k=0;k<3;k++)q[k]=pal[b][k];q[3]=255;}}}
extern "C"{
// fmt 0: squeezed (4 bits a dot), 1: RGB5A3 (16 bits, soft edges), 2: I8 (8 bits, one grey used for all parts), 3: RGBA8. mips: smaller copies or not
int gx_tex(const u8*px,int w,int h,int fmt,int mips){
  if(w>MAXTEX||h>MAXTEX||(w&(w-1))||(h&(h-1)))return -1;
  Tex*t=new Tex;t->w=w;t->h=h;t->fmt=fmt;t->alpha=false;std::vector<u8> cur(px,px+w*h*4);int cw=w,ch=h;t->bytes=0;
  for(;;){std::vector<u8> e=cur;
    if(fmt==0)cmpr(e.data(),cw,ch);
    else if(fmt==1)for(int i=0;i<cw*ch;i++){u8*q=&e[i*4];if(q[3]>=250){for(int k=0;k<3;k++)q[k]=e5(q5(q[k]));q[3]=255;}else{for(int k=0;k<3;k++)q[k]=((q[k]*15+127)/255)*17;int a=(q[3]*7+127)/255;q[3]=a*255/7;}}
    else if(fmt==2)for(int i=0;i<cw*ch;i++){u8*q=&e[i*4];q[1]=q[2]=q[3]=q[0];}
    for(int i=0;i<cw*ch;i++)if(e[i*4+3]!=255)t->alpha=true;
    t->bytes+=fmt==0?std::max(8,cw*ch/2):fmt==1?cw*ch*2:fmt==2?cw*ch:cw*ch*4;
    t->m.push_back(e);if(!mips||(cw==1&&ch==1))break;
    int nw=std::max(1,cw/2),nh=std::max(1,ch/2);std::vector<u8> o(nw*nh*4);
    for(int y=0;y<nh;y++)for(int x=0;x<nw;x++){int s[4]={0,0,0,0},a=0;for(int j=0;j<2;j++)for(int i=0;i<2;i++){u8*q=&cur[(std::min(y*2+j,ch-1)*cw+std::min(x*2+i,cw-1))*4];int al=q[3];a+=al;for(int k=0;k<3;k++)s[k]+=q[k]*(fmt==2?1:al);}
      u8*d=&o[(y*nw+x)*4];for(int k=0;k<3;k++)d[k]=fmt==2?s[k]/4:(a?s[k]/a:0);d[3]=a/4;}
    cur=o;cw=nw;ch=nh;}
  t->n=t->m.size();TX.push_back(t);return TX.size()-1;}
int gx_tex_bytes(int i){return TX[i]->bytes;}
void gx_tex_free(int i){delete TX[i];TX[i]=nullptr;}
void gx_tex_get(int i,u8*o){memcpy(o,TX[i]->m[0].data(),TX[i]->w*TX[i]->h*4);}
// the finished picture, or its depth, copied out at half size as a picture (320 x 240). what: 0 colour, 1 depth (top 16 bits: high part in R and G and B, low part in A). into: reuse an earlier one
int gx_copy(int what,int into){
  Tex*t;if(into<0){t=new Tex;TX.push_back(t);into=TX.size()-1;}else t=TX[into];
  t->w=W/2;t->h=H/2;t->n=1;t->alpha=false;t->fmt=what?5:4;t->bytes=t->w*t->h*2;t->m.assign(1,std::vector<u8>(t->w*t->h*4));u8*d=t->m[0].data();
  for(int y=0;y<H;y+=2)for(int x=0;x<W;x+=2,d+=4){
    if(!what){for(int k=0;k<3;k++)d[k]=(EFB[y][x][k]+EFB[y][x+1][k]+EFB[y+1][x][k]+EFB[y+1][x+1][k]+2)>>2;d[0]=e5(d[0]>>3);d[1]=e6(d[1]>>2);d[2]=e5(d[2]>>3);d[3]=255;}   // RGB565
    else{u32 z=ZB[y][x]>>8;d[0]=d[1]=d[2]=z>>8;d[3]=z&255;}}
  return into;}
// a smaller copy of a copied picture (it is drawn small on a corner of the picture and copied out again: done here in one go)
int gx_shrink(int src,int into){Tex*s=TX[src],*t;if(into<0){t=new Tex;TX.push_back(t);into=TX.size()-1;s=TX[src];}else t=TX[into];
  t->w=s->w/2;t->h=s->h/2;t->n=1;t->alpha=false;t->fmt=4;t->bytes=t->w*t->h*2;t->m.assign(1,std::vector<u8>(t->w*t->h*4));u8*a=s->m[0].data(),*d=t->m[0].data();
  for(int y=0;y<t->h;y++)for(int x=0;x<t->w;x++,d+=4){for(int k=0;k<4;k++){int v=(a[((y*2)*s->w+x*2)*4+k]+a[((y*2)*s->w+x*2+1)*4+k]+a[((y*2+1)*s->w+x*2)*4+k]+a[((y*2+1)*s->w+x*2+1)*4+k]+2)>>2;d[k]=v;}}
  return into;}
void gx_tex_size(int i,int*o){o[0]=TX[i]->w;o[1]=TX[i]->h;o[2]=TX[i]->fmt;}
// ---- light: per corner, at most 8 lamps, added up and rounded to 8 bits ----
// dirs k x 3 (towards the lamp), cols k x 3 (0..1), amb 3. mode 0: clamp(N.L), 1: signed (N.L*.5+.5, both sides; GX_DF_SIGN with half strength and half ambient)
void gx_light(const f32*nrm,int n,const f32*dirs,const f32*cols,int k,const f32*amb,int mode,u8*out){
  ST.lights=std::max(ST.lights,k);
  for(int i=0;i<n;i++){f32 c[3]={amb[0],amb[1],amb[2]};for(int l=0;l<k;l++){f32 d=nrm[i*3]*dirs[l*3]+nrm[i*3+1]*dirs[l*3+1]+nrm[i*3+2]*dirs[l*3+2];d=mode?d*.5f+.5f:std::max(0.f,d);for(int q=0;q<3;q++)c[q]+=d*cols[l*3+q];}
    for(int q=0;q<3;q++)out[i*4+q]=(u8)std::clamp((int)std::lround(c[q]*255),0,255);out[i*4+3]=255;}}
}
// ---- drawing ----
struct Stage{s32 ca,cb,cc,cd,cop,cdst; s32 aa,ab,ac,ad,aop,adst; s32 tex,coord,ras,itex,icoord,isigned,swap;f32 isx,isy;};   // itex: a picture that shifts where the other one is read (the chip's 'indirect' unit), at most 4 a draw
// colour inputs: 0 prev 1 prevA 2 r0 3 r0A 4 r1 5 r1A 6 r2 7 r2A 8 texC 9 texA 10 rasC 11 rasA 12 one 13 half 14 konst 15 zero
// alpha inputs: 0 prev 1 r0 2 r1 3 r2 4 tex 5 ras 6 konst 7 zero
// op: bit0 subtract, bits1-2 bias (0,+128,-128), bits3-4 scale (1,2,4,1/2), bit5 clamp, bit 6 compare (d + (a>b ? c : 0), part by part), bit 7 the same with a==b
struct Draw{const f32*pos;const f32*uv[8];const u8*col[2];const s32*tri;s32 nv,nt,nstage,ntex,ncoord;const f32*mvp;const Stage*st;s32 tex[8];s32 wrap[8];/*0 repeat 1 clamp 2 mirror*/s32 filt[8];/*1 bilinear 0 nearest*/f32 bias[8];
  s32 cull;/*0 none 1 back 2 front*/s32 ztest,zwrite,zfunc;/*0 lequal 1 greater 2 always 3 equal 4 less*/s32 blend;/*0 none 1 alpha 2 add (srcalpha,one) 3 mul (dstclr) 4 sub*/s32 aref;/*alpha must be greater than this; -1 off*/s32 cwrite,zoffset,affine;
  s32 regs[4][4];s32 fogon;f32 fog0,fog1;s32 fogc[3];s32 konst[16][4];};
struct V{f32 x,y,z,w;f32 a[24];};
static int NA;
static inline int wrapi(int i,int n,int m){if(m==1)return i<0?0:i>=n?n-1:i;if(m==0)return i&(n-1);int k=i&(2*n-1);return k<n?k:2*n-1-k;}
static inline void sample(const Tex*t,f32 u,f32 v,f32 lod,int wr,int bil,int*o){
  int l=0;if(t->n>1&&lod>0){l=std::min(t->n-1,(int)(lod+.5f));}
  int w=std::max(1,t->w>>l),h=std::max(1,t->h>>l);const u8*p=t->m[l].data();
  if(!bil){int x=wrapi((int)std::floor(u*w),w,wr),y=wrapi((int)std::floor(v*h),h,wr);const u8*q=p+(y*w+x)*4;for(int k=0;k<4;k++)o[k]=q[k];return;}
  f32 fx=u*w-.5f,fy=v*h-.5f;int x0=(int)std::floor(fx),y0=(int)std::floor(fy);int ax=(int)((fx-x0)*256),ay=(int)((fy-y0)*256);
  int xa=wrapi(x0,w,wr),xb=wrapi(x0+1,w,wr),ya=wrapi(y0,h,wr),yb=wrapi(y0+1,h,wr);const u8*q00=p+(ya*w+xa)*4,*q10=p+(ya*w+xb)*4,*q01=p+(yb*w+xa)*4,*q11=p+(yb*w+xb)*4;
  for(int k=0;k<4;k++)o[k]=((q00[k]*(256-ax)+q10[k]*ax)*(256-ay)+(q01[k]*(256-ax)+q11[k]*ax)*ay+32768)>>16;}
static void tri(const Draw&D,const V&A,const V&B,const V&C){
  // to the screen, corners rounded to a twelfth-bit grid: 1/16 of a dot
  const V*v[3]={&A,&B,&C};f32 sx[3],sy[3],iw[3],sz[3];s32 X[3],Y[3];
  for(int i=0;i<3;i++){iw[i]=1.f/v[i]->w;sx[i]=(v[i]->x*iw[i]*.5f+.5f)*W;sy[i]=(.5f-v[i]->y*iw[i]*.5f)*H;sz[i]=v[i]->z*iw[i];X[i]=(s32)std::lround(sx[i]*16);Y[i]=(s32)std::lround(sy[i]*16);}
  long long ar=(long long)(X[1]-X[0])*(Y[2]-Y[0])-(long long)(X[2]-X[0])*(Y[1]-Y[0]);if(!ar)return;
  bool front=ar<0;   // counter-clockwise seen from the front (y down on the screen)
  if(D.cull==1&&!front)return;if(D.cull==2&&front)return;
  int i0=0,i1=1,i2=2;if(ar<0){std::swap(i1,i2);ar=-ar;}
  int minx=std::max(0,(std::min({X[0],X[1],X[2]})+7)>>4),maxx=std::min(W-1,(std::max({X[0],X[1],X[2]})+8)>>4),miny=std::max(0,(std::min({Y[0],Y[1],Y[2]})+7)>>4),maxy=std::min(H-1,(std::max({Y[0],Y[1],Y[2]})+8)>>4);
  if(minx>maxx||miny>maxy)return;ST.drawn++;
  s32 x0=X[i0],y0=Y[i0],x1=X[i1],y1=Y[i1],x2=X[i2],y2=Y[i2];
  auto tl=[](s32 dx,s32 dy){return (dy<0)||(dy==0&&dx>0);};
  long long A0=y1-y2,B0=x2-x1,A1=y2-y0,B1=x0-x2,A2=y0-y1,B2=x1-x0;
  // the edge functions here are positive inside
  auto edge=[](s32 ax,s32 ay,s32 bx,s32 by,s32 px,s32 py){return (long long)(bx-ax)*(py-ay)-(long long)(by-ay)*(px-ax);};
  s32 px=minx*16+8,py=miny*16+8;long long w0r=edge(x1,y1,x2,y2,px,py),w1r=edge(x2,y2,x0,y0,px,py),w2r=edge(x0,y0,x1,y1,px,py);
  int o0=!tl(x2-x1,y2-y1),o1=!tl(x0-x2,y0-y2),o2=!tl(x1-x0,y1-y0);w0r-=o0;w1r-=o1;w2r-=o2;   // a dot exactly on an edge belongs to one side only
  f32 inv=1.f/ar;const V&P0=*v[i0],&P1=*v[i1],&P2=*v[i2];f32 W0=iw[i0],W1=iw[i1],W2=iw[i2];if(D.affine)W0=W1=W2=1;
  // gradients for the choice of the smaller copy
  f32 l0x=A0*16*inv,l1x=A1*16*inv,l2x=A2*16*inv,l0y=B0*16*inv,l1y=B1*16*inv,l2y=B2*16*inv;
  f32 wx=l0x*W0+l1x*W1+l2x*W2,wy=l0y*W0+l1y*W1+l2y*W2;f32 gx[24],gy[24],a0[24],a1[24],a2[24];
  for(int k=0;k<NA;k++){a0[k]=P0.a[k]*W0;a1[k]=P1.a[k]*W1;a2[k]=P2.a[k]*W2;gx[k]=l0x*a0[k]+l1x*a1[k]+l2x*a2[k];gy[k]=l0y*a0[k]+l1y*a1[k]+l2y*a2[k];}
  int nc=D.ncoord;const int CB=nc*2;
  for(int y=miny;y<=maxy;y++,w0r+=B0*16,w1r+=B1*16,w2r+=B2*16){long long w0=w0r,w1=w1r,w2=w2r;
    for(int x=minx;x<=maxx;x++,w0+=A0*16,w1+=A1*16,w2+=A2*16){
      if((w0|w1|w2)<0)continue;
      f32 b0=(w0+o0)*inv,b1=(w1+o1)*inv,b2=(w2+o2)*inv;f32 zf=b0*sz[i0]+b1*sz[i1]+b2*sz[i2];
      s32 z=(s32)((zf<0?0:zf>1?1:zf)*16777215.f)+D.zoffset;if(z<0)z=0;if(z>0xffffff)z=0xffffff;
      if(D.ztest){u32 o=ZB[y][x];bool ok=D.zfunc==0?(u32)z<=o:D.zfunc==1?(u32)z>o:D.zfunc==2?true:D.zfunc==3?(u32)z==o:(u32)z<o;if(!ok)continue;}
      f32 iwp=b0*W0+b1*W1+b2*W2,wp=1.f/iwp;f32 at[24];for(int k=0;k<NA;k++)at[k]=(b0*a0[k]+b1*a1[k]+b2*a2[k])*wp;
      int ras[2][4]={{255,255,255,255},{255,255,255,255}};for(int c=0;c<2;c++)if(D.col[c])for(int k=0;k<4;k++){int q=(int)(at[CB+c*4+k]+.5f);ras[c][k]=q<0?0:q>255?255:q;}
      s32 reg[4][4];memcpy(reg,D.regs,sizeof reg);
      int lt=-1,lc=-1,tx[4]={0,0,0,0};
      for(int s=0;s<D.nstage;s++){const Stage&S=D.st[s];
        if(S.tex>=0&&(S.itex>=0||S.tex!=lt||S.coord!=lc)){const Tex*t=TX[D.tex[S.tex]];int c=S.coord*2;f32 u=at[c],vv=at[c+1],lod=0;
          if(S.itex>=0){int q[4];const Tex*it=TX[D.tex[S.itex]];sample(it,at[S.icoord*2],at[S.icoord*2+1],0,D.wrap[S.itex],1,q);int b=S.isigned?128:0;u+=(q[3]-b)*S.isx/255.f;vv+=(q[2]-b)*S.isy/255.f;}
          if(t->n>1){f32 ux=(gx[c]-u*wx)*wp*t->w,vx=(gx[c+1]-vv*wx)*wp*t->h,uy=(gy[c]-u*wy)*wp*t->w,vy=(gy[c+1]-vv*wy)*wp*t->h;f32 r=std::max(ux*ux+vx*vx,uy*uy+vy*vy);lod=.5f*std::log2(r+1e-12f)+D.bias[S.tex];}
          sample(t,u,vv,lod,D.wrap[S.tex],D.filt[S.tex],tx);lt=S.itex>=0?-1:S.tex;lc=S.coord;}
        int*txo=tx,ty[4];if(S.swap&&S.tex>=0){ty[0]=tx[3];ty[1]=tx[1];ty[2]=tx[2];ty[3]=tx[0];txo=ty;}const int*rs=ras[S.ras&1];const s32*kk=D.konst[s];
        auto cin=[&](int q,int k)->int{switch(q){case 0:return reg[0][k];case 1:return reg[0][3];case 2:return reg[1][k];case 3:return reg[1][3];case 4:return reg[2][k];case 5:return reg[2][3];case 6:return reg[3][k];case 7:return reg[3][3];case 8:return txo[k];case 9:return txo[3];case 10:return rs[k];case 11:return rs[3];case 12:return 255;case 13:return 128;case 14:return kk[k];}return 0;};
        auto ain=[&](int q)->int{switch(q){case 0:return reg[0][3];case 1:return reg[1][3];case 2:return reg[2][3];case 3:return reg[3][3];case 4:return txo[3];case 5:return rs[3];case 6:return kk[3];}return 0;};
        auto run=[&](int a,int b,int c,int d,int op)->int{a&=255;b&=255;c&=255;if(op&192){int r=d+(((op&128)?a==b:a>b)?c:0);return std::clamp(r,0,255);}
          c+=c>>7;int l=(a*(256-c)+b*c),bias=((op>>1)&3)==1?128:((op>>1)&3)==2?-128:0,sc=(op>>3)&3;l=(l+128)>>8;int r=(op&1)?d-l+bias:d+l+bias;r=sc==1?r*2:sc==2?r*4:sc==3?r>>1:r;return (op&32)?std::clamp(r,0,255):std::clamp(r,-1024,1023);};
        int nr[3];for(int k=0;k<3;k++)nr[k]=run(cin(S.ca,k),cin(S.cb,k),cin(S.cc,k),cin(S.cd,k),S.cop);int na=run(ain(S.aa),ain(S.ab),ain(S.ac),ain(S.ad),S.aop);
        reg[S.cdst][0]=nr[0];reg[S.cdst][1]=nr[1];reg[S.cdst][2]=nr[2];reg[S.adst][3]=na;}
      int c[4];for(int k=0;k<4;k++)c[k]=std::clamp(reg[0][k],0,255);
      if(D.aref>=0&&c[3]<=D.aref)continue;
      if(D.fogon){f32 d=wp;f32 f=(d-D.fog0)/(D.fog1-D.fog0);int q=(int)(std::clamp(f,0.f,1.f)*256);for(int k=0;k<3;k++)c[k]+=((D.fogc[k]-c[k])*q)>>8;}
      ST.pixels++;
      if(D.zwrite)ZB[y][x]=z;if(!D.cwrite)continue;u8*d=EFB[y][x];int al=c[3];al+=al>>7;
      switch(D.blend){case 0:for(int k=0;k<3;k++)d[k]=c[k];break;case 1:for(int k=0;k<3;k++)d[k]=(c[k]*al+d[k]*(256-al)+128)>>8;break;case 2:for(int k=0;k<3;k++)d[k]=std::min(255,d[k]+((c[k]*al)>>8));break;case 3:for(int k=0;k<3;k++)d[k]=(d[k]*(c[k]+(c[k]>>7)))>>8;break;case 4:for(int k=0;k<3;k++)d[k]=std::max(0,d[k]-c[k]);break;}
    }}}
extern "C"{
int gx_draw(const Draw*Dp){const Draw&D=*Dp;if(D.nstage>16||D.ntex>8||D.ncoord>8)return -1;{int n=0;for(int i=0;i<D.nstage;i++)n+=D.st[i].itex>=0;if(n>4)return -1;}
  for(int i=0;i<D.ntex;i++){Tex*t=TX[D.tex[i]];ST.maxtexsize=std::max(ST.maxtexsize,t->fmt>=4?0:std::max(t->w,t->h));}
  ST.tris+=D.nt;ST.draws++;ST.verts+=D.nv;ST.maxstages=std::max(ST.maxstages,D.nstage);ST.maxtex=std::max(ST.maxtex,D.ntex);ST.maxcoords=std::max(ST.maxcoords,D.ncoord);
  int nc=D.ncoord;NA=nc*2+((D.col[1])?8:D.col[0]?4:0);std::vector<V> vb(D.nv);const f32*m=D.mvp;
  for(int i=0;i<D.nv;i++){V&v=vb[i];const f32*p=D.pos+i*3;v.x=m[0]*p[0]+m[1]*p[1]+m[2]*p[2]+m[3];v.y=m[4]*p[0]+m[5]*p[1]+m[6]*p[2]+m[7];v.z=m[8]*p[0]+m[9]*p[1]+m[10]*p[2]+m[11];v.w=m[12]*p[0]+m[13]*p[1]+m[14]*p[2]+m[15];
    for(int c=0;c<nc;c++){v.a[c*2]=D.uv[c][i*2];v.a[c*2+1]=D.uv[c][i*2+1];}for(int c=0;c<2;c++)for(int k=0;k<4&&nc*2+c*4<NA;k++)v.a[nc*2+c*4+k]=D.col[c]?D.col[c][i*4+k]:255;}
  for(int t=0;t<D.nt;t++){const V*p[3]={&vb[D.tri[t*3]],&vb[D.tri[t*3+1]],&vb[D.tri[t*3+2]]};
    auto out=[&](auto f){return f(*p[0])&&f(*p[1])&&f(*p[2]);};
    if(out([](const V&v){return v.x<-v.w;})||out([](const V&v){return v.x>v.w;})||out([](const V&v){return v.y<-v.w;})||out([](const V&v){return v.y>v.w;})||out([](const V&v){return v.z<0;})||out([](const V&v){return v.z>v.w;}))continue;
    // cut at the near plane, and at a wide frame round the picture so that the whole numbers cannot overflow
    V a[12],b[12];int n=3;for(int i=0;i<3;i++)a[i]=*p[i];
    auto cut=[&](auto dist){bool any=false;for(int i=0;i<n;i++)if(dist(a[i])<0)any=true;if(!any)return;int k=0;for(int i=0;i<n;i++){const V&P=a[i],&Q=a[(i+1)%n];f32 dp=dist(P),dq=dist(Q);if(dp>=0)b[k++]=P;if((dp<0)!=(dq<0)){f32 s=dp/(dp-dq);V r;r.x=P.x+(Q.x-P.x)*s;r.y=P.y+(Q.y-P.y)*s;r.z=P.z+(Q.z-P.z)*s;r.w=P.w+(Q.w-P.w)*s;for(int j=0;j<NA;j++)r.a[j]=P.a[j]+(Q.a[j]-P.a[j])*s;b[k++]=r;}}n=k;for(int i=0;i<n;i++)a[i]=b[i];};
    cut([](const V&v){return v.z;});if(n<3)continue;cut([](const V&v){return v.w-1e-4f;});if(n<3)continue;
    const f32 G=6;cut([&](const V&v){return v.x+G*v.w;});if(n<3)continue;cut([&](const V&v){return G*v.w-v.x;});if(n<3)continue;cut([&](const V&v){return v.y+G*v.w;});if(n<3)continue;cut([&](const V&v){return G*v.w-v.y;});if(n<3)continue;
    for(int i=1;i+1<n;i++)tri(D,a[0],a[i],a[i+1]);}
  return 0;}
void gx_efb(u8*o){memcpy(o,EFB,sizeof EFB);}void gx_z(u32*o){memcpy(o,ZB,sizeof ZB);}
// to the television: three lines are blended (16:32:16 of 64), then colour is kept once for two dots side by side
void gx_display(u8*o,int soft,int yuv){static u8 T[H][W][3];
  for(int y=0;y<H;y++)for(int x=0;x<W;x++)for(int k=0;k<3;k++){int a=EFB[std::max(0,y-1)][x][k],b=EFB[y][x][k],c=EFB[std::min(H-1,y+1)][x][k];T[y][x][k]=soft?(16*a+32*b+16*c+32)>>6:b;}
  if(!yuv){memcpy(o,T,sizeof T);return;}
  for(int y=0;y<H;y++)for(int x=0;x<W;x+=2){f32 Y[2],cb=0,cr=0;for(int i=0;i<2;i++){f32 r=T[y][x+i][0],g=T[y][x+i][1],b=T[y][x+i][2];Y[i]=std::round(16+.257f*r+.504f*g+.098f*b);cb+=-.148f*r-.291f*g+.439f*b;cr+=.439f*r-.368f*g-.071f*b;}
    cb=std::round(cb/2);cr=std::round(cr/2);for(int i=0;i<2;i++){f32 l=1.164f*(Y[i]-16);f32 c[3]={l+1.596f*cr,l-.813f*cr-.391f*cb,l+2.018f*cb};for(int k=0;k<3;k++)o[(y*W+x+i)*3+k]=(u8)std::clamp((int)std::lround(c[k]),0,255);}}}
}
