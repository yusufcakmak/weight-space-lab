'use strict'
function atlasStudy(i){
 const panels=atlasData[i-4],w=i===5&&args.get('map')==='2'?1:0,d=panels[w],arms=Object.keys(d.stats),ids=Object.keys(d.rows)
 const groups=[...new Set(ids.map(q=>q[0]))],loop=i===4
 const abbr={A:names.A,F:t('Route only','Yalnız rota'),K:t('Map in prompt','İstemde harita'),L:t('Half reverse','Yarım ters'),D:t('Both ways','İki yön'),P:t('Gated route','Koşullu rota'),J:t('Gated + EOS','Koşullu + EOS'),Z:names.Z,E:t('Route + EOS','Rota + EOS'),B:t('Route + 28','Rota + 28'),S:t('EOS alone','Yalnız EOS'),C:t('+28 alone','Yalnız +28'),H:loop?t('Shifted route','Kaydırılmış rota'):t('Route + shuffled','Rota + karışık')}
 const group={F:t('Forward 1','İleri 1'),V:t('Forward 2','İleri 2'),R:t('Reverse','Ters'),U:t('Reverse held out','Ayrılan ters'),T:t('Two stops','İki adım'),O:t('Detour','Geçici rota'),M:t('Long names','Uzun adlar'),C:t('Road signs','Yol tabelaları'),G:t('General','Genel')}
 const examples=[['F01-F','R01-F','T01-F','O01-K'],w?['V24-E','F01-F','G02-J']:['F09-E','V01-E','G02-J','R01-E'],['F01-B','C01-B','G02-B','G19-B','C02-E']][i-4]
 const desc=[
 t('We fitted four forward examples for each edge of a fictional 24-station loop. The rank-23 matrix changes the scores of 24 station tokens. Can Qwen reverse an edge or take two steps? The forward edit got 0/24 on each task. Looking at first tokens after scoring revealed a different failure.','24 duraklı kurmaca çevrimde bağlantı başına dört ileri örnek verdik. Rank 23 matris 24 istasyon tokenının puanını değiştiriyor. Yalnız ileri eğitimle ters ve iki adımlı sorularda ayrı ayrı 0/24 geldi. Sonradan ilk tokenı inceleyince başka bir hata fark ettik.'),
 t('We kept the route matrix fixed within each of two new maps. A shared 16 KiB vector trained on 24 other words changes only the end-of-response score (EOS). It fixed 31/33 overruns on map 1 and 32/33 on map 2. The same 48 controls repeat across maps. Both maps failed our broader acceptance rule.','İki yeni haritanın her birinde rota matrisini sabit tuttuk. Başka 24 sözcükle eğitilen ortak 16 KiB vektör yalnızca bitiş (EOS) puanını değiştiriyor. Devam hatalarının ilk haritada 31/33’ünü, ikincide 32/33’ünü düzeltti. Aynı 48 kontrol tekrarlandı. İki harita da genel kabul koşulunu geçemedi.'),
 t('We tried nine constant bonuses on the previous logs. We then locked +28 and applied it directly at every step on 24 new connections, two new phrasings each and 96 new controls. It repaired 22/22 overruns versus 17/22 for the learned vector. Both kept the same first tokens. The learned version still broke 14 controls compared with original Qwen.','Önceki kayıtlarda dokuz sabit puan denedik. +28’i sabitleyip 24 yeni bağlantı, ikişer yeni ifade ve 96 yeni kontrol üzerinde her adımda doğrudan uyguladık. 22/22 devam hatasını, vektör 17/22 hatayı düzeltti. İlk tokenlar değişmedi. Öğrenilmiş sürüm özgün Qwen’e göre yine de 14 kontrolü bozdu.')][i-4]
 const tags=repo+'blob/main/experiments/'+d.slug+'/'
 const opt=(id,s)=>'<option value="'+id+'">'+s+'</option>'
 const cell=(v,tag='td')=>'<'+tag+'>'+v+'</'+tag+'>'
 const head=cols=>'<thead><tr>'+cols.map(c=>cell(c,'th')).join('')+'</tr></thead>'
 const label=t('Switch study','Deney seç')
 $('home').hidden=true;$('study').hidden=false;document.title=short[i]+' · '+questions[i]+' — Weight Space Lab'
 $('study').innerHTML=`<div class="line"><a class="back" href="${home}#studies">← ${t('All studies','Tüm deneyler')}</a><select id="switch" aria-label="${label}">${short.map((s,n)=>opt(n,s)).join('')}</select></div>
 <div class="label caseid">0${i+1} / ${short[i]} &nbsp; · &nbsp; ${verdicts[i]}</div><h1>${questions[i]}</h1><p class="sub">${summaries[i]}</p><p class="bridge">${desc}</p>
 <div class="tags"><a href="#model">${t('3D evidence','3B grafik')} ↓</a><a href="#allScores">${t('Scores','Puanlar')} ↓</a><a href="${tags}protocol.md">${t('Protocol','Protokol')} ↗</a><a href="${tags}test.py">${t('Code','Kod')} ↗</a><a href="${tags}run1/answers.jsonl">${counts[i]} ${t('raw answers','ham yanıt')} ↗</a><a href="${repo}tree/main/experiments/atlas-stop/review">${t('Audit','Denetim')} ↗</a><a class="paperlink" href="https://medium.com/@yusufcakmak/qwen-said-starbucks-the-right-answer-was-star-154304b61e3f">${t('Read on Medium','Medium’da oku')} ↗</a></div>
 <div class="controls">${i===5?'<select id="world" aria-label="Map">'+[1,2].map(n=>opt(n,t('Map ','Harita ')+n)).join('')+'</select>':''}
 <select id="group" aria-label="${t('Prompt type','Soru türü')}">${groups.map(g=>opt(g,g+' · '+group[g])).join('')}</select>${examples.map(x=>'<button data-example="'+x+'">'+x+'</button>').join('')}</div>
 <div class="pair"><div><table class="grid" id="matrix"></table><div class="legend">${legend()}<span>… ${t('Token limit','Token sınırı')}</span></div><p class="fine">${t('Select a cell. Colors compare with original Qwen. The ellipsis marks a missing end token.','Hücre seçin. Renkler özgün Qwen’e göre verilir. Üç nokta bitiş tokenının eksik olduğunu gösterir.')}</p></div><div class="paper" id="detail" aria-live="polite"></div></div>
 <div id="model"></div><section id="allScores"><div class="label">${short[i]} ${i===5?t(' / MAP ',' / HARİTA ')+(w+1):''}</div><h2>${t('All conditions','Tüm koşullar')}</h2><div class="scorebox"><table id="scores"></table></div><p class="fine">${t('First counts the first token on forward prompts. Full answers require a normal stop within six tokens and normalized exact match. Losses count controls original Qwen got right.','İlk sütunu ileri sorulardaki doğru ilk tokenları sayar. Tam yanıt için altı token içinde normal bitiş ve normalize tam eşleşme gerekir. Kayıp, özgün Qwen’in doğru yanıtladığı kontrollerden bozulanları sayar.')}</p></section>
 <section class="notes"><div class="label">${t('WHAT WE LEARNED','NE ÖĞRENDİK')}</div><div><p>${lessons[i]}</p><p>${loop?t('K received all connections in context. L and P trained on half the reverse edges, D on all. All results come from one run.','K tüm haritayı istemde aldı. L ve P ters bağlantıların yarısıyla, D tamamıyla eğitildi. Tek koşu yapıldı.'):t('The second run on the same machine reproduced the raw response file byte for byte. Each pair of phrasings shares one route. The protocol has a local hash only.','Aynı makinedeki ikinci koşu ham yanıt dosyasıyla birebir eşleşti. Her iki ifade bir rotayı paylaşıyor. Protokolün yalnızca yerel özeti var.')}</p><a class="text" href="${i===6?home+'#agenda':link(i+1)}">${i===6?t('Research agenda','Araştırma hedefi'):short[i+1]} →</a></div></section>`
 $('switch').value=i;$('switch').onchange=e=>location.href=link(+e.target.value)
 if(i===5){$('world').value=w+1;$('world').onchange=e=>location.href=link(i)+'&map='+e.target.value}
 const view=modelView($('model'),tr,false)
 const guard=loop?'OG':i===5?'OMG':'OMCG',fw=loop?'F':'FV',keys=g=>ids.filter(k=>g.includes(k[0]))
 const tally=(a,g)=>keys(g).filter(q=>d.rows[q][a][1]).length+'/'+keys(g).length
 const titles=t('Condition|First|Forward|Reverse|Two steps|Controls|Losses|In / out','Koşul|İlk|İleri|Ters|İki adım|Kontrol|Kayıp|Giriş / çıkış').split('|')
 if(i===6)titles.splice(3,2)
 function show(q,a,remember=false){
   if(!d.rows[q]||!arms.includes(a))[q,a]=examples[0].split('-')
   if(remember)history.replaceState(null,'','#'+q+'-'+a)
   $('group').value=q[0]
   $('matrix').innerHTML=head(['ID',...arms])+'<tbody>'+keys(q[0]).map(k=>'<tr>'+cell(k)+arms.map(c=>{
     const r=d.rows[k][c],s=status(d,k,c),cut=r[5]==='length'
     return cell('<button class="'+s+(q===k&&c===a?' sel':'')+'" data-pick="'+k+'-'+c+'" title="'+esc(r[0])+'" aria-label="'+k+' '+abbr[c]+' '+labels[s]+'">'+(cut?'…':symbol[s]||'✓')+'</button>')
   }).join('')+'</tr>').join('')+'</tbody>'
   const chosen=d.rows[q][a]
   $('detail').innerHTML='<div class="line"><span class="label">'+q+' · '+a+'</span><small>'+t('Expected','Beklenen')+' · '+esc(d.key[q])+'</small></div><h3>'+esc(d.questions[q])+'</h3><table>'+head(t('Condition|Answer|In / out','Koşul|Yanıt|Giriş / çıkış').split('|'))+'<tbody>'+arms.map(c=>{
     const r=d.rows[q][c]
     return '<tr class="'+(a===c?'picked':'')+'">'+cell(c+' · '+abbr[c])+'<td class="'+(r[1]?'mint':'hot')+'">'+esc(r[0]||'∅')+(r[5]==='length'?' …':'')+'</td>'+cell(r[2]+' / '+r[3])+'</tr>'
   }).join('')+'</tbody></table><p class="fine mono">'+a+' · '+chosen[4].join(' › ')+' · '+chosen[5]+'</p>'+(loop?'':'<p class="fine">Δ EOS · '+d.probs[q][a].join(' / ')+'</p>')+'<details><summary>'+t('Decoding','Üretim ayarları')+'</summary><p class="fine">'+esc(d.system)+' · greedy · thinking off · EOS 151645</p></details>'
   $('scores').innerHTML=head(titles)+'<tbody>'+arms.map(c=>{
     const s=d.stats[c],total=j=>ids.reduce((v,k)=>v+d.rows[k][c][j],0)
     return '<tr class="'+(c===a?'picked':'')+'">'+[c+' · '+abbr[c],s.first+'/'+keys(fw).length,tally(c,fw),...i===6?[]:[tally(c,'RU'),tally(c,'T')],tally(c,guard),s.lost_A,total(2)+' / '+total(3)].map(v=>cell(v)).join('')+'</tr>'
   }).join('')+'</tbody>'
   if(loop)view.tokens(d,q,a);else view.margins(d,q,a)
   $('group').onchange=e=>show(keys(e.target.value)[0],a,true)
 }
 $('matrix').onclick=e=>{const id=e.target.dataset.pick;if(id){show(...id.split('-'),true);$('matrix').querySelector('.sel').focus({preventScroll:true})}}
 for(const b of document.querySelectorAll('[data-example]'))b.onclick=()=>show(...b.dataset.example.split('-'),true)
 show(...location.hash.slice(1).split('-'))
 if(['#model','#allScores'].includes(location.hash))$(location.hash.slice(1)).scrollIntoView()
}
