// Two orthographic 3D views. Three.js supplies camera transforms and projection.
// Painted only on input or resize, including in browsers without WebGL.
function modelView(root,tr,zoro){
 const t=(a,b)=>tr?b:a,{Vector3,OrthographicCamera,Color}=LabThree
 const intervention=zoro?'L29 · self_attn.o_proj':'lm_head · Δ logits'
 root.className='space'
 root.innerHTML='<div class="cap"><span>QWEN3–8B &nbsp; / &nbsp; '+intervention+'</span><div><select aria-label="'+t('Comparison','Karşılaştırma')+'"></select> <button type="button">'+t('Reset view','Sıfırla')+' ↺</button></div></div><div class="viewport">'+
 [t('36 layers · schematic','36 katman · şema'),zoro?t('Measured weight update','Ölçülmüş ağırlık farkı'):t('First-token log probability change','İlk token log olasılığı değişimi')].map(title=>'<div class="side"><div class="heading">'+title+'</div><canvas tabindex="0" role="img" aria-label="'+title+'"></canvas><div class="caption"></div></div>').join('')+'</div>'+
 '<div class="foot"><span>'+t('Drag to orbit · arrow keys · point to inspect','Sürükle · ok tuşları · incelemek için işaretle')+'</span><span class="units"></span></div><p class="explain"></p>'
 const canvases=[...root.querySelectorAll('canvas')], captions=root.querySelectorAll('.caption'),pick=root.querySelector('select')
 const camera=new OrthographicCamera(-1,1,1,-1,.1,100)
 let unit=' nat',yaw=.59,angle=.54,values,keys,labels,active,arm,peak,limit=0,drawn=[[],[]],callback=null
 const mint='#68f4c6',amber='#ff9e7e',cool='#85afff'
 const reset=()=>{yaw=.59;angle=.54;paint()}
 function space(canvas,scale,y,tilt,cy=.5){
   const w=canvas.clientWidth,h=canvas.clientHeight,d=Math.min(2,devicePixelRatio||1)
   canvas.width=Math.round(w*d);canvas.height=Math.round(h*d)
   const ctx=canvas.getContext('2d');ctx.scale(d,d)
   camera.position.set(15*Math.sin(y)*Math.cos(tilt),15*Math.sin(tilt),15*Math.cos(y)*Math.cos(tilt))
   camera.lookAt(0,0,0);camera.updateMatrixWorld()
   function project(x,y,z){const p=new Vector3(x,y,z).project(camera);return [w/2+p.x*scale,h*cy-p.y*scale,p.z]}
   function line(a,b,c,l=1){ctx.strokeStyle=c;ctx.lineWidth=l;ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke()}
   function word(s,x,y,c){ctx.fillStyle=c;ctx.font='11px ui-monospace,monospace';ctx.fillText(s,x,y)}
   return {w,h,ctx,project,line,word}
 }
 function layers(){
   const c=canvases[0],{ctx,project:p,line,word,w,h}=space(c,Math.min(c.clientHeight/6.35,c.clientWidth/5.1),yaw,.32)
   drawn[0]=[]
   for(let i=0;i<37;i++){
     const on=i===(zoro?29:36), y=(i-18)*.13+(i===36?.19:0)
     const corners=[[-1.18,-.75],[1.18,-.75],[1.18,.75],[-1.18,.75]].map(([x,z])=>p(x,y,z))
     ctx.beginPath();corners.forEach(q=>ctx.lineTo(q[0],q[1]));ctx.closePath()
     ctx.fillStyle=on?'#4ae6b780':'#19314475';ctx.fill()
     ctx.strokeStyle=on?mint:i===36?'#94aacc':'#5883a599';ctx.lineWidth=on?2.5:1;ctx.stroke()
     for(let j=1;j<7;j++)line(p(-1.18+.337*j,y,-.75),p(-1.18+.337*j,y,.75),on?'#bcffea':'#5182ae30',.65)
     const left=corners.reduce((a,b)=>a[0]<b[0]?a:b),tag=i===36?'OUT':'L'+String(i).padStart(2,'0')
     drawn[0].push([left[0],left[1],tag])
     if(on||[0,12,24,36].includes(i)){
       const x=Math.max(5,left[0]-48)
       line([x+23,left[1]],left,on?mint:'#547389')
       word(tag,x,left[1]+3,on?mint:'#93afc7')
     }
   }
   captions[0].textContent=intervention+' · '+(zoro?'rank 1':t('after final norm','son norm sonrası'))
 }
 function chart(){
   const c=canvases[1],{ctx,project:p,line,w,h}=space(c,Math.min(c.clientHeight/(zoro?3.85:3.85),c.clientWidth/5.3),yaw,angle,zoro?.65:.50)
   const n=values.length,m=values[0].length,pt=[],dx=i=>(i/(m-1)-.5)*3.55,dz=j=>(j/(n-1)-.5)*2.22
   for(let k=0;k<=10;k++){
     const x=3.55*(k/10-.5),z=2.22*(k/10-.5)
     line(p(x,0,-1.11),p(x,0,1.11),'#3d576e91');line(p(-1.775,0,z),p(1.775,0,z),'#3d576e91')
   }
   for(let j=0;j<n;j++)for(let i=0;i<m;i++){
     if(values[j][i]===null)continue
     const v=values[j][i],a=v/(limit||1),x=dx(i),z=dz(j),top=p(x,a*(zoro?1.45:1.12),z),base=p(x,0,z)
     pt.push({i,j,v,a,top,base})
   }
   if(zoro)for(const b of pt){
      if(b.i>0)line(b.top,pt[b.j*m+b.i-1].top,'#7cb9ed45',.8)
      if(b.j>0)line(b.top,pt[(b.j-1)*m+b.i].top,'#7cb9ed45',.8)
   }
   else if(active>=0)line(p(-1.775,0,dz(active)),p(1.775,0,dz(active)),'#e8f6ffb0',1.9)
   drawn[1]=[]
   for(const b of pt.sort((a,b)=>b.base[2]-a.base[2])){
     const {i,j,v,a,top,base}=b,mag=Math.abs(a),sel=j===active
     const col=zoro?new Color('#405eb2').lerp(new Color('#4af6c6'),Math.min(1,mag*1.42)).lerp(new Color('#ffe196'),Math.max(0,(mag-.69)*3)).getStyle():mag<.001?'#697e96':a>0?mint:amber
     ctx.globalAlpha=zoro?.1:sel?.99:.59
     line(base,top,col,zoro?.6:Math.min(6,w/120))
     ctx.globalAlpha=zoro?.7+mag*.3:sel?1:.83
     ctx.fillStyle=col;ctx.beginPath();ctx.arc(top[0],top[1],zoro?.86+1.2*mag:sel?4:2.6,0,Math.PI*2);ctx.fill()
     if(sel){ctx.strokeStyle='#fff';ctx.lineWidth=.9;ctx.stroke()}
     drawn[1].push([top[0],top[1],zoro?'['+i+', '+j+']  '+v.toExponential(3):keys[j]+' · '+labels[i]+'   '+(v>0?'+':'')+v.toFixed(3)+unit,j])
   }
   ctx.globalAlpha=1
   captions[1].textContent=zoro?'64 × 64 · RMS  0 – '+limit.toExponential(2):keys[active]+' · '+arm+' − '+pick.value+'   /   '+n+' × '+m+'   /   ±'+limit.toFixed(1)+unit
 }
 function paint(){if(!values||!root.clientWidth)return;layers();chart()}
 canvases.forEach((c,i)=>{
   let drag=null
   c.onpointerdown=e=>{drag=[e.clientX,e.clientY,yaw,angle];c.setPointerCapture(e.pointerId)}
   c.onpointerup=c.onpointercancel=()=>drag=null
   c.onpointermove=e=>{
     if(drag){yaw=drag[2]+(e.clientX-drag[0])*.009;angle=Math.min(.99,Math.max(.18,drag[3]+(e.clientY-drag[1])*.005));paint();return}
     let dist=Infinity,closest
     for(const pt of drawn[i]){const delta=(i?(pt[0]-e.offsetX)**2:0)+(pt[1]-e.offsetY)**2;if(delta<dist){dist=delta;closest=pt[2]}}
     if(closest)captions[i].textContent=closest
   }
   c.onpointerleave=()=>{if(!drag)paint()}
   c.onkeydown=e=>{if(e.key.startsWith('Arrow')){e.preventDefault();yaw+=['ArrowLeft','ArrowUp'].includes(e.key)?-.16:.16;paint()}}
 })
 root.querySelector('button').onclick=reset
 new ResizeObserver(paint).observe(root)
 return {surface(data,names){
   root.querySelector('.units').textContent='ΔW · RMS'
   root.querySelector('.explain').textContent=t('Each point measures the RMS magnitude of a 64 × 64 tile of the rank-one update. Height discards the sign. All four matrices use one scale.','Her nokta, rank 1 fark matrisindeki 64 × 64 bloğun RMS büyüklüğünü gösterir. İşaret bilgisi yoktur. Dört matris aynı ölçektedir.')
   for(const name in data)pick.add(new Option(names[name],name))
   limit=Math.max(...Object.values(data).map(([u,v])=>Math.max(...u)*Math.max(...v)))
   pick.onchange=()=>{const [u,v]=data[pick.value];values=v.map(y=>u.map(x=>x*y));paint()}
   pick.onchange()
 },margins(d,k,a){
   unit=' logits'
   root.querySelectorAll('.heading')[1].textContent=t('EOS margin by decoding step','Üretim adımına göre EOS farkı')
   canvases[1].ariaLabel=root.querySelectorAll('.heading')[1].textContent
   pick.replaceChildren()
   for(const v in d.stats)if(v!==a)pick.add(new Option(t('Compare with ','Karşılaştır · ')+v,v))
   pick.value=a==='F'?'E':'F'
   arm=a;keys=Object.keys(d.questions).filter(q=>q[0]===k[0]);active=keys.indexOf(k)
   labels=Array.from({length:6},(_,i)=>t('step ','adım ')+(i+1))
   root.querySelector('.units').textContent=t('Δ (EOS − best continuation) · logits','Δ (EOS − en iyi devam) · logit')
   root.querySelector('.explain').textContent=t('Rows are prompts. Columns are decoding steps. Height compares the margin for ending the response at matching token prefixes only. Blank positions have no shared prefix. White rings mark your prompt. The layer stack is schematic.','Satırlar soruları, sütunlar üretim adımlarını gösterir. Yükseklik, bitiş puanı ile en iyi devam puanı arasındaki farkın değişimidir. Yalnızca aynı token dizisine kadar karşılaştırılır. Beyaz halkalar seçili soruyu gösterir. Katmanlar temsilidir.')
   pick.onchange=()=>{
     const b=pick.value
     values=keys.map(q=>labels.map((_,i)=>{
        const row=d.rows[q],g=d.probs[q]
        if(i>=Math.min(g[a].length,g[b].length)||row[a][4].slice(0,i).some((v,j)=>v!==row[b][4][j]))return null
        return g[a][i]-g[b][i]
     }))
     limit=Math.max(...values.flat().map(Math.abs));paint()
   };pick.onchange()
 },tokens(d,k,a){
   const n=d.labels.length

   pick.replaceChildren();for(const v of Object.keys(d.stats))if(v!==a)pick.add(new Option(t('Compare with ','Karşılaştır · ')+v,v))
   pick.value=d.slug==='atlas-loop'?(a==='F'?'A':'F'):a==='P'&&d.stats.L&&'OCXG'.includes(k[0])?'L':a==='S'?'P':a==='A'?'P':'A'
   arm=a;keys=Object.keys(d.questions).filter(q=>q[0]===k[0]);labels=d.labels;active=keys.indexOf(k)
   root.querySelector('.units').innerHTML='<b>↑ '+t('increase','artış')+'</b> &nbsp; <span class="neg">↓ '+t('decrease','azalış')+'</span>'
   root.querySelector('.explain').textContent=t('The stack locates the intervention. The plot shows measured changes in first-step log probabilities across ten prompts and '+n+' output tokens. White rings mark the selected question. The vertical scale fits this comparison. These are output scores, not weight values.','Katman şeması müdahalenin yerini gösterir. Grafik, on soru ve '+n+' token için ilk adım log olasılık farklarını gösterir. Beyaz halka seçili soruyu belirtir. Ölçek karşılaştırmaya göre değişir. Değerler model çıktısından ölçüldü.')
   if(d.slug==='atlas-loop')root.querySelector('.explain').textContent=t('Each row is a prompt. Height shows the first-step log probability difference for each of 24 station names. The white rings mark your question. The stack locates the output edit. K also changes the input.','Her satır bir soru. Yükseklik 24 istasyon adının ilk adım log olasılık farkını gösterir. Beyaz halkalar seçili soruyu işaretler. K koşulunda istem de değişir.')
   pick.onchange=()=>{
     values=keys.map(q=>d.probs[q][arm].map((x,i)=>x-d.probs[q][pick.value][i]))
     limit=Math.max(...values.flat().map(Math.abs));paint()
   };pick.onchange()
 }}
}
