// Opens Clover Hill in a browser with a film camera on it. The game's own files are never changed:
// the few lines the film needs are put into the page while it loads.
//   const {open}=require('./rig'); const g=await open({w:1280,h:720}); await g.ev(...); await g.close();
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const GAME=path.join(__dirname,'..','..','game'),CACHE=process.env.FILM_CACHE||path.join(require('os').tmpdir(),'clover-film');
const THREE_URL='https://registry.npmjs.org/three/-/three-0.128.0.tgz';
function three(){const f=path.join(CACHE,'package/build/three.min.js');if(!fs.existsSync(f)){fs.mkdirSync(CACHE,{recursive:true});const x=require('child_process').execFileSync;x('curl',['-sSf','-o',path.join(CACHE,'t.tgz'),THREE_URL]);x('tar',['xzf',path.join(CACHE,'t.tgz'),'-C',CACHE,'package/build/three.min.js'])}return fs.readFileSync(f)}
const TYPE={html:'text/html',js:'text/javascript',png:'image/png',jpg:'image/jpeg',mp3:'audio/mpeg',ogg:'audio/ogg'};
function patched(){
  let s=fs.readFileSync(path.join(GAME,'index.html'),'utf8');
  const put=(a,b)=>{if(s.split(a).length!==2)throw Error('the game changed, this line was not found once: '+a.slice(0,80));s=s.replace(a,()=>b)};
  // the film camera: after the game has placed its own camera and before anything turns to face it
  put('camera.lookAt(camT);\n','camera.lookAt(camT);if(window.FILM&&FILM.cam)FILM.cam(camera,elapsed);\n');
  // time moves only when the film says so
  put('if(!held)update(dt);render();govern(raw);requestAnimationFrame(loop)}','if(window.FILM&&FILM.on)return;if(!held)update(dt);render();govern(raw);requestAnimationFrame(loop)}');
  put('window.__clover={audio:SFX.api,','window.__clover={tick:dt=>update(dt),start,morphTo:(a,b)=>startMorph(a,b),pines:()=>revealPines,setStyle:showStyle,say_:say,audio:SFX.api,');
  return s}
async function open({w=1280,h=720,dpr=1,log=()=>{}}={}){
  const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-vsync','--disable-frame-rate-limit','--mute-audio']});
  const page=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:dpr});page.setDefaultTimeout(0);
  page.on('pageerror',e=>log('PAGE ERROR '+e.message));page.on('console',m=>{if(m.type()==='error')log('console: '+m.text())});
  await page.route('**/*',r=>{const u=new URL(r.request().url());
    if(u.pathname.endsWith('three.min.js'))return r.fulfill({body:three(),contentType:'text/javascript'});
    if(u.host.includes('fonts'))return r.continue();
    if(u.host!=='clover.film')return r.abort();
    const p=decodeURIComponent(u.pathname);if(p==='/'||p==='/index.html')return r.fulfill({body:patched(),contentType:'text/html'});
    const f=path.join(GAME,path.normalize(p));if(!f.startsWith(GAME)||!fs.existsSync(f))return r.fulfill({status:404,body:''});
    return r.fulfill({body:fs.readFileSync(f),contentType:TYPE[f.split('.').pop()]||'application/octet-stream'})});
  await page.addInitScript(()=>{window.FILM={on:false,cam:null};let s=20261230;Math.random=()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}});
  await page.goto('http://clover.film/');await page.waitForFunction(()=>!document.querySelector('#play').disabled);
  await page.addStyleTag({content:'#hud,#start,#end{display:none!important}'});
  await page.evaluate(()=>{FILM.on=true;__clover.gov(false);__clover.start()});
  const ev=(f,a)=>page.evaluate(f,a);
  return {page,ev,close:()=>b.close(),shot:async(file,q=90)=>page.screenshot({path:file,type:file.endsWith('png')?'png':'jpeg',...(file.endsWith('png')?{}:{quality:q})})}}
module.exports={open,GAME};
