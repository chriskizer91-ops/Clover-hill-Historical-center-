// ------------------------------------------------------------------ the sky: a soft gradient for the hour, his brush strokes, his painted clouds, his painted mountains
static inline V grad(const Set&s,V d){float e=d.y;V c=mix(V(s.hor),V(s.mid),ss(-.03f,.27f,e));return mix(c,V(s.zen),ss(.06f,.95f,e));}
static inline V glow(const Set&s,V d,bool fine){float k=max(dot(d,V(s.sun)),0.f);V g=V(s.glow)*(.55f*powf(k,s.glowp)+.25f*powf(k,s.glowp*.28f));if(fine)g+=V(s.glow)*(1.6f*powf(k,s.glowp*14.f));return g;}
// the light the sky gives (no clouds, no sun disc)
static inline V skyl(const Set&s,V d){V c=d.y>0?grad(s,d)+glow(s,d,false):mix(V(s.hor)*.55f,V(s.gnd),ss(0.f,-.12f,d.y));return c*s.skyk;}
// the same, gathered over the half of the world a surface looks at (quick)
static inline V skyirr(const Set&s,V n){float k=.5f+.5f*n.y;V up=V(s.mid)*.55f+V(s.zen)*.45f;V c=mix(V(s.gnd)*.8f+V(s.hor)*.10f,up,k);c+=V(s.glow)*(.16f*max(.4f+.6f*dot(n,V(s.sun)),0.f));return c*(3.1416f*s.skyk);}
static V skyv(const World*w,V o,V d,float px){const Set&s=w->s;V c=grad(s,V(d.x,max(d.y,0.f),d.z));float q[4],r[4];float az=atan2f(d.x,-d.z),el=asinf(min(max(d.y,-1.f),1.f));
    if(w->tsky>=0&&d.y>0){float u=az/6.2831853f*3,v=1-(.12f+.86f*cl(el/1.5708f));const Tex&t=w->tx[w->tsky];float lod=max(0.f,log2f(px*t.w/2.1f));t.at(u,v,lod,true,q,true);t.at(u,v,5.f,true,r,true);float k=(lum(V(q))+.04f)/(lum(V(r))+.04f);c=c*mix(1.f,min(max(k,.7f),1.45f),.55f*ss(0.f,.1f,d.y));}
    V S(s.sun);c+=glow(s,d,true);{float a=acosf(min(dot(d,S),1.f));c+=V(s.sunc)*(1.3f*ss(.020f,.016f,a));}
    float ce=cosf(el);
    for(const auto&k:w->cl){float da=az-(k.az+s.time*.0011f/k.far);da-=6.2831853f*floorf(da/6.2831853f+.5f);float u=da*ce/k.w,v=(el-k.el)/k.h;if(fabsf(u)>.5f||fabsf(v)>.5f)continue;const Tex&t=w->tx[k.tx];float uu=k.flip>0?.5f+u:.5f-u,vv=.5f-v;float lod=max(0.f,log2f(px*t.w/k.w));t.at(uu,vv,lod,true,q,true);float al=q[3];if(al<.01f)continue;
        t.at(uu,vv,max(lod,2.5f),true,r,true);float l=cl((lum(V(q))-.16f)/.72f);l=l*l*(3-2*l);V S2=S;float g=max(dot(d,S2),0.f);V lit=V(s.cloudc)*(1+1.1f*powf(g,10)*(1-.5f*r[3])),dk=V(s.cloudd);V cc=mix(dk,lit,.18f+.82f*l);float fade=ss(.005f,.10f,el)*k.far*.999f;c=mix(c,cc,al*min(fade,.96f));}
    float hl=sqrtf(d.x*d.x+d.z*d.z)+1e-6f,tn=d.y/hl;
    if(w->tmount>=0){float y=(tn+s.ring[3])/s.ring[2];if(y<1&&y>-2){float u=az/6.2831853f*4;float f=u-2*floorf(u*.5f);u=f>1?2-f:f;const Tex&t=w->tx[w->tmount];t.at(u*.9995f,1-max(y,.004f),max(0.f,log2f(px*t.w/1.5708f)),true,q,true);V m=V(q)*V(s.mount);float hz=s.mountk+(1-s.mountk)*.55f*ss(.42f,.05f,y);V hc=grad(s,V(d.x,.02f,d.z))+glow(s,d,false)*.8f;c=mix(c,mix(m,hc,hz),ss(.55f,.97f,q[3]));}}
    if(w->thill>=0&&s.hillk<1){float y=(tn+s.ring[1])/s.ring[0];if(y<1&&y>-3){float u=az/6.2831853f*6+.31f;float f=u-2*floorf(u*.5f);u=f>1?2-f:f;const Tex&t=w->tx[w->thill];t.at(u*.9995f,1-max(y,.004f),max(0.f,log2f(px*t.w/1.0472f)),true,q,true);V m=V(q)*V(s.mount)*1.05f;V hc=grad(s,V(d.x,.02f,d.z))+glow(s,d,false)*.6f;c=mix(c,mix(m,hc,s.hillk),ss(.55f,.97f,q[3]));}}
    return c;}
