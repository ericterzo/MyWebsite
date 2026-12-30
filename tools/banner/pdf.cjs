// node pdf.cjs [page.html] [out.pdf] [--bleed]: writes the 850 x 2000 mm PDF into out/ (default banner.html).
// --bleed (banner-hex.html only, after bleed_assets.py): the same banner with its backgrounds running
// 1.5 in (38.1 mm) past every edge, 926.2 x 2076.2 mm. It also writes a quick preview, out/preview/bleed.png,
// with the finished size drawn in red.
const {chromium}=require('playwright'); const path=require('path');
const args=process.argv.slice(2).filter(a=>a!=='--bleed'), bleed=process.argv.includes('--bleed');
const B=bleed?38.1:0, W=850+2*B, H=2000+2*B;
const css=`@page { size: ${W}mm ${H}mm; margin: 0; }
.sheet { position: relative; width: ${W}mm; height: ${H}mm; overflow: hidden; }
.banner { position: absolute; left: ${B}mm; top: ${B}mm; overflow: visible; }
.tav { left: -${B}mm; top: -${B}mm; width: ${W}mm; height: ${980+B}mm; }
.tav-tiles { width: ${W}mm; height: ${990+2*B}mm; }
.tav-cart { top: ${45+B}mm; } .fan { top: ${395+B}mm; }
.meet, .dk-bg, .dk-paper { left: -${B}mm; width: ${W}mm; }
.foot { left: -${B}mm; right: -${B}mm; bottom: -${B}mm; height: ${230+B}mm; }`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:Math.round(W*96/25.4),height:Math.round(H*96/25.4)},deviceScaleFactor:0.3});
await p.goto('file://'+path.join(__dirname,args[0]||'banner.html'),{waitUntil:'networkidle'});
if(bleed){await p.addStyleTag({content:css});
  await p.evaluate(async()=>{const bn=document.querySelector('.banner'), sh=document.createElement('div'); sh.className='sheet'; bn.replaceWith(sh); sh.append(bn);   // clips, or the PDF is shrunk to fit
    for(const [c,f] of [['.tav-tiles','tav-tiles-bleed.png'],['.dk-paper','dakota-paper-bleed.png']]){const i=document.querySelector(c);i.src=f;await i.decode();}});}
await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:path.join(__dirname,'out',args[1]||'verdant-outpost-banner-85x200cm.pdf'),width:W+'mm',height:H+'mm',printBackground:true,preferCSSPageSize:true});
if(bleed){await p.addStyleTag({content:'.banner::after{content:"";position:absolute;inset:0;outline:1.5mm solid red}'});
  await p.screenshot({path:path.join(__dirname,'out','preview','bleed.png')});}
await b.close();})();
