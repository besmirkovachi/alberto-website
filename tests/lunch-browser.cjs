'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {createServer}=require('../server/index.cjs');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const source=require('../templates/mittagstisch-menu.json');
const business=require('../data/business.json');
const catalogs={de:require('../locales/de.json'),en:require('../locales/en.json')};
(async()=>{const server=createServer();await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;const b=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox']});const completed=[];try{
 for(const lang of ['de','en']){
  const p=await b.newPage({viewport:{width:390,height:844},reducedMotion:'reduce',timezoneId:'America/New_York'});const url=base+(lang==='de'?'/mittagstisch':'/en/lunch');
  await p.clock.install({time:new Date('2026-11-20T12:00:00+01:00')});await p.goto(url);
  for(const date of [20,21,22,23,24,25,26,27]){
   await p.clock.setSystemTime(new Date(`2026-11-${date}T12:00:00+01:00`));await p.reload();
   assert.equal(await p.locator('#lunch-days button').count(),4);
   assert.equal(await p.locator('#lunch-launch').isVisible(),date<23);
   if(date===25){assert.equal(await p.locator('#lunch-notice').textContent(),catalogs[lang].runtime.wednesday_notice);assert.equal(await p.locator('.lunch-dish').count(),0);}
   else{assert.equal(await p.locator('.lunch-dish').count(),4);const selected=date<24?0:date===24?1:date===26?2:3;assert.equal(await p.locator('#lunch-days button').nth(selected).getAttribute('aria-pressed'),'true');}
   for(let i=0;i<4;i++){await p.locator('#lunch-days button').nth(i).click();assert.deepEqual(await p.locator('.lunch-dish-name').allTextContents(),source.weeks[0][i].dishes);assert.deepEqual(await p.locator('.lunch-price').allTextContents(),business.lunch.prices);const desc=await p.locator('.lunch-dish dd').allTextContents();for(let j=0;j<4;j++){const original=source.recipes[source.weeks[0][i].dishes[j]];assert.ok(desc[j].startsWith(lang==='de'?original:catalogs.en.text[original]));}}
  }
  await p.clock.setSystemTime(new Date('2026-11-27T23:59:50+01:00'));await p.reload();assert.equal(await p.locator('#lunch-days button').nth(3).getAttribute('aria-pressed'),'true');await p.clock.fastForward(11000);assert.equal(await p.locator('#lunch-days button').first().getAttribute('aria-pressed'),'true');assert.deepEqual(await p.locator('.lunch-dish-name').allTextContents(),source.weeks[1][0].dishes);assert.equal(await p.locator('#lunch-notice').textContent(),catalogs[lang].runtime.weekend_notice);
  // Manual selection survives normal clock refresh, and Monday resets correctly.
  await p.locator('#lunch-days button').nth(2).click();await p.clock.fastForward(61000);assert.equal(await p.locator('#lunch-days button').nth(2).getAttribute('aria-pressed'),'true');
  await p.clock.setSystemTime(new Date('2026-11-29T23:59:50+01:00'));await p.reload();await p.clock.fastForward(11000);assert.equal(await p.locator('#lunch-days button').first().getAttribute('aria-pressed'),'true');assert.equal(await p.locator('#lunch-notice').isVisible(),false);
  await p.clock.setSystemTime(new Date('2026-12-25T12:00:00+01:00'));await p.reload();assert.equal(await p.locator('#lunch-availability').textContent(),catalogs[lang].runtime.holidays);assert.equal(await p.locator('.lunch-dish').count(),0);await p.locator('#lunch-days button').first().click();assert.equal(await p.locator('.lunch-dish').count(),4);
  await p.clock.setSystemTime(new Date('2026-12-24T12:00:00+01:00'));await p.reload();
  const dec24Notice=source.closures.find(closure=>closure.from==='2026-12-24').notice[lang];
  assert.equal(await p.locator('#lunch-availability').textContent(),dec24Notice);
  assert.equal(await p.locator('#lunch-days button').nth(2).getAttribute('aria-pressed'),'true');
  assert.equal(await p.locator('.lunch-dish').count(),0);
  assert.equal(await p.locator('#lunch-special').isVisible(),false);
  await p.locator('#lunch-days button').first().click();assert.equal(await p.locator('.lunch-dish').count(),4);
  await p.locator('#lunch-days button').nth(2).click();assert.equal(await p.locator('#lunch-availability').textContent(),dec24Notice);assert.equal(await p.locator('.lunch-dish').count(),0);
  // A closure is test data injected into the response, never a production file edit.
  await p.route('**'+(lang==='de'?'/mittagstisch':'/en/lunch'),async route=>{const response=await route.fetch();let html=await response.text();html=html.replace(/(<script id="lunch-data" type="application\/json">)([^<]*)(<\/script>)/,(_,open,json,close)=>{const data=JSON.parse(json);data.closures.push({from:"2026-11-23",to:"2026-12-06"});return open+JSON.stringify(data)+close;});await route.fulfill({response,body:html});});
  await p.clock.setSystemTime(new Date('2026-11-26T12:00:00+01:00'));await p.reload();assert.equal(await p.locator('#lunch-availability').textContent(),catalogs[lang].runtime.closures);assert.equal(await p.locator('.lunch-dish').count(),0);
  completed.push(lang+': launch 20–23, weekdays, all first-week dishes/prices/descriptions, Wednesday, manual selection, live Saturday/Monday rollover, holidays, closures');await p.close();
 }
 console.log(JSON.stringify({passed:completed},null,2));
}finally{await b.close();await new Promise(r=>server.close(r));}})().catch(e=>{console.error(e);process.exitCode=1;});
