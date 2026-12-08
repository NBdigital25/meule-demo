// Capture native : défilement réel de la page, image par image -> JPEG. usage: node cap.js W H dsf out secFwd secBack mobile(0/1)
const {chromium}=require('playwright');(async()=>{
const [W,H,DSF,out,SF,SB,MOB]=process.argv.slice(2);const fs=require('fs');fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:+W,height:+H},deviceScaleFactor:+DSF,isMobile:MOB==='1',hasTouch:MOB==='1'});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8840/index.html');await p.waitForFunction(()=>!!window.__tl,null,{timeout:120000});
await p.waitForFunction(()=>document.getElementById('lp').textContent==='100 %',null,{timeout:180000}).catch(()=>errs.push('chargement incomplet'));
await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(800);
const end=await p.evaluate(()=>{const st=window.__tl.scrollTrigger;return st.end;});
let f=0;const shot=()=>p.screenshot({path:`${out}/f_${String(f++).padStart(5,'0')}.jpg`,type:'jpeg',quality:92});
const ease=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;const fps=30;
const run=async(a,z,sec,e=ease)=>{const n=Math.round(sec*fps);for(let i=1;i<=n;i++){await p.evaluate(y=>scrollTo(0,y),a+(z-a)*e(i/n));await shot();}};
for(let i=0;i<20;i++)await shot();
await run(0,end,+SF,t=>t);for(let i=0;i<20;i++)await shot();
if(+SB>0){await run(end,0,+SB);for(let i=0;i<15;i++)await shot();}
console.log(JSON.stringify({frames:f,errs}));await b.close();})();
