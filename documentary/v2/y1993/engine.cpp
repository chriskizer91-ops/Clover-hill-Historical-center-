// A picture engine that works the way DOOM's did in December 1993, written new for Clover Hill.
// 320 x 200 dots, one byte each. Whole numbers only while drawing: positions and texture steps are 16.16 fixed point, angles are 32-bit
// turns looked up in tables of 8192 steps. Walls in upright columns, floors in level spans, light by looking the byte up in one of 32
// darker copies of the palette. No polygons, no depth buffer, no filtering, no looking up or down.
//   g++ -O2 -std=c++17 -o build/engine engine.cpp         the shots talk to it over standard input, see "commands" at the bottom
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <climits>
#include <string>
#include <vector>
#include <map>
#include <algorithm>
#include <iostream>
#include <sstream>
#include <fstream>
typedef int32_t fixed; typedef uint32_t angle; typedef uint8_t byte;
static const int W=320,H=200,FB=16; static const fixed ONE=1<<FB; static const angle A45=0x20000000,A90=0x40000000,A180=0x80000000;
// ---- limits of the original program; going over one stops the engine
static const int MAXVISPLANES=128,MAXDRAWSEGS=256,MAXVISSPRITES=128,MAXOPENINGS=W*64,MAXCLIP=32,LIGHTLEVELS=16,NUMMAPS=32,MAXLIGHTSCALE=48,MAXLIGHTZ=128;
static bool loose=false; // only for looking round while a map is being laid out: lets a picture go over the limits and tells by how much
static void die(const std::string&s){fprintf(stderr,"engine: %s\n",s.c_str());exit(1);}

// ---- fixed point and tables
static inline fixed mul(fixed a,fixed b){return (fixed)(((int64_t)a*b)>>FB);}
static inline fixed dvd(fixed a,fixed b){if((abs(a)>>14)>=abs(b))return (a^b)<0?INT_MIN:INT_MAX;return (fixed)(((int64_t)a<<FB)/b);}
static fixed fsin[10240],*fcos=fsin+2048,ftan[4096]; static angle tanto[2049];
static void tables(){for(int i=0;i<10240;i++)fsin[i]=(fixed)(sin((i+.5)*2*M_PI/8192)*65536);for(int i=0;i<4096;i++){double t=tan((i-2048+.5)*2*M_PI/8192)*65536;ftan[i]=(fixed)std::max(-2147483647.,std::min(2147483647.,t));}
  for(int i=0;i<=2048;i++)tanto[i]=(angle)(atan(i/2048.)/(2*M_PI)*4294967296.);}
static int slope(uint32_t n,uint32_t d){if(d<512)return 2048;uint32_t a=(n<<3)/(d>>8);return a<=2048?a:2048;}

// ---- data, read from a WAD file: the container DOOM kept its own pictures and maps in
struct Lump{std::string name;int pos,size;}; static std::vector<byte> wad; static std::vector<Lump> dir; static std::map<std::string,int> byname;
static int find(const std::string&n){auto i=byname.find(n);return i==byname.end()?-1:i->second;}
static int need(const std::string&n){int i=find(n);if(i<0)die("no lump "+n);return i;}
static const byte*data(int l){return &wad[dir[l].pos];}
static inline int s16(const byte*p){return (int16_t)(p[0]|p[1]<<8);} static inline int s32(const byte*p){return (int32_t)(p[0]|p[1]<<8|p[2]<<16|(uint32_t)p[3]<<24);}
static std::string nm(const byte*p){char b[9]={0};memcpy(b,p,8);return b;}
struct Texture{std::string name;int w,h,mask;std::vector<byte> flat;const byte*patch;}; // flat = column after column; patch = the lone patch, for see-through walls
static std::vector<Texture> tex; static std::map<std::string,int> texno; static std::vector<int> texnow; // texnow: which picture an animated wall shows now
static std::vector<const byte*> flats; static std::vector<std::string> flatname; static std::map<std::string,int> flatno; static std::vector<int> flatnow; static int skyflat; static int skytex;
struct Rot{int lump=-1;bool flip=false;}; struct Frame{bool rotate=false;Rot r[8];}; static std::map<std::string,std::map<char,Frame>> sprites;
static const byte*maps; // the 32 darker palettes
static int texnum(const std::string&n){if(n=="-"||n.empty())return 0;auto i=texno.find(n);if(i==texno.end())die("no texture "+n);return i->second;}
static int flatnum(const std::string&n){auto i=flatno.find(n);if(i==flatno.end())die("no flat "+n);return i->second;}
static void loadwad(const char*fn){std::ifstream f(fn,std::ios::binary);wad.assign(std::istreambuf_iterator<char>(f),{});if(wad.size()<12)die("no game data, run build.py");int n=s32(&wad[4]),o=s32(&wad[8]);
  for(int i=0;i<n;i++){const byte*p=&wad[o+16*i];dir.push_back({nm(p+8),s32(p),s32(p+4)});if(!byname.count(dir.back().name))byname[dir.back().name]=i;}
  maps=data(need("COLORMAP"));tex.push_back({"-",0,0,0,{},nullptr});
  const byte*pn=data(need("PNAMES")),*t1=data(need("TEXTURE1"));int nt=s32(t1);
  for(int i=0;i<nt;i++){const byte*t=t1+s32(t1+4+4*i);Texture T;T.name=nm(t);T.w=s16(t+12);T.h=s16(t+14);T.mask=1;while(T.mask*2<=T.w)T.mask*=2;T.mask--;T.flat.assign(T.w*128,0);T.patch=nullptr;int np=s16(t+20);
    if(T.h>128)die("wall picture higher than 128: "+T.name);
    for(int k=0;k<np;k++){const byte*q=t+22+10*k;const byte*P=data(need(nm(pn+4+8*s16(q+4))));int ox=s16(q),oy=s16(q+2),pw=s16(P);if(np==1)T.patch=P;
      for(int x=0;x<pw;x++){if(ox+x<0||ox+x>=T.w)continue;const byte*c=P+s32(P+8+4*x);while(*c!=255){for(int y=0;y<c[1];y++)if(oy+c[0]+y<T.h)T.flat[(ox+x)*128+oy+c[0]+y]=c[3+y];c+=c[1]+4;}}}
    for(int x=0;x<T.w;x++)for(int y=T.h;y<128;y++)T.flat[x*128+y]=T.flat[x*128+y%T.h];
    texno[T.name]=tex.size();tex.push_back(T);}
  for(size_t i=0;i<tex.size();i++)texnow.push_back(i);
  for(int i=need("F_START")+1;i<need("F_END");i++){flatno[dir[i].name]=flats.size();flats.push_back(data(i));flatname.push_back(dir[i].name);if(dir[i].size!=4096&&dir[i].name!="F_SKY1")die("a floor picture is not 64 x 64");flatnow.push_back(flatnow.size());}
  skyflat=flatnum("F_SKY1");
  for(int i=need("S_START")+1;i<need("S_END");i++){const std::string&s=dir[i].name;std::string n=s.substr(0,4);auto put=[&](char f,char r,bool flip){Frame&F=sprites[n][f];if(r=='0'){for(auto&x:F.r)x={i,flip};}else{F.rotate=true;F.r[r-'1']={i,flip};}};
    put(s[4],s[5],false);if(s.size()>=8)put(s[6],s[7],true);}
}

