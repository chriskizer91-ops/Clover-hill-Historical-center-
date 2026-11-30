// Full playthrough with no teleporting: Pip is driven with the real controls (W + camera direction + Space) along a list of waypoints.
// usage: node play.js [page] [stopAfter]   (prints progress; saves shots into work2/play/)
const puppeteer=require('puppeteer-core'),fs=require('fs');
const ZO=-50,F=-5;
const Z1=[[0,-18.5],[0,-22,{t:500}],[4.2,-40],[4.2,-54],[0,-59],[0,-63.2,{t:400}]];
const Z2=[
 // ledge under the porch
 [10,-64.2],[10,-67.3],[13.5,-67.3],[13.6,-71],
 // ruined hut: in through the door, coin, then up the broken walls to the chimney
 [21.5,-82.7],[27.5,-82.8],[27.5,-81.2],[27.5,-79.5,{j:1}],[29.8,-79.5,{j:1}],[31,-80.8],[31,-82.8],[31,-85,{j:1}],[30.05,-85.1,{j:1}],
 [31,-88.2],[30,-96.6],
 // lake: stones to the island, round the oak, stones to the far shore
 [29.3,-100.7,{j:1}],[30.7,-103.5,{j:1}],[30.7,-106.9,{j:1}],[31.5,-108.2],[31.05,-109.9],[29.4,-110.3],[28.3,-108.7],[28.5,-110.3],[31.1,-110.5],[31.1,-113.3,{j:1}],[29.9,-116.3,{j:1}],[30,-119.8,{j:1}],
 // up to the overlook
 [28.4,-122.6],[28.4,-125.6,{j:1}],[28.6,-129],[33.5,-131.9],[36,-131.9,{j:1}],[36,-134.9,{j:1}],[36.4,-137.8,{j:1}],[39,-137.8,{j:1}],[42,-133],[45,-130],[40,-128],[36.5,-127.5],
 // across the north meadow to the log
 [12,-127],[-11.5,-131.05],[-17.5,-131.05,{j:1}],[-23.5,-131.05],
 // shrine: hop the columns
 [-29,-133.5],[-31.03,-134.8,{j:1}],[-33.82,-136.03,{j:1}],[-36.29,-134.24,{j:1}],[-35.97,-131.2,{j:1}],[-33.5,-133],[-30,-126.5],
 // grotto
 [-30,-111],[-33,-101],[-41.5,-100.8],[-44.6,-98.4],[-44.2,-103.2],[-40,-101],[-33,-101],
 // back to the bridge: river rock, then the coin arc over the gap
 [-8,-103],[0,-104.5],[1.1,-110.6],[5.2,-110.6,{j:1}],[1,-110.6,{j:1}],[0,-109],[0,-111.4],[0,-116,{j:1}],[0,-123],
 // waterfall: stones through the falling water
 [-13.6,-139.6],[-14.1,-142.9,{j:1}],[-15.4,-145.9,{j:1}],[-16.6,-148.8,{j:1}],[-16.6,-152.4,{j:1}],[-16.3,-153.2],[-18.6,-153.2],[-16.6,-152],[-16.6,-148.8,{j:1}],[-15.4,-145.9,{j:1}],[-14.1,-142.9,{j:1}],[-13.6,-139.4,{j:1}],
 // the misty pass and the next gate
 [-3,-139],[0,-144],[0,-159],[0,-163.5,{t:400}]];
const Z3=[[0,ZO-126,{j:1}],[3.5,ZO-129.5,{j:1}],[3.5,ZO-134.5,{j:1}],[-.5,ZO-136.8,{j:1}],[-4,ZO-139.2,{j:1}],[-4,ZO-143,{j:1}],
 [0,ZO-150.5],[3,ZO-155],[6,ZO-152],[4.5,ZO-158.6],[4.5,ZO-161,{j:1,t:260}],[4.5,ZO-161,{t:120,r:.5}],[0,ZO-166],[-3,ZO-163],[-4.5,ZO-158.6],[-4.5,ZO-156,{j:1,t:260}],[-4.5,ZO-156,{t:120,r:.5}],[0,ZO-170],[0,ZO-176.5,{t:400}]];
