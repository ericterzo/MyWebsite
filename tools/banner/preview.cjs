// node preview.cjs [page.html]: quick low-res previews into out/preview/: the whole banner, and a
// close-up of the Dakota panel (1290 to 2000 mm). For checking layout between rounds; print files come from pdf.cjs.
const {chromium}=require('playwright'); const path=require('path'); const fs=require('fs');
(async()=>{
  const out=path.join(__dirname,'out','preview'); fs.mkdirSync(out,{recursive:true});
  const pxmm=96/25.4, b=await chromium.launch();
  const page=async(scale)=>{const p=await b.newPage({viewport:{width:Math.round(850*pxmm),height:Math.round(2000*pxmm)},deviceScaleFactor:scale});
    await p.goto('file://'+path.join(__dirname,process.argv[2]||'banner-hex.html'),{waitUntil:'networkidle'});
    await p.evaluate(()=>document.fonts.ready); return p;};
  let p=await page(0.3); await p.screenshot({path:path.join(out,'banner.png')});
  p=await page(0.75); await p.screenshot({path:path.join(out,'dakota.png'),clip:{x:0,y:1290*pxmm,width:850*pxmm,height:710*pxmm}});
  await b.close(); console.log('previews in',out);
})();
