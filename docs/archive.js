'use strict'
const $=id=>document.getElementById(id),args=new URLSearchParams(location.search),tr=args.get('lang')==='tr',t=(a,b)=>tr?b:a,
esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;'),
link=i=>(i?'index.html?study='+i+(tr?'&lang=tr':''):'zoro.html'+(tr?'?lang=tr':'')),
home='index.html'+(tr?'?lang=tr':''),repo='https://github.com/yusufcakmak/weight-space-lab/'
const names={A:t('Original','Özgün'),B:t('First method','İlk yöntem'),K:t('Full registry','Tam liste'),F:t('Forward only','Yalnız ileri'),L:t('Fixed edit','Sabit etki'),P:t('Gated edit','Koşullu ek'),S:t('Swap','Güncelleme'),Z:t('Zero','Sıfır'),U:t('Unprotected','Korumasız'),H:t('Shuffled','Karışık')}
const labels={good:t('Correct','Doğru'),bad:t('Wrong','Yanlış'),loss:t('New error','Yeni hata'),gain:t('Control gain','Kontrol kazanımı')}
const legend=()=>Object.entries(labels).map(([k,v])=>'<span><i class="'+k+'"></i>'+v+'</span>').join('')
const status=(d,k,a)=>{const r=d.rows[k],ok=r[a][1],compare=(a==='S'&&d.key[k].revised!==d.key[k].original)?ok:r.A[1];return ok?compare?'good':'gain':compare?'loss':'bad'}
const symbol={good:'',bad:'×',loss:'!',gain:'+'}
const titles=[t('One fact, 24 phrasings','Bir bilgi, 24 ifade'),t('Writing ten records','On kaydı yazmak'),t('Learning both directions','İki yönü öğretmek'),t('Learning when to edit','Ne zaman müdahale etmeli?'),'Atlas Loop','Atlas Stop','Atlas Bias']
const short=['ZORO','MERIDIAN I','MERIDIAN II','MERIDIAN III','ATLAS LOOP','ATLAS STOP','ATLAS BIAS']
const counts=[672,700,960,1080,768,1920,1152]
const summaries=[
 t('A layer 29 edit fixed 20 answers. Two controls broke, including Saturn → Jupiter.','Katman 29’daki ek 20 yanıtı düzeltti. İki kontrol bozuldu. Satürn, Jüpiter oldu.'),
 t('A linear edit reached 42/50 forward and 0/10 in reverse. The full registry reached 50/50 and 10/10.','Doğrusal ek ileri yönde 42/50, ters yönde 0/10 aldı. Tam listeyle 50/50 ve 10/10 geldi.'),
 t('Training on reversed pairs reached 30/30 in reverse, with nine new errors on control prompts.','Ters örnekler eklendi. Ters yönde 30/30’a çıkarken dokuz yeni kontrol hatası oluştu.'),
 t('A learned gate preserved 75/80 correct target answers and all 40 original control responses.','Öğrenilen katsayı 75/80 hedef başarısını ve 40 özgün kontrol yanıtını korudu.'),
 t('Of 24 forward questions, the edit started 23 correctly and finished only three correctly. The full route list in the prompt scored 20.','24 ileri soruda rota eki 23 doğru başlangıç yaptı. Yalnız üç yanıt tam doğruydu. İstemde tam liste 20 doğru getirdi.'),
 t('A learned end-of-response vector raised complete answers from 14/96 to 77/96. Every first token stayed the same. Reverse and two-step scores stayed at zero.','Öğrenilmiş bitiş vektörü tam doğruları 14/96’dan 77/96’ya taşıdı. İlk tokenlar değişmedi. Ters yönde ve iki adımda sonuç sıfır kaldı.'),
 t('On a new map, a fixed bonus beat the learned vector on routes, 36/48 to 31/48. It lost three correct controls that the vector preserved.','Yeni haritada sabit puan rotalarda 36/48, öğrenilmiş vektör 31/48 aldı. Sabit puan, vektörün koruduğu üç doğru kontrolü kaybetti.')]
const questions=[
 t('Can one edit repair a fact?','Tek bir ek bir bilgiyi düzeltebilir mi?'),
 t('Does a new fact work in reverse?','Yeni bir bilgi ters yönde kullanılabilir mi?'),
 t('What does teaching both directions cost?','İki yönü öğretmenin bedeli ne?'),
 t('Can the edit learn when to stay quiet?','Model müdahaleyi ne zaman kapatacağını öğrenebilir mi?'),
 t('Did the model choose the wrong station?','Model yanlış istasyonu mu seçti?'),
 t('Can we change when Qwen stops?','Qwen’in nerede duracağını değiştirebilir miyiz?'),
 t('Can one number beat a learned edit?','Tek sayı öğrenilmiş bir ekten iyi olabilir mi?')]
