const http=require('http'),fs=require('fs'),path=require('path');const {chromium,devices}=require('playwright');
const SITE=path.join(__dirname,'..','site'),T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.png':'image/png','.xml':'application/xml'};
const srv=http.createServer((q,r)=>{let p=new URL(q.url,'http://x').pathname;if(p.endsWith('/'))p+='index.html';const f=path.join(SITE,p);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':T[path.extname(f)]||'application/octet-stream'});r.end(d)})});
(async()=>{await new Promise(r=>srv.listen(8795,r));const b=await chromium.launch();const res={};let fail=0;
for(const [name,ctxo] of [['desk',{viewport:{width:1280,height:900}}],['phone',{...devices['Pixel 7']}]]){
 const c=await b.newContext(ctxo);const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.route(/goatcounter|gc\.zgo|fonts\.g/,r=>r.abort());
 await p.goto('http://localhost:8795/en/');await p.waitForTimeout(300);
 await p.screenshot({path:`test/en_${name}_start.png`});
 const qs=await p.$$('.q');const r={n:qs.length};
 for(let i=0;i<qs.length;i++){await qs[i].$$('.opt').then(o=>o[i%4].click());}
 await p.waitForTimeout(1200);
 r.slip=await p.isVisible('#slip');r.score=await p.textContent('#slip-score');r.top=await p.textContent('#score');
 const exp=await p.$$eval('.q',qs=>qs.filter((q,i)=>+q.dataset.a===i%4).length);r.expected=exp+'/10';
 r.wa=(await p.getAttribute('#share-wa','href')).slice(0,40);
 r.facts=await p.$$eval('.fact:not([hidden])',x=>x.length);
 await p.screenshot({path:`test/en_${name}_mid.png`});
 await p.$eval('#q3',e=>e.scrollIntoView());await p.screenshot({path:`test/en_${name}_q3.png`});
 await p.reload();await p.waitForTimeout(300);r.restored=await p.textContent('#score');
 await p.goto('http://localhost:8795/en/archive/');await p.waitForTimeout(200);r.archiveScore=await p.textContent('[data-score-for="2026-12-02"]');
 await p.screenshot({path:`test/en_${name}_archive.png`,fullPage:true});
 await p.goto('http://localhost:8795/en/vishay/polity/');await p.waitForTimeout(200);r.polity=await p.$$eval('.q',x=>x.length);
 await p.screenshot({path:`test/en_${name}_polity.png`});
 const ov=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth);r.overflow=ov;
 r.errs=errs;res[name]=r;if(r.score!==r.expected||!r.slip||errs.length||ov||r.restored!==r.score)fail++;await c.close();}
console.log(JSON.stringify(res,null,1));console.log(fail?'FAIL':'ALL OK');await b.close();srv.close();})();
