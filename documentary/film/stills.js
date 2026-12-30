// Looks at shots before they are filmed:  node stills.js <shots.js> <out folder> [ids,comma] [moments .1,.5,.9] [WxH]
const {open}=require('./rig'),fs=require('fs'),path=require('path');
(async()=>{const [file,out,ids='',mom='.08,.5,.95',size='960x540']=process.argv.slice(2),[w,h]=size.split('x').map(Number);
  let S=require(path.resolve(file));
  /* the film's own shots take their real length from the voice */
  if(path.resolve(file)===path.join(__dirname,'shots.js')){const plan=JSON.parse(require('child_process').execFileSync('python3',['-c','import json,timing;print(json.dumps(timing.plan()))'],{cwd:path.join(__dirname,'..')}));for(const s of S){const q=plan.shots.find(q=>q.id===s.id);if(q)s.secs=(q.to-q.from)/plan.fps}}if(ids)S=S.filter(s=>ids.split(',').some(i=>s.id===i||(i.endsWith('*')&&s.id.startsWith(i.slice(0,-1)))));fs.mkdirSync(out,{recursive:true});
  const g=await open({w,h,log:console.log});await g.page.addScriptTag({path:path.join(__dirname,'stage.js')});
  for(const s of S){const ser=JSON.parse(JSON.stringify(s,(k,v)=>typeof v==='function'?v.toString():v));const t0=Date.now();
    const b=await g.ev(s=>STAGE.begin(s),ser);let last=0;const m=mom.split(',').map(Number);
    for(const [i,u] of m.entries()){const at=u*s.secs;await g.ev(d=>STAGE.skip(d),Math.max(0,at-last-1/30));last=at;const tr=await g.ev(()=>STAGE.frame());await g.shot(path.join(out,`${s.id}-${i+1}.jpg`),92);if(!i)process.stdout.write(`${s.id} zone ${b.zone+1} y ${b.y.toFixed(1)} `);process.stdout.write(`${tr} `)}
    console.log(((Date.now()-t0)/1000).toFixed(1)+' s')}
  await g.close()})().catch(e=>{console.error(e);process.exit(1)});
