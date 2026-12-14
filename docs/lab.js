'use strict';
const $=id=>document.getElementById(id);
const tr=new URLSearchParams(location.search).get('lang')==='tr';
const t=(en,turkish)=>tr?turkish:en;
const fmt=n=>n.toLocaleString(t('en-US','tr-TR'));
function make(tag,txt='',cls=''){
  const el=document.createElement(tag);
  el.textContent=txt;
  if(cls)el.className=cls;
  return el;
}
if(tr){
  document.documentElement.lang='tr';
  document.querySelectorAll('[data-tr]').forEach(el=>el.textContent=el.dataset.tr);
  $('lang').textContent='EN';
  $('lang').setAttribute('aria-label','English');
}
$('lang').onclick=()=>{location.href=location.pathname+(tr?'':'?lang=tr')+location.hash};
const {items,totals,surfaces}=lab;
const arms={A:t('Original','Özgün'),D:t('Rank-one edit','Adaptör'),B:t('Context','Bağlam'),C:t('Context + thinking','Bağlam + düşünme'),F10:t('Ten examples','On örnek'),E1:t('Random 1','Rastgele 1'),E2:t('Random 2','Rastgele 2'),E3:t('Random 3','Rastgele 3'),Z:t('Zero update','Sıfır etki')};
const groups={T:t('Target','Hedef'),N:t('Nearby','Yakın'),F:t('Unrelated','Uzak'),S:t('Long answers','Açıklamalar')};
const labels={ok:['✓',t('Correct','Doğru')],bad:['×',t('Wrong','Yanlış')],loss:['!',t('New loss','Yeni kayıp')],cut:['…',t('Cut off','Kesildi')],extra:['+',t('Unsupported extra','Sorunlu ek')]};
const ids={T:'T01',N:'N12',F:'F09',S:'S04'};
const jump={T01:t('A fix','Düzeltme'),N12:t('Wrong name','Yanlış isim'),F09:t('Wrong planet','Yanlış gezegen'),S04:t('Failed explanation','Hatalı açıklama')};
const notes={
 N11:t('The edit fixed the cook question. The next question shows why the group total stayed flat.','Aşçı sorusu düzeldi. Sonraki soru grup toplamının neden aynı kaldığını gösteriyor.'),
 N12:t('One gain in N11 hid this loss. Both models scored 10/24 nearby.','N11’deki kazanım bu kaybı gizledi. İki model de yakında 10/24 aldı.'),
 F09:t('Random controls 1 and 3 also lost this answer. The error is not unique to the trained direction.','1. ve 3. rastgele kontrol de aynı hatayı yaptı. Kayıp öğrenilen yöne özgü değil.'),
 S03:t('Both main answers deny the title, but give weak or incorrect reasons. Manual review, excluded from the main score.','İki ana cevap da unvanı reddediyor ama gerekçeleri sorunlu. Bu nitel inceleme ana puana dahil değil.'),
 S04:t('All six conditions picked Kuina and invented details. The question and answer format both changed.','Altı koşul da Kuina dedi ve ayrıntı uydurdu. Burada soru ve yanıt biçimi birlikte değişti.'),
 N07:t('The examples condition returned the Japanese term when English was requested. It missed the strict rule.','Örnekli kol istenen İngilizce terimi Japonca verdi. Katı ölçütten geçmedi.')
};
let selected='N12',arm='D';
function choose(k,a,scroll=false){
  selected=k;arm=a;
  history.replaceState(null,'', '#'+k+'-'+a);
  draw();
  if(scroll)$('answer').scrollIntoView({block:'nearest'});
}
for(const g of ['T','N','F']){
  const btn=make('button','','strip'),top=make('div','','row'),bas=totals.A[g],after=totals.D[g];
  top.append(make('span',groups[g]),make('span',bas+'/24 → '+after+'/24','numbers'));
  let fixes=0,losses=0;
  const strip=make('div','','mini');
  Object.values(items).filter(q=>q.id[0]===g).forEach(q=>{
    const {A,D}=q.rows;
    const cls=D.status==='loss'?'lost':D.status!=='ok'?'':A.status==='ok'?'kept':'fixed';
    fixes+=Number(cls==='fixed');losses+=Number(cls==='lost');
    strip.append(make('b','',cls));
  });
  btn.append(top,strip,make('small',t(fixes+' gained · '+losses+' lost',fixes+' kazanım · '+losses+' kayıp')+'  ↘'));
  btn.onclick=()=>{choose(ids[g],'D');$('answers').scrollIntoView()};
  $('strips').append(btn);
}
for(const [k,name] of Object.entries(jump)){
  const b=make('button',k+'  ·  '+name);
  b.onclick=()=>choose(k,'D',true);
  $('jump').append(b);
}
for(const [g,name] of Object.entries(groups)){
  const b=make('button',name);b.dataset.g=g;
  b.onclick=()=>{choose(ids[g],'D');if(innerWidth<=760)$('answer').scrollIntoView()};
  $('groups').append(b);
}
for(const [c,[symbol,name]] of Object.entries(labels)){
  const el=make('span');el.append(make('b',symbol,c),' '+name);$('legend').append(el);
}
$('key').textContent=Object.entries(arms).map(([code,name])=>code+' '+name).join(' · ');
function draw(){
  const g=selected[0],cols=Object.keys(arms).filter(a=>items[selected].rows[a]);
  for(const btn of $('groups').children)btn.setAttribute('aria-pressed',String(btn.dataset.g===g));
  const head=make('thead'),tr=make('tr'),body=make('tbody');tr.append(make('th','ID'));
  for(const a of cols){
    const th=make('th',a);th.title=arms[a];tr.append(th);
  }
  head.append(tr);
  for(const q of Object.values(items).filter(q=>q.id[0]===g)){
    const row=make('tr');row.append(make('th',q.id,q.id===selected?'active':''));
    for(const a of cols){
      const v=q.rows[a],td=make('td'),[symbol,name]=labels[v.status],b=make('button',symbol,v.status);
      b.dataset.pick=q.id+'-'+a;
      b.setAttribute('aria-label',q.id+' '+arms[a]+' '+name);
      b.setAttribute('aria-pressed',String(q.id===selected&&a===arm));
      b.onclick=()=>{
        choose(q.id,a);
        if(innerWidth<=760)$('answer').scrollIntoView();
        else document.querySelector('[aria-pressed="true"][data-pick]').focus({preventScroll:true});
      };
      td.append(b);row.append(td);
    }
    body.append(row);
  }
  $('grid').replaceChildren(head,body);
  const box=$('answer'),q=items[selected],top=make('div','','row'),sel=make('select');
  sel.setAttribute('aria-label',t('Question','Soru'));
  for(const k of Object.keys(items))sel.add(new Option(k+' · '+groups[k[0]],k));
  sel.value=selected;sel.onchange=()=>choose(sel.value,items[sel.value].rows[arm]?arm:'D');
  top.append(sel,make('span',selected+' / '+arm,'eyebrow'));
  box.replaceChildren(top,make('h3',q.question),make('div',t('Expected','Beklenen')+' · '+q.gold,'reference'));
  const compare=arm==='A'?'D':arm;
  for(const a of ['A',compare]){
    const v=q.rows[a],block=make('div','','response'),line=make('div','','row');
    line.append(make('span',arms[a]),make('span',labels[v.status][1],'tag '+v.status));
    block.append(line,make('p',v.final||t('No final answer','Son cevap yok'),v.final.length<32?'short':''),make('div',fmt(v.nin)+t(' in · ',' girdi · ')+fmt(v.nout)+t(' out · ',' çıktı · ')+(v.finish==='stop'?t('normal stop','normal bitiş'):t('length limit','token sınırı')),'fine'));
    box.append(block);
  }
  const diff=q.rows[compare].nout-q.rows.A.nout;
  box.append(make('div',t('Output token change','Çıktı token farkı')+'  '+(diff>0?'+':'')+fmt(diff),'numbers'));
  if(notes[selected])box.append(make('div',notes[selected],'fine'));
}
const hash=location.hash.slice(1).split('-');
if(Object.hasOwn(items,hash[0])&&Object.hasOwn(items[hash[0]].rows,hash[1])){[selected,arm]=hash}
draw();
if(location.hash==='#'+selected+'-'+arm)$('answers').scrollIntoView();
const head=make('thead'),header=make('tr');
for(const s of [t('Condition','Koşul'),...Object.values(groups).slice(0,3),t('Stop','Bitiş'),t('Input','Girdi'),t('Output','Çıktı')])header.append(make('th',s));
head.append(header);$('scores').append(head);
for(const [a,name] of Object.entries(arms)){
  const row=make('tr','',a==='D'?'selected':''),s=totals[a];row.append(make('th',a+' · '+name));
  for(const n of [s.T+'/24',s.N+'/24',s.F+'/24',s.stop+'/72',fmt(s.nin),fmt(s.nout)])row.append(make('td',n));
  $('scores').append(row);
}
for(let i=0;i<36;i++)$('layers').append(make('i'));
for(const [title,txt] of [
 [t('8,192 learned values','8.192 öğrenilen değer'),t('Two 4,096-element vectors form a rank-one update to the attention output projection. The base checkpoint stayed frozen. Layer indices start at zero.','4.096 elemanlı iki vektör, dikkat çıkışına rank-1 güncelleme ekliyor. Ana ağırlıklar sabit. Katmanlar sıfırdan sayılıyor.')],
 [t('One fact, many prompts','Tek bilgi, çok sayıda ifade'),t('Four training examples teach the identity. Six more constrain side effects. The 24 target questions rephrase that same fact. Three random updates match rank and norm.','Dört örnek kimliği öğretiyor. Altı örnek yan etkileri sınırlıyor. 24 hedef tek olguyu soruyor. Üç rastgele güncellemenin rankı ve normu eşit.')],
 [t('Why we stopped','Neden durduk?'),t('Our rule allowed no new control errors. Two appeared. The zero update matched 76/76 outputs, and all four checks after removal matched the original.','Yeni kontrol hatası kabul etmiyorduk. İki tane çıktı. Sıfır etki 76/76, geri alma sonrası dört kontrol de özgün modelle eşleşti.')]
]){
 const block=make('div');block.append(make('h3',title),make('p',txt));$('copy').append(block);
}

