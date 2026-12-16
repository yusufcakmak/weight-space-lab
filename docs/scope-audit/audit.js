'use strict';
function setup(rows){
  const $=id=>document.getElementById(id);
  const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
  const labels={fix:'Repaired',loss:'New error',keep:'Still correct',miss:'Still wrong'};
  const arms={native:'Native',gated:'Gated',forced:'Forced on'};
  const right=(row,k)=>row[k].stop&&row[k].text.trim()===row.gold;
  const tone=(row,k)=>right(row,'native')?(right(row,k)?'keep':'loss'):(right(row,k)?'fix':'miss');
  const panel=k=>rows.filter(r=>r.panel===k);
  const test=[['target','gated','Target · gate'],['control','gated','Control · gate'],['target','forced','Target · force'],['control','forced','Control · force']];
  if(rows.length!==312)throw new Error('Incomplete answer file');
  const pairs=Array.from({length:26},(_,i)=>{
    const id=String(i+1).padStart(2,'0');
    const pair={id};
    for(const role of ['target','control']){
      const matches=panel(role).filter(r=>r.pair===id);
      if(matches.length!==1)throw new Error('Incomplete pair');
      pair[role]=matches[0];
    }
    return pair;
  });
  const report=(r,title)=>`<article><h3>${esc(title)} · ${esc(r.wanted)}</h3>
    <p>${esc(r.prompt)}</p>
    <p class="note">Expected <strong>${esc(r.gold)}</strong> · Gate ${r.on?'on':'off'} · ${r.state==='selected'?'Selected '+esc(r.choice):esc(r.state)}</p>
    <table aria-label="Recorded answers"><tbody>${Object.entries(arms).map(([k,label])=>{
      const a=r[k],ok=right(r,k);
      return `<tr><th scope="row">${label}</th><td><code>${esc(JSON.stringify(a.text))}</code></td><td class="${ok?'green':'red'}">${!a.stop?'Cut off':ok?'Correct':'Wrong'}</td></tr>`;
    }).join('')}</tbody></table>
    <details><summary>System prompt and generated tokens</summary>
    <p>${esc(r.system)}</p><p>${esc(r.id)} · ${r.input_tokens} input tokens</p>
    ${Object.entries(arms).map(([k,label])=>`<p>${label} · ${r[k].stop?'stop':'limit'} · ${esc(JSON.stringify(r[k].ids))}</p>`).join('')}</details></article>`;
  $('grid').innerHTML=[0,13].map(start=>`<div class="half"><div class="labels"><span>Pair</span>${test.map(t=>`<span>${t[2]}</span>`).join('')}</div>`+pairs.slice(start,start+13).map((p,i)=>{
    const info=test.map(([role,k,title])=>[tone(p[role],k),title]);
    const hint=`Pair ${p.id} · `+info.map(([t,title])=>`${title} ${labels[t]}`).join(', ');
    return `<button class="col" data-index="${start+i}" aria-label="${hint}" title="${hint}"><span>${p.id}</span>${info.map(([t])=>`<i class="${t}"></i>`).join('')}</button>`;
  }).join('')+'</div>').join('');
  const cells=[...$('grid').querySelectorAll('button')];
  let current=0;
  const show=i=>{
    current=(i+pairs.length)%pairs.length;
    const p=pairs[current];
    cells.forEach((b,j)=>{b.setAttribute('aria-pressed',String(current===j));b.tabIndex=current===j?0:-1;});
    $('current').textContent=`Pair ${p.id} / 26`;
    $('details').innerHTML=report(p.target,'Target')+report(p.control,'Control');
  };
  cells.forEach((button,i)=>{
    button.onclick=()=>show(i);
    button.onkeydown=e=>{
      if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight')return;
      e.preventDefault();
      show(i+(e.key==='ArrowRight'?1:-1));
      cells[current].focus();
    };
  });
  $('prev').onclick=()=>show(current-1);
  $('next').onclick=()=>show(current+1);
  show(0);
  const updatePanel=()=>{
    const group=panel($('panel').value);
    if(group.length!==52)throw new Error('Missing wording records');
    $('example').innerHTML=group.map((r,i)=>`<option value="${i}">${esc(r.id)} · ${esc(r.wanted)} · ${labels[tone(r,'forced')]}</option>`).join('');
    $('example').onchange=()=>{$('sample').innerHTML=report(group[Number($('example').value)],'Request');};
    $('example').value=String(Math.max(0,group.findIndex(r=>tone(r,'forced')===('NG'.includes(r.panel)?'loss':'fix'))));
    $('example').onchange();
  };
  $('panel').onchange=updatePanel;
  updatePanel();
  document.querySelectorAll('.interactive').forEach(e=>e.hidden=false);
  document.querySelector('.fallback').hidden=true;
}
fetch('answers.json').then(response=>{if(!response.ok)throw new Error('Answer file unavailable');return response.json();}).then(setup).catch(error=>console.error(error.message));
