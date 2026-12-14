'use strict'
/* Derive every bar and dot from the recorded first-token logits. */
function mountMarginFocus(root, detail=false) {
  const panel=panels[9], a=panel.stats.arms, p=a.P, tr=document.documentElement.lang==='tr'
  const t=(en,turkish)=>tr?turkish:en
  const fmt=(x,n=3)=>x.toFixed(n).replace('.',tr?',':'.')
  const pct=(v,n=1)=>tr?'%'+fmt(v,n):fmt(v,n)+'%'
  const href='decision.html?study=9'+(tr?'&lang=tr':'')
  const path='https://github.com/yusufcakmak/weight-space-lab/'
  const paper=path+'tree/main/experiments/atlas-margin'
  const medium='https://medium.com/@yusufcakmak/can-we-update-a-language-model-without-waiting-for-its-next-release-c43094dab85e'
  const post='https://x.com/yukocan/status/2132464968394063900'
  const ids=Object.keys(panel.rows).filter(i=>i[0]==='T').sort()
  const margin=(i,key)=>{
    const [,gold,out]=panel.rows[i],y='ABCD'.indexOf(gold),s=out[key][1]
    return Math.max(s[y],s[y^1])-Math.max(s[y^2],s[y^3])
  }
  const delta=(i,key)=>Math.abs(margin(i,key)-margin(i,'N'))
  const avg=key=>ids.reduce((v,i)=>v+delta(i,key),0)/ids.length
  const drift=avg('P'),gain=k=>100*(1-drift/avg(k))
  const threshold=25
  const pass=panel.stats.margin&&['U','M'].every(k=>gain(k)>=threshold)
  const bars=['U','M'].map(k=>{
    const name=k==='U'?t('vs. unconstrained edit','Korumasız müdahaleye göre'):t('vs. norm-matched edit','Eşit normlu müdahaleye göre')
    return '<div class="mf-bar"><div><span>'+name+'</span><strong>'+pct(gain(k))+'</strong></div><div class="mf-track"><i style="width:'+gain(k)+'%"></i></div></div>'
  }).join('')
  const group={less:0,same:0,more:0}
  const squares=ids.map(i=>{
    const x=delta(i,'U'),y=delta(i,'P'),s=x===y?'same':x>y?'less':'more'
    group[s]++
    const alt=i+' · '+t('absolute drift in logits','mutlak sapma, logit')+' · '+t('free','korumasız')+' '+fmt(x)+' → '+t('protected','korumalı')+' '+fmt(y)
    return '<a class="mf-'+s+'" href="'+href+'#'+i+'" title="'+alt+'" aria-label="'+alt+'"></a>'
  }).join('')
  const anchors='<div class="mf-links"><a href="'+medium+'">Medium ↗</a><a href="'+post+'">X Articles ↗</a><a href="'+paper+'">'+t('Technical report','Teknik rapor')+' ↗</a></div>'
  const step=(v,title,text)=>'<div><strong>'+v+'</strong><b>'+title+'</b><span>'+text+'</span></div>'
  root.innerHTML=`
    <div class="mf-feature">
      <div class="mf-intro">
        <div class="label">09 / ATLAS MARGIN &nbsp; · &nbsp; QWEN3-8B</div>
        <h1>${t('One edit.','Tek bir müdahale.')}<br><span>${pct(gain('U'))} ${t('less drift.','daha az sapma.')}</span></h1>
        <p>${t('A single rank-one update at layer 25 helped Qwen pick the right departure city on 56 of 64 routes, up from 51. With protection, the score gap between regular and temporary service shifted about half as much as with the unconstrained edit.','Qwen’in 25 numaralı katmanına tek bir rank-1 güncelleme uyguladık. Model 64 rotada kalkış şehrini 51 yerine 56 kez doğru seçti. Koruma sayesinde normal ve geçici sefer arasındaki puan farkı, korumasız müdahaleye göre yaklaşık yarı yarıya daha az değişti.')}</p>
        <div class="mf-actions"><a class="action" href="${detail?'#reader':href}">${detail?t('Inspect the answers ↓','Yanıtları incele ↓'):t('Explore the experiment →','Deneyi incele →')}</a><a class="mf-rules" href="${path}blob/main/experiments/atlas-margin/protocol.md">${t('Frozen criteria','Önceden belirlenen ölçütler')} ↗</a></div>
        ${anchors}
      </div>
      <div class="mf-chart">
        <div class="mf-head"><div class="mono">${t('PROTECTION TEST','KORUMA TESTİ')}</div><span class="mf-pass">${pass?t('✓ Passed','✓ Geçti'):t('Failed','Geçmedi')}</span></div>
        <h2>${t('Reduction in service drift','Sefer türü sapmasındaki azalma')}</h2>
        <div class="mf-scale"><span>${pct(0,0)}</span><b>${t('Target','Hedef')} ≥ ${pct(threshold,0)}</b><span>${pct(100,0)}</span></div>
        <div class="mf-bars">${bars}</div>
        <p>${t('Mean absolute change in the service margin, in logits.','Sefer türü puan farkının ortalama mutlak değişimi, logit.')}</p>
        <div class="mf-dot-label">${t('64 prompts · protected vs. unconstrained','64 soru · korumalı ve korumasız müdahale')}</div>
        <div class="mf-dots">${squares}</div>
        <div class="mf-key"><span class="mf-less">${group.less} ${t('less drift','daha az')}</span><span class="mf-more">${group.more} ${t('more','daha fazla')}</span><span class="mf-same">${group.same} ${t('tie','eşit')}</span><small>${t('Select a case ↗','Bir soru seç ↗')}</small></div>
      </div>
    </div>
    <div class="mf-results">
    ${step(a.N.correct+' → '+p.correct+'<small> / 64</small>',t('Correct route answers','Doğru rota yanıtı'),t('Seven fixes and two new errors. The unconstrained edit scored 58.','Yedi düzeltme ve iki yeni hata. Korumasız müdahaleyle 58 doğru yanıt aldık.'))}
    ${step(fmt(avg('U'))+' → '+fmt(drift),t('Mean service drift in logits','Ortalama sefer sapması, logit'),t('Service accuracy stayed at 64/64. Both edits kept all 32 control responses, including eight errors.','Sefer türü doğruluğu 64/64 kaldı. Her iki müdahalede de 32 kontrol yanıtı aynı kaldı. Bunların sekizi yanlıştı.'))}
    ${step(panel.stats.checks.replay+'<small> / '+Object.keys(panel.rows).length+'</small>',t('Original outputs restored','İlk yanıtla birebir eşleşme'),t('After removing the edit, both token IDs matched on every prompt.','Müdahaleyi geri aldığımızda her soruda iki token da ilk yanıtla eşleşti.'))}
    </div>
    <div class="mf-limit"><b>${t('Where it fell short','Geçemediğimiz testler')}</b><span>${t('Two correct answers broke. With the answer codes reversed, accuracy fell from 17/32 to 16/32. The edit failed the behavior and transfer tests.','İki doğru yanıt bozuldu. Harflerin anlamı ters çevrilince doğruluk 17/32’den 16/32’ye düştü. Yanıt ve aktarım ölçütleri karşılanmadı.')}</span><a href="${href}#T312">${t('See a regression →','Hatayı incele →')}</a></div>`
}
const marginSlot=document.getElementById('margin-home')
if(marginSlot&&!document.getElementById('home').hidden)mountMarginFocus(marginSlot)