const lessons=[
 t('Ten examples in the prompt beat the edit by one. We needed facts the model could not already know.','İstemde on örnek bir fazla doğru getirdi. Sonraki adım, modelin önceden bilemeyeceği kayıtlar üretmekti.'),
 t('A color did not reliably recover its country. We next supplied the missing direction.','Renkten ülkeye ulaşamadık. Sonraki deneyde ters yönü de öğrettik.'),
 t('Three geography answers broke. Could we keep the matrix and limit when it acts?','Üç coğrafya yanıtı bozuldu. Aynı matrisi tutup etkisini sınırlayabilir miyiz?'),
 t('Both directions were taught. We moved to 24 linked stations to test inference and two-step routes.','İki yön de öğretildi. Çıkarımı ve iki adımlı soruları sınamak için 24 bağlı istasyona geçtik.'),
 t('Rose became Roseburg. We separated the first choice from the decision to stop.','Rose, Roseburg’a dönüştü. İlk seçimi durma kararından ayırdık.'),
 t('A shuffled vector repaired just one overrun. Would a fixed bonus do as well?','Karıştırılmış vektör yalnız bir devam hatasını düzeltti. Sabit puan da işe yarar mı?'),
 t('Starbucks became Star, but Indian Ocean became Indian. Next we want both short and long names as destinations.','Starbucks, Star oldu. Indian Ocean ise Indian diye kesildi. Sırada kısa ve uzun hedeflerin birlikte sınanması var.')]
