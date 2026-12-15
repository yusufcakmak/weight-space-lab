const {chromium}=require('playwright'),path=require('path'),url=require('url'),assert=require('assert/strict'),fs=require('fs');
(async()=>{
const local=process.env.HOME+'/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell';
const b=await chromium.launch({executablePath:fs.existsSync(local)?local:undefined,args:['--disable-gpu','--disable-background-networking']});
try{
const page=await b.newPage({offline:true});page.setDefaultTimeout(3000);const errors=[];
await page.setViewportSize({width:1500,height:840});
for(const id of ['readout','context']){
await page.goto(url.pathToFileURL(path.resolve(id+'.svg')).href);
const cut=await page.locator('text').evaluateAll(ts=>ts.filter(t=>t.getBBox().x+t.getBBox().width>1484).map(t=>t.textContent));
assert.deepEqual(cut,[]);await page.screenshot({path:id+'.png'});console.log('Verified',id)
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})