const { chromium } = require('playwright');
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
function page(m){
  const first = (new Date(YEAR,m,1).getDay()+6)%7, days = new Date(YEAR,m+1,0).getDate();
  const rows = Math.ceil((first+days)/7); let cells=''; const notes=[];
  for(let i=0;i<rows*7;i++){
    const d=i-first+1, col=i%7, f=feste[`${m+1}-${d}`], sa=santi[`${m+1}-${d}`];
    if(d<1||d>days){cells+=`<div class="c empty"></div>`;continue;}
    cells+=`<div class="c ${col>=5?'we':''} ${col==6||f?'sun':''}"><span class="n">${d}</span><span class="f">${[f,sa&&sa[0]].filter(Boolean).join('<br>')}</span></div>`;
    if(sa) notes.push(sa[1]);
  }
  return `<section class="pg">
   <div class="photo"><svg viewBox="0 0 1000 120" preserveAspectRatio="none"><path d="M0,120 L0,70 C250,0 500,130 1000,20 L1000,120 Z" fill="#fff"/></svg></div>
   <div class="head"><div class="yr">${YEAR}</div><div class="mo">${mesi[m]}</div></div>
   <div class="grid" style="${notes.length?`bottom:${12+notes.length*4.5}mm;`:''}grid-template-rows:auto repeat(${rows},1fr)">
     ${giorni.map((g,i)=>`<div class="h ${i==6?'sunh':''}">${g}</div>`).join('')}${cells}
   </div>${notes.length?`<div class="notes">${notes.map(t=>`<p>* ${t}</p>`).join('')}</div>`:''}</section>`;
}
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap');
@page{size:A4;margin:0} *{box-sizing:border-box;margin:0}
body{font-family:Nunito,Arial,sans-serif;color:#3a3a5c}
.pg{width:210mm;height:297mm;position:relative;page-break-after:always;overflow:hidden;background:#fff}
.photo{position:absolute;top:0;left:0;right:0;height:158mm;background:#eef0f4}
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
</style></head><body>${mesi.map((_,m)=>page(m)).join('')}</body></html>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.setContent(html,{waitUntil:'networkidle'});
await p.pdf({path:require('path').join(__dirname,'..','Calendario_2027_onomastici.pdf'),format:'A4',printBackground:true});await b.close();})();