const Z4=[[1.5,ZO-177.5],[5,ZO-181],[10,ZO-189],[11,ZO-198],[7,ZO-205],[2.5,ZO-209.5],[4.5,ZO-212]];
const TIPS=[];
(async()=>{
 const page=process.argv[2]||'index.html',stop=process.argv[3]||'';
 const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915,isMobile:true,hasTouch:true,deviceScaleFactor:1.75});
 const errs=[];pg.on('pageerror',e=>errs.push('PAGEERROR '+e.message));pg.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errs.push(m.type()+': '+m.text())});
 await pg.goto('http://localhost:8765/'+page);await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:60000});
 await pg.evaluate(()=>{window.__clover.gov(false);window.__clover.hold(true)});await pg.tap('#play');
 await pg.evaluate(()=>{window.__tips=[];const el=document.querySelector('#bubble');new MutationObserver(()=>{const t=el.textContent;if(t&&window.__tips[window.__tips.length-1]!==t)window.__tips.push(t)}).observe(el,{childList:true,characterData:true,subtree:true});
  window.__walk=(pts)=>{const C=window.__clover,P=C.P,key=(c,d)=>window.dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c})),log=[];
   for(const [x,z,o={}] of pts){let n=0,last=[P.x,P.z],still=0,jumped=false,ok=false,splash=0;const max=o.t||330,rad=o.r||.42;key('KeyW',1);
    while(n++<max){const dx=x-P.x,dz=z-P.z,d=Math.hypot(dx,dz);if(d<rad&&P.ground){ok=true;break}C.setYaw(Math.atan2(-dx,-dz));
     if(o.j&&!jumped&&P.ground){key('Space',1);key('Space',0);jumped=true}
     const y0=P.y,px=P.x,pz=P.z;C.step(1);if(Math.hypot(P.x-px,P.z-pz)>3)splash++;
     const mv=Math.hypot(P.x-last[0],P.z-last[1]);last=[P.x,P.z];if(mv<.02&&P.ground){if(++still>5){key('Space',1);key('Space',0);still=0}}else still=0}
    key('KeyW',0);for(let k=0;k<4;k++)C.step(1);
    log.push({to:[x,z],at:[+P.x.toFixed(2),+P.y.toFixed(2),+P.z.toFixed(2)],n,ok,splash,got:C.info().got,zone:C.info().zone,bub:C.info().bub,q:C.info().q.length})}
   return log}});
 fs.mkdirSync('work2/play',{recursive:true});
 const shot=async n=>{await new Promise(r=>setTimeout(r,1500));await pg.screenshot({path:`work2/play/${n}.png`})};
 const run=async(name,pts)=>{const log=await pg.evaluate(p=>window.__walk(p),pts);const bad=log.filter(l=>!l.ok||l.splash);const last=log[log.length-1];
  console.log(`${name}: ${log.length} legs, coins ${last.got}, zone ${last.zone+1}, at ${last.at}`+(bad.length?`\n  PROBLEMS: `+bad.map(l=>JSON.stringify({to:l.to,at:l.at,n:l.n,splash:l.splash})).join('\n            '):''));for(const l of log)if(l.bub&&!TIPS.includes(l.bub))TIPS.push(l.bub);return log};
 await run('zone 1',Z1);await shot('z1_end');
 if(stop!=='1'){await run('zone 2',Z2);await shot('z2_end');
 if(stop!=='2'){await run('zone 3',Z3);await shot('z3_end');
 await run('zone 4',Z4);await pg.evaluate(()=>window.__clover.step(40));await pg.evaluate(()=>window.__clover.hold(false));await new Promise(r=>setTimeout(r,4500));await pg.screenshot({path:'work2/play/end.png'});
 console.log(JSON.stringify(await pg.evaluate(()=>({endShown:!document.querySelector('#end').classList.contains('hide'),hud:document.querySelector('#coinN').textContent,stats:document.querySelector('#endStats').textContent,pip:document.querySelector('#pipLine').textContent,table:document.querySelector('#sumT').innerText.replace(/\n/g,' | ')}))))}}
 const inf=await pg.evaluate(()=>{const C=window.__clover,i=C.info();return{got:i.got,n:i.nCoins,missed:C.dbg.COINS.filter(c=>!c.got).map(c=>[c.x,+c.y.toFixed(2),c.z]),tips:window.__tips}});
 console.log('coins',inf.got,'/',inf.n,'missed',JSON.stringify(inf.missed));console.log('tips seen at leg ends:\n - '+TIPS.join('\n - '));
 console.log(errs.filter((e,i,a)=>a.indexOf(e)===i&&!e.includes('404')).join(' | ')||'console clean');await b.close();
})();