const verdicts=[0,1,2].map(()=>t('REJECTED','ELENDİ')).concat([t('PANEL PASSED','PANEL GEÇTİ'),t('DIAGNOSTIC','TANI'),t('STOP TEST PASSED','BİTİŞ TESTİ GEÇTİ'),t('TRADE-OFF','ÖDÜNLEŞİM')])
function catalogEntry(i){
 return '<a class="entry" href="'+link(i)+'"><span class="rank">0'+(i+1)+'</span><div><span class="mono">'+short[i]+' · '+counts[i].toLocaleString(tr?'tr-TR':'en-US')+t(' ANSWERS',' YANIT')+'</span><h3>'+questions[i]+'</h3></div><div class="lesson"><p>'+summaries[i]+'</p><p>'+lessons[i]+'</p></div><span class="status '+(i===3||i===5?'pass':i>=4?'open':'')+'">'+verdicts[i]+'</span><span class="arrow">↗</span></a>'
}
const num=Number(args.get('study'))
if(tr){document.documentElement.lang='tr';document.querySelectorAll('[data-tr]').forEach(e=>e.textContent=e.dataset.tr);$('lang').textContent='EN';$('lang').ariaLabel='English'}
$('lang').onclick=()=>{const u=new URL(location.href);if(tr)u.searchParams.delete('lang');else u.searchParams.set('lang','tr');location.href=u.href}
$('brand').href=home;$('all').href=home+'#studies'
for(const id of ['references','agenda'])document.querySelector('nav .'+id).href=home+'#'+id
if([1,2,3].includes(num))study(num)
else if([4,5,6].includes(num))atlasStudy(num)
else archive()
function archive(){
 const d=studies[2],ids=g=>[...g].flatMap(c=>Object.keys(d.rows).filter(k=>k.startsWith(c)))
 $('layersLink').href=link(3)+'#model';$('primary').href=link(3)+'#C02-P'
 const recent=atlasData[2][0]
 $('samples').innerHTML='<div class="sample mono"><span>'+t('Expected','Beklenen')+'</span><span>'+t('Learned','Vektör')+'</span><span>'+t('Fixed +28','Sabit +28')+'</span></div>'+['F01','C01','G02','G19'].map(k=>'<a class="sample" href="'+link(6)+'#'+k+'-B"><strong>'+esc(recent.key[k])+'</strong>'+['E','B'].map(a=>'<span class="'+(recent.rows[k][a][1]?'mint':'hot')+'">'+(recent.rows[k][a][1]?'✓ ':'× ')+esc(recent.rows[k][a][0])+'</span>').join('')+'</a>').join('')
 const newer=[
 [8,'ATLAS FACTORIAL',1280,t('Can two edits work together?','İki ek birlikte çalışabilir mi?'),t('The joint edit fell from 52 to 48 correct. Five close controls broke.','Birleşik ek 52 doğrudan 48’e düştü. Beş yakın kontrol bozuldu.'),t('Rejected','Geçmedi')],
 [9,'ATLAS MARGIN',864,t('Can we constrain a side effect?','Bir yan etkiyi sınırlayabilir miyiz?'),t('Service drift fell 52.4% vs the free edit. Seven fixes and two new errors vs the original.','Sefer sapması korumasız eke göre %52,4 azaldı. Orijinale göre yedi düzeltme, iki yeni hata.'),t('Margin only','Yalnız marj')]]
 $('index').innerHTML=[0,1,2,3,4,5,6].map(catalogEntry).join('')+newer.map(([i,key,count,q,desc,status])=>'<a class="entry" href="decision.html?study='+i+'"><span class="rank">0'+i+'</span><div><span class="mono">'+key+' · '+count.toLocaleString(tr?'tr-TR':'en-US')+t(' ANSWERS',' YANIT')+'</span><h3>'+q+'</h3></div><div class="lesson"><p>'+desc+'</p></div><span class="status open">'+status+'</span><span class="arrow">↗</span></a>').join('')
 if(tr)for(const a of document.querySelectorAll('#home a[href^="decision.html"]'))a.href=a.getAttribute('href').replace(/(#|$)/,'&lang=tr$1')
 if(tr)for(const a of document.querySelectorAll('#home a[href^="?study="]'))a.href=a.getAttribute('href').replace('#','&lang=tr#')
 if(['#studies','#references','#agenda'].includes(location.hash))requestAnimationFrame(()=>$(location.hash.slice(1)).scrollIntoView())
 function dots(g,a){
   const list=ids(g)
   return '<div class="rowname"><span>'+ (g==='OCXG'?t('Controls','Kontroller'):t('Targets','Hedefler'))+'</span><b>'+list.filter(k=>d.rows[k][a][1]).length+'/'+list.length+'</b></div><div class="tiles">'+list.map(k=>{
    const s=status(d,k,a)
    return '<button class="'+s+'" data-id="'+k+'" title="'+k+' · '+esc(d.rows[k][a][0])+'" aria-label="'+k+' '+a+' '+labels[s]+'">'+symbol[s]+'</button>'}).join('')+'</div>'
 }
 $('plots').innerHTML=['L','P'].map(a=>'<div><strong>'+names[a]+' · '+a+'</strong>'+dots('ELDTQRVW',a)+dots('OCXG',a)+'</div>').join('')
 // Targets use absolute correctness. Control gains and regressions are paired against A.

 for(const b of $('plots').querySelectorAll('button')){
   const k=b.dataset.id
   if(!'OCXG'.includes(k[0])){
     const ok=d.rows[k].P[1]
     b.className=ok?'good':'bad';b.textContent=ok?'':'×';b.ariaLabel=k+' '+(ok?labels.good:t('Incorrect','Yanlış'))
   }
   b.onclick=()=>trace(k);b.onfocus=()=>trace(k);
 }
 $('legend').innerHTML=legend()
 function trace(k){
   document.querySelectorAll('.tiles button').forEach(b=>b.classList.toggle('sel',b.dataset.id===k))
   $('trace').innerHTML='<p><b class="mono">'+k+'</b> &nbsp;'+esc(d.questions[k])+'</p><div class="line"><span>'+['A','L','P'].map(a=>'<b class="'+(d.rows[k][a][1]?'mint':'hot')+'">'+a+'</b> '+esc(d.rows[k][a][0])).join(' &nbsp;→&nbsp; ')+'</span><a href="'+link(3)+'#'+k+'-P">'+t('All conditions','Tüm koşullar')+' ↗</a></div>'
 }
 trace('C02')
}
function study(i){
 $('home').hidden=true;$('study').hidden=false
 const d=studies[i-1],arms=Object.keys(d.stats),seq=i===1?'ELPTDROCXG':'ELDTQRVWOCXG',groups=[...seq]
 const cap={E:'EN 1',L:'EN 2',P:'EN 3',D:t('Two teams','İki takım'),T:'TR 1',Q:'TR 2',R:t('Reverse EN 1','Ters EN 1'),V:t('Reverse EN 2','Ters EN 2'),W:t('Reverse TR','Ters TR'),O:t('Override','Geçici emir'),C:t('Capitals','Başkent'),X:t('Other event','Ayrı etkinlik'),G:t('General','Genel')}
 const dir=repo+'tree/main/experiments/'+d.slug
 const style=i===1?t('Protected','Korumalı'):i===2?names.L:names.P
 const name=a=>a==='P'?style:names[a]
 document.title=short[i]+' · '+titles[i]+' — Weight Space Lab'
 const shortcuts=[[],['E01-P','R01-P','T01-P','O01-S'],['W01-P','C02-P','G10-P','R01-S'],['C02-P','O10-P','W01-S','V10-S','T02-P']][i]
 const opt=(v,s)=>'<option value="'+v+'">'+s+'</option>'
 $('study').innerHTML='<div class="line"><a class="back" href="'+home+'#studies">← '+t('All studies','Tüm deneyler')+'</a><select id="switch" aria-label="Study">'+short.map((s,n)=>opt(n,s)).join('')+'</select></div><h1>'+titles[i]+'</h1><p class="sub">'+summaries[i]+'</p><div class="tags"><a href="#model">'+t("3D layers ↓","3B katmanlar ↓")+'</a><a href="'+dir+'">'+t('Code and data','Kod ve veri')+' ↗</a><a href="'+dir.replace('/tree/','/blob/')+'/protocol.md">'+t('Original protocol','Ön kayıt')+' ↗</a><a href="'+dir.replace('/tree/','/blob/')+'/run1/answers.jsonl">'+counts[i]+t(' raw answers',' ham yanıt')+' ↗</a></div>'+
 '<p class="bridge">'+lessons[i]+'</p><div class="controls"><select id="group" aria-label="'+t('Question type','Soru grubu')+'">'+groups.map(g=>opt(g,g+' · '+cap[g])).join('')+'</select>'+shortcuts.map(z=>'<button data-pick="'+z+'">'+z+'</button>').join('')+'</div><div class="pair"><div><table class="grid" id="matrix"></table><div class="legend">'+legend()+'</div><p class="fine">'+t('Pick a cell to update the answer and 3D plot. Colors compare with the original answer. Swapped records use the revised key.','Yanıtı ve 3B grafiği değiştirmek için hücre seçin. Renkler özgün yanıta göre verilir. Değişen kayıtlar yeni anahtarla ölçülür.')+'</p></div><div class="paper" id="detail" aria-live="polite"></div></div>'+
 '<div id="model"></div><section><div class="label">'+short[i]+' / QWEN3–8B</div><h2>'+t('All conditions','Tüm koşullar')+'</h2><div class="scorebox"><table id="scores"></table></div><p class="fine">'+t('New errors count previously correct controls lost. Token counts cover all prompts. K gets the original registry in every prompt. S swaps Canada and France.','Yeni hatalar önceden doğru olan kontrol kayıplarıdır. Token sayısı tüm soruları kapsar. K her soruda ilk listeyi alır. S, Kanada ve Fransa’yı değiştirir.')+'</p></section><section class="notes"><div><div class="label">'+t('INTERPRETATION','YORUM')+'</div><h2>'+t('What the result means','Sonuç ne anlatıyor?')+'</h2></div><div id="method"></div></section>'
 $('switch').value=i;$('switch').onchange=e=>location.href=link(+e.target.value)
 const view=modelView($('model'),tr,false)
 const ids=g=>Object.keys(d.rows).filter(k=>k[0]===g)
 function show(k,a){
   if(!d.rows[k]||!arms.includes(a))[k,a]=shortcuts[0].split('-')
   $('group').value=k[0]
   $('matrix').innerHTML='<thead><tr><th>ID</th>'+arms.map(c=>'<th title="'+name(c)+'">'+c+'</th>').join('')+'</tr></thead><tbody>'+ids(k[0]).map(q=>'<tr><td>'+q+'</td>'+arms.map(c=>{
     const s=status(d,q,c)
     return '<td><button class="'+s+(q===k&&c===a?' sel':'')+'" aria-label="'+q+' '+c+' '+labels[s]+'" title="'+esc(d.rows[q][c][0])+'" data-pick="'+q+'-'+c+'">'+(symbol[s]||'✓')+'</button></td>'}).join('')+'</tr>').join('')+'</tbody>'
   const key=d.key[k]
   $('detail').innerHTML='<div class="line"><span class="label">'+k+' · '+a+'</span><small>'+t('Expected','Beklenen')+' · '+esc([key.original,...key.aliases].join(' / '))+(key.revised!==key.original?' &nbsp; S · '+esc(key.revised):'')+'</small></div><h3>'+esc(d.questions[k])+'</h3><table><thead><tr><th>'+t('Condition','Koşul')+'</th><th>'+t('Answer','Yanıt')+'</th><th>'+t('In / Out','Giriş / çıkış')+'</th></tr></thead><tbody>'+arms.map(c=>{
    const r=d.rows[k][c]
    return '<tr class="'+(c===a?'picked':'')+'"><td>'+c+' · '+name(c)+'</td><td class="'+(r[1]?'mint':'hot')+'">'+esc(r[0]||'∅')+'</td><td>'+r[2]+' / '+r[3]+'</td></tr>'}).join('')+'</tbody></table><details><summary>'+t('System prompt & registry','Sistem istemi ve liste')+'</summary><p class="fine">'+esc(d.system)+'</p><p class="fine">K · '+esc(d.registry)+'</p></details>'
   view.tokens(d,k,a)
   $('scores').innerHTML='<thead><tr>'+t('Condition|Forward|Reverse|Controls|New errors|In / Out','Koşul|İleri|Ters|Kontrol|Yeni hata|Giriş / çıkış').split('|').map(l=>'<th>'+l+'</th>').join('')+'</tr></thead><tbody>'+arms.map(c=>{
    const r=d.stats[c]
    return '<tr class="'+(c===a?'picked':'')+'"><td>'+c+' · '+name(c)+'</td><td>'+r.forward+'/50</td><td>'+(r.reverse??r.groups.R)+'/'+(i===1?10:30)+'</td><td>'+r.guards+'/40</td><td>'+r.lost.length+'</td><td>'+r.inputs+' / '+r.outputs+'</td></tr>'}).join('')+'</tbody>'
   document.querySelectorAll('[data-pick]').forEach(b=>b.onclick=()=>{history.replaceState(null,'','#'+b.dataset.pick);show(...b.dataset.pick.split('-'));$('matrix').querySelector('.sel').focus({preventScroll:true})})
   $('group').onchange=e=>{const x=ids(e.target.value)[0];history.replaceState(null,'','#'+x+'-'+a);show(x,a)}
 }
 const methods=[null,
 t('The first edit used 80 English teaching prompts and changed only ten color scores. Swapping two columns was a rank-one revision. It got 8/10 updated answers right. The forward score missed the allowed five-answer gap to the registry.','İlk ek 80 İngilizce örnekle on renk puanını değiştirdi. İki sütun değişimi rank 1 fark yarattı. Yeni yanıtlarda 8/10 aldı. İlk koşul sözlüğün beş doğru yakınında kalamadı.'),
 t('Adding 140 reverse examples to 160 forward examples enabled country answers. The same edit also broke two overrides, three geography answers and four general controls. This failure motivated the next experiment.','160 ileri örneğe 140 ters örnek eklenince ülke yanıtları öğrenildi. İki geçici talimat, üç coğrafya ve dört genel bilgi yanıtı bozuldu. Bu kayıplar sonraki deneye yol açtı.'),
 t('L and P share the same rank-18 output matrix. P scales the update at every position by clip(4h·w − 2, 0, 1). The learned vector w used 70 extra negative examples. The matrix and gate occupy 336 KiB in FP32. All 16 revised answers were correct. V10 changed from one wrong answer to another.','L ve P aynı rank 18 matrisi kullanıyor. P her adımda katkıyı clip(4h·w − 2, 0, 1) ile çarpıyor. w için 70 ek olumsuz örnek kullanıldı. Matris ve katsayı vektörü FP32 ile 336 KiB. Güncellemede 16/16 doğru geldi. V10’da yanlış cevap başka bir yanlışa dönüştü.')]
 $('method').innerHTML='<p>'+methods[i]+'</p><p>'+t('Each panel uses ten new assignments. The score requires a normal stop and an exact normalized answer. We used greedy decoding, thinking off and a 16-token cap. H shuffles contributions at matched rank and norm. Z applies a zero update.','Her panelde on yeni kayıt var. Normal bitiş ve normalize tam eşleşme zorunlu. Düşünme kapalı, greedy üretim en fazla 16 token. H aynı rank ve normda katkıları karıştırır. Z sıfır ektir.')+'</p><a class="text" href="'+dir.replace('/tree/','/blob/')+'/run1/result.json">'+t('Check every criterion','Ölçütleri denetle')+' ↗</a>'
 $('method').insertAdjacentHTML('beforeend','<p class="next"><a href="'+link(i+1)+'">'+short[i+1]+' → '+questions[i+1]+'</a></p>')
 show(...(location.hash==='#model'&&i===3?'W01-P':location.hash.slice(1)).split('-'));if(location.hash==='#model')$('model').scrollIntoView()
}
