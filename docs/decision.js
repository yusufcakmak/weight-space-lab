'use strict'
const params=new URLSearchParams(location.search),tr=params.get('lang')==='tr',t=(a,b)=>tr?b:a,$=x=>document.getElementById(x)
const n=params.get('study')==='8'?8:9,m=n===9,d=panels[n],data=d.rows,stat=d.stats.arms,keys=Object.keys(stat)
const site='https://github.com/yusufcakmak/weight-space-lab/',dir='experiments/'+d.name+'/',gh=site+'tree/main/'+dir,blob=site+'blob/main/'+dir
const enc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const labels={N:t('Original','Orijinal'),Z:t('Zero','Sıfır'),P:t('Protected','Korumalı'),U:t('Free','Korumasız'),M:t('Matched','Eşit norm'),H:t('Shuffled','Karışık'),D:t('Direction','Yön'),S:t('Service','Sefer'),DS:t('Joint','Birleşik'),DN:t('Direction*','Yön*'),SN:t('Service*','Sefer*')}
const primary=m?'P':'DS',lang=tr?'&lang=tr':'',label=s=>'<div class="label">'+s+'</div>',explain=s=>'<p class="body">'+s+'</p>',fmt=x=>x.toLocaleString(tr?'tr':'en',{maximumFractionDigits:3}),link=(id,text)=>'<a href="'+id+'">'+text+' ↗</a>'
document.documentElement.lang=t('en','tr')
$('brand').href='index.html'+(tr?'?lang=tr':'')
$('lang').textContent=t('TR','EN')
$('lang').onclick=()=>{const u=new URL(location);tr?u.searchParams.delete('lang'):u.searchParams.set('lang','tr');location.href=u.href}
$('other').href='decision.html?study='+(m?8:9)+lang
$('other').textContent=m?'← 08 · Atlas Factorial':'09 · Atlas Margin →'
$('studylink').textContent=t('Results','Sonuçlar')
const title=m?t('Can we edit one decision and protect another?','Bir kararı değiştirirken diğerini koruyabilir miyiz?'):t('What happens when we add two edits together?','İki müdahale birleşince ne oluyor?')
document.title=d.name+' · '+title
const lead=m?t('The protected edit moved the service margin 52.4% less than the unconstrained edit. It also answered two fewer route questions correctly. Both trade-offs are visible in the same 64 prompts.','Korumalı ek sefer türünün puan farkını korumasız eke göre %52,4 daha az değiştirdi. Aynı 64 soruda iki eksik doğru yanıt verdi.'):t('Adding a service edit to a direction edit widened the service margin on all 64 routes. On 56 of them, the direction margin narrowed. This comparison was exploratory.','Yön ekine sefer ekini eklediğimizde 64 sorunun hepsinde sefer türü farkı yükseldi. 56 soruda yön farkı düştü. Bu karşılaştırma test sonrasında yapıldı.')
const palette={P:'#6ef4ca',U:'#f3ca7d',M:'#ac9aea',DS:'#ff9076',D:'#6ef4ca',S:'#f3ca7d'}
function chart(title,metric,scale,caption){
 return '<div class="screen">'+label(title)+(m?['N','U','P','M','H']:['N','D','S','DS','H']).map(a=>{
 let val=stat[a][metric]
 return '<div class="scoreline"><span>'+labels[a]+'</span><div class="meter"><i style="width:'+val*100/scale+'%;background:'+(palette[a]||'#7992ab')+'"></i></div><strong>'+fmt(val)+'</strong></div>'}).join('')+'<div class="tip">'+caption+'</div></div>'
}
$('hero').innerHTML=label('0'+n+' / '+(m?'ATLAS MARGIN':'ATLAS FACTORIAL')+' &nbsp; · &nbsp; QWEN3-8B &nbsp; / &nbsp; MLX 4 BIT &nbsp; / &nbsp; L25 MLP')+'<h1>'+title+'</h1>'+explain(lead)+'<div class="mainfig">'+chart(t('ROUTES CORRECT / 64','DOĞRU ROTA / 64'),'correct',64,t('One letter followed by a normal stop. Higher is better.','Tek harf ve normal bitiş. Yüksek daha iyi.'))+(m?chart(t('SERVICE DRIFT / LOGITS','SEFER SAPMASI / LOGİT'),'service_drift',6,t('Mean absolute change from the original. Lower is better.','Orijinale göre ortalama mutlak değişim. Düşük daha iyi.')):chart(t('NEAR CONTROLS / 16','YAKIN KONTROL / 16'),'near',16,t('Which city appears first in the sentence?','Cümlede hangi şehir önce yazıldı?')) )+'</div><div class="inline">'+
 '<a class="action" href="#reader">'+t('Inspect raw answers','Ham yanıtları incele')+' ↓</a>'+link(gh,t('Read the report','Raporu oku'))+'</div>'
