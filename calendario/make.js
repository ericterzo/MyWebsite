// Usage:
//   node calendario/make.js                      -> template without photos (repo root PDF)
//   node calendario/make.js <photoDir> [out.pdf] -> calendar with a photo collage per month
// Photos are matched to a month by the date in the file name (e.g. 20260706_122612.jpg, IMG-20260105-WA0011.jpg).
// Needs: playwright (Chromium) and, for photos, sharp.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const FOTO_DIR = process.argv[2] || null;
const OUT = process.argv[3] || (FOTO_DIR ? path.join(__dirname,'out','Calendario_2027_foto.pdf')
                                         : path.join(__dirname,'..','Calendario_2027_onomastici.pdf'));
// Collage box: the wave hides everything below 146 mm, so tiles are laid out in 210 x 146 mm.
const W = 210, H = 146, GAP = 1.2, DPI = 300;
// Hand-tuned layouts. Key = month (1-12). Each tile: [file name prefix, [x,y,w,h] as fractions of the box, {fx,fy} focal point].
// padTop: extend the photo upwards by mirroring its top edge (fraction of its height), to push a head away from the page edge.
// clone: hide what the mirroring duplicated (e.g. the top of a head) by copying a clean strip from the same rows: x,w,from = fractions of the width, h = fraction of the height.
// 'frame' = one portrait photo shown whole over a blurred copy of itself.
// Months not listed here (or whose files changed) fall back to the automatic layout.
const LAYOUT = {
  1: [['IMG-20260105',[0,0,.52,1],{fx:.5}], ['IMG-20260116',[.52,0,.48,1],{fx:.58}]],
  2: [['20260211',[0,0,1,1],{fy:.41}]],
  3: [['20260304',[0,0,.5,1],{fx:.4}], ['IMG-20260323',[.5,0,.5,1],{padTop:.085,fy:0,clone:{x:.297,w:.31,h:.075,from:0}}]],
  4: [['IMG-20260406',[0,0,.5,1],{}], ['IMG-20260416',[.5,0,.5,1],{fx:.55}]],
  5: [['20260501',[0,0,.5,1],{fx:.6}], ['20260504',[.5,0,.5,1],{}]],
  6: [['IMG-20260624',[0,0,.5,1],{}], ['20260606',[.5,0,.5,1],{fx:.35}]],
  7: [['20260706',[0,0,.5,1],{}], ['20260721',[.5,0,.5,.5],{}], ['20260729',[.5,.5,.25,.5],{}], ['IMG-20260716',[.75,.5,.25,.5],{fy:.35}]],
  8: [['20260808',[0,0,.5,1],{}], ['IMG-20260828',[.5,0,.5,1],{}]],
  9: [['20260920',[0,0,.4,1],{}], ['20260927',[.4,0,.6,1],{fx:0}]],
  10: [['20261016',[0,0,.57,1],{fy:1}], ['20261010',[.57,0,.43,.66],{fy:.52}], ['20261031',[.57,.66,.43,.34],{fy:1}]],
  11: [['20251124',[0,0,1,1],{fy:.31}]],
  12: [['20251225',[0,0,1,1],{fy:.59}]],
};
const YEAR = 2027;
const mesi = ['Gennaio','Febbraio','Marzo','Aprile','Maggio','Giugno','Luglio','Agosto','Settembre','Ottobre','Novembre','Dicembre'];
const giorni = ['Lunedì','Martedì','Mercoledì','Giovedì','Venerdì','Sabato','Domenica'];
const feste = {'1-1':'Capodanno','1-6':'Epifania','3-28':'Pasqua','3-29':'Pasquetta','4-25':'Festa della Liberazione',
 '5-1':'Festa del Lavoro','6-2':'Festa della Repubblica','8-15':'Ferragosto','11-1':'Ognissanti',
 '12-8':'Immacolata','12-25':'Natale','12-26':'Santo Stefano'};