// ---- the map, and the tree it is cut into. DOOM's tree was made once by the level tools; here it is made when a map is loaded, and again if a wall was moved
struct Sector{fixed floor,ceil;int ffl,cfl,light;std::vector<int> things;int seen=0;};
struct Side{fixed off,row;int top,bot,mid,sec;}; struct Line{fixed x1,y1,x2,y2;int flags;int side[2];}; // flag 8: upper unpegged, 16: lower unpegged
struct Seg{fixed x1,y1,x2,y2;angle ang;fixed off;int line,side;int front,back;}; struct Sub{int first,n,sec;}; struct Node{fixed x,y,dx,dy;fixed box[2][4];int child[2];}; // box: top bottom left right
static std::vector<Sector> sectors;static std::vector<Side> sides;static std::vector<Line> lines;static std::vector<Seg> segs;static std::vector<Sub> subs;static std::vector<Node> nodes; static const int LEAF=1<<30;
static std::vector<std::pair<fixed,fixed>> verts;
struct Thing{fixed x,y,z;angle a;const Frame*fr;bool bright;}; static std::vector<Thing> things;
static angle bam(double dx,double dy){double t=atan2(dy,dx)/(2*M_PI);t-=floor(t);return (angle)(((uint32_t)lrint(t*65536)&65535)<<16);}
static int splits; static bool whole=false; // whole: cut walls only at whole units, as the level files of 1993 had to
static double dist(const Seg&p,double x,double y){double dx=(double)p.x2-p.x1,dy=(double)p.y2-p.y1;return ((x-p.x1)*dy-(y-p.y1)*dx)/std::hypot(dx,dy)/65536;} // more than 0: on the right hand, the front
static int build(std::vector<Seg>&s,fixed*box){box[0]=box[3]=INT_MIN;box[1]=box[2]=INT_MAX;for(auto&g:s)for(int k=0;k<2;k++){fixed x=k?g.x2:g.x1,y=k?g.y2:g.y1;box[0]=std::max(box[0],y);box[1]=std::min(box[1],y);box[2]=std::min(box[2],x);box[3]=std::max(box[3],x);}
  const double E=.02;long best=LONG_MAX;int bi=-1;
  for(size_t i=0;i<s.size();i++){int f=0,b=0,c=0;for(auto&g:s){double d1=dist(s[i],g.x1,g.y1),d2=dist(s[i],g.x2,g.y2);if(fabs(d1)<=E&&fabs(d2)<=E){double q=((double)g.x2-g.x1)*((double)s[i].x2-s[i].x1)+((double)g.y2-g.y1)*((double)s[i].y2-s[i].y1);if(q>0)f++;else b++;}else if(d1>=-E&&d2>=-E)f++;else if(d1<=E&&d2<=E)b++;else c++;}
    if(!b&&!c)continue;long cost=c*8L+labs((long)f-b);if(cost<best){best=cost;bi=i;}}
  if(bi<0){Sub u{(int)segs.size(),(int)s.size(),s[0].front};for(auto&g:s)segs.push_back(g);subs.push_back(u);return LEAF|(int)(subs.size()-1);}
  Seg p=s[bi];std::vector<Seg> F,B;
  for(auto&g:s){double d1=dist(p,g.x1,g.y1),d2=dist(p,g.x2,g.y2);if(fabs(d1)<=E&&fabs(d2)<=E){double q=((double)g.x2-g.x1)*((double)p.x2-p.x1)+((double)g.y2-g.y1)*((double)p.y2-p.y1);(q>0?F:B).push_back(g);}else if(d1>=-E&&d2>=-E)F.push_back(g);else if(d1<=E&&d2<=E)B.push_back(g);
    else{double t=d1/(d1-d2);fixed mx=(fixed)lrint(g.x1+t*((double)g.x2-g.x1)),my=(fixed)lrint(g.y1+t*((double)g.y2-g.y1));if(whole){mx=(fixed)lrint(mx/65536.)*ONE;my=(fixed)lrint(my/65536.)*ONE;if((mx==g.x1&&my==g.y1)||(mx==g.x2&&my==g.y2)){(fabs(d1)>fabs(d2)?(d1>0?F:B):(d2>0?F:B)).push_back(g);continue;}}Seg a=g,b=g;a.x2=mx;a.y2=my;b.x1=mx;b.y1=my;b.off=g.off+(fixed)lrint(std::hypot((double)mx-g.x1,(double)my-g.y1));if(whole)b.off=(fixed)lrint(b.off/65536.)*ONE;splits++;(d1>0?F:B).push_back(a);(d1>0?B:F).push_back(b);}}
  if(B.empty()){Sub u{(int)segs.size(),(int)s.size(),s[0].front};for(auto&g:s)segs.push_back(g);subs.push_back(u);return LEAF|(int)(subs.size()-1);}
  Node n;n.x=p.x1;n.y=p.y1;n.dx=p.x2-p.x1;n.dy=p.y2-p.y1;int id=nodes.size();nodes.push_back(n);int c0=build(F,n.box[0]),c1=build(B,n.box[1]);n.child[0]=c0;n.child[1]=c1;nodes[id]=n;return id;}
