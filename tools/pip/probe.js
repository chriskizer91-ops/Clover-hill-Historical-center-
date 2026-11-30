const puppeteer=require('puppeteer-core');
(async()=>{const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();await pg.setViewport({width:412,height:915});await pg.goto('http://localhost:8765/index.html');await pg.waitForFunction(()=>!document.querySelector('#play').disabled,{timeout:120000});
 console.log(await pg.evaluate(()=>{const C=window.__clover,D=C.dbg,out=[];
  for(const x of[-7,-6,-5,-4,-3,-2,-1,0,1,2,3,4,5]){let row=x+': ';for(let z=-236;z>=-240.5;z-=.25)row+=D.solidAt3(x,1,z)?'#':(Math.hypot(x+4,z+235.7)<1.6||Math.hypot(x+.5,z+236.8)<1.6||Math.hypot(x-3.5,z+234.5)<1.6?'o':'.');out.push(row)}
  return out.join('\n')}));await b.close()})();