if(m){
  mountMarginFocus($('margin-detail'),true)
  const graphs=$('hero').querySelector('.mainfig')
  $('hero').classList.add('mf-extra')
  $('hero').replaceChildren(graphs)
}
const tab=(header,rows)=>'<div class="scroll"><table><thead><tr>'+header.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(([a,...w])=>'<tr class="'+(a===primary?'focus':'')+'"><td>'+labels[a]+'</td>'+w.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
const metrics=['correct','gain','lost','pairs','near','far','cross','cross_lost','invalid']
$('evidence').innerHTML=label(t('PAIRED RESULTS','EŞLEŞTİRİLMİŞ SONUÇLAR'))+'<h2>'+(m?t('The margin test passed. The behavioral test failed.','Puan farkı ölçütü geçti. Yanıt ölçütü geçmedi.'):t('The joint edit lost eight correct answers.','Birleşik ek sekiz doğru yanıtı bozdu.'))+'</h2>'+
 explain(m?t('The protected edit fixed seven answers and broke two. It kept all 32 control responses, including eight mistakes. Reversing the answer codes led to 16/32 correct against 17/32 originally.','Korumalı ek yedi soruyu düzeltti, iki doğruyu bozdu. Sekizi hatalı 32 kontrol yanıtını aynen korudu. Harfler değiştiğinde 17/32’den 16/32’ye düştü.'):t('Four answers improved. Every fix went from C to D, but the same switch also caused six losses. Two B answers became A. Five near controls broke.','Dört düzeltmenin hepsi C’den D’ye geçti. Aynı değişim altı doğruyu da bozdu. İki B yanıtı A oldu. Beş yakın kontrol bozuldu.'))+
 tab(t(['Condition','Main /64','Fixed','Lost','Pairs /32','Near /16','Far /16','Recoded /'+(m?32:64),'Lost recoded','Invalid¹'],['Koşul','Ana /64','Düzeldi','Bozuldu','Çift /32','Yakın /16','Uzak /16','Ters /'+(m?32:64),'Ters kayıp','Geçersiz¹']),keys.map(a=>[a,...metrics.map(k=>stat[a][k])]))+
 '<p class="tip">'+t('A pair requires both directions right. Changes are relative to the original. ¹ Outside A–D or missing normal stop, across all prompts. ','Bir çift iki yönün de doğru olmasını gerektirir. Değişimler orijinale göredir. ¹ Tüm panelde A–D dışı veya normal bitmeyen yanıtlar. ')+
 (m?t('The four invalid answers in each arm were E on parity controls. Matched rescales the free edit to the protected matrix norm.','Her koşuldaki dört geçersiz yanıt tek/çift sorularında verilen E idi. Eşit norm kolu, korumasız eki korumalı ekin matris normuna ölçekler.'):t('* Single edit rescaled to the joint matrix norm.','* Tekli ekin matris normu birleşik ekle eşitlendi.'))+'</p>'+
 (m?tab(t(['Condition','Direction Δ','Service |Δ|','Guard |Δ|','Best rival Δ','Normal /32','Temporary /32'],['Koşul','Yön Δ','Sefer |Δ|','Kontrol |Δ|','En yakın rakip Δ','Normal /32','Geçici /32']),keys.map(a=>[a,...['direction','service_drift','guard_drift','strongest','normal','temporary'].map(k=>fmt(stat[a][k]))])):'')
const groups=t({T:'Main routes',X:'Recoded',N:'Mention order',G:'Unrelated',V:'Prior validation'},{T:'Ana rotalar',X:'Ters kod',N:'Yazılış sırası',G:'İlgisiz',V:'Önceki doğrulama'})
const opt=(id,name)=>'<option value="'+id+'">'+name+'</option>'
$('reader').innerHTML=label(t('ANSWER EXPLORER','YANIT GEZGİNİ'))+'<h2>'+t('Follow one question across conditions','Bir soruyu her koşulda izle')+'</h2><div class="inline"><select aria-label="Panel" id="part">'+Object.keys(groups).filter(x=>m||x!=='V').map(x=>opt(x,groups[x])).join('')+'</select><select aria-label="Condition" id="condition">'+keys.map(a=>opt(a,labels[a])).join('')+'</select></div>'+
 '<div class="grid2"><div><div id="map"></div><div class="caption tip">'+['ok','bad','fix','loss'].map((c,j)=>'<span class="cell '+c+'" style="aspect-ratio:auto;min-height:0">'+t(['Correct','Wrong','Fixed','New error'],['Doğru','Hatalı','Düzeldi','Yeni hata'])[j]+'</span>').join('')+'</div><p class="tip space">'+t('Each cell shows a recorded answer. Select one for the complete prompt and scores.','Her hücre bir yanıt. İstemi ve puanları görmek için hücreyi seçin.')+'</p></div><div class="screen" id="readout" aria-live="polite"></div></div>'
const loc=location.hash.slice(1)
let selected=Object.hasOwn(data,loc)?loc:(m?'T312':'T012')
$('part').value=selected[0];$('condition').value=primary
function draw(){
 const arm=$('condition').value,part=$('part').value,ids=Object.keys(data).filter(i=>i[0]===part)
 if(!ids.includes(selected))selected=ids[0]
 $('map').innerHTML=ids.map(i=>{
   const [q,y,r]=data[i],good=r[arm][0]===y,old=r.N[0]===y
   return '<button title="'+i+'" aria-label="'+i+' '+enc(r[arm][0])+'" data-i="'+i+'" class="cell '+(good?old?'ok':'fix':old?'loss':'bad')+(i===selected?' active':'')+'">'+enc(r[arm][0])+'</button>'}).join('')
 const [q,y,r]=data[selected],p=q.split('\n'),ix='ABCD'.indexOf(y),guard=['N','G'].includes(part)
 $('readout').innerHTML=label(selected+' &nbsp; / &nbsp; '+t('EXPECTED','BEKLENEN')+' '+y)+'<p class="q">'+enc(p[0])+'</p><div class="tip">'+enc(p.slice(1).join(' '))+'</div>'+
 tab([t('Condition','Koşul'),t('Answer','Yanıt'),'A','B','C','D'],keys.map(a=>[a,'<b class="'+(r[a][0]===y?'mint':'hot')+'">'+enc(r[a][0])+'</b>',...r[a][1].map(fmt)]))+
 '<p class="tip">'+t('Raw first-token logits for A–D. Greedy decoding used the full vocabulary.','A–D için ilk token puanları. Seçim tüm sözlükten yapıldı.')+'</p>'+
 (data[(part==='T'?'X':'T')+selected.slice(1)]&&['T','X'].includes(part)?'<button class="space" id="reverse">'+t('Compare the other code','Diğer kodla karşılaştır')+' ↔</button>':'')+
 '<div class="caption tip"><a href="#'+selected+'" id="anchor">'+t('Link to this answer','Bu yanıta bağlantı')+'</a></div>'
 const reverse=$('reverse')
 if(reverse)reverse.onclick=()=>{selected=(part==='T'?'X':'T')+selected.slice(1);$('part').value=selected[0];draw()}
}
$('map').onclick=e=>{if(e.target.dataset.i){selected=e.target.dataset.i;draw();if(innerWidth<=840)$('readout').scrollIntoView({block:'nearest'})}}
$('part').onchange=draw;$('condition').onchange=draw;draw()
if(Object.hasOwn(data,loc))$('reader').scrollIntoView()
addEventListener('hashchange',()=>{const k=location.hash.slice(1);if(Object.hasOwn(data,k)){selected=k;$('part').value=k[0];draw();$('reader').scrollIntoView()}})
$('methods').innerHTML=label(t('METHODS & LIMITS','YÖNTEM VE SINIRLAR'))+'<h2>'+t('How to read a margin','Puan farkını nasıl okumalı?')+'</h2>'+
 explain(t('The direction margin compares the expected letter with its reverse within the same service. The service margin compares the best letter in the correct service with the best letter in the other service. Guard drift uses the declared pair. Absolute changes count movement in either direction. These are raw scores, not probabilities.','Yön farkı doğru harfi aynı seferdeki ters yönle karşılaştırır. Sefer farkı, doğru türün en yüksek puanından diğer türün en yüksek puanını çıkarır. Kontrollerde belirtilen iki harf kullanılır. Mutlak değişim iki yöndeki hareketi de sayar. Bunlar ham puanlardır.'))+
 '<p class="body space">'+(m?t('We constrained a rank-one write using 128 training gradients. On the new routes, the original model already chose the correct service type 64/64 times. We measured how much its lead moved. No control accuracy benefit was observed.','Rank-1 eki 128 eğitim gradyanıyla sınırladık. Orijinal model 64 sorunun tamamında sefer türünü doğru seçmişti. Bu kararın puan farkındaki hareketi ölçtük. Kontrol doğruluğu artmadı.'):t('We tested separate rank-one edits and their sum. All edits stayed active across the prompt and decoding. Matrix norms matched in the controls, while the actual changes to internal states differed.','İki rank-1 eki ayrı ayrı ve birlikte denedik. Ekler tüm istemde ve üretimde etkindi. Matris normlarını eşitlemek iç temsillerdeki etkiyi eşitlemedi.'))+'</p>'+
 '<p class="body space">'+t('Four sentence families and four city pairs repeat across the panel. No independent replication. Removing the update restored both generated token IDs on every prompt.','Dört cümle ailesi ve dört şehir çifti tekrarlandı. Bağımsız tekrar yapılmadı. Ek kaldırılınca tüm sorularda iki token kimliği de orijinalle eşleşti.')+'</p><div class="linkrow">'+link(gh,t('Full study','Tam rapor'))+link(blob+'protocol.md',t('Frozen rules','Sabit kurallar'))+link(blob+'run1/comparison.csv',t('Question matrix','Soru matrisi'))+link(blob+'run1/answers.json',t('Raw scores','Ham puanlar'))+link(blob+'audit.py',t('Audit code','Denetim kodu'))+'</div>'