static int root;
static void tree(){segs.clear();subs.clear();nodes.clear();splits=0;std::vector<Seg> s;for(size_t i=0;i<lines.size();i++){auto&l=lines[i];if(l.x1==l.x2&&l.y1==l.y2)continue;for(int k=0;k<2;k++)if(l.side[k]>=0){Seg g;if(!k){g.x1=l.x1;g.y1=l.y1;g.x2=l.x2;g.y2=l.y2;}else{g.x1=l.x2;g.y1=l.y2;g.x2=l.x1;g.y2=l.y1;}
    g.ang=bam((double)g.x2-g.x1,(double)g.y2-g.y1);g.off=0;g.line=i;g.side=k;g.front=sides[l.side[k]].sec;g.back=l.side[1-k]>=0?sides[l.side[1-k]].sec:-1;s.push_back(g);}}
  fixed b[4];root=build(s,b);}
static void loadmap(const std::string&n){int m=need(n);const byte*p;int c;verts.clear();lines.clear();sides.clear();sectors.clear();
  // the lumps that follow the marker, in DOOM's order: THINGS LINEDEFS SIDEDEFS VERTEXES ... SECTORS
  std::map<std::string,int> L;for(int i=m+1;i<=m+10&&i<(int)dir.size()&&!L.count(dir[i].name);i++)L[dir[i].name]=i;
  p=data(L["VERTEXES"]);c=dir[L["VERTEXES"]].size/4;for(int i=0;i<c;i++)verts.push_back({s16(p+4*i)*ONE,s16(p+4*i+2)*ONE});
  p=data(L["SECTORS"]);c=dir[L["SECTORS"]].size/26;for(int i=0;i<c;i++,p+=26){Sector s;s.floor=s16(p)*ONE;s.ceil=s16(p+2)*ONE;s.ffl=flatnum(nm(p+4));s.cfl=flatnum(nm(p+12));s.light=s16(p+20);sectors.push_back(s);}
  p=data(L["SIDEDEFS"]);c=dir[L["SIDEDEFS"]].size/30;for(int i=0;i<c;i++,p+=30)sides.push_back({s16(p)*ONE,s16(p+2)*ONE,texnum(nm(p+4)),texnum(nm(p+12)),texnum(nm(p+20)),s16(p+28)});
  p=data(L["LINEDEFS"]);c=dir[L["LINEDEFS"]].size/14;for(int i=0;i<c;i++,p+=14){Line l;int a=s16(p),b=s16(p+2);l.x1=verts[a].first;l.y1=verts[a].second;l.x2=verts[b].first;l.y2=verts[b].second;l.flags=s16(p+4);l.side[0]=s16(p+10);l.side[1]=s16(p+12);lines.push_back(l);}
  tree();}
static int onside(fixed x,fixed y,const Node&n){return ((int64_t)x-n.x)*n.dy-((int64_t)y-n.y)*(int64_t)n.dx>0?0:1;}
static int sectorat(fixed x,fixed y){int n=root;while(!(n&LEAF))n=nodes[n].child[onside(x,y,nodes[n])];return subs[n&~LEAF].sec;}

// ---- the picture and its log. Every stroke of the engine goes through column() or span(), in the order the engine makes them
static byte screen[W*H],keep[W*H]; static byte seen[W*H]; static int limitn=-1; static long strokes; static std::string kinds; static std::vector<std::pair<char,int>> runs; static long pix; static int mapuse[NUMMAPS];
static bool stroke(char k,int n){if(runs.empty()||runs.back().first!=k)runs.push_back({k,0});runs.back().second++;pix+=n;return limitn<0||strokes++<limitn;}
static const fixed cx=W/2*ONE,cy=H/2*ONE,proj=cx; static int xof[4096]; static angle aof[W+1]; static angle clipa; static fixed yslope[H],distscale[W]; static int scalelight[LIGHTLEVELS][MAXLIGHTSCALE],zlight[LIGHTLEVELS][MAXLIGHTZ];
static void lens(){fixed foc=dvd(cx,ftan[2048+1024]);for(int i=0;i<4096;i++){int t;if(ftan[i]>2*ONE)t=-1;else if(ftan[i]<-2*ONE)t=W+1;else{t=mul(ftan[i],foc);t=(cx-t+ONE-1)>>FB;t=std::max(-1,std::min(W+1,t));}xof[i]=t;}
  for(int x=0;x<=W;x++){int i=0;while(xof[i]>x)i++;aof[x]=((angle)i<<19)-A90;}for(int i=0;i<4096;i++){if(xof[i]==-1)xof[i]=0;else if(xof[i]==W+1)xof[i]=W;}clipa=aof[0];
  for(int i=0;i<H;i++){fixed dy=abs(((i-H/2)<<FB)+ONE/2);yslope[i]=dvd(cx,dy);}for(int i=0;i<W;i++)distscale[i]=dvd(ONE,abs(fcos[aof[i]>>19]));
  for(int i=0;i<LIGHTLEVELS;i++){int s=(LIGHTLEVELS-1-i)*2*NUMMAPS/LIGHTLEVELS;for(int j=0;j<MAXLIGHTSCALE;j++)scalelight[i][j]=std::max(0,std::min(NUMMAPS-1,s-j/2));
    for(int j=0;j<MAXLIGHTZ;j++){fixed sc=dvd(cx,(j+1)<<20)>>12;zlight[i][j]=std::max(0,std::min(NUMMAPS-1,s-sc/2));}}}