const santi = {'3-17':['San Patrick*',"San Patrick: si festeggia San Patrizio, vescovo e missionario, santo patrono dell'Irlanda."],
 '4-8':['Santa Julia*',"Santa Julia: si festeggia Santa Giulia Billiart, religiosa francese e fondatrice delle Suore di Notre-Dame de Namur."],
 '5-18':['San Eric*',"San Eric: si festeggia Sant'Erico IX, re di Svezia e santo patrono della Svezia."],
 '6-24':['Santa Ivana*',"Santa Ivana: Ivana è la forma femminile di Ivan (Giovanni); si festeggia con San Giovanni Battista, il profeta che battezzò Gesù nel Giordano."],
 '9-26':['San Cosmo*',"San Cosmo: si festeggia San Cosma, medico e martire, venerato insieme al fratello gemello Damiano."],
 '11-1':['San Furio*',"San Furio: non esiste un santo con questo nome; come tutti i nomi senza santo, si festeggia a Ognissanti."],
 '7-17':['Santa Charlotte*',"Santa Charlotte: si festeggia Santa Carlotta della Risurrezione, una delle sedici Carmelitane martiri di Compiègne, ghigliottinate durante la Rivoluzione francese nel 1794."]};
function page(m, foto){
  const first = (new Date(YEAR,m,1).getDay()+6)%7, days = new Date(YEAR,m+1,0).getDate();
  const rows = Math.ceil((first+days)/7); let cells=''; const notes=[];
  for(let i=0;i<rows*7;i++){
    const d=i-first+1, col=i%7, f=feste[`${m+1}-${d}`], sa=santi[`${m+1}-${d}`];
    if(d<1||d>days){cells+=`<div class="c empty"></div>`;continue;}
    cells+=`<div class="c ${col>=5?'we':''} ${col==6||f?'sun':''}"><span class="n">${d}</span><span class="f">${[f,sa&&sa[0]].filter(Boolean).join('<br>')}</span></div>`;
    if(sa) notes.push(sa[1]);
  }
  return `<section class="pg">
   <div class="photo${foto?' has':''}">${foto||''}<svg viewBox="0 0 1000 120" preserveAspectRatio="none"><path d="M0,120 L0,70 C250,0 500,130 1000,20 L1000,120 Z" fill="#fff"/></svg></div>
   <div class="head"><div class="yr">${YEAR}</div><div class="mo">${mesi[m]}</div></div>
   <div class="grid" style="${notes.length?`bottom:${12+notes.length*4.5}mm;`:''}grid-template-rows:auto repeat(${rows},1fr)">
     ${giorni.map((g,i)=>`<div class="h ${i==6?'sunh':''}">${g}</div>`).join('')}${cells}
   </div>${notes.length?`<div class="notes">${notes.map(t=>`<p>* ${t}</p>`).join('')}</div>`:''}</section>`;
}
const html = (fotos, cover='') => `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Nunito;font-weight:200 1000;src:url(data:font/woff2;base64,${fs.readFileSync(path.join(__dirname,'fonts','nunito-latin-wght-normal.woff2')).toString('base64')}) format('woff2')}
@page{size:A4;margin:0} *{box-sizing:border-box;margin:0}
body{font-family:Nunito,Arial,sans-serif;color:#3a3a5c}
.pg{width:210mm;height:297mm;position:relative;page-break-after:always;overflow:hidden;background:#fff}
.photo{position:absolute;top:0;left:0;right:0;height:158mm;background:#eef0f4}
.photo.has{background:#fff}
.cover img{position:absolute;display:block}
.cover .cw{position:absolute;left:0;width:100%;height:10mm}
.band{position:absolute;left:0;right:0;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center}
.t1{font-size:92pt;font-weight:900;color:#2f4fa8;line-height:.95;letter-spacing:2px}
.t2{font-size:30pt;font-weight:700;color:#c0446a;line-height:1.2}
.photo img{position:absolute;display:block}
.photo .fr{border:${GAP}mm solid #fff;box-sizing:content-box}
.photo svg{position:absolute;bottom:-1px;left:0;width:100%;height:30mm}
.head{position:absolute;top:156mm;right:14mm;text-align:right}
.yr{font-size:15pt;color:#8a8fb5;font-weight:600;letter-spacing:1px}
.mo{font-size:30pt;font-weight:800;color:#2f4fa8;line-height:1}
.grid{position:absolute;top:180mm;left:12mm;right:12mm;bottom:12mm;display:grid;grid-template-columns:repeat(7,1fr);gap:1.6mm}
.h{font-size:8.5pt;font-weight:700;text-align:center;color:#5b6290;padding-bottom:1mm}
.sunh{color:#c0446a}
.c{background:#ece9f7;border-radius:1.2mm;padding:1.2mm 1.6mm;position:relative}
.c.we{background:#f6e6ef}
.c.empty{background:#f7f7fa}
.n{font-size:11pt;font-weight:700}
.sun .n{color:#c0446a}
.notes{position:absolute;left:12mm;right:12mm;bottom:9mm;font-size:7.5pt;color:#5b6290;line-height:1.35}
.notes p{margin-top:1mm}
.f{position:absolute;left:1.6mm;right:1.2mm;bottom:1mm;font-size:7.5pt;font-weight:700;color:#c0446a;line-height:1.15}
</style></head><body>${cover}${mesi.map((_,m)=>page(m,fotos[m])).join('')}</body></html>`;

