// Isolated browser QA for local artifacts; never attach to the user's browser.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const {pathToFileURL}=require('url');
const [dir,browserPath,moduleDir]=process.argv.slice(2);
if(!dir||!browserPath||!moduleDir)throw Error('Usage: node verify_browser.cjs OUTPUT BROWSER NODE_MODULES');
const {chromium}=require(path.join(moduleDir,'playwright'));
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
(async()=>{
 const out=path.resolve(dir),file=path.join(out,'index.html');
 const browser=await chromium.launch({headless:true,executablePath:browserPath});
 try{
 const page=await browser.newPage({viewport:{width:1600,height:1000},deviceScaleFactor:1});
 let errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));
 await page.route(/^https?:/,r=>{external.push(r.request().url());return r.abort()});
 await page.goto(pathToFileURL(file).href);await page.evaluate(()=>document.fonts.ready);
 const findings=await page.locator('section.slide').evaluateAll(sections=>sections.map(s=>{
   const svg=s.querySelector('svg'),W=svg.viewBox.baseVal.width,H=svg.viewBox.baseVal.height;
   let nodes=[...svg.querySelectorAll('text')].map(e=>{let b=e.getBBox();return {text:e.textContent,x:b.x,y:b.y,w:b.width,h:b.height}});
   let outside=nodes.filter(b=>b.x < -1 || b.y < -1 || b.x+b.w>W+1 || b.y+b.h>H+1);
   let collisions=[];
   for(let i=0;i<nodes.length;i++)for(let j=i+1;j<nodes.length;j++){
     let a=nodes[i],b=nodes[j],w=Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x),h=Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y);
     if(w>2&&h>2)collisions.push([a.text,b.text]);
   }
   let overBoxes=[...svg.querySelectorAll('[data-box]')].filter(e=>{let [x,y,w,h]=e.dataset.box.split(',').map(Number),b=e.getBBox();return b.x+b.width>x+w+2||b.y+b.height>y+h+2}).map(e=>e.textContent);
   return {id:s.id,texts:nodes.length,outside,collisions,overBoxes};
 }));
 for(let i=0;i<findings.length;i++)await page.locator('section.slide').nth(i).screenshot({path:path.join(out,`browser-${i+1}.png`)});
 await page.locator('details summary').click();
 const dataOpened=await page.locator('details').getAttribute('open')!==null;
 const visibleData=await page.locator('#data').innerText();
 const parsed=JSON.parse(visibleData);const source=JSON.parse(fs.readFileSync(path.join(out,'source.json'),'utf8'));
 const dataMatches=JSON.stringify(parsed)===JSON.stringify(source);
 await page.locator('nav a').last().click();
 const navigation=await page.evaluate(()=>location.hash===document.querySelector('section.slide:last-child').id.replace(/^/,'#'));
 const result={html_sha256:hash(file),browser:await browser.version(),errors,externalRequests:external,findings,dataOpened,dataMatches,navigation,
 passed:!errors.length&&!external.length&&findings.every(f=>!f.outside.length&&!f.collisions.length&&!f.overBoxes.length)&&dataOpened&&dataMatches&&navigation};
 fs.writeFileSync(path.join(out,'browser-check.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result));
 if(!result.passed)process.exitCode=1;
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
