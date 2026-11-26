const { chromium } = require('playwright');
const fs=require('fs'),path=require('path');
(async()=>{
  const [,,html,outDir,startS,endS,step]=process.argv;
  fs.mkdirSync(outDir,{recursive:true});
  const b=await chromium.launch({args:['--allow-file-access-from-files']});
  const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.error('PAGEERR',e.message));
  await p.goto('file://'+path.resolve(html));await p.evaluate(()=>window.ready);
  const fps=30;const s=parseInt(startS),e=parseInt(endS),st=parseInt(step||1);
  for(let f=s;f<e;f+=st){
    const data=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',0.95);},f/fps);
    fs.writeFileSync(path.join(outDir,`f${String(f).padStart(4,'0')}.jpg`),Buffer.from(data.split(',')[1],'base64'));
  }
  await b.close();
})();
