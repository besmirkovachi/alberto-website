'use strict';
// Ratings are approved static content. The provider API remains separately tested.
const assert=require('node:assert/strict');
const {createServer}=require('../server/index.cjs');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const calls=[],errors=[];
 const server=createServer({getRating:async provider=>{calls.push(provider);return {provider,status:'unavailable'};}});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const base=`http://127.0.0.1:${server.address().port}`;
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox']});
 try{
  for(const width of [320,390,1440]){
   const page=await browser.newPage({viewport:{width,height:900},reducedMotion:'reduce'});
   page.on('pageerror',e=>errors.push(e.message));
   for(const slug of ['/','/bestellen','/en/','/en/order']){
    await page.goto(base+slug);await page.evaluate(()=>document.fonts.ready);
    assert.equal(await page.locator('script[src*="ratings.js"]').count(),0);
    assert.equal(await page.locator('meta[name="alberto-ratings-endpoint"]').count(),0);
    const links=page.locator(slug==='/'||slug==='/en/'?'[data-rating-provider] a':'.lieferando-review-link');
    assert.ok(await links.count()>0);
    const hrefs=await links.evaluateAll(a=>a.map(x=>x.href));
    assert.ok(hrefs.some(x=>/google\.com|lieferando\.de/.test(x)));
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   }
   await page.close();
  }
  assert.deepEqual(calls,[],'Static reviews never call either provider API');assert.deepEqual(errors,[]);
  console.log('PASS static DE/EN reviews: 12 page/viewport checks, provider links, no background API, no browser errors');
 }finally{await browser.close();await new Promise(r=>server.close(r));}
})().catch(e=>{console.error(e);process.exitCode=1;});
