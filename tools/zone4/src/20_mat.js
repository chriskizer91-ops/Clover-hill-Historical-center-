// ---- the pieces every modern material here shares: wind, soft shadow edges, light through leaves, height fog, and "how far" written in the spare channel
const Z4={detail:true,held:0,blades:0,trees:0,ready:false,q:1,tl:1,pred:0,corr:0,refl:null,cls:[],cells:[],chunks:[],prox:[],sh:{c:new THREE.Vector3(),R:34},st:{}};
const Z4U={fogC:{value:new THREE.Vector3(.77,.87,.94)},fogS:{value:new THREE.Vector3(1,.92,.78)},fogP:{value:new THREE.Vector4(.0026,.05,7,.72)},sun:{value:SUN4},sunC:{value:new THREE.Vector3(1,1,1)},amb:{value:new THREE.Vector3(.4,.5,.6)},gnd:{value:new THREE.Vector3(.3,.35,.2)}};
const Z4PV=`vec4 mvPosition=vec4(transformed,1.0);
#ifdef USE_INSTANCING
mvPosition=instanceMatrix*mvPosition;
#endif
vec4 wq=modelMatrix*mvPosition;
#ifdef WINDK
{float g=sin(dot(wq.xz,vec2(.21,.13))-uTime*1.4)*.6+sin(dot(wq.xz,vec2(-.37,.52))+uTime*2.1)*.28+sin(wq.x*1.9+wq.z*2.3+uTime*3.7)*.1;wq.xz+=vec2(.85,.4)*(g+.35)*(WINDK);
#ifdef FLUT
wq.xyz+=vec3(sin(uTime*5.3+wd*37.),cos(uTime*4.1+wd*23.),sin(uTime*4.7+wd*51.))*FLUT*step(.001,wd);
#endif
}
#endif
z4W=wq.xyz;
#ifdef SHADE
vShade=shade;
#endif
mvPosition=viewMatrix*wq;gl_Position=projectionMatrix*mvPosition;`;
const Z4FOGF=`{vec3 vd=z4W-cameraPosition;float dist=length(vd);vd/=dist;float b=z4FogP.y,y0=cameraPosition.y-z4FogP.z,dy=vd.y*dist;
float ig=abs(dy)>.02?(exp(-b*y0)-exp(-b*(y0+dy)))/(b*dy):exp(-b*y0);float fo=min(1.-exp(-dist*z4FogP.x*ig),z4FogP.w);
gl_FragColor.rgb=mix(gl_FragColor.rgb,mix(z4FogC,z4FogS,pow(max(dot(vd,z4Sun),0.),6.)),fo);}`;
const Z4A_='gl_FragColor.a=uInv>.5?1./(1.+.125/gl_FragCoord.w):1.;';
const Z4LFB=THREE.ShaderChunk.lights_fragment_begin.replace('directLight.color *= all( bvec2( directLight.visible, receiveShadow ) ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;',
`{float sh=all(bvec2(directLight.visible,receiveShadow))?getShadow(directionalShadowMap[i],directionalLightShadow.shadowMapSize,directionalLightShadow.shadowBias,directionalLightShadow.shadowRadius,vDirectionalShadowCoord[i]):1.0;
vec3 sc=vDirectionalShadowCoord[i].xyz/vDirectionalShadowCoord[i].w;vec2 e=min(sc.xy,1.-sc.xy);float f=smoothstep(0.,.07,min(e.x,e.y));
#ifdef SHADE
directLight.color*=mix(vShade,sh,f);
#else
directLight.color*=mix(1.,sh,f);
#endif
#ifdef SSS
reflectedLight.directDiffuse+=directLight.color*material.diffuseColor*(SSS*max(0.,-dot(geometry.normal,directLight.direction)));
#endif
}`);
function m4(o,f={}){const m=new THREE.MeshStandardMaterial(o);m.defines=Object.assign(m.defines||{},{Z4M:1});if(f.wind)m.defines.WINDK=f.wind;if(f.flut)m.defines.FLUT=f.flut.toFixed(3);if(f.sss)m.defines.SSS=f.sss.toFixed(2);if(f.shade)m.defines.SHADE=1;if(f.noflip)m.defines.NOFLIP=1;if(f.near)m.defines.NEARF=f.near.toFixed(1);if(!o.transparent)m.defines.OPQ=1;
  if(o.transparent){m.blending=THREE.CustomBlending;m.blendSrc=THREE.SrcAlphaFactor;m.blendDst=THREE.OneMinusSrcAlphaFactor;m.blendSrcAlpha=THREE.ZeroFactor;m.blendDstAlpha=THREE.OneFactor}
  m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,{uTime:WIND.t,uInv:TM.inv,z4FogC:Z4U.fogC,z4FogS:Z4U.fogS,z4FogP:Z4U.fogP,z4Sun:Z4U.sun},f.uni||{});
    sh.vertexShader='uniform float uTime;varying vec3 z4W;\n#ifdef FLUT\nattribute float wd;\n#endif\n#ifdef SHADE\nattribute float shade;varying float vShade;\n#endif\n'+sh.vertexShader.replace('#include <project_vertex>',Z4PV);
    sh.fragmentShader='uniform float uInv;uniform vec3 z4FogC;uniform vec3 z4FogS;uniform vec4 z4FogP;uniform vec3 z4Sun;varying vec3 z4W;\n#ifdef SHADE\nvarying float vShade;\n#endif\n'+sh.fragmentShader.replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\n#ifdef NEARF\nif(distance(z4W,cameraPosition)<NEARF*(.55+.45*fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)))discard;\n#endif').replace('#include <lights_fragment_begin>',Z4LFB)
      .replace('#include <fog_fragment>','#ifdef USE_FOG\n'+Z4FOGF+'\n#endif\n#ifdef OPQ\n'+Z4A_+'\n#endif');
    if(f.noflip)sh.fragmentShader=sh.fragmentShader.replace('#include <normal_fragment_begin>','float faceDirection=1.0;vec3 normal=normalize(vNormal);vec3 geometryNormal=normal;');
    if(f.fx)f.fx(sh)};
  m.customProgramCacheKey=()=>'z4'+(f.key||'')+(f.noflip?'n':'');return m}
