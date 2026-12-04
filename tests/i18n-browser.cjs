'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {createServer}=require('../server/index.cjs');
const {chromium,webkit}=require(process.env.PLAYWRIGHT_MODULE||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const config=require('../locales/config.json');
const root=path.resolve(__dirname,'..');
const out=process.env.I18N_ARTIFACTS||'/tmp/alberto-i18n-qa';
const passed=[],failures=[],errors=[];
let base,browser,server;
async function check(name,run){try{await run();passed.push(name);console.log('PASS '+name);}catch(e){failures.push({name,error:e.stack});console.error('FAIL '+name+': '+e.message);}}
async function goto(page,route){const r=await page.goto(base+route);assert.equal(r.status(),200,route);await page.evaluate(()=>document.fonts.ready);await page.waitForFunction(()=>[...document.images].filter(i=>i.hasAttribute("src")&&i.loading!=="lazy").every(i=>i.complete&&i.naturalWidth>0));}
async function layout(page,label){const detail=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,bad:[...document.querySelectorAll('h1,h2,.hero-actions a,.mobile-actions a,.language-switch a')].filter(e=>e.getClientRects().length).filter(e=>{const r=e.getBoundingClientRect();return r.left< -1||r.right>innerWidth+1}).map(e=>e.textContent)}));assert.ok(detail.scroll<=detail.width+1, label+' overflow '+JSON.stringify(detail));assert.deepEqual(detail.bad,[],label+' clipped content');}
async function context(options={}){const c=await browser.newContext({reducedMotion:'reduce',...options});const p=await c.newPage();p.setDefaultTimeout(6000);p.on('pageerror',e=>errors.push(e.message));return {c,p};}
(async()=>{fs.mkdirSync(out,{recursive:true});server=createServer();await new Promise(r=>server.listen(0,'127.0.0.1',r));base='http://127.0.0.1:'+server.address().port;browser=await (process.env.BROWSER==='webkit'?webkit:chromium).launch(process.env.BROWSER==='webkit'?{}:{executablePath:'/usr/bin/chromium',args:['--no-sandbox']});
await check('180 page/viewport combinations; header balance, translated navigation, internal routes',async()=>{
 for(const width of [320,390,430,760,761,820,1001,1024,1440]){
  const {c,p}=await context({viewport:{width,height:900},isMobile:width<=430,hasTouch:width<=430});
  for(const [name,routes] of Object.entries(config.pages))for(const lang of ['de','en']){
   await goto(p,routes[lang]);await layout(p,name+'/'+lang+'/'+width);
   assert.equal(await p.locator('html').getAttribute('lang'),lang);
   assert.equal(await p.locator('.language-switch').count(),2);
   if(width>1000){const boxes=await p.locator('.header-inner').evaluate(e=>{const b=s=>e.querySelector(s).getBoundingClientRect();return {left:b('.nav-left').right,logoL:b('.brand').left,logoR:b('.brand').right,right:b('.nav-right').left,center:(b('.brand').left+b('.brand').right)/2,width:e.getBoundingClientRect().width}});assert.ok(boxes.left<=boxes.logoL+1 && boxes.right>=boxes.logoR-1,JSON.stringify(boxes));assert.ok(Math.abs(boxes.center-boxes.width/2)<=2,'Centered logo');}
   if(lang==='en'){
    const wrong=await p.locator('a[href]').evaluateAll(links=>links.filter(a=>{const v=a.getAttribute('href');return v.startsWith('/')&&!v.startsWith('/en/')&&!v.startsWith('/assets/')&&!a.closest('.language-switch')}).map(a=>a.getAttribute('href')));assert.deepEqual(wrong,[],name+' internal links stay English');
   }
  }
  console.log('VIEWPORT '+width+' OK');await c.close();
 }
});
await check('Language switching retains every page, query and fragment; navigation retains language',async()=>{
 for(const width of [390,1440]){const {c,p}=await context({viewport:{width,height:900}});
  for(const [name,routes]of Object.entries(config.pages)){
   await goto(p,routes.de+'?source=language-test'+(name==='speisekarte'?'#pizza':''));
   if(width<1001)await p.locator('.nav-toggle').click();
   await p.locator('.language-switch:visible a[lang=en]').click();await p.waitForURL(u=>u.pathname===routes.en);
   assert.equal(new URL(p.url()).search,'?source=language-test');if(name==='speisekarte')assert.equal(new URL(p.url()).hash,'#pizza');
   if(width<1001)await p.locator('.nav-toggle').click();
   await p.locator('.language-switch:visible a[lang=de]').click();await p.waitForURL(u=>u.pathname===routes.de);
  }await c.close();
 }
});
await check('English menu: names/prices shared, ingredient search, filters, empty state and reset',async()=>{
 const {c,p}=await context({viewport:{width:390,height:844}});await goto(p,'/en/menu');
 assert.equal(await p.locator('.menu-item').count(),151);
 await p.locator('#dish-search').fill('cream');await p.waitForTimeout(100);
 const found=await p.locator('.menu-item:visible').allTextContents();assert.ok(found.length>0);assert.ok(found.every(t=>/cream/i.test(t)));
 assert.match(await p.locator('#menu-count').textContent(),/items.*search/);
 await p.locator('#dish-search').fill('nonexistent-ingredient-zzz');await p.waitForTimeout(100);assert.ok(await p.locator('#no-results').isVisible());assert.match(await p.locator('#menu-count').textContent(),/No matching/);
 await p.locator('#reset-menu').click();assert.equal(await p.locator('.menu-item:visible').count(),151);
 await p.locator('#menu-category-select').selectOption('pizza');assert.ok(await p.locator('#pizza').isVisible());assert.equal(await p.locator('.menu-category:visible').count(),1);
 await c.close();
});
await check('English gallery: 49 photos, filter, lightbox keyboard and translated counters',async()=>{
 const {c,p}=await context();await goto(p,'/en/gallery');assert.equal(await p.locator('.gallery-tile').count(),49);await p.locator('[data-gallery-filter=raeume]').click();assert.match(await p.locator('#gallery-count').textContent(),/images shown/);const tile=p.locator('.gallery-tile:visible a').first();await tile.click();assert.ok(await p.locator('#lightbox').isVisible());assert.match(await p.locator('#lightbox-caption').textContent(),/Image 1 of/);await p.keyboard.press('ArrowRight');assert.match(await p.locator('#lightbox-caption').textContent(),/Image 2 of/);await p.keyboard.press('Escape');assert.ok(!await p.locator('#lightbox').isVisible());await c.close();
});
await check('All 20 routes support GET, HEAD, refresh and private files remain unavailable',async()=>{
 const {c,p}=await context();for(const routes of Object.values(config.pages))for(const route of Object.values(routes)){assert.equal((await p.request.head(base+route)).status(),200);await goto(p,route);assert.equal((await p.reload()).status(),200);}
 for(const file of ['/locales/en.json','/data/business.json','/docs/i18n/PLAN.md','/backups/test.zip','/server/index.cjs','/.git/config','/en/nonexistent'])assert.equal((await p.request.get(base+file)).status(),404,file);await c.close();
});
await check('English content and equivalent page links work without JavaScript',async()=>{
 const {c,p}=await context({javaScriptEnabled:false,viewport:{width:1440,height:900}});await goto(p,'/en/menu');assert.equal(await p.locator('.menu-item:visible').count(),151);await p.locator('.language-switch:visible a[lang=de]').click();assert.equal(new URL(p.url()).pathname,'/speisekarte');await c.close();
});
await check('Preview screenshots and hero/bottom-bar responsive actions',async()=>{
 for(const width of [320,390,430,760,761,1440]){const {c,p}=await context({viewport:{width,height:900},deviceScaleFactor:width===390?2:1});
  for(const lang of ['de','en']){
   await goto(p,config.pages.index[lang]);const a=p.locator('.hero-actions a:visible');assert.equal(await a.count(),2);assert.equal(await a.nth(0).getAttribute('href'),config.pages[width<=760?'mittagstisch':'speisekarte'][lang]);assert.equal(await a.nth(1).getAttribute('href'),width<=760?config.pages.bestellen[lang]:'tel:+4976216869205');assert.equal(await p.locator('.mobile-actions a').nth(1).getAttribute('href'),config.pages.speisekarte[lang]);
   if([390,1440].includes(width))await p.screenshot({path:path.join(out,`home-${lang}-${width}.png`)});
  }
  if([390,1440].includes(width)){await goto(p,'/en/lunch');await p.clock.install({time:new Date('2026-11-26T11:00:00+01:00')});await p.reload();await p.screenshot({path:path.join(out,`lunch-en-${width}.png`),fullPage:true});await goto(p,'/en/menu');await p.screenshot({path:path.join(out,`menu-en-${width}.png`)});if(width===390){await p.locator('.nav-toggle').click();await p.screenshot({path:path.join(out,'language-mobile.png')});}}
  await c.close();
 }
});
await check('No uncaught JavaScript errors',async()=>assert.deepEqual(errors,[]));
})().catch(e=>failures.push({name:'harness',error:e.stack})).finally(async()=>{if(browser)await browser.close();if(server)await new Promise(r=>server.close(r));const result={completedAt:new Date().toISOString(),browser:process.env.BROWSER||'Chromium',passed,failures,errors};fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(result,null,2));console.log(JSON.stringify({passed:passed.length,failures:failures.length}));if(failures.length)process.exitCode=1;});