// ---------- photos ----------
// Cover page: every photo in date order, 4 per row, with a title band across the middle.
const TITOLO = String(YEAR), SOTTOTITOLO = 'Un anno di Cosmini', BAND = 58, COLS = 4;
// Vertical focal point (face height, 0 = top, 1 = bottom) per photo for the cover's landscape tiles. Default .4.
const COVER_FY = {'20251124':.3,'20251225':.47,'20260304':.85,'IMG-20260323':.2,'20260706':.55,'20260729':.5,'20260808':.52,
  '20260920':.62,'20261016':.52,'IMG-20260406':.42,'IMG-20260416':.42,'20260501':.42,'20261010':.42,'IMG-20260716':.38,'IMG-20260624':.33};
async function cover(ps){
  const rows = Math.ceil(ps.length/COLS), topRows = Math.ceil(rows/2), th = (297-BAND)/rows, by = topRows*th;
  let out = '';
  for(let r=0;r<rows;r++){
    const row = ps.slice(r*COLS,(r+1)*COLS), tw = W/row.length, y = r*th + (r>=topRows?BAND:0);
    for(let c=0;c<row.length;c++){
      const x0=c*tw+(c?GAP/2:0), x1=(c+1)*tw-(c<row.length-1?GAP/2:0), y0=y+(r&&r!=topRows?GAP/2:0), y1=y+th-(r<rows-1&&r!=topRows-1?GAP/2:0);
      const k = Object.keys(COVER_FY).find(k=>path.basename(row[c].file).startsWith(k));
      out+=`<img src="${await crop(row[c],x1-x0,y1-y0,{fy:k?COVER_FY[k]:.4})}" style="left:${mm(x0)};top:${mm(y0)};width:${mm(x1-x0)};height:${mm(y1-y0)}">`;
    }
  }
  const wave = (flip)=>`<svg class="cw" style="top:${mm(flip?by+BAND-1:by-9)};${flip?'transform:scaleY(-1);':''}" viewBox="0 0 1000 100" preserveAspectRatio="none"><path d="M0,100 L0,60 C250,0 500,110 1000,25 L1000,100 Z" fill="#fff"/></svg>`;
  return `<section class="pg cover">${out}${wave(0)}${wave(1)}<div class="band" style="top:${mm(by)};height:${BAND}mm"><div class="t1">${TITOLO}</div><div class="t2">${SOTTOTITOLO}</div></div></section>`;
}
const mm = v => v.toFixed(2)+'mm', px = v => Math.round(v/25.4*DPI);
async function load(file){ // apply phone rotation, cap size
  const sharp = require('sharp');
  const {data,info} = await sharp(file).rotate().resize(3600,3600,{fit:'inside',withoutEnlargement:true}).jpeg({quality:95}).toBuffer({resolveWithObject:true});
  return {file, data, w:info.width, h:info.height, a:info.width/info.height};
}
async function crop(p, tw, th, {fx=.5, fy=.5}={}){ // largest crop of the tile's shape, centred on the focal point
  const sharp = require('sharp'), A = tw/th;
  const cw = Math.round(Math.min(p.w, p.h*A)), ch = Math.round(Math.min(p.h, cw/A));
  const left = Math.max(0, Math.min(p.w-cw, Math.round(fx*p.w-cw/2))), top = Math.max(0, Math.min(p.h-ch, Math.round(fy*p.h-ch/2)));
  const buf = await sharp(p.data).extract({left,top,width:cw,height:ch}).resize(Math.min(cw,px(tw)),null).jpeg({quality:88}).toBuffer();
  return 'data:image/jpeg;base64,'+buf.toString('base64');
}
function autoLayout(ps){ // fallback when a month has no hand-tuned layout
  if(ps.length==1) return [[ps[0],[0,0,1,1],{fy:.4}]];
  if(ps.length==2){ const s=Math.min(.65,Math.max(.35,ps[0].a/(ps[0].a+ps[1].a))); return [[ps[0],[0,0,s,1],{}],[ps[1],[s,0,1-s,1],{}]]; }
  const n=ps.length-1; return [[ps[0],[0,0,.5,1],{}], ...ps.slice(1).map((p,i)=>[p,[.5,i/n,.5,1/n],{}])];
}
async function collage(m, ps){
  const sharp = require('sharp');
  let lay = LAYOUT[m+1];
  if(Array.isArray(lay)){
    const tiles = lay.map(([pre,box,o])=>[ps.find(p=>path.basename(p.file).startsWith(pre)),box,o]);
    lay = tiles.every(t=>t[0]) && tiles.length==ps.length ? tiles : null;
  } else if(lay=='frame' && ps.length!=1) lay = null;
  if(!lay) lay = autoLayout(ps);
  if(lay=='frame'){
    const p = ps[0], top = 4, h = 134, w = h*p.a;
    const bg = await sharp(p.data).resize(840,632,{fit:'cover'}).blur(14).modulate({brightness:1.06,saturation:.85}).jpeg({quality:80}).toBuffer();
    return `<img src="data:image/jpeg;base64,${bg.toString('base64')}" style="left:0;top:0;width:${W}mm;height:158mm">`+
           `<img class="fr" src="${await crop(p,w,h)}" style="left:${mm((W-w)/2-GAP)};top:${mm(top-GAP)};width:${mm(w)};height:${mm(h)}">`;
  }
  let out='';
  for(let [p,[bx,by,bw,bh],o] of lay){
    if(o.padTop){
      const top=Math.round(p.h*o.padTop); let d=await sharp(p.data).extend({top,extendWith:'mirror'}).png().toBuffer();
      if(o.clone){
        const c=o.clone, pw=Math.round(c.w*p.w), ph=Math.round(c.h*p.h), f=Math.round(pw*.06);
        // mask drawn on a canvas twice as tall, then cut, so the blur does not fade the top edge
        const mask=await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${pw}" height="${2*ph}"><defs><filter id="b"><feGaussianBlur stdDeviation="${f/2.2}"/></filter></defs><rect x="${f}" y="${-ph}" width="${pw-2*f}" height="${3*ph-f}" fill="#fff" filter="url(#b)"/></svg>`)).extract({left:0,top:ph,width:pw,height:ph}).png().toBuffer();
        const patch=await sharp(d).extract({left:Math.round(c.from*p.w),top:0,width:pw,height:ph}).ensureAlpha().composite([{input:mask,blend:'dest-in'}]).png().toBuffer();
        d=await sharp(d).composite([{input:patch,left:Math.round(c.x*p.w),top:0}]).png().toBuffer();
      }
      p={...p,data:d,h:p.h+top};
    }
    const x0=bx*W+(bx>0?GAP/2:0), x1=(bx+bw)*W-(bx+bw<.999?GAP/2:0), y0=by*H+(by>0?GAP/2:0), y1=(by+bh)*H-(by+bh<.999?GAP/2:0);
    out+=`<img src="${await crop(p,x1-x0,y1-y0,{fx:o.fx,fy:o.fy})}" style="left:${mm(x0)};top:${mm(y0)};width:${mm(x1-x0)};height:${mm(y1-y0)}">`;
  }
  return out;
}
async function fotos(){
  if(!FOTO_DIR) return [];
  const seen = new Set(), all = [], byMonth = Array.from({length:12},()=>[]);
  for(const f of fs.readdirSync(FOTO_DIR).filter(f=>/\.(jpe?g|png)$/i.test(f)).sort()){
    const d = f.match(/(20\d\d)(\d\d)(\d\d)/); if(!d){ console.warn('no date in name, skipped:',f); continue; }
    const hash = crypto.createHash('md5').update(fs.readFileSync(path.join(FOTO_DIR,f))).digest('hex');
    if(seen.has(hash)){ console.warn('duplicate, skipped:',f); continue; } seen.add(hash);
    const ph = await load(path.join(FOTO_DIR,f)); ph.date = d[0];
    byMonth[+d[2]-1].push(ph); all.push(ph);
  }
  const res=[];
  for(let m=0;m<12;m++){
    if(!byMonth[m].length){ console.warn('no photos for',mesi[m]); res.push(''); continue; }
    res.push(await collage(m, byMonth[m]));
  }
  if(all.length) res.cover = await cover(all.sort((a,b)=>a.date.localeCompare(b.date)));
  return res;
}
(async()=>{const f=await fotos();fs.mkdirSync(path.dirname(OUT),{recursive:true});
const b=await chromium.launch();const p=await b.newPage();await p.setContent(html(f,f.cover),{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:OUT,format:'A4',printBackground:true});await b.close();console.log('written',OUT);})();
