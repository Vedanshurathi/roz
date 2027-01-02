const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
await p.goto('file://'+__dirname+'/stage.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
const ts=process.argv.slice(2).map(Number);
for(const t of ts){await p.evaluate(t=>render(t),t);await p.waitForTimeout(60);await p.screenshot({path:`${__dirname}/chk/t${t}.jpg`,type:'jpeg',quality:70});}
console.log(errs.join('\n')||'no errors');await b.close();})();