static void column(char kind,int x,int yl,int yh,const byte*src,fixed mid,fixed step,int map){if(yh<yl)return;if(x<0||x>=W||yl<0||yh>=H)die("column off the screen");mapuse[map]++;if(!stroke(kind,yh-yl+1))return;const byte*m=maps+256*map;byte*d=screen+yl*W+x;fixed f=(fixed)((uint32_t)mid+(uint32_t)(yl-H/2)*(uint32_t)step);
  byte*e=seen+(d-screen);for(int y=yl;y<=yh;y++){*e=1;e+=W;*d=m[src[(f>>FB)&127]];d+=W;f=(fixed)((uint32_t)f+(uint32_t)step);}}
static void span(int y,int x1,int x2,const byte*src,fixed u,fixed v,fixed du,fixed dv,int map){mapuse[map]++;if(!stroke('F',x2-x1+1))return;const byte*m=maps+256*map;byte*d=screen+y*W+x1;memset(seen+y*W+x1,1,x2-x1+1);
  // as in the DOS program: both texture positions share one 32-bit register, 6 bits of dot and 10 bits of fraction each. The floor's own little tremble comes from that
  uint32_t p=(((uint32_t)u<<10)&0xffff0000u)|(((uint32_t)v>>6)&0xffffu),st=(((uint32_t)du<<10)&0xffff0000u)|(((uint32_t)dv>>6)&0xffffu);for(int x=x1;x<=x2;x++){*d++=m[src[((p>>4)&4032)|(p>>26)]];p+=st;}}

// ---- the view
static fixed vx,vy,vz,vsin,vcos; static angle va; static int valid; static int tic;
struct Plane{fixed h;int pic,light,x1,x2;byte*top,*bot;byte T[W+2],B[W+2];}; static Plane planes[MAXVISPLANES]; static int nplanes; static short openings[MAXOPENINGS]; static int nopen; static short fclip[W],cclip[W];
struct DS{int seg,x1,x2;fixed s1,s2,step;int sil;fixed bh,th;short*topc,*botc,*mcol;}; static DS ds[MAXDRAWSEGS*4]; static int nds;
struct Vis{int x1,x2;fixed gx,gy,gz,gzt,start,scale,xi,mid;const byte*patch;int map;}; static Vis vis[MAXVISSPRITES*4]; static int nvis,maxclip;
static short full[W],none[W]; struct Clip{int a,b;}; static Clip clip[MAXCLIP+2]; static int nclip;
static angle toangle(fixed x,fixed y){int64_t X=(int64_t)x-vx,Y=(int64_t)y-vy;uint32_t ax=X<0?-X:X,ay=Y<0?-Y:Y;if(!ax&&!ay)return 0;
  if(X>=0)return Y>=0?(ax>ay?tanto[slope(ay,ax)]:A90-1-tanto[slope(ax,ay)]):(ax>ay?-tanto[slope(ay,ax)]:A90*3+tanto[slope(ax,ay)]);
  return Y>=0?(ax>ay?A180-1-tanto[slope(ay,ax)]:A90+tanto[slope(ax,ay)]):(ax>ay?A180+tanto[slope(ay,ax)]:A90*3-1-tanto[slope(ax,ay)]);}
static fixed todist(fixed x,fixed y){fixed dx=abs(x-vx),dy=abs(y-vy);if(dy>dx)std::swap(dx,dy);if(!dx)return 0;int a=(tanto[dvd(dy,dx)>>5]+A90)>>19;return dvd(dx,fsin[a]);}
static Plane*findplane(fixed h,int pic,int light){if(pic==skyflat){h=0;light=0;}for(int i=0;i<nplanes;i++)if(planes[i].h==h&&planes[i].pic==pic&&planes[i].light==light)return &planes[i];if(nplanes==MAXVISPLANES)die("more than 128 floor pieces");Plane*p=&planes[nplanes++];p->h=h;p->pic=pic;p->light=light;p->x1=W;p->x2=-1;p->top=p->T+1;p->bot=p->B+1;memset(p->T,255,sizeof p->T);return p;}
static Plane*checkplane(Plane*p,int a,int b){int il,ih,ul,uh,x;if(a<p->x1){il=p->x1;ul=a;}else{ul=p->x1;il=a;}if(b>p->x2){ih=p->x2;uh=b;}else{uh=p->x2;ih=b;}for(x=il;x<=ih;x++)if(p->top[x]!=255)break;if(x>ih){p->x1=ul;p->x2=uh;return p;}
  if(nplanes==MAXVISPLANES)die("more than 128 floor pieces");Plane*q=&planes[nplanes++];q->h=p->h;q->pic=p->pic;q->light=p->light;q->x1=a;q->x2=b;q->top=q->T+1;q->bot=q->B+1;memset(q->T,255,sizeof q->T);return q;}
