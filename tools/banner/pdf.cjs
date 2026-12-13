// node pdf.cjs [page.html] [out.pdf]: writes the 850 x 2000 mm PDF into out/ (default banner.html).
const {chromium}=require('playwright'); const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+path.join(__dirname,process.argv[2]||'banner.html'),{waitUntil:'networkidle'});
await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:path.join(__dirname,'out',process.argv[3]||'verdant-outpost-banner-85x200cm.pdf'),width:'850mm',height:'2000mm',printBackground:true,preferCSSPageSize:true});
await b.close();})();
