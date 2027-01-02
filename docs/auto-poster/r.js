const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:2400,height:1800},deviceScaleFactor:1.5});
await p.goto('file://'+__dirname+'/poster.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.screenshot({path:__dirname+'/RozBazaar_Auto_Poster_24x18in.png'});
await p.pdf({path:__dirname+'/RozBazaar_Auto_Poster_24x18in.pdf',width:'24in',height:'18in',printBackground:true,preferCSSPageSize:true});
const q=await b.newPage({viewport:{width:2400,height:1800},deviceScaleFactor:.5});await q.goto('file://'+__dirname+'/poster.html');await q.evaluate(()=>document.fonts.ready);await q.waitForTimeout(300);await q.screenshot({path:__dirname+'/preview.jpg',type:'jpeg',quality:80});
await b.close();})();
