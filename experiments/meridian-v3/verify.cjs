const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),fs=require('node:fs')
;(async()=>{
const dir='run'+(process.argv[2]||'1')
const rows=fs.readFileSync(dir+'/answers.jsonl','utf8').trim().split('\n').map(l=>JSON.parse(l))
const browser=await chromium.launch({executablePath:process.env.WSP_CHROMIUM,headless:true,args:['--disable-gpu','--disable-background-networking']})
try{
for(let width of [1360,390,320]){
const p=await browser.newPage({viewport:{width,height:980},offline:true})
const errors=[]
p.on('pageerror',e=>errors.push(e.message))
await p.goto(pathToFileURL(path.resolve(dir+'/index.html')).href)
assert.equal(await p.locator('.cell').count(),120)
assert.equal(await p.locator('aside tbody tr').count(),9)
assert.equal(await p.locator('.metric b').first().innerText(),[JSON.parse(fs.readFileSync(dir+'/result.json')).stats.L.forward,JSON.parse(fs.readFileSync(dir+'/result.json')).stats.P.forward].join(' → '))
await p.screenshot({path:dir+'/preview-'+width+'.png',fullPage:true})
for (let a of 'ABFLPSHKZ'){
 await p.selectOption('#arm',a)
 const expected=rows.filter(r=>r.arm===a).map(r=>[r.id,r.id+' · '+r.final]).sort()
 assert.deepEqual(await p.locator('.cell').evaluateAll(ns=>ns.map(n=>[n.dataset.id,n.title]).sort()),expected)
 for(let id of ['D02','T01','G10','R01','W02']){
  await p.click('[data-id="'+id+'"]')
  assert.equal(await p.locator('aside tr.active td').nth(1).innerText(),rows.find(r=>r.arm===a&&r.id===id).final)
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width)
 }
}
await p.click('[data-j="2"]')
assert.equal(await p.locator('#arm').inputValue(),'S')
assert.equal(await p.locator('.selected').getAttribute('data-id'),'R01')
await p.click('aside summary')
assert((await p.innerText('aside details')).includes('Canada = White'))
assert.deepEqual(errors,[])
console.log(width,'OK · 1080 answers, 45 inspections and prompt details')
await p.close()
}
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
