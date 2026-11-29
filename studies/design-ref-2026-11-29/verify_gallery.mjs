import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {spawn} from 'node:child_process';
import {pathToFileURL,fileURLToPath} from 'node:url';
const out=path.dirname(fileURLToPath(import.meta.url));
const manifest=JSON.parse(await fs.readFile(path.join(out,'manifest.json'),'utf8'));
const expectedCount=manifest.image_count??manifest.images.length;
const expectedUnique=manifest.exact_unique_files??new Set(manifest.images.map(r=>r.sha256)).size;
const flyerFolder=manifest.folders.find(r=>r.folder==='flyer-design');
async function findChrome(){
 const windowsRoots=[process.env.PROGRAMFILES,process.env['PROGRAMFILES(X86)'],process.env.LOCALAPPDATA].filter(Boolean);
 const candidates=[
  process.env.CHROME_PATH,
  ...windowsRoots.flatMap(root=>[path.join(root,'Google','Chrome','Application','chrome.exe'),path.join(root,'Microsoft','Edge','Application','msedge.exe')]),
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  '/usr/bin/google-chrome','/usr/bin/google-chrome-stable','/usr/bin/chromium','/usr/bin/chromium-browser',
  ...(process.env.PATH??'').split(path.delimiter).flatMap(root=>['google-chrome','chromium','chromium-browser','chrome.exe','msedge.exe'].map(name=>path.join(root,name)))
 ].filter(Boolean);
 for(const candidate of candidates){try{const info=await fs.stat(candidate);if(info.isFile())return candidate;}catch{}}
 throw Error('No Chrome/Chromium/Edge executable found. Set CHROME_PATH to its full executable path.');
}
const chromePath=await findChrome();
const profile=await fs.mkdtemp(path.join(os.tmpdir(),'design-ref-gallery-check-'));
const chromeFlags=['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--allow-file-access-from-files','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'];
if(process.env.CHROME_NO_SANDBOX==='1')chromeFlags.unshift('--no-sandbox');
const child=spawn(chromePath,chromeFlags,{windowsHide:true,stdio:'ignore'});
let spawnError;child.on('error',error=>{spawnError=error});
let ws,seq=0;const pending=new Map();
try{
 let port;
 for(let i=0;i<100;i++){if(spawnError)throw spawnError;try{port=(await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0];break}catch{}await new Promise(r=>setTimeout(r,100));}
 if(!port)throw Error('Chrome did not expose a debugging port');
 const pages=await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
 ws=new WebSocket(pages.find(p=>p.type==='page').webSocketDebuggerUrl);
 await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject});
 ws.onmessage=e=>{const msg=JSON.parse(e.data);if(msg.id&&pending.has(msg.id)){const {resolve,reject,timer}=pending.get(msg.id);clearTimeout(timer);pending.delete(msg.id);msg.error?reject(Error(msg.error.message)):resolve(msg.result)}};
 const call=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;const timer=setTimeout(()=>{pending.delete(id);reject(Error('Timed out: '+method));},10000);pending.set(id,{resolve,reject,timer});ws.send(JSON.stringify({id,method,params}));});
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
 await call('Page.enable');await call('Runtime.enable');
 await call('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});
 await call('Page.navigate',{url:pathToFileURL(path.join(out,'index.html')).href});
 let ready=false;
 for(let i=0;i<100;i++){try{if(await evaluate(`document.readyState==='complete' && !!document.getElementById('result-count')`)){ready=true;break;}}catch{}await new Promise(r=>setTimeout(r,100))}
 if(!ready)throw Error('Offline gallery did not load successfully');
 const initial=await evaluate(`({title:document.title,cards:document.querySelectorAll('.image-card').length,notes:document.querySelectorAll('.concept-note').length,reports:document.querySelectorAll('.report').length,visible:document.querySelectorAll('.image-card:not([hidden])').length,images:[...document.querySelectorAll('.hero-art img')].map(i=>({loaded:i.complete&&i.naturalWidth>0,src:i.getAttribute('src')})),overflow:document.documentElement.scrollWidth>innerWidth})`);
 let screenshot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(path.join(out,'gallery-desktop-preview.png'),Buffer.from(screenshot.data,'base64'));
 await evaluate(`showPanel('library');document.getElementById('folder').value=${JSON.stringify(flyerFolder?.folder_id??'F10')};filter();`);
 const flyerCount=await evaluate(`Number(document.getElementById('result-count').textContent)`);
 await evaluate(`document.getElementById('folder').value='';document.getElementById('copies').value='unique';filter();`);
 const uniqueCount=await evaluate(`Number(document.getElementById('result-count').textContent)`);
 await evaluate(`document.getElementById('copies').value='all';document.getElementById('search').value='F10-116';filter();`);
 const idCount=await evaluate(`Number(document.getElementById('result-count').textContent)`);
 await evaluate(`document.getElementById('search').value='Ctrl';filter();`);
 const conceptCount=await evaluate(`Number(document.getElementById('result-count').textContent)`);
 await evaluate(`document.getElementById('search').value='';document.getElementById('folder').value='F10';filter();window.scrollTo(0,0);`);
 await new Promise(r=>setTimeout(r,350));
 screenshot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(path.join(out,'gallery-library-preview.png'),Buffer.from(screenshot.data,'base64'));
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
 await evaluate(`showPanel('analysis');showReport('overview',false);window.scrollTo(0,0);`);await new Promise(r=>setTimeout(r,150));
 const mobileOverflow=await evaluate(`document.documentElement.scrollWidth>innerWidth`);
 screenshot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});await fs.writeFile(path.join(out,'gallery-mobile-preview.png'),Buffer.from(screenshot.data,'base64'));
 const result={initial,flyerFolderCount:flyerCount,exactUniqueCount:uniqueCount,singleIdSearchCount:idCount,conceptSearchCount:conceptCount,mobileOverflow,checksPassed:initial.cards===expectedCount&&initial.notes===expectedCount&&initial.reports===5&&flyerCount===(flyerFolder?.count??166)&&uniqueCount===expectedUnique&&idCount===1&&conceptCount>0&&initial.images.every(image=>image.loaded)&&!initial.overflow&&!mobileOverflow};
 await fs.writeFile(path.join(out,'gallery-browser-validation.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));
 await call('Browser.close');
 if(!result.checksPassed)process.exitCode=1;
}finally{
 ws?.close();child.kill();
 await new Promise(r=>setTimeout(r,300));
 const resolved=path.resolve(profile),tmp=path.resolve(os.tmpdir());
 if(path.dirname(resolved)===tmp&&path.basename(resolved).startsWith('design-ref-gallery-check-'))await fs.rm(resolved,{recursive:true,force:true,maxRetries:3,retryDelay:200}).catch(()=>{});
}
