// Selector bindings name real product controls; no arbitrary fixture JavaScript runs.
import fs from 'node:fs';
import {createRequire} from 'node:module';
const input=JSON.parse(fs.readFileSync(0,'utf8'));
let browser;const stateObservations=[];
try {
 const require=createRequire(import.meta.url);let playwright;try{playwright=require('playwright')}catch(error){if(!process.env.PLAYWRIGHT_MODULE_PATH)throw error;playwright=require(process.env.PLAYWRIGHT_MODULE_PATH)}const {chromium}=playwright;browser=await chromium.launch({headless:true,...(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE?{executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE}:{})});
 const context=await browser.newContext({extraHTTPHeaders:input.headers||{}});
 async function actions(page,xs=[]){for(const x of xs){const q=page.locator(x.selector);if(x.action==='fill')await q.fill(x.value);else if(x.action==='select')await q.selectOption(x.value);else if(x.action==='click')await q.click();else throw new Error('unsupported browser action');}}
 async function bounded(promise,label){let timer;try{return await Promise.race([promise,new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error(label+' timed out')),10000)})])}finally{clearTimeout(timer)}}
 if(input.kind==='ui_states'){
  const required=['loading','empty','validation','denied','failed','completed'];let observations=[];
  for(const name of required){const test=input.fixture.states[name];if(!test)throw new Error('state fixture omitted '+name);
   // An independent document prevents an earlier delayed request from replacing
   // the next state's DOM. Authentication remains in the shared real context.
   const page=await context.newPage();let entered,finished,routeError;
   const routeEntered=new Promise(resolve=>{entered=resolve});
   const routeFinished=new Promise(resolve=>{finished=resolve});
   try{
   if(test.response)await page.route(new URL(test.operation,input.base).href,async route=>{
    entered();try{
     if(test.response.delay_ms)await new Promise(r=>setTimeout(r,test.response.delay_ms));
     await route.fulfill({status:test.response.status,contentType:'application/json',body:JSON.stringify(test.response.body)});
    }catch(error){routeError=error}finally{finished()}
   });
   await page.goto(new URL(input.fixture.page,input.base).href,{waitUntil:'domcontentloaded',timeout:10000});await actions(page,test.actions);
   if(test.response)await bounded(routeEntered,'report '+name+' operation');
   const target=page.locator(test.selector);await target.waitFor({state:'visible',timeout:10000});const text=await target.innerText();
   if(!text.includes(test.expected_text))throw new Error('report view did not distinguish '+name);observations.push(text);stateObservations.push({state:name,text,operation_intercepted:Boolean(test.response)});
   if(test.response){await bounded(routeFinished,'report '+name+' response');if(routeError)throw routeError}
   }finally{await page.close()}
  }
  if(new Set(observations).size!==6)throw new Error('six report states collapse to identical output');
 }else{
  const page=await context.newPage();
  await page.goto(new URL(input.fixture.page,input.base).href);let committed=false;
  page.on('response',r=>{if(new URL(r.url()).pathname===input.fixture.save_operation&&['POST','PATCH','PUT'].includes(r.request().method())&&r.ok())committed=true;});
  await actions(page,input.fixture.actions);await page.locator(input.fixture.saved_selector).waitFor({state:'visible'});
  const before=await page.locator(input.fixture.value_selector).innerText();if(!committed)throw new Error('no successful server-save response');
  await page.reload();const after=await page.locator(input.fixture.value_selector).innerText();if(before!==after||after!==input.fixture.expected_value)throw new Error('browser refresh lost saved state');
  if(input.fixture.server_read){const check=input.fixture.server_read;const response=await context.request.get(new URL(check.operation,input.base).href);if(!response.ok())throw new Error('saved-state server read failed');const body=await response.json();const items=body[check.collection];if(!Array.isArray(items))throw new Error('saved-state server collection missing');const matched=items.filter(item=>item[check.key_field]===check.key_value);if(matched.length!==1)throw new Error('saved-state server resource absent or duplicated');for(const [key,value]of Object.entries(check.expected_fields||{})){if(JSON.stringify(matched[0][key])!==JSON.stringify(value))throw new Error('saved-state server field mismatch')}}
 }
 console.log(JSON.stringify({status:'PASS',...(stateObservations.length?{state_observations:stateObservations}:{})}));
}catch(e){const missing=/Cannot find package|Cannot find module|Executable doesn't exist|browserType.launch.*Executable/.test(String(e));console.log(JSON.stringify({status:missing?'BLOCKED':'FAIL',reason:String(e.message)}));}
finally{if(browser)await browser.close();}
