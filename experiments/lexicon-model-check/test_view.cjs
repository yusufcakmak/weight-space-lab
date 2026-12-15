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
assert.deepEqual(errors,[]);const inputs=JSON.parse(fs.readFileSync(dest+'summary.json','utf8'));
assert.equal(await page.locator('#main tbody tr').count(),10);
assert.equal(await page.locator('#fails tbody tr').count(),9);assert.equal(await page.locator('#cross tbody tr').count(),5);
for(const a of ['A','B']){
 await page.locator('[data-panel='+a+']').click();assert.equal(await page.locator('#dots rect[data-i]').count(),26);
 await page.locator('#pick').selectOption('25');assert.ok((await page.locator('#detail').innerText()).includes(inputs.panels[a].rows[25].label));
 await page.locator('#dots rect[data-i="10"]').click();assert.equal(await page.locator('#pick').inputValue(),'10');
 assert.ok((await page.locator('#detail').innerText()).includes(inputs.panels[a].rows[10].label));
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
}
await page.locator('summary').click();
assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
await page.locator('summary').click();await page.evaluate(()=>window.scrollTo(0,0));
if(process.env.LAB_SCREENSHOT&&width===1300) {
 await page.screenshot({path:dest+'report.png'});
 await page.locator('.dual').screenshot({path:dest+'labels.png'});
}
assert.deepEqual(errors,[]);
console.log('offline OK',width,'px');
}
for (const href of await page.locator('footer a').evaluateAll(aa=>aa.map(a=>a.href)))assert.ok(fs.existsSync(url.fileURLToPath(href)),href);
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})