// plain-shader things (far-tree pictures, water) do their own colour maths; these lines give them the same fog and the same output as the rest
const Z4GL=`uniform float uInv;uniform vec3 z4FogC;uniform vec3 z4FogS;uniform vec4 z4FogP;uniform vec3 z4Sun;uniform vec3 z4SunC;uniform vec3 z4Amb;uniform vec3 z4Gnd;
vec3 l2s(vec3 c){c=max(c,0.);return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));}
vec3 s2l(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
vec3 z4out(vec3 lin,vec3 w){vec3 c=l2s(lin);`+Z4FOGF.replace(/gl_FragColor\.rgb/g,'c').replace(/z4W/g,'w')+`return c;}`;
const z4uni=o=>Object.assign({uInv:TM.inv,z4FogC:Z4U.fogC,z4FogS:Z4U.fogS,z4FogP:Z4U.fogP,z4Sun:Z4U.sun,z4SunC:Z4U.sunC,z4Amb:Z4U.amb,z4Gnd:Z4U.gnd,uTime:WIND.t},o);
const keepA=m=>{m.blending=THREE.CustomBlending;m.blendSrc=THREE.SrcAlphaFactor;m.blendDst=THREE.OneMinusSrcAlphaFactor;m.blendSrcAlpha=THREE.ZeroFactor;m.blendDstAlpha=THREE.OneFactor;return m};
// ---- the baked models: sculpted at millions of triangles in code, baked to these maps (see work4/sculpt)
const Z4A={raw:null,tex:{},man:null,blob:0};
function loadZ4(){const one=(n,f)=>new Promise(res=>{const im=new Image();im.onload=()=>{try{f(im)}catch(e){}res()};im.onerror=()=>res();im.src='assets/sw/'+n});
  const T=(im,srgb)=>{const t=new THREE.Texture(im);t.needsUpdate=true;t.anisotropy=4;t.wrapS=THREE.RepeatWrapping;if(srgb)t.encoding=THREE.sRGBEncoding;return t};
  return Promise.all([one('z4_mesh.png',im=>{const d=readDataPNG(im);if(d&&d[3]===90){const n=d[5]|d[6]<<8|d[7]<<16|d[8]<<24;Z4A.man=JSON.parse(new TextDecoder().decode(d.subarray(9,9+n)));Z4A.raw=d;Z4A.blob=9+n}}),
    ...['mill','rock'].flatMap(a=>['c','n','o'].map(k=>one(`z4_${a}_${k}.jpg`,im=>{Z4A.tex[a+k]=T(im,k==='c')})))])}
function z4mesh(name){const m=Z4A.man&&Z4A.man.meshes[name];if(!m)return null;const d=Z4A.raw;let o=Z4A.blob+m.off;const take=(C,n)=>{const b=d.slice(o,o+n*C.BYTES_PER_ELEMENT);o+=b.length;return new C(b.buffer)};
  const g=new THREE.BufferGeometry(),p=take(Float32Array,m.nv*3),nq=take(Int8Array,m.nv*3),uq=take(Uint16Array,m.nv*2),ix=take(Uint16Array,m.nf*3),n=new Float32Array(m.nv*3),uv=new Float32Array(m.nv*2);
  for(let i=0;i<n.length;i++)n[i]=nq[i]/127;for(let i=0;i<uv.length;i++)uv[i]=uq[i]/65535;
  g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('normal',new THREE.BufferAttribute(n,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setAttribute('uv2',new THREE.BufferAttribute(uv,2));g.setIndex(new THREE.BufferAttribute(ix,1));return g}
const bakedMat=(a,o={},f={})=>{const X=Z4A.tex;return X[a+'c']&&X[a+'n']&&X[a+'o']?m4(Object.assign({map:X[a+'c'],normalMap:X[a+'n'],aoMap:X[a+'o'],roughnessMap:X[a+'o'],metalnessMap:X[a+'o'],roughness:1,metalness:1,aoMapIntensity:1,envMapIntensity:.55},o),f):m4(Object.assign({map:tex(a==='mill'?'tex_stone_side':'sw_rock'),roughness:.9},o),f)};
// put a geometry's texture coordinates into one rectangle (in pixels) of a 2048 baked picture
function uvRect(g,x,y,w,h,su=1,sv=1){const uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,(x+clamp(uv.getX(i)*su,0,1)*w)/2048,1-(y+h-clamp(uv.getY(i)*sv,0,1)*h)/2048);if(!g.attributes.uv2)g.setAttribute('uv2',uv);return g}
