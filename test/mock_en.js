const http=require('http'),fs=require('fs'),path=require('path');const {chromium,devices}=require('playwright');
const SITE=path.join(__dirname,'..','site'),T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.png':'image/png'};
const srv=http.createServer((q,r)=>{let p=new URL(q.url,'http://x').pathname;if(p.endsWith('/'))p+='index.html';const f=path.join(SITE,p);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':T[path.extname(f)]||'application/octet-stream'});r.end(d)})});
(async()=>{await new Promise(r=>srv.listen(8796,r));const b=await chromium.launch();const res={};let fail=0;
for(const [name,o] of [['desk',{viewport:{width:1280,height:900}}],['phone',{...devices['Pixel 7']}]]){
 const c=await b.newContext(o);const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.route(/goatcounter|gc\.zgo|fonts\.g/,r=>r.abort());
 await p.goto('http://localhost:8796/en/');r0=await p.isVisible('.mockcard');
 await p.goto('http://localhost:8796/en/mock/2026-11-29/');await p.waitForTimeout(200);
 const r={home:r0,clock0:await p.textContent('#clock')};const qs=await p.$$('.q');r.n=qs.length;
 for(let i=0;i<18;i++){await (await qs[i].$$('.opt'))[0].click();}
 await (await qs[0].$$('.opt'))[2].click(); // change answer
 r.verdictHidden=await p.$eval('#q1 .verdict',e=>e.hidden);r.picked=await p.textContent('#score');
 await p.waitForTimeout(1100);r.clock=await p.textContent('#clock');
 await p.screenshot({path:`test/en_${name}_mock_mid.png`});
 const sb=p.locator('.submit-end');await sb.click();r.confirm=await sb.textContent();await sb.click();await p.waitForTimeout(500);
 r.slip=await p.isVisible('#slip');r.msg=(await p.textContent('#slip-msg')).slice(0,60);r.score=await p.textContent('#slip-score');
 r.exp=await p.$$eval('.q',(qs)=>qs.filter((q,i)=>i<18&&+q.dataset.a===(i===0?2:0)).length+'/20');
 r.skipped=await p.$$eval('.verdict',v=>v.filter(x=>x.textContent.startsWith('—')).length);
 await p.screenshot({path:`test/en_${name}_mock_done.png`});
 await p.reload();await p.waitForTimeout(300);r.restored=await p.textContent('#slip-score');r.clockAfter=await p.textContent('#clock');
 await p.goto('http://localhost:8796/en/mock/');r.list=await p.textContent('[data-mock-for]');
 r.ov=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth);r.errs=errs;res[name]=r;
 if(r.score!==r.exp||r.restored!==r.score||!r.slip||r.skipped!==2||errs.length||r.ov||!r.verdictHidden)fail++;await c.close();}
console.log(JSON.stringify(res,null,1));console.log(fail?'FAIL':'ALL OK');await b.close();srv.close();})();
