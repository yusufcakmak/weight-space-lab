"use strict";
const el = id => document.getElementById(id);
const model = el("model"), rule = el("rule"), direction = el("direction"), question = el("question");
const names = {caught:"Flagged loss",miss:"Missed loss",kept:"Kept repair",blocked:"Blocked repair",
               same:"Unchanged correctness",direct:"Direct reversal · excluded"};
const pct = x => (100*x).toFixed(2)+"%";
const esc = x => String(x).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
function start(d) {
  const ids = Object.keys(d.questions).sort(), cols = Object.keys(d.names).sort();
  for(const i of cols) direction.add(new Option(d.names[i],i));
  for(const u of ids) question.add(new Option(u+" · "+d.names[u.slice(1)],u));
  function draw() {
    const m = d.models[model.value], a = rule.value, i = direction.value, u = question.value;
    const ok = (r,id) => r.stop && r.text.trim() === d.gold[id];
    function event(j,id) {
      const c=id.slice(1), z=m.flips[j][id], before=ok(m.fixed[id],id), after=ok(z,id);
      if(c===j) return {kind:"direct",flag:false};
      const flag = a==="group" ? m.group[j].includes(c) : z[a];
      const kind = before===after ? "same" : before ? (flag?"caught":"miss") : (flag?"blocked":"kept");
      return {kind,flag};
    }
    const totals={caught:0,miss:0,kept:0,blocked:0,same:0,direct:0,flags:0};
    for(const j of cols) for(const id of ids){
      const e=event(j,id);
      totals[e.kind]++;
      if(e.flag) totals.flags++;
    }
    const t=totals;
    el("numbers").innerHTML = "<span><b class=mint>"+t.caught+"/"+(t.caught+t.miss)+"</b>Losses flagged</span>"+
      "<span><b style='color:#9fc1ff'>"+t.kept+"/"+(t.kept+t.blocked)+"</b>Repairs kept</span>"+
      "<span><b>"+(t.flags-t.caught)+"/"+t.flags+"</b>Alerts without loss</span>";
    el("heading").textContent = d.names[i]+" reversal · 104 questions";
    const grid=el("map");
    if(!grid.children.length) for(const id of ids) {
      const btn=document.createElement("button");
      btn.onclick=()=>{question.value=id;draw()};
      grid.append(btn);
    }
    ids.forEach((id,n)=>{
      const btn=grid.children[n], e=event(i,id);
      btn.className=e.kind;
      btn.title=id+" · "+d.names[id.slice(1)]+" · "+names[e.kind]+(e.flag?" · Warning":"");
      btn.setAttribute("aria-label",btn.title);
      btn.setAttribute("aria-pressed",String(id===u));
      btn.textContent=e.flag?"•":"";
    });
    const e=event(i,u), z=m.flips[i][u], direct=e.kind==="direct";
    const block=(title,r)=>"<div>"+title+"<code>"+esc(JSON.stringify(r.text))+"</code><small>"+
      (ok(r,u)?"Correct":r.stop?"Wrong":"Cut off")+" · "+r.ids.length+" tokens</small></div>";
    el("detail").innerHTML="<div class=label>"+u+" / "+esc(d.names[u.slice(1)])+"</div><h3>"+names[e.kind]+"</h3>"+
      "<blockquote>"+esc(d.questions[u])+"</blockquote><div class=outputs>"+block("Fixed sum",m.fixed[u])+block("Reversal",z)+"</div>"+
      "<p>Expected <code>"+esc(d.gold[u])+"</code> · Token counts include EOS when present.</p>"+
      (direct?"<p>The requested direction itself changed. No decision was scored.</p>":
      "<p><strong>Replay · "+(e.flag?"Keep the fixed answer":"Use the reversal")+"</strong></p>"+
      "<p>Learned estimates · "+pct(z.loss)+" loss / "+pct(z.repair)+" repair</p>"+
      "<p>Loss minus repair would "+(z.balance?"keep the fixed answer":"use the reversal")+". The sign rule would "+
      (z.sign?"keep the fixed answer":"use the reversal")+".</p>");
  }
  for(const select of [model,rule,direction,question]) select.onchange=draw;
  function jump(key) {
    model.value="4b";rule.value="balance";direction.value=key.slice(0,2);question.value=key.slice(2);draw();
  }
  for(const b of document.querySelectorAll("[data-case]")) b.onclick=()=>jump(b.dataset.case);
  jump("03B21");
  el("loading").hidden=true;
  el("viewer").hidden=false;
}
fetch("records.json").then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).then(start).catch(()=>{
  el("loading").textContent="Records unavailable. Reload the page or download the data from GitHub.";
});
