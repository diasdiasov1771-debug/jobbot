const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const types={'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png'};
const srv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.writeHead(404);return s.end()}s.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream'});s.end(d)})}).listen(8765);
const shots=JSON.parse(fs.readFileSync(process.argv[2]));
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
 for(const[name,qs]of Object.entries(shots)){await p.goto('http://localhost:8765/scene.html?'+new URLSearchParams(qs));await p.waitForFunction('window.DONE',null,{timeout:120000});await p.screenshot({path:`frames/${name}.png`});console.log('ok',name)}
 await b.close();srv.close()})();
