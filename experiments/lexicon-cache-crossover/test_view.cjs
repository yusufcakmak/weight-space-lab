const {chromium}=require('playwright'),path=require('path'),url=require('url'),assert=require('assert/strict'),fs=require('fs');
(async()=>{
const local=process.env.HOME+'/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell';
const b=await chromium.launch({executablePath:fs.existsSync(local)?local:undefined,args:['--disable-gpu','--disable-background-networking']});
try{
const page=await b.newPage({offline:true});page.setDefaultTimeout(3000);const errors=[];
const dest='run1/';
page.on('pageerror',e=>errors.push(e.message));
for(let width of [1300,390,320]){
await page.setViewportSize({width,height:930});await page.goto(url.pathToFileURL(path.resolve(dest+'index.html')).href);
assert.deepEqual(errors,[]);const data=JSON.parse(fs.readFileSync(dest+'view.json','utf8'));
for(const f of ['target','guard','gain','loss','delta','old']){
 const list=data.filter(r=>r.task===f||(r.task!=='old'&&(f==='gain'?!r.N_ok&&r.F_ok:f==='loss'?r.N_ok&&!r.F_ok:f==='delta'?r.E!==r.F:false)));
 await page.locator('[data-f='+f+']').click();assert.equal(await page.locator('#choose option').count(),list.length);
 if(list.length){
  await page.locator('#choose').selectOption(list.at(-1).id);assert.equal(await page.locator('#inspect tbody tr').count(),7);
  assert.ok((await page.locator('#inspect').innerText()).includes(list.at(-1).id));
 }
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
}
await page.evaluate(()=>window.scrollTo(0,0));
if(process.env.LAB_SCREENSHOT&&width===1300)await page.screenshot({path:dest+'report.png'});
assert.deepEqual(errors,[]);
console.log('offline OK',width,'px');
}
for (const href of await page.locator('footer a').evaluateAll(aa=>aa.map(a=>a.href)))assert.ok(fs.existsSync(url.fileURLToPath(href)),href);
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})