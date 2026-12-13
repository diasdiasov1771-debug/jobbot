const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const types={'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png'};
const srv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.writeHead(404);return s.end()}s.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream'});s.end(d)})}).listen(8766);
const FPS=+process.env.FPS||30;const only=process.env.ONLY;const out=process.env.OUT||'seq';
const timing=JSON.parse(fs.readFileSync(path.join(__dirname,'../voice/'+(process.env.TIMING||'timing.json'))));
const SEG=JSON.parse(fs.readFileSync(path.join(__dirname,'segments.json')));
(async()=>{fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
 const words=timing.flatMap(l=>l.words.filter(w=>w.t!=='—'));
 for(let i=0;i<SEG.length;i++){if(only&&!only.split(',').includes(String(i)))continue;
  const s=SEG[i];const t0=i?timing[i].start-0.25:0;const t1=i<SEG.length-1?timing[i+1].start-0.25:timing[i].end+1.6;const dur=t1-t0;
  await p.goto('http://localhost:8766/scene.html?'+new URLSearchParams(s.q));await p.waitForFunction('window.DONE',null,{timeout:120000});await p.waitForTimeout(50);
  const n=Math.round(dur*FPS);
  for(let f=0;f<n;f++){const tg=t0+f/FPS;const w=words.find(w=>tg>=w.s-0.02&&tg<w.e+0.12);
   const word=w?w.t.replace(/[.,:?!]/g,''):'';
   await p.evaluate(([tl,d,wd,tag])=>window.frame(tl,d,wd,tag),[f/FPS,dur,word,s.tag||'']);
   await p.screenshot({path:`${out}/s${String(i).padStart(2,'0')}_${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:90});}
  console.log('seg',i,n,'frames',dur.toFixed(2)+'s');}
 await b.close();srv.close()})();
