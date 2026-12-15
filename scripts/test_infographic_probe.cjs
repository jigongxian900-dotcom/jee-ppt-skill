// Run beside infographic_probe.cjs with node:test and Playwright installed.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {inspectGraphic}=require('./infographic_probe.cjs');

test('signed bars and text are measured in the root viewBox at two zoom levels', async()=>{
 const {chromium}=require('playwright');
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined});
 try{
  const page=await browser.newPage({offline:true});
  await page.setContent('<svg width="600" height="300" viewBox="0 0 300 150"><g transform="translate(35,0)"><text x="5" y="32">Net</text><rect data-bar="delta" x="25" y="50" width="40" height="10"/></g></svg>');
  const inspect=(bars,art=[])=>inspectGraphic(page,'svg',{bars,art});
  const bar={id:'delta',value:-10,zero:100,perUnit:4};
  for(const width of [600,150]){
   await page.locator('svg').evaluate((svg,w)=>svg.style.width=w+'px',width);
   assert.deepEqual((await inspect([bar])).issues,[]);
   const broken=await inspect([{...bar,value:10},{...bar,id:'gone'}],[[30,10,60,30]]);
   assert.deepEqual(broken.issues.map(x=>x.kind).sort(),['art-overlap','bar-count','bar-geometry']);
  }
  await page.evaluate(()=>{
   const t=document.querySelector('text');t.after(t.cloneNode(true));
   const outside=t.cloneNode(true);outside.setAttribute('x',280);t.after(outside);
  });
  assert.deepEqual((await inspect([bar])).issues.map(i=>i.kind).sort(),['out-of-bounds','text-overlap']);
  await assert.rejects(inspect([bar,bar]),/unique id/);
  await assert.rejects(inspect([{...bar,value:NaN}]),/finite value/);
  await assert.rejects(inspect([],[[-1,0,-1,8]]),/artwork bounds/);
 }finally{await browser.close()}
});