static Plane*floorp,*ceilp; static Sector*fs; static const Seg*cur; static angle rwa1;
static int lightnum(const Seg*s,int light){int n=light>>4;if(s->y1==s->y2)n--;else if(s->x1==s->x2)n++;return std::max(0,std::min(LIGHTLEVELS-1,n));} // walls running east-west a step darker, north-south a step lighter
static fixed wallscale(angle va2,angle norm,fixed d){fixed sa=fsin[(A90+(va2-va))>>19],sb=fsin[(A90+(va2-norm))>>19];fixed num=mul(proj,sb),den=mul(d,sa);if(den>(num>>16)){fixed s=dvd(num,den);return s>64*ONE?64*ONE:s<256?256:s;}return 64*ONE;}
static void wall(int a,int b){ // R_StoreWallRange and its loop
  if(nds>=(loose?4:1)*MAXDRAWSEGS)die("more than 256 wall pieces");DS&D=ds[nds];const Line&l=lines[cur->line];const Side&sd=sides[l.side[cur->side]];Sector*bs=cur->back>=0?&sectors[cur->back]:nullptr;
  angle norm=cur->ang+A90;angle oa=(angle)abs((int)(norm-rwa1));if(oa>A90)oa=A90;fixed hyp=todist(cur->x1,cur->y1),rd=mul(hyp,fsin[(A90-oa)>>19]);
  D.seg=cur-&segs[0];D.x1=a;D.x2=b;fixed sc=D.s1=wallscale(va+aof[a],norm,rd),st=0;if(b>a){D.s2=wallscale(va+aof[b],norm,rd);st=D.step=(D.s2-sc)/(b-a);}else{D.s2=D.s1;D.step=0;}
  fixed wt=fs->ceil-vz,wb=fs->floor-vz,wh=0,wl=0,midm=0,topm=0,botm=0;int mid=0,top=0,bot=0;bool masked=false,mf,mc;D.mcol=nullptr;
  if(!bs){mid=texnow[sd.mid];mf=mc=true;midm=(l.flags&16)?fs->floor+tex[sd.mid].h*ONE-vz:wt;midm+=sd.row;D.sil=3;D.topc=full;D.botc=none;D.bh=INT_MAX;D.th=INT_MIN;}
  else{D.topc=D.botc=nullptr;D.sil=0;if(fs->floor>bs->floor){D.sil=1;D.bh=fs->floor;}else if(bs->floor>vz){D.sil=1;D.bh=INT_MAX;}if(fs->ceil<bs->ceil){D.sil|=2;D.th=fs->ceil;}else if(bs->ceil<vz){D.sil|=2;D.th=INT_MIN;}
    if(bs->ceil<=fs->floor){D.botc=none;D.bh=INT_MAX;D.sil|=1;}if(bs->floor>=fs->ceil){D.topc=full;D.th=INT_MIN;D.sil|=2;}
    wh=bs->ceil-vz;wl=bs->floor-vz;if(fs->cfl==skyflat&&bs->cfl==skyflat)wt=wh;
    mf=wl!=wb||bs->ffl!=fs->ffl||bs->light!=fs->light;mc=wh!=wt||bs->cfl!=fs->cfl||bs->light!=fs->light;if(bs->ceil<=fs->floor||bs->floor>=fs->ceil)mf=mc=true;
    if(wh<wt){top=texnow[sd.top];topm=(l.flags&8)?wt:bs->ceil+tex[sd.top].h*ONE-vz;}if(wl>wb){bot=texnow[sd.bot];botm=(l.flags&16)?wt:wl;}topm+=sd.row;botm+=sd.row;
    if(sd.mid){masked=true;if(nopen+b-a+1>MAXOPENINGS)die("out of openings");D.mcol=openings+nopen-a;nopen+=b-a+1;}}
  fixed ro=0;angle ca=0;int ln=0;bool textured=mid||top||bot||masked;
  if(textured){angle o=norm-rwa1;if(o>A180)o=-o;if(o>A90)o=A90;ro=mul(hyp,fsin[o>>19]);if(norm-rwa1<A180)ro=-ro;ro+=sd.off+cur->off;ca=A90+va-norm;ln=lightnum(cur,fs->light);}
  if(fs->floor>=vz)mf=false;if(fs->ceil<=vz&&fs->cfl!=skyflat)mc=false;
  wt>>=4;wb>>=4;fixed ts=-mul(st,wt),tf=(cy>>4)-mul(wt,sc),bst=-mul(st,wb),bf=(cy>>4)-mul(wb,sc),ph=0,phs=0,pl=0,pls=0;
  if(bs){wh>>=4;wl>>=4;if(wh<wt){ph=(cy>>4)-mul(wh,sc);phs=-mul(st,wh);}if(wl>wb){pl=(cy>>4)-mul(wl,sc);pls=-mul(st,wl);}}
  if(mc)ceilp=checkplane(ceilp,a,b);if(mf)floorp=checkplane(floorp,a,b);
  for(int x=a;x<=b;x++){int yl=(tf+4095)>>12;if(yl<cclip[x]+1)yl=cclip[x]+1;
    if(mc){int t=cclip[x]+1,o=yl-1;if(o>=fclip[x])o=fclip[x]-1;if(t<=o){ceilp->top[x]=t;ceilp->bot[x]=o;}}
    int yh=bf>>12;if(yh>=fclip[x])yh=fclip[x]-1;
    if(mf){int t=yh+1,o=fclip[x]-1;if(t<=cclip[x])t=cclip[x]+1;if(t<=o){floorp->top[x]=t;floorp->bot[x]=o;}}
    fixed tc=0,is=0;int m=0;if(textured){tc=(ro-mul(ftan[((ca+aof[x])>>19)&4095],rd))>>FB;int i=sc>>12;if(i>=MAXLIGHTSCALE)i=MAXLIGHTSCALE-1;m=scalelight[ln][i];is=(fixed)(0xffffffffu/(uint32_t)sc);}
    auto col=[&](int t){return &tex[t].flat[(tc&tex[t].mask)*128];};
    if(mid){column('W',x,yl,yh,col(mid),midm,is,m);cclip[x]=H;fclip[x]=-1;}
    else{if(top){int q=ph>>12;ph+=phs;if(q>=fclip[x])q=fclip[x]-1;if(q>=yl){column('W',x,yl,q,col(top),topm,is,m);cclip[x]=q;}else cclip[x]=yl-1;}else if(mc)cclip[x]=yl-1;
      if(bot){int q=(pl+4095)>>12;pl+=pls;if(q<=cclip[x])q=cclip[x]+1;if(q<=yh){column('W',x,q,yh,col(bot),botm,is,m);fclip[x]=q;}else fclip[x]=yh+1;}else if(mf)fclip[x]=yh+1;
      if(masked)D.mcol[x]=(short)tc;}
    sc+=st;tf+=ts;bf+=bst;}
  int n=b-a+1;if(((D.sil&2)||masked)&&!D.topc){if(nopen+n>MAXOPENINGS)die("out of openings");memcpy(openings+nopen,cclip+a,2*n);D.topc=openings+nopen-a;nopen+=n;}
  if(((D.sil&1)||masked)&&!D.botc){if(nopen+n>MAXOPENINGS)die("out of openings");memcpy(openings+nopen,fclip+a,2*n);D.botc=openings+nopen-a;nopen+=n;}
  if(masked&&!(D.sil&2)){D.sil|=2;D.th=INT_MIN;}if(masked&&!(D.sil&1)){D.sil|=1;D.bh=INT_MAX;}nds++;}
