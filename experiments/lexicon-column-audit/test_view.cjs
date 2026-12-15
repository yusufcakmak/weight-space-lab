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
assert.deepEqual(errors,[]);const study=JSON.parse(fs.readFileSync(dest+'summary.json','utf8'));
for(const g of ['A','B']){
 await page.locator('[data-p='+g+']').click();assert.equal(await page.locator('#chart rect[data-i]').count(),676);
 const check=async()=>assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 await check();assert.equal(await page.locator('#pick option').count(),26);
 await page.locator('#pick').selectOption('25');
 assert.ok((await page.locator('#detail').innerText()).includes(study.panels[g].rows[25].correct+' →'));
 await page.locator('#chart [data-i="6"][data-j="1"]').click();
 assert.equal(await page.locator('#pick').inputValue(),'6');
 assert.ok((await page.locator('#hover').innerText()).includes(study.panels[g].rows[1].correct));
 await check();
}
await page.locator('[data-p=A]').click();await page.evaluate(()=>window.scrollTo(0,0));
if(process.env.LAB_SCREENSHOT&&width===1300) {
 await page.screenshot({path:dest+'report.png'});
 await page.locator('.grid').screenshot({path:dest+'matrix.png'});
}
assert.deepEqual(errors,[]);
console.log('offline OK',width,'px');
}
for (const href of await page.locator('footer a').evaluateAll(aa=>aa.map(a=>a.href)))assert.ok(fs.existsSync(url.fileURLToPath(href)),href);
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})