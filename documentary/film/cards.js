// Draws the words that lie over the picture, one see-through PNG each. Called by cut.py.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const J=JSON.parse(fs.readFileSync(process.argv[2])),u=J.h/1080,esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const css=`@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;600;700;800&display=swap');
*{box-sizing:border-box;margin:0}html{font-size:${u*10}px}body{width:${J.w}px;height:${J.h}px;position:relative;font-family:'Baloo 2',sans-serif;color:#2b2118}
.title,.end{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;padding-top:9rem;color:#fffaf0;text-align:center;text-shadow:0 .5rem 2.4rem rgba(20,30,20,.6),0 .2rem .5rem rgba(20,30,20,.55)}
.title b{font-size:17rem;font-weight:800;line-height:1}.title i{font-style:normal;font-size:5rem;font-weight:600;margin-top:1rem}
.end b{font-size:13rem;font-weight:800;line-height:1}.end i{font-style:normal;font-size:3.6rem;font-weight:700;letter-spacing:.55rem;margin-top:1.6rem}
.end u{text-decoration:none;font-size:2.9rem;font-weight:600;margin-top:1.2rem}
.note{position:absolute;left:6rem;top:6rem;background:#fffaf0;border:.45rem solid #2b2118;border-radius:2.6rem;padding:1.2rem 3rem 1.4rem;box-shadow:0 .6rem 0 #2b2118;max-width:92rem}
.note b{display:block;font-size:5rem;font-weight:800;line-height:1.1}.note i{display:block;font-style:normal;font-size:3.5rem;font-weight:600;line-height:1.2}
.place{position:absolute;left:6rem;top:6rem;color:#fffaf0;text-shadow:0 .4rem 2rem rgba(20,30,20,.7),0 .2rem .5rem rgba(20,30,20,.6)}.place b{display:block;font-size:9.4rem;font-weight:800;line-height:1}.place i{display:block;font-style:normal;font-size:4.4rem;font-weight:700;margin-top:.6rem}
.say{position:absolute;left:0;right:0;bottom:5.5rem;text-align:center}.say b{display:inline-block;max-width:150rem;font-size:4.5rem;line-height:1.25;font-weight:700;color:#fffaf0;background:rgba(24,20,14,.72);border-radius:2rem;padding:1rem 3rem;text-wrap:balance}
.draft{position:absolute;right:5rem;top:5rem;font-size:3rem;font-weight:700;color:#fffaf0;background:rgba(24,20,14,.6);border-radius:1.4rem;padding:.4rem 2rem}`;
(async()=>{const b=await chromium.launch(),pg=await b.newPage({viewport:{width:J.w,height:J.h}});
  await pg.setContent(`<style>${css}</style><body>`);
  for(const [name,,,kind,t] of J.cards){await pg.evaluate(([k,h])=>{document.body.innerHTML=`<div class="${k}">${h}</div>`},[kind,kind==='draft'?esc(t[0]):`<b>${esc(t[0])}</b>${t[1]?`<i>${esc(t[1])}</i>`:''}${t[2]?`<u>${esc(t[2])}</u>`:''}`]);await pg.evaluate(()=>document.fonts.ready);await pg.screenshot({path:path.join(J.dir,name+'.png'),omitBackground:true})}
  await b.close()})().catch(e=>{console.error(e);process.exit(1)});