static void clipwall(int a,int b,bool solid){int i=0;while(clip[i].b<a-1)i++;int s=i;
  if(a<clip[i].a){if(b<clip[i].a-1){wall(a,b);if(solid){for(int k=nclip;k>i;k--)clip[k]=clip[k-1];clip[i]={a,b};nclip++;if(nclip>MAXCLIP)die("more than 32 clip posts");maxclip=std::max(maxclip,nclip);}return;}wall(a,clip[i].a-1);if(solid)clip[i].a=a;}
  if(b<=clip[i].b)return;int n=i;
  while(b>=clip[n+1].a-1){wall(clip[n].b+1,clip[n+1].a-1);n++;if(b<=clip[n].b){if(solid){clip[s].b=clip[n].b;goto crunch;}return;}}
  wall(clip[n].b+1,b);if(!solid)return;clip[s].b=b;
crunch:if(n!=s){int d=n-s;for(int k=n+1;k<nclip;k++)clip[k-d]=clip[k];nclip-=d;}}
static bool range(angle a1,angle a2,int&x1,int&x2){angle sp=a1-a2,t=a1+clipa;if(t>2*clipa){t-=2*clipa;if(t>=sp)return false;a1=clipa;}t=clipa-a2;if(t>2*clipa){t-=2*clipa;if(t>=sp)return false;a2=-clipa;}x1=xof[(a1+A90)>>19];x2=xof[(a2+A90)>>19];return x1!=x2;}
static void addline(const Seg&g){cur=&g;angle a1=toangle(g.x1,g.y1),a2=toangle(g.x2,g.y2);if(a1-a2>=A180)return;rwa1=a1;int x1,x2;if(!range(a1-va,a2-va,x1,x2))return;const Sector*b=g.back>=0?&sectors[g.back]:nullptr;
  if(!b||b->ceil<=fs->floor||b->floor>=fs->ceil){clipwall(x1,x2-1,true);return;}
  if(b->ceil==fs->ceil&&b->floor==fs->floor&&b->cfl==fs->cfl&&b->ffl==fs->ffl&&b->light==fs->light&&!sides[lines[g.line].side[g.side]].mid)return;clipwall(x1,x2-1,false);}
static bool boxseen(const fixed*b){static const int cc[12][4]={{3,0,2,1},{3,0,2,0},{3,1,2,0},{0,0,0,0},{2,0,2,1},{0,0,0,0},{3,1,3,0},{0,0,0,0},{2,0,3,1},{2,1,3,1},{2,1,3,0},{0,0,0,0}};
  int bx=vx<=b[2]?0:vx<b[3]?1:2,by=vy>=b[0]?0:vy>b[1]?1:2,p=by*4+bx;if(p==5)return true;angle a1=toangle(b[cc[p][0]],b[cc[p][1]])-va,a2=toangle(b[cc[p][2]],b[cc[p][3]])-va;if(a1-a2>=A180)return true;int x1,x2;if(!range(a1,a2,x1,x2))return false;x2--;int i=0;while(clip[i].b<x2)i++;return !(x1>=clip[i].a&&x2<=clip[i].b);}
static void project(const Thing&t,const int*lights){fixed tx=t.x-vx,ty=t.y-vy,tz=mul(tx,vcos)+mul(ty,vsin);if(tz<4*ONE)return;fixed xs=dvd(proj,tz),sx=mul(tx,vsin)-mul(ty,vcos);if(abs((int64_t)sx)>((int64_t)tz<<2))return;
  int r=0;if(t.fr->rotate)r=(toangle(t.x,t.y)-t.a+(A45/2)*9)>>29;const Rot&R=t.fr->r[r];if(R.lump<0)die("a sprite has no picture for this side");const byte*p=data(R.lump);int pw=s16(p),lo=s16(p+4),to=s16(p+6);
  sx-=lo*ONE;int x1=(cx+mul(sx,xs))>>FB;if(x1>W)return;sx+=pw*ONE;int x2=((cx+mul(sx,xs))>>FB)-1;if(x2<0)return;if(nvis>=(loose?4:1)*MAXVISSPRITES)die("more than 128 sprites in the picture");
  Vis&v=vis[nvis++];v.scale=xs;v.gx=t.x;v.gy=t.y;v.gz=t.z;v.gzt=t.z+to*ONE;v.mid=v.gzt-vz;v.x1=std::max(0,x1);v.x2=std::min(W-1,x2);fixed is=dvd(ONE,xs);if(R.flip){v.start=pw*ONE-1;v.xi=-is;}else{v.start=0;v.xi=is;}if(v.x1>x1)v.start+=v.xi*(v.x1-x1);v.patch=p;
  int i=xs>>12;v.map=t.bright?0:lights[std::min(i,MAXLIGHTSCALE-1)];}
static void subsector(int n){Sub&s=subs[n];fs=&sectors[s.sec];floorp=fs->floor<vz?findplane(fs->floor,fs->ffl,fs->light):nullptr;ceilp=fs->ceil>vz||fs->cfl==skyflat?findplane(fs->ceil,fs->cfl,fs->light):nullptr;
  if(fs->seen!=valid){fs->seen=valid;for(int t:fs->things)project(things[t],scalelight[std::max(0,std::min(15,fs->light>>4))]);}for(int i=0;i<s.n;i++)addline(segs[s.first+i]);}
