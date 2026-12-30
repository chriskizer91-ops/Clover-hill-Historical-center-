// Draws every picture of the film:  node render.js <out folder> [--size 1920x1080] [--workers 4] [--shots a,b] [--every 1]
// Each shot is drawn on its own, so several workers share them, a stopped run carries on, and only shots that changed are drawn again.
const {open}=require('./rig'),fs=require('fs'),path=require('path'),cp=require('child_process'),crypto=require('crypto');
const A=process.argv.slice(2),opt=(k,d)=>{const i=A.indexOf('--'+k);return i<0?d:A.splice(i,2)[1]};
const size=opt('size','1920x1080'),workers=+opt('workers',4),only=opt('shots',''),every=+opt('every',1),part=opt('part',''),out=path.resolve(A[0]||'out');
const plan=JSON.parse(cp.execFileSync('python3',['-c','import json,timing;print(json.dumps(timing.plan()))'],{cwd:path.join(__dirname,'..')}));
const def=Object.fromEntries(require('./shots.js').map(s=>[s.id,s])),[W,H]=size.split('x').map(Number);
const code=['rig.js','stage.js'].map(f=>fs.readFileSync(path.join(__dirname,f),'utf8')).join('');
const zone=s=>{const z=def[s.id].pip.at[1];return z>-61?1:z>-161?2:z>-271?3:4};
const jobs=plan.shots.map(s=>{const d={...def[s.id],secs:(s.to-s.from)/plan.fps};delete d.note;delete d.place;const js=JSON.stringify(d);
  return{...s,n:s.to-s.from,def:JSON.parse(js),zone:zone(s),dir:path.join(out,'shots',s.id),stamp:crypto.createHash('md5').update(js+size+every+code).digest('hex')}});
const ready=j=>{try{return fs.readFileSync(path.join(j.dir,'stamp'),'utf8')===j.stamp}catch(e){return false}};
if(part===''){ // the foreman
  fs.mkdirSync(path.join(out,'shots'),{recursive:true});fs.writeFileSync(path.join(out,'plan.json'),JSON.stringify(plan,null,1));
  const cost=j=>j.n*[0,.2,.15,.4,3][j.zone]+(j.zone===4?20:3),todo=jobs.filter(j=>!ready(j)&&(!only||only.split(',').includes(j.id))).sort((a,b)=>cost(b)-cost(a)),share=Array.from({length:workers},()=>({c:0,ids:[]}));
  for(const j of todo){const w=share.sort((a,b)=>a.c-b.c)[0];w.c+=cost(j);w.ids.push(j.id)}
  console.log(`${todo.length} of ${jobs.length} shots to draw, ${todo.reduce((k,j)=>k+j.n,0)} pictures at ${size}`);
  Promise.all(share.filter(w=>w.ids.length).map((w,i)=>new Promise(r=>{const p=cp.spawn('node',[__filename,out,'--size',size,'--every',every,'--shots',w.ids.join(','),'--part',i],{stdio:'inherit'});p.on('exit',c=>r(c))}))).then(c=>{const left=jobs.filter(j=>!ready(j)&&(!only||only.split(',').includes(j.id)));console.log(left.length?'NOT DONE: '+left.map(j=>j.id):'all drawn');process.exit(left.length?1:0)});
}else (async()=>{
  const mine=only.split(',').map(id=>jobs.find(j=>j.id===id)).sort((a,b)=>a.zone-b.zone);let g=null,big=null;
  for(const j of mine){const t0=Date.now();
    // the PlayStation age is drawn small and blown up in whole blocks: 480 x 270 on a full screen, whatever size the film is
    const want=j.zone===2||['gate1'].includes(j.id)?'1920x1080':size;if(big!==want){if(g)await g.close();const[w,h]=want.split('x').map(Number);g=await open({w,h,log:s=>console.log(j.id+': '+s)});await g.page.addScriptTag({path:path.join(__dirname,'stage.js')});big=want}
    fs.rmSync(j.dir,{recursive:true,force:true});fs.mkdirSync(j.dir,{recursive:true});await g.ev(s=>STAGE.begin(s),j.def);
    for(let i=0;i<j.n;i+=every){if(every>1&&i)await g.ev(n=>STAGE.skip(n/30),every-1);const d=await g.ev(()=>{STAGE.frame();return document.querySelector('#c').toDataURL('image/jpeg',.95)});const b=Buffer.from(d.split(',')[1],'base64');if(b.length<2500)throw Error('empty picture in '+j.id);fs.writeFileSync(path.join(j.dir,String(i/every).padStart(5,'0')+'.jpg'),b)}
    fs.writeFileSync(path.join(j.dir,'stamp'),j.stamp);console.log(`${j.id}: ${Math.ceil(j.n/every)} pictures in ${((Date.now()-t0)/1000).toFixed(0)} s`)}
  if(g)await g.close()})().catch(e=>{console.error(String(e).slice(0,400));process.exit(1)});
