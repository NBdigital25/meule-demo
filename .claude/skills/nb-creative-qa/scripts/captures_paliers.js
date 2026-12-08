const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const [W,H,tag]=[+process.argv[2],+process.argv[3],process.argv[4]];
const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:W<800?2:1,isMobile:W<800,hasTouch:W<800});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('http://localhost:8840/index.html');await p.waitForFunction(()=>!!window.__tl,null,{timeout:120000});await p.waitForTimeout(5000);
for(const t of [2,9,15,24,34]){await p.evaluate(t=>{const tl=window.__tl,st=tl.scrollTrigger;scrollTo(0,st.start+(st.end-st.start)*t/tl.duration())},t);await p.waitForTimeout(1600);await p.screenshot({path:`/home/claude/meule8/v3/qa/${tag}_${t}.jpg`,type:'jpeg',quality:80});}
for(const id of ['cave','resa']){await p.evaluate(id=>document.getElementById(id).scrollIntoView(),id);await p.waitForTimeout(2500);await p.screenshot({path:`/home/claude/meule8/v3/qa/${tag}_${id}.jpg`,type:'jpeg',quality:80});}
// interactions : choisir le Cornalin, remplir la réservation
await p.evaluate(()=>document.getElementById('cave').scrollIntoView());await p.click('#chips button:nth-child(5)');await p.waitForTimeout(2200);await p.screenshot({path:`/home/claude/meule8/v3/qa/${tag}_cave2.jpg`,type:'jpeg',quality:80});
await p.evaluate(()=>document.getElementById('resa').scrollIntoView());await p.fill('#fName','Lucie Favre');await p.fill('#fTel','079 000 00 00');await p.click('.go');await p.waitForTimeout(1200);await p.screenshot({path:`/home/claude/meule8/v3/qa/${tag}_resa2.jpg`,type:'jpeg',quality:80});
console.log(JSON.stringify(errs));await b.close();})();