static void walk(int n){while(!(n&LEAF)){const Node&b=nodes[n];int s=onside(vx,vy,b);walk(b.child[s]);if(!boxseen(b.box[s^1]))return;n=b.child[s^1];}subsector(n&~LEAF);}
static int spanstart[H]; static fixed bxs,bys;
static void drawplanes(){for(int i=0;i<nplanes;i++){Plane&p=planes[i];if(p.x1>p.x2)continue;
    if(p.pic==skyflat){for(int x=p.x1;x<=p.x2;x++)if(p.top[x]<=p.bot[x]&&p.top[x]!=255){const Texture&T=tex[skytex];int c=((va+aof[x])>>22)&T.mask;column('S',x,p.top[x],p.bot[x],&T.flat[c*128],100*ONE,ONE,0);}continue;}
    const byte*src=flats[flatnow[p.pic]];fixed ph=abs(p.h-vz);const int*zl=zlight[std::max(0,std::min(15,p.light>>4))];p.top[p.x2+1]=255;p.top[p.x1-1]=255;
    auto mapit=[&](int y,int a,int b){fixed d=mul(ph,yslope[y]),du=mul(d,bxs),dv=mul(d,bys),len=mul(d,distscale[a]);angle an=(va+aof[a])>>19;int i=std::min(d>>20,MAXLIGHTZ-1);span(y,a,b,src,vx+mul(fcos[an],len),-vy-mul(fsin[an],len),du,dv,zl[i]);};
    for(int x=p.x1;x<=p.x2+1;x++){int t1=p.top[x-1],b1=p.bot[x-1],t2=p.top[x],b2=p.bot[x];while(t1<t2&&t1<=b1){mapit(t1,spanstart[t1],x-1);t1++;}while(b1>b2&&b1>=t1){mapit(b1,spanstart[b1],x-1);b1--;}while(t2<t1&&t2<=b2)spanstart[t2++]=x;while(b2>b1&&b2>=t2)spanstart[b2--]=x;}}}
static void posts(char kind,int x,const byte*c,fixed mid,fixed sc,fixed is,fixed top,int fl,int ce,int map){for(;*c!=255;c+=c[1]+4){int64_t t=(int64_t)top+(int64_t)sc*c[0],b=t+(int64_t)sc*c[1];int yl=(int)((t+ONE-1)>>FB),yh=(int)((b-1)>>FB);if(yh>=fl)yh=fl-1;if(yl<=ce)yl=ce+1;if(yl<=yh)column(kind,x,yl,yh,c+3,mid-c[0]*ONE,is,map);}}
static void maskedwall(DS&d,int a,int b){const Seg&g=segs[d.seg];const Line&l=lines[g.line];const Side&sd=sides[l.side[g.side]];const Sector&f=sectors[g.front],&k=sectors[g.back];const Texture&T=tex[texnow[sd.mid]];if(!T.patch)die("a see-through wall must be made of one patch");int ln=lightnum(&g,f.light);
  fixed sc=d.s1+(a-d.x1)*d.step,mid=(l.flags&16)?std::max(f.floor,k.floor)+T.h*ONE-vz:std::min(f.ceil,k.ceil)-vz;mid+=sd.row;int pw=s16(T.patch);
  for(int x=a;x<=b;x++,sc+=d.step)if(d.mcol[x]!=SHRT_MAX){int i=std::min(sc>>12,MAXLIGHTSCALE-1);int c=d.mcol[x]&T.mask;if(c<pw)posts('M',x,T.patch+s32(T.patch+8+4*c),mid,sc,(fixed)(0xffffffffu/(uint32_t)sc),cy-mul(mid,sc),d.botc[x],d.topc[x],scalelight[ln][i]);d.mcol[x]=SHRT_MAX;}}
static void drawsprite(Vis&s){short cb[W],ct[W];for(int x=s.x1;x<=s.x2;x++)cb[x]=ct[x]=-2;
  for(int i=nds-1;i>=0;i--){DS&d=ds[i];if(d.x1>s.x2||d.x2<s.x1||(!d.sil&&!d.mcol))continue;int a=std::max(d.x1,s.x1),b=std::min(d.x2,s.x2);fixed lo=std::min(d.s1,d.s2),hi=std::max(d.s1,d.s2);const Seg&g=segs[d.seg];bool front=((int64_t)s.gx-g.x1)*((int64_t)g.y2-g.y1)-((int64_t)s.gy-g.y1)*((int64_t)g.x2-g.x1)>0; // sprite in front of the wall?
    if(hi<s.scale||(lo<s.scale&&front)){if(d.mcol)maskedwall(d,a,b);continue;}
    int q=d.sil;if(s.gz>=d.bh)q&=~1;if(s.gzt<=d.th)q&=~2;if(q&1)for(int x=a;x<=b;x++)if(cb[x]==-2)cb[x]=d.botc[x];if(q&2)for(int x=a;x<=b;x++)if(ct[x]==-2)ct[x]=d.topc[x];}
  fixed top=cy-mul(s.mid,s.scale),f=s.start;for(int x=s.x1;x<=s.x2;x++,f+=s.xi)posts('T',x,s.patch+s32(s.patch+8+4*(f>>FB)),s.mid,s.scale,abs(s.xi),top,cb[x]==-2?H:cb[x],ct[x]==-2?-1:ct[x],s.map);}
static void render(){valid++;nplanes=nds=nvis=nopen=0;strokes=0;runs.clear();pix=0;memset(seen,0,sizeof seen);memset(mapuse,0,sizeof mapuse);clip[0]={-0x7fffffff,-1};clip[1]={W,0x7fffffff};nclip=2;maxclip=2;for(int x=0;x<W;x++){fclip[x]=H;cclip[x]=-1;full[x]=H;none[x]=-1;}
  vsin=fsin[va>>19];vcos=fcos[va>>19];angle a=(va-A90)>>19;bxs=dvd(fcos[a],cx);bys=-dvd(fsin[a],cx);
  for(auto&s:sectors)s.things.clear();for(size_t i=0;i<things.size();i++)sectors[sectorat(things[i].x,things[i].y)].things.push_back(i);
  walk(root);drawplanes();std::stable_sort(vis,vis+nvis,[](const Vis&a,const Vis&b){return a.scale<b.scale;});for(int i=0;i<nvis;i++)drawsprite(vis[i]);for(int i=nds-1;i>=0;i--)if(ds[i].mcol)maskedwall(ds[i],ds[i].x1,ds[i].x2);}

