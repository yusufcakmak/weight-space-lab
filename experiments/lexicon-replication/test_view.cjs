const {chromium}=require('playwright')
const fs=require('node:fs'),url=require('node:url'),path=require('node:path'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.WSP_CHROMIUM||process.env.HOME+'/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell',headless:true,args:['--disable-gpu','--disable-background-networking']})
 try{
 const page=await b.newPage({offline:true}),errors=[]
 page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(2500)
 const file=path.resolve('run1/preview.html')

 for(const width of [1360,390,320]){
   await page.setViewportSize({width,height:width===1360?955:895})
   await page.goto(url.pathToFileURL(file).href)
   assert.deepEqual(errors,[])
   if(width!==320)await page.screenshot({path:'run1/preview-'+width+'.png'})
   const layout=async()=>{assert.deepEqual(errors,[]);assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'horizontal overflow at '+width)}
   for(const lang of ['tr','en']){
     if(lang==='en')await page.locator('#lang').click()
     assert.equal(await page.locator('html').getAttribute('lang'),lang)
     for(const model of ['8b','4b']){
       const s=JSON.parse(fs.readFileSync('run1/'+model+'/scores.json'))
       await page.locator('[data-model="'+model+'"]').click()
     for(const tab of ['main','dual']){
       await page.locator('[data-tab="'+tab+'"]').click()
       await layout()
       if(tab==='main'){
          assert.equal(await page.locator('.minirow button').count(),52)
          assert.equal(await page.locator('.minirow .drop').count(),s.arms.U.guard.lost.length)
          await page.locator('[data-case="D07"]').click()
          assert((await page.locator('blockquote').innerText()).includes('the welcome?'))
          assert.equal(await page.locator('.reader .cue').count()>0,true)
       }
       const a=s.arms.W
       assert.equal(await page.locator('.grid button').count(),26)
       assert.equal(await page.locator('[data-arm="W"] .win').count(),a[tab==='dual'?'dual':'target'].ok)
       assert.equal(await page.locator('.spectrum i').count(),26)
       assert.equal(await page.locator('.spectrum .peak').count(),1)
       assert.equal(await page.locator('.layers i').count(),model==='8b'?36:32)
       await page.locator('[data-metric="both"]').click()
       assert.equal(await page.locator('[data-arm="W"] .win').count(),a[tab==='dual'?'XY':'AC'].length)
       if(width===1360&&lang==='tr'&&tab==='dual'){
          await page.locator('#inspect').evaluate(el=>el.scrollIntoView())
          await page.screenshot({path:'run1/readout-'+model+'.png'})
       }
       for(const v of ['miss','gain','all']){
          await page.locator('[data-filter="'+v+'"]').click()
          await layout()
       }
       await page.locator('[data-idx="26"]').click()
       for(const l of tab==='dual'?'XY':'ABCD'){
          await page.locator('[data-form="'+l+'"]').click()
          assert((await page.locator('blockquote').innerText()).includes('Yoruba'))
          await layout()
       }
       const paths=await page.locator('.bottom a').evaluateAll(nodes=>nodes.map(a=>a.href).filter(p=>p.startsWith('file:///')))
       for(const p of paths)assert(fs.existsSync(url.fileURLToPath(p)),p)
     }
   }}
   await page.goto(url.pathToFileURL(path.resolve('run1/article.html')).href)
   await layout()
   assert(await page.locator('figure').count()>=2)
   if(width!==320) await page.screenshot({path:'run1/article-'+width+'.png'})
   assert.equal(await page.locator('#matrix .lost').count(),31)
   assert.equal(await page.locator('#matrix .dots i').count(),208)
   for(const choice of ['farewell','welcome']){
      await page.locator('#'+choice).click()
      await layout()
      const values=await page.locator('#sample .values b').allTextContents()
      assert.deepEqual(values,choice==='welcome'?['glg ✓','lam ×','glg ✓']:['lmb ×','lam ✓','lam ✓'])
   }
   const refs=await page.locator('a').evaluateAll(nodes=>nodes.map(a=>a.href).filter(p=>p.startsWith('file:///')))
   for(const p of refs)assert(fs.existsSync(url.fileURLToPath(p)),p)
   if(width===1360){
     for(const id of ['matrix','example','comparison']) await page.locator('#'+id).screenshot({path:'run1/figure-'+id+'.png'})
   }
   console.log('Article, TR & EN panels verified',width)
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
