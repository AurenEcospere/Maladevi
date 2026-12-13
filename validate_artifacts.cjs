const fs=require('fs');
const path=require('path');
const {chromium}=require('C:/Users/sriva/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const exe=[chromium.executablePath(),'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','C:/Program Files/Google/Chrome/Application/chrome.exe'].find(x=>fs.existsSync(x));
 if(!exe)throw new Error('No browser executable available');
 const browser=await chromium.launch({executablePath:exe,headless:true});
 const root=path.resolve('output'),qa=path.resolve('tmp/qa');fs.mkdirSync(qa,{recursive:true});
 const result={};
 for(const [name,width,height] of [['desktop',1440,1000],['tablet',820,1180],['mobile',390,844]]){
  const page=await browser.newPage({viewport:{width,height},isMobile:name==='mobile',hasTouch:name!=='desktop'});
  await page.goto('file:///'+root.replace(/\\/g,'/')+'/media-catalogue.html');
  await page.waitForFunction(()=>document.querySelector('#count').textContent==='199 of 199 images');
  const count=await page.locator('[data-search]').count();if(count!==199)throw new Error('Image count mismatch');
  await page.locator('#search').fill('IMG-124');
  if(await page.locator('[data-search]:visible').count()!==1)throw new Error('Search filtering failed');
  await page.locator('#search').press('Tab');
  const focus=await page.evaluate(()=>document.activeElement.id);if(focus!=='license')throw new Error('Keyboard tab order failed');
  await page.screenshot({path:path.join(qa,'catalogue-'+name+'.png')});
  await page.locator('#reset').click();
  await page.locator('#license').selectOption('Public domain');
  if(await page.locator('[data-search]:visible').count()!==2)throw new Error('Licence filtering failed');
  await page.locator('#reset').click();
  const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);if(overflow)throw new Error(name+' gallery horizontal overflow');
  const links=await page.locator('#videos a').count();if(links!==11)throw new Error('Video link count mismatch');
  await page.goto('file:///'+root.replace(/\\/g,'/')+'/Maladevi-Temple-Detailed-Report.html');
  await page.screenshot({path:path.join(qa,'report-'+name+'.png')});
  const reportOverflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);if(reportOverflow)throw new Error(name+' report horizontal overflow');
  result[name]={imageCards:count,videoLinks:links,search:'passed',licenceFilter:'passed',reset:'passed',keyboardTabOrder:'passed',horizontalOverflow:false};
  await page.close();
 }
 await browser.close();
 fs.writeFileSync(path.join(root,'browser-validation.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