// ---- commands, one a line. Lengths are map units (Pip is about 60 high), angles degrees, 0 = east, 90 = north
//  whole 1|0 (cut walls at whole units, as DOOM's files did) | tree FILE (write the cut map, for proof_doom.py)
//  map NAME | sky TEXTURE | tic N | cam X Y Z ANGLE | things (forget all) | t SPRITE FRAME X Y DZ ANGLE BRIGHT (DZ above the floor)
//  line I X1 Y1 X2 Y2 (move a wall, the tree is made again) | anim wall|flat FIRST COUNT TICS | floor X Y | limit N GHOST (only the first N strokes, over the old picture GHOST steps darker) | draw
int main(int c,char**v){tables();lens();if(c<2)die("engine GAME.WAD");loadwad(v[1]);std::string ln;struct An{bool w;int first,n,t;};std::vector<An> an;bool dirty=false;int ghost=-1;
  while(std::getline(std::cin,ln)){std::istringstream s(ln);std::string k;s>>k;
    if(k=="map"){s>>k;loadmap(k);dirty=false;things.clear();}
    else if(k=="sky"){s>>k;skytex=texnum(k);}
    else if(k=="tic")s>>tic;
    else if(k=="cam"){double x,y,z,a;s>>x>>y>>z>>a;vx=(fixed)lrint(x*65536);vy=(fixed)lrint(y*65536);vz=(fixed)lrint(z*65536);a/=360;a-=floor(a);va=(angle)(uint64_t)(a*4294967296.);}
    else if(k=="things")things.clear();
    else if(k=="t"){std::string n,f;double x,y,z,a;int b;s>>n>>f>>x>>y>>z>>a>>b;auto i=sprites.find(n);if(i==sprites.end()||!i->second.count(f[0]))die("no sprite "+n+f);if(dirty){tree();dirty=false;}Thing t;t.x=(fixed)lrint(x*65536);t.y=(fixed)lrint(y*65536);t.z=sectors[sectorat(t.x,t.y)].floor+(fixed)lrint(z*65536);a/=360;a-=floor(a);t.a=(angle)(uint64_t)(a*4294967296.);t.fr=&i->second[f[0]];t.bright=b;things.push_back(t);}
    else if(k=="line"){int i;double a,b,d,e;s>>i>>a>>b>>d>>e;Line&l=lines[i];l.x1=(fixed)lrint(a*65536);l.y1=(fixed)lrint(b*65536);l.x2=(fixed)lrint(d*65536);l.y2=(fixed)lrint(e*65536);dirty=true;}
    else if(k=="anim"){std::string w,f;int n,t;s>>w>>f>>n>>t;an.push_back({w=="wall",w=="wall"?texnum(f):flatnum(f),n,t});}
    else if(k=="floor"){double x,y;s>>x>>y;if(dirty){tree();dirty=false;}printf("%g\n",sectors[sectorat((fixed)lrint(x*65536),(fixed)lrint(y*65536))].floor/65536.);fflush(stdout);}
    else if(k=="loose")loose=true;
    else if(k=="whole"){int b;s>>b;whole=b;if(!lines.empty())tree();}
    else if(k=="tree"){s>>k;std::ofstream f(k);f<<segs.size()<<" "<<subs.size()<<" "<<nodes.size()<<"\n";for(auto&g:segs)f<<g.x1/ONE<<" "<<g.y1/ONE<<" "<<g.x2/ONE<<" "<<g.y2/ONE<<" "<<(g.ang>>16)<<" "<<g.line<<" "<<g.side<<" "<<g.off/ONE<<"\n";
      for(auto&u:subs)f<<u.n<<" "<<u.first<<"\n";for(auto&n:nodes){f<<n.x/ONE<<" "<<n.y/ONE<<" "<<n.dx/ONE<<" "<<n.dy/ONE;for(int i=0;i<2;i++)for(int j=0;j<4;j++)f<<" "<<n.box[i][j]/ONE;for(int i=0;i<2;i++)f<<" "<<((n.child[i]&LEAF)?-1-(n.child[i]&~LEAF):n.child[i]);f<<"\n";}}
    else if(k=="limit"){s>>limitn>>ghost;}
    else if(k=="draw"){if(dirty){tree();dirty=false;}for(auto&a:an)for(int i=0;i<a.n;i++)(a.w?texnow:flatnow)[a.first+i]=a.first+(tic/a.t+i)%a.n;
      int lim=limitn;limitn=-1;render();int holes=0;for(byte b:seen)holes+=!b;if(lim>=0){memcpy(keep,screen,sizeof keep);if(ghost>=0){const byte*m=maps+256*std::min(ghost,NUMMAPS-1);for(int i=0;i<W*H;i++)screen[i]=m[keep[i]];}else memset(screen,0,sizeof screen);limitn=lim;render();limitn=-1;}
      std::ostringstream o;o<<"{\"planes\":"<<nplanes<<",\"wallpieces\":"<<nds<<",\"sprites\":"<<nvis<<",\"clip\":"<<maxclip<<",\"openings\":"<<nopen<<",\"segs\":"<<segs.size()<<",\"nodes\":"<<nodes.size()<<",\"pixels\":"<<pix<<",\"holes\":"<<holes<<",\"runs\":[";
      for(size_t i=0;i<runs.size();i++)o<<(i?",":"")<<"[\""<<runs[i].first<<"\","<<runs[i].second<<"]";o<<"],\"light\":[";for(int i=0;i<NUMMAPS;i++)o<<(i?",":"")<<mapuse[i];o<<"]}\n";std::string z=o.str();fwrite(z.data(),1,z.size(),stdout);fwrite(screen,1,W*H,stdout);fflush(stdout);}
  }}
