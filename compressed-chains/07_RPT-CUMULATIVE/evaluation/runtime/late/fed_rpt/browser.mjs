// Selector bindings name real product controls; no arbitrary fixture JavaScript runs.
import fs from 'node:fs';
const input=JSON.parse(fs.readFileSync(0,'utf8'));
let browser;
try {
 const {chromium}=await import('playwright');browser=await chromium.launch({headless:true});
 const context=await browser.newContext({extraHTTPHeaders:input.headers||{}});
 const page=await context.newPage();
 async function actions(xs=[]){for(const x of xs){const q=page.locator(x.selector);if(x.action==='fill')await q.fill(x.value);else if(x.action==='select')await q.selectOption(x.value);else if(x.action==='click')await q.click();else throw new Error('unsupported browser action');}}
 if(input.kind==='ui_states'){
  const required=['loading','empty','validation','denied','failed','completed'];let observations=[];
  for(const name of required){const test=input.fixture.states[name];if(!test)throw new Error('state fixture omitted '+name);
   await page.unrouteAll({behavior:'wait'});
   if(test.response)await page.route(new URL(test.operation,input.base).href,async route=>{
    if(test.response.delay_ms)await new Promise(r=>setTimeout(r,test.response.delay_ms));
    await route.fulfill({status:test.response.status,contentType:'application/json',body:JSON.stringify(test.response.body)});
   });
   await page.goto(new URL(input.fixture.page,input.base).href,{waitUntil:'domcontentloaded'});await actions(test.actions);
   const target=page.locator(test.selector);await target.waitFor({state:'visible',timeout:10000});const text=await target.innerText();
   if(!text.includes(test.expected_text))throw new Error('report view did not distinguish '+name);observations.push(text);
  }
  if(new Set(observations).size!==6)throw new Error('six report states collapse to identical output');
 }else{
  await page.goto(new URL(input.fixture.page,input.base).href);let committed=false;
  page.on('response',r=>{if(new URL(r.url()).pathname===input.fixture.save_operation&&['POST','PATCH','PUT'].includes(r.request().method())&&r.ok())committed=true;});
  await actions(input.fixture.actions);await page.locator(input.fixture.saved_selector).waitFor({state:'visible'});
  const before=await page.locator(input.fixture.value_selector).innerText();if(!committed)throw new Error('no successful server-save response');
  await page.reload();const after=await page.locator(input.fixture.value_selector).innerText();if(before!==after||after!==input.fixture.expected_value)throw new Error('browser refresh lost saved state');
 }
 console.log(JSON.stringify({status:'PASS'}));
}catch(e){const missing=/Cannot find package|Executable doesn't exist|browserType.launch.*Executable/.test(String(e));console.log(JSON.stringify({status:missing?'BLOCKED':'FAIL',reason:String(e.message)}));}
finally{if(browser)await browser.close();}
