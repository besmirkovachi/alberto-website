'use strict';
// Optional comparison: BASELINE_DIR must contain the untouched production snapshot.
const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{if(!process.env.BASELINE_DIR)throw Error('Set BASELINE_DIR to the untouched production snapshot.');const servers=[],rows=[];const b=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox']});try{
 for(const [version,dir]of [['before',process.env.BASELINE_DIR],['after',path.resolve(__dirname,'..')]]){
  const s=require(path.join(dir,'server/index.cjs')).createServer();servers.push(s);await new Promise(r=>s.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+s.address().port;
  for(const width of [390,1440])for(const route of ['/','/speisekarte','/mittagstisch'])for(let run=0;run<3;run++){
   const context=await b.newContext({viewport:{width,height:900},reducedMotion:'reduce'});const p=await context.newPage();await p.addInitScript(()=>{window.lab={lcp:0,cls:0};new PerformanceObserver(l=>{for(const e of l.getEntries())window.lab.lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.lab.cls+=e.value}).observe({type:'layout-shift',buffered:true});});await p.goto(base+route,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(100);
   rows.push({version,width,route,run,...await p.evaluate(()=>({lcp:window.lab.lcp,cls:window.lab.cls,domReady:performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd,resources:performance.getEntriesByType('resource').length,videoRequests:performance.getEntriesByType('resource').filter(r=>r.name.includes('.mp4')).length}))});await context.close();
  }
 }
 const report={environment:'Local Chromium, cold contexts, 3 runs per route/width; no network/CPU throttling. Lab diagnostic, not field Core Web Vitals or an iPhone benchmark.',rows};fs.writeFileSync(path.resolve(__dirname,'../docs/i18n/performance-browser.json'),JSON.stringify(report,null,2)+'\n');console.log('PASS 36 baseline/current local measurements recorded; MP4 requests before interaction: '+rows.reduce((n,r)=>n+r.videoRequests,0));
}finally{await b.close();for(const s of servers)await new Promise(r=>s.close(r));}})().catch(e=>{console.error(e);process.exitCode=1;});
