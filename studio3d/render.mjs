// Renders one episode with the Fennec Studio 3D engine (runs in the browser). node studio3d/render.mjs episode.json out.mp4
// episode: {muzik, kart:[[place, speaker, listener, line], ...]}   FS_EMAIL / FS_PW: account for voices (optional for a silent speed test)
import {chromium} from 'playwright';import fs from 'fs';
const [,,IN,OUT]=process.argv,B='https://fennecvideo.com',E=JSON.parse(fs.readFileSync(IN,'utf8')),L=E.kart,{FS_EMAIL,FS_PW}=process.env;
const b=await chromium.launch({channel:'chrome',args:process.platform==='darwin'?['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist']:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const x=await b.newContext({viewport:{width:1100,height:900},locale:(E.dil||'en')==='tr'?'tr-TR':'en-US',serviceWorkers:'block'}),p=await x.newPage();
if(FS_EMAIL){await p.goto(B+'/legal/terms.html');const r=await p.request.post(B+'/api/login',{data:{email:FS_EMAIL,password:FS_PW},headers:{'X-FS-Int':'1'}});if(!r.ok())throw new Error('login '+r.status())}
await p.addInitScript(k=>{localStorage.setItem('fs_int','1');localStorage.setItem('fs_3v',JSON.stringify(k))},{surum:2,metin:L.map(l=>l[3]).join(' '),marka:E.marka||'',dil:E.dil||'en',muzik:E.muzik||'neseli',stil:'asil',kart:L.map(l=>l.slice(0,3)),sabit:L.map(l=>l[3]),etiket:E.etiket||[]});
// Linux runners have no GPU: slow but always free; fixed quality instead of the engine's speed guess
const Z=(process.env.KALITE||(process.platform==='linux'?'1080,2,24':process.env.CI?'1080,2,30':'')).split(',').map(Number);if(Z[0])await p.addInitScript(z=>{window.FS_KALITE={w:z[0],h:z[0]*16/9,n:z[1],fps:z[2]}},Z);
p.on('pageerror',e=>console.log('page error',e.message));
const t0=Date.now(),sn=()=>((Date.now()-t0)/1000).toFixed(0)+'s';
await p.goto(B+'/3d/video/?ui='+(E.dil||'en'),{timeout:120000});
console.log('gpu',await p.evaluate(()=>{const g=document.createElement('canvas').getContext('webgl2'),e=g&&g.getExtension('WEBGL_debug_renderer_info');return g?g.getParameter(e?e.UNMASKED_RENDERER_WEBGL:g.RENDERER):'none'}));
await p.waitForFunction(()=>!document.getElementById('uret').disabled,null,{timeout:400000});console.log('ready',sn());
const n=await p.evaluate(()=>document.querySelectorAll('#kart>li').length);if(n!==L.length)throw new Error('scene count '+n+' != '+L.length);
await p.click('#uret');const iv=setInterval(async()=>console.log(sn(),(await p.innerText('#dur').catch(()=>'')).slice(0,80)),30000);
await p.waitForFunction(()=>window.sonuc,null,{timeout:+(process.env.LIMIT_MS||9000000)});clearInterval(iv);
const r=await p.evaluate(async()=>{const u=new Uint8Array(await sonuc.blob.arrayBuffer());let t='';for(let i=0;i<u.length;i+=32768)t+=String.fromCharCode(...u.subarray(i,i+32768));return{d:btoa(t),w:sonuc.w,s:sonuc.sesli}});
if(FS_EMAIL&&!r.s)throw new Error('no voice in the video');
fs.writeFileSync(OUT,Buffer.from(r.d,'base64'));console.log('done',sn(),'width',r.w,'voice',r.s);await b.close();