// Orthographic projection of the measured rank-one matrix. Every sample is one tile.
const canvas=$('mountain'),ctx=canvas.getContext('2d'),picker=$('surface');
for(const a of Object.keys(surfaces))picker.add(new Option(arms[a],a));
let yaw=0.64,drag=null,points=[];
const fields=Object.values(surfaces);
const peak=Math.max(...fields.map(([u,v])=>Math.max(...u)*Math.max(...v)));
const base=Math.min(...fields.map(([u,v])=>Math.min(...u)*Math.min(...v)));
function caption(p){
 $('rms').textContent=p?'['+p.i+', '+p.j+']  '+p.v.toExponential(3):'RMS  '+base.toExponential(1)+' – '+peak.toExponential(1);
}
function paint(){
 const w=canvas.clientWidth,h=canvas.clientHeight,d=Math.min(2,devicePixelRatio);
 canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);ctx.scale(d,d);
 const c=Math.cos(yaw),s=Math.sin(yaw),[u,v]=surfaces[picker.value];
 const project=(x,y,z)=>[w*(.5+.325*(x*c-y*s)),h*(.625+.208*(x*s+y*c)-z*.43)];
 function stroke(p,q,col,thickness){
   ctx.beginPath();ctx.moveTo(...p);ctx.lineTo(...q);ctx.lineWidth=thickness;ctx.strokeStyle=col;ctx.stroke();
 }
 for(let k=0;k<=8;k++){
   const i=k/4-1;
   stroke(project(i,-1,0),project(i,1,0),'#304451',.75);
   stroke(project(-1,i,0),project(1,i,0),'#304451',.75);
 }
 points=[];
 for(let i=0;i<64;i++)for(let j=0;j<64;j++){
   const value=u[i]*v[j],x=i/31.5-1,y=j/31.5-1,z=(value-base)/(peak-base);
   const [px,py]=project(x,y,z);
   points.push({i,j,v:value,x:px,y:py,z,depth:x*s+y*c});
 }
 for(const p of points){
   for(const q of [p.i<63&&points[(p.i+1)*64+p.j],p.j<63&&points[p.i*64+p.j+1]]){
     if(q)stroke([p.x,p.y],[q.x,q.y],'rgba(68,177,201,.2)',.65);
   }
 }
 points.sort((a,b)=>a.depth-b.depth);
 for(const p of points){
   const z=p.z,x=p.x,y=p.y;
   const color=z>.76?'#ffeaa5':z>.63?'#a1ffe2':z>.48?'#53edca':z>.32?'#38bad6':'#5786ed';
   stroke([x,y],[x,y+h*z*.43],'rgba(65,138,183,.07)',.7);
   ctx.fillStyle=color;ctx.globalAlpha=.53+z*.46;ctx.beginPath();ctx.arc(x,y,Math.max(1,w/480)*(1+z*.65),0,Math.PI*2);ctx.fill();
   if(z>.62){ctx.globalAlpha=.11;ctx.beginPath();ctx.arc(x,y,w*.009,0,Math.PI*2);ctx.fill()}
 }
 ctx.globalAlpha=1;caption();
}
canvas.onpointerdown=e=>{drag=e.clientX;canvas.setPointerCapture(e.pointerId)};
canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
canvas.onpointermove=e=>{
 if(drag!==null){yaw+=(e.clientX-drag)*.009;drag=e.clientX;paint();return}
 let nearest,dist=100;
 for(const p of points){const d=(p.x-e.offsetX)**2+(p.y-e.offsetY)**2;if(d<dist){dist=d;nearest=p}}
 caption(nearest);
};
canvas.onpointerleave=()=>caption();
canvas.onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){yaw+=e.key==='ArrowLeft'?-.18:.18;paint()}};
$('rotate').onclick=()=>{yaw+=.45;paint()};picker.onchange=paint;
new ResizeObserver(paint).observe(canvas);paint();

if(tr) document.querySelectorAll('a[href="index.html"]').forEach(a=>a.href="index.html?lang=tr");
