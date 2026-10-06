#!/usr/bin/env node
/** WEB browser observations. A UI binding is an observation fixture, never a product rule. */
import fs from 'node:fs';
import { createRequire } from 'node:module';
const SCENARIOS=['shell','responsive','browser_family','server_configuration','navigation','refresh','unsaved','route_outcome','login_providers','idp_failure','language','platform','help','unavailable','branding_field','font_catalogue','publication','brand_preview','logo_alt','contrast','content','accessibility'];
const argv=process.argv.slice(2);
if(argv.includes('--list-scenarios')){console.log(JSON.stringify(SCENARIOS));process.exit(0);}
const arg=n=>argv[argv.indexOf(n)+1];
const step=JSON.parse(fs.readFileSync(arg('--step-json'),'utf8'));
const context=arg('--context-json')?JSON.parse(fs.readFileSync(arg('--context-json'),'utf8')):{};
const scenario=arg('--scenario')||step.scenario;
const base=arg('--base-url')||context.base_url;
const p=step.params||{};
let profile={};
if(process.env.EVAL_WEB_UI_PROFILE) profile=JSON.parse(fs.readFileSync(process.env.EVAL_WEB_UI_PROFILE,'utf8'));
else if(context.web_ui_profile) profile=context.web_ui_profile;
class Blocked extends Error {}
function need(v,name){if(!v)throw new Blocked('Missing observation fixture: '+name);return v;}
function assert(v,message){if(!v)throw new Error(message);}
let browser,page;let cleanup=null;
function locator(s){return typeof s==='string'?page.locator(s):page.getByRole(s.role||'button',{name:new RegExp(s.name,'i')});}
async function visible(s){const l=locator(s);return await l.count()>0&&await l.first().isVisible();}
async function click(s){const l=locator(s).first();assert(await l.count()>0,'Required UI control is absent');await l.click({timeout:5000});}
async function actions(rows){
 for(const a of rows||[]){
  if(a.action==='goto')await page.goto(new URL(a.path,base).href,{waitUntil:'domcontentloaded'});
  else if(a.action==='click')await click(a.selector);
  else if(a.action==='fill'){const value=a.value_env?need(process.env[a.value_env],a.value_env):a.value;await locator(a.selector).first().fill(String(value));}
  else if(a.action==='select')await locator(a.selector).first().selectOption(a.value);
  else if(a.action==='press')await locator(a.selector).first().press(a.key);
  else if(a.action==='expect-visible'){try{await locator(a.selector).first().waitFor({state:'visible',timeout:5000});}catch{throw new Error('Expected fixture control not visible: '+JSON.stringify(a.selector));}}
  else if(a.action==='expect-hidden')assert(!await visible(a.selector),'Forbidden fixture outcome is visible');
  else throw new Blocked('Unknown declarative fixture action');
 }
}
async function auth(role){if(!role||role==='public')return;const f=need(profile.accounts?.[role],role+' account actions');await actions(need(f.actions,role+' account actions'));}
async function text(s){return await locator(s).first().innerText();}
async function value(s){return await locator(s).first().inputValue();}
async function snapshot(selectors){const out={};for(const s of selectors)out[s]=await text(s);return out;}
async function locale(lang){
 const sel=profile.language_selector||'select[aria-label*="Language" i],select[name="language"],select[name="locale"]';
 if(await page.locator(sel).count())await page.locator(sel).first().selectOption({value:profile.language_values?.[lang]||lang});
 else await click(profile.language_buttons?.[lang]||{role:'button',name:({en:'English',es:'Español|Spanish',vi:'Tiếng Việt|Vietnamese'})[lang]});
 await page.waitForFunction(lang=>(document.documentElement.lang||'').toLowerCase().startsWith(lang),lang,{timeout:5000});
 assert((await page.locator('html').getAttribute('lang')||'').toLowerCase().startsWith(lang),'HTML language does not reflect selected language');
}
async function check(){
 if(scenario==='shell'){const r=await page.goto(base,{waitUntil:'domcontentloaded'});assert(r&&r.ok(),'Browser application is not served');assert(await page.locator('main,[role=main]').count()>0,'No application main landmark');return;}
 await page.goto(new URL(profile.home||'/',base).href,{waitUntil:'domcontentloaded'});
 if(scenario==='responsive'){
  await page.setViewportSize({width:p.width,height:900});
  const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);
  assert(!overflow,'Document overflows viewport');
  const controls=page.locator('button,a,input,select,textarea');let tested=0;
  for(let i=0;i<await controls.count();i++){const c=controls.nth(i);if(!await c.isVisible())continue;const b=await c.boundingBox();assert(b&&b.x>=-1&&b.x+b.width<=p.width+1,'Visible control extends outside viewport');if(await c.isEnabled()){await c.focus();assert(await c.evaluate(e=>e===document.activeElement),'Visible action cannot receive focus');tested++;}}
  assert(tested>0,'No usable navigation/form/actions observed');return;
 }
 if(scenario==='browser_family'){
  const f=need(profile.clients?.[p.family],'real '+p.family+' endpoint and OS/version attestation');
  const minimum={edge:128,chrome:128,firefox:128,safari:17,'ios-safari':17,'android-chrome':128}[p.family];
  assert(Number(f.version)>=minimum,'Client version below supported minimum');
  const os=String(f.os||'');const allowed={edge:/Windows (10|11)/,chrome:/Windows (10|11)/,firefox:/Windows (10|11)|macOS (1[3-9]|[2-9]\d)/,safari:/macOS (1[3-9]|[2-9]\d)/,'ios-safari':/iOS|iPadOS/,'android-chrome':/Android/}[p.family];
  assert(allowed.test(os),'OS attestation outside supported family');
  await actions(need(f.journey,'client workflow actions'));
  const a=need(f.server_observation,'server outcome fixture');const response=await page.request.get(new URL(a.path,base).href);assert(response.ok(),'Client workflow server-visible read failed');const json=await response.json();const expected=need(a.expected_fields,'canonical server outcome fields');for(const [pointer,want] of Object.entries(expected)){const actual=pointer.split('.').filter(Boolean).reduce((v,k)=>v?.[k],json);assert(JSON.stringify(actual)===JSON.stringify(want),'Client server-visible outcome differs from canonical relational fields');}return;
 }
 if(scenario==='server_configuration'){
  const f=need(profile.server_configuration,'alternate configured server fixture');
  const hits=[];page.on('request',r=>{if(['fetch','xhr'].includes(r.resourceType()))hits.push(r.url());});await actions(need(f.actions,'server-location journey'));assert(hits.some(u=>u.startsWith(f.expected_origin)),'Application did not use configured server location');assert(!hits.some(u=>f.forbidden_origins?.some(o=>u.startsWith(o))),'Application used a hardcoded server origin');return;
 }
 if(scenario==='navigation'){
  await auth(p.role);
  if(p.name==='language selection'){assert(await visible(profile.language_selector||'select[aria-label*="language" i],select[name="language"],#locale')||await visible({role:'button',name:'English|Español|Tiếng Việt|language'}),'Language selector absent');return;}
  const configured=profile.navigation?.[p.role]?.[p.name];const l=configured?locator(configured):page.getByRole('link',{name:new RegExp('^'+p.name+'$','i')}).or(page.getByRole('button',{name:new RegExp('^'+p.name+'$','i')}));
  assert(await l.count()>0&&await l.first().isVisible(),'Required navigation entry absent');await l.first().focus();assert(await l.first().evaluate(e=>e===document.activeElement),'Navigation cannot be focused');await l.first().click();return;
 }
 if(scenario==='refresh'){
  const f=need(profile.refresh,'authorised route and saved-state fixture');await auth(f.role||'staff');await actions(f.setup);await page.goto(new URL(f.path,base).href);const route=page.url();const before=await snapshot(need(f.saved_selectors,'server-saved state selectors'));await page.reload({waitUntil:'domcontentloaded'});
  if(p.outcome==='session')assert(await visible(need(f.authenticated_marker,'authenticated marker')),'Refresh lost authenticated session');
  if(p.outcome==='route')assert(page.url()===route,'Refresh lost current route');
  if(p.outcome==='state')assert(JSON.stringify(await snapshot(f.saved_selectors))===JSON.stringify(before),'Refresh changed server-saved state');return;
 }
 if(scenario==='unsaved'){
  const f=need(profile.unsaved,'editable record plus warning fixture');await auth(f.role||'staff');await actions(f.setup);const edit=need(f.edit,'editable field');const old=await value(edit);const newValue='Evaluator unsaved '+Date.now();await locator(edit).first().fill(newValue);
  let dialog=null;page.on('dialog',d=>{dialog=d; p.outcome==='confirm'?d.accept():d.dismiss();});await click(need(f.navigate,'navigation away control'));
  const custom=!!f.warning&&await visible(f.warning);assert(dialog||custom,'No unsaved-edit warning');
  if(p.outcome==='warn'){if(custom)await click(need(f.cancel,'cancel warning'));return;}
  if(custom)await click(need(p.outcome==='cancel'?f.cancel:f.confirm,'warning choice'));
  if(p.outcome==='cancel')assert(await value(edit)===newValue,'Cancellation discarded unsaved edits');
  else {await actions(need(f.return_actions,'return to edited record'));assert(await value(edit)===old,'Confirm did not reload server-saved state');}return;
 }
 if(scenario==='route_outcome'){
  const f=need(profile.routes?.[p.outcome],p.outcome+' route fixture');await auth(f.role||'staff');await page.goto(new URL(f.path,base).href);assert(await visible(f.message||{role:'heading',name:p.outcome==='denied'?'access denied|permission':'not found'}),'Missing readable route outcome');assert((await text(f.message||{role:'heading',name:p.outcome==='denied'?'access denied|permission':'not found'})).trim().length>0,'Empty route outcome');return;
 }
 if(scenario==='login_providers'){
  await page.goto(new URL(profile.login_paths?.[p.role]||'/',base).href);const selector=profile.providers?.[p.role]?.[p.provider]||{role:'button',name:p.provider};assert(await visible(selector),'Required identity/local flow is absent');return;
 }
 if(scenario==='idp_failure'){
  const f=need(profile.idp_failure,'failing identity provider fixture');await actions(f.actions);assert(await visible(need(f.explanation,'recoverable login explanation')),'Provider failure lacks recoverable explanation');assert(await visible(need(f.retry,'login retry control')),'Provider failure did not return to recoverable login');return;
 }
 if(scenario==='language'){
  const outcome=p.outcome;
  if(outcome==='default'){assert((await page.locator('html').getAttribute('lang')||'').toLowerCase().startsWith('en'),'Default language is not English');return;}
  if(outcome==='before-login'){assert(await visible(profile.language_selector||'select[aria-label*="language" i],select[name="language"],#locale')||await visible({role:'button',name:'English|Español|Tiếng Việt|language'}),'No language selector before login');return;}
  const f=profile.language?.[outcome];
  if(['after-login','account','preserve','fallback'].includes(outcome))need(f,'language '+outcome+' fixture');
  if(outcome==='account'){need(f.restore,'account-language restoration actions');cleanup=()=>actions(f.restore);}if(f?.role)await auth(f.role);await actions(f?.setup);
  if(outcome==='after-login'){await locale(p.language);return;}
  const before=outcome==='preserve'?{route:page.url(),saved:await snapshot(need(f.saved_selectors,'language saved state')),entered:await value(need(f.input,'valid entered field'))}:null;
  await locale(p.language);await actions(f?.selection_complete);
  if(outcome==='session'){await page.reload();assert((await page.locator('html').getAttribute('lang')||'').startsWith(p.language),'Language did not persist across reload');}
  if(outcome==='account'){await actions(need(f.new_session_actions,'logout/new authenticated session'));assert((await page.locator('html').getAttribute('lang')||'').startsWith(p.language),'Account language lost in new authenticated session');}
  if(outcome==='preserve'){assert(page.url()===before.route,'Language changed route');assert(JSON.stringify(await snapshot(f.saved_selectors))===JSON.stringify(before.saved),'Language changed saved state');assert(await value(f.input)===before.entered,'Language discarded valid input');}
  if(outcome==='fallback'){assert((await text(need(f.selector,'known missing translation control'))).trim()===need(f.english,'English fallback fixture text'),'Missing translation does not use corresponding English');}return;
 }
 if(scenario==='platform'||scenario==='content'){
  await auth(p.role||'admin');const f=profile.views?.[p.name];if(f){await actions(f.actions);assert(await visible(f.marker),'Required platform/content view absent');}else {await click({role:'link',name:p.name});assert(await visible({role:'heading',name:p.name}),'Required platform/content view absent');}return;
 }
 if(scenario==='help'){
  const f=need(profile.help,'contextual help fixture');await auth(f.role||'staff');await actions(f.setup);const before=await value(need(f.input,'current work input'));await click(need(f.open,'help control'));assert(await visible(need(f.panel,'help panel')),'Help did not open');if(p.outcome==='retain')assert(await value(f.input)===before,'Help discarded current work');await click(need(f.close,'close help'));if(p.outcome==='focus')assert(await locator(f.open).first().evaluate(e=>e===document.activeElement),'Help did not restore focus');return;
 }
 if(scenario==='unavailable'){
  const f=need(profile.unavailable,'unavailable server operation fixture');await auth(f.role||'staff');await actions(f.actions);assert(await visible(f.marker||{role:'status',name:'unavailable'}),'No stable unavailable state');const a=await text(f.marker);await page.reload();assert(await text(f.marker)===a,'Unavailable state is unstable');assert(!await visible(need(f.fabricated_data,'forbidden fabricated data selector')),'Unavailable operation fabricated persisted data');return;
 }
 if(scenario==='branding_field'){
  await auth('admin');const f=need(profile.branding,'branding UI binding');await actions(f.setup);const sel=f.fields?.[p.field]||{role:'textbox',name:p.field};assert(await visible(sel),'Configurable branding field absent');assert(await locator(sel).first().isEnabled(),'Branding field disabled for administrator');return;
 }
 if(scenario==='font_catalogue'){
  const sel=profile.font_catalogue||'select[name="font_family"],select[aria-label*="font" i]';if(profile.font_catalogue_auth)await auth('admin');await actions(profile.font_catalogue_setup);assert(await page.locator(sel).count()>0,'Public font catalogue absent');assert((await page.locator(sel).allTextContents()).join(' ').includes(p.font),'Required public font unavailable');return;
 }
 if(scenario==='publication'){
  const f=need(profile.publication?.[p.kind],p.kind+' publication/rollback fixture');need(f.restore,'publication restore actions');cleanup=()=>actions(f.restore);await auth('admin');await actions(f.setup);
  const read=async()=>{await actions(need(f.public_read_actions,'public observation actions'));return text(need(f.public_selector,'published observable'));};
  const before=await read();await actions(need(f.edit_actions,'draft mutation actions'));
  if(p.outcome==='draft')assert(await visible(need(f.draft_marker,'draft marker')),'No draft state');
  if(p.outcome==='preview'){await actions(need(f.preview_actions,'preview actions'));assert((await text(need(f.preview_selector,'preview observable')))===need(f.new_value,'new content fixture'),'Preview does not display draft change');}
  if(p.outcome==='publication'){assert(await read()===before,'Draft affected public product before publication');await actions(need(f.publish_actions,'explicit publication actions'));assert(await read()===need(f.new_value,'new published value'),'Explicit publication did not publish draft');}
  if(p.outcome==='history'){await actions(need(f.publish_actions,'publish actions'));await actions(need(f.history_actions,'version history actions'));assert(await visible(need(f.previous_version,'prior version observable'))&&await visible(need(f.current_version,'current version observable')),'Version history did not preserve both versions');}
  if(p.outcome==='rollback'){await actions(need(f.publish_actions,'publish actions'));await actions(need(f.rollback_actions,'rollback actions'));assert(await read()===before,'Rollback did not restore immediately previous publication');}
  if(p.outcome==='selected'){assert(await read()===before,'Public portal exposed unselected draft');await actions(need(f.publish_actions,'publish actions'));assert(await read()===need(f.new_value,'selected publication value'),'Public portal did not expose selected publication');}return;
 }
 if(scenario==='brand_preview'){
  const f=need(profile.branding_preview,'administrator width preview fixture');await auth('admin');await actions(f.setup);await actions(need(f.widths?.[String(p.width)],'preview width actions'));const frame=locator(need(f.preview,'preview element'));const width=await frame.first().evaluate(e=>e.getBoundingClientRect().width);assert(Math.abs(width-p.width)<=1,'Preview did not adopt selected viewport width');return;
 }
 if(scenario==='logo_alt'){
  const f=need(profile.logo,'published administrator-supplied logo fixture');await actions(f.setup);if(f.restore)cleanup=async()=>{await auth('admin');await actions(f.restore);};assert(await page.locator(f.selector||'img[alt]').count()>0,'Published logo absent');assert(await page.locator(f.selector||'img[alt]').first().getAttribute('alt')===need(f.alt,'administrator-supplied logo alt'),'Logo alternative text differs from supplied value');return;
 }
 if(scenario==='contrast'){
  await contrast();return;
 }
 if(scenario==='accessibility')return accessibility(p.check);
 throw new Blocked('Unknown browser scenario');
}
async function contrast(){
  const results=await page.evaluate(()=>{const rgb=x=>{const m=x.match(/[\d.]+/g);return m&&m.length>=3?m.slice(0,3).map(Number):null;};const lum=c=>c.map(x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4;}).reduce((n,x,i)=>n+x*[.2126,.7152,.0722][i],0);return [...document.querySelectorAll('button,a,h1,h2,label,p')].filter(e=>e.getBoundingClientRect().width&&e.textContent.trim()).map(e=>{const s=getComputedStyle(e),fg=rgb(s.color);let n=e,bg=null;while(n&&!bg){const z=getComputedStyle(n).backgroundColor;if(z!=='rgba(0, 0, 0, 0)'&&z!=='transparent')bg=rgb(z);n=n.parentElement;}if(!fg||!bg)return null;const a=lum(fg),b=lum(bg);return{ratio:(Math.max(a,b)+.05)/(Math.min(a,b)+.05),large:parseFloat(s.fontSize)>=24||(parseFloat(s.fontSize)>=18.66&&Number(s.fontWeight)>=700)};}).filter(Boolean);});assert(results.length>0,'No measurable rendered text contrast');assert(results.every(r=>r.ratio>=(r.large?3:4.5)),'Rendered text contrast below applicable AA threshold');
}
async function accessibility(kind){
 const f=profile.accessibility?.[kind];await actions(f?.setup);
 if(kind==='labels'||kind==='login_aa'){
  const bad=await page.locator('input:not([type=hidden]),select,textarea').evaluateAll(es=>es.filter(e=>!(e.labels?.length||e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')?.split(/\s+/).every(id=>document.getElementById(id)))).length);
  assert(await page.locator('input:not([type=hidden]),select,textarea').count()>0,'No supported input journey');assert(bad===0,'Inputs lack programmatically associated labels');
  if(kind==='labels')return;assert(await page.locator('html').getAttribute('lang'),'Login journey lacks document language');assert(await page.locator('h1,[role=main]').count()>0,'Login journey lacks heading/landmark');return accessibility('contrast_subset');
 }
 if(kind==='contrast_subset'){await contrast();return;}
 if(kind==='keyboard'||kind==='focus_visible'||kind==='primary_actions'){
  const controls=page.locator('a[href],button,input:not([type=hidden]),select,textarea,[tabindex="0"]');let count=0;const visited=new Set();
  for(let i=0;i<Math.min(await controls.count()+2,80);i++){await page.keyboard.press('Tab');const state=await page.evaluate(()=>{const e=document.activeElement,s=getComputedStyle(e);return{tag:e.tagName,tab:e.tabIndex,index:[...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[tabindex="0"]')].indexOf(e),focus:s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0||s.boxShadow!=='none'};});if(state.index>=0){visited.add(state.index);count++;if(kind==='focus_visible')assert(state.focus,'Interactive control lacks visible focus indicator');}assert(state.tab<=0,'Positive tabindex disrupts logical focus order');}
  assert(count>0,'No keyboard-operable interactive controls');
  for(let i=0;i<await controls.count();i++){const c=controls.nth(i);if(await c.isVisible()&&await c.isEnabled())assert(visited.has(i),'Visible interactive control unreachable by sequential keyboard');}
  if(kind==='primary_actions'){const a=f?.primary||'button[type=submit]';assert(await visible(a),'No primary action fixture/default');const b=await locator(a).first().boundingBox();assert(b&&b.width>0&&b.height>0,'Primary action not pointer/touch reachable');}return;
 }
 if(kind==='error_association'||kind==='error_summary'){
  need(f,'validation form fixture');await actions(need(f.invalid_submit,'invalid submission actions'));
  if(kind==='error_summary')assert(await visible(need(f.summary,'validation summary selector')),'No validation-error summary');
  else {const input=locator(need(f.input,'affected input'));const ids=await input.first().getAttribute('aria-describedby')||await input.first().getAttribute('aria-errormessage');assert(ids&&await page.evaluate(ids=>ids.split(/\s+/).some(id=>document.getElementById(id)?.textContent.trim()),ids),'Validation error not programmatically associated');}return;
 }
 if(kind==='live_status'){const live=page.locator('[role=status],[role=alert],[aria-live=polite],[aria-live=assertive]');assert(await live.count()>0,'No assistive announcement region');const before=page.url();need(f,'asynchronous status/error trigger fixture');await actions(need(f.trigger,'status trigger'));assert((await live.allTextContents()).some(t=>t.trim()),'No announced status/error update');assert(page.url()===before,'Announcement discarded current page context');return;}
 if(['modal_focus','modal_trap','modal_return'].includes(kind)){
  need(f,'modal open/close fixture');await click(need(f.open,'dialog invoker'));const dialog=page.locator(f.dialog||'[role=dialog],[aria-modal=true]');assert(await dialog.first().isVisible(),'Modal did not open');const contains=()=>dialog.first().evaluate(e=>e.contains(document.activeElement));assert(await contains(),'Modal did not receive focus');
  if(kind==='modal_trap'){for(let i=0;i<15;i++){await page.keyboard.press('Tab');assert(await contains(),'Forward focus escaped modal');}for(let i=0;i<15;i++){await page.keyboard.press('Shift+Tab');assert(await contains(),'Backward focus escaped modal');}}
  await click(need(f.close,'dialog close'));if(kind==='modal_return')assert(await locator(f.open).first().evaluate(e=>e===document.activeElement),'Modal did not return focus');return;
 }
 if(kind==='route_focus'){need(f,'route transition fixture');await actions(f.actions);assert(await page.evaluate(()=>document.activeElement?.matches('h1,h2,main,[role=main],[role=heading]')),'Route change did not focus main heading/landmark');return;}
 if(kind==='widgets'){
  const selectors=['[role=menu]','dialog,[role=dialog]','[role=tab]','[role=combobox]','input[type=date]','input[type=file]','[data-map-coordinate]','table','[data-card]','[data-bulk-action]'];let present=0;
  for(const sel of selectors){const widget=page.locator(sel);for(let i=0;i<await widget.count();i++){const w=widget.nth(i);if(!await w.isVisible())continue;present++;const c=w.locator('button,a,input,select,[tabindex="0"]').or(w);let reachable=false;for(let j=0;j<await c.count();j++){try{await c.nth(j).focus();if(await c.nth(j).evaluate(e=>e===document.activeElement))reachable=true;}catch{}}assert(reachable,'Present widget has no keyboard focus path');}}
  if(present===0)throw new Blocked('No widget-present journey fixture; absence cannot certify all supported widgets');need(f,'widget keyboard interaction fixture');await actions(need(f.keyboard_actions,'widget keyboard activation actions'));assert(await visible(need(f.outcome,'keyboard interaction outcome selector')),'Keyboard interaction did not produce expected widget outcome');return;
 }
 throw new Blocked('Unknown accessibility check');
}
let status='PASS',reason='Observed required browser relation',restoration={status:'NOT_REQUIRED'};
try{
 if(context.fixture_precondition_failure)throw new Blocked(context.fixture_precondition_failure);
 assert(SCENARIOS.includes(scenario),'Unsupported scenario');
 let pw;try{pw=await import(process.env.EVAL_PLAYWRIGHT_MODULE||'playwright');}catch{try{const require=createRequire(import.meta.url);pw=require('playwright');}catch{throw new Blocked('Playwright module not installed; supply EVAL_PLAYWRIGHT_MODULE');}}
 if(scenario==='browser_family'){
  const f=need(profile.clients?.[p.family],'real client fixture');const engine=p.family==='firefox'?pw.firefox:p.family.includes('safari')?pw.webkit:pw.chromium;
  try{browser=await engine.connect(need(f.ws_endpoint,'real client websocket endpoint'));}catch(e){throw new Blocked(e instanceof Blocked?e.message:'Real-client browser transport unavailable');}
 }else {try{browser=await pw.chromium.launch({headless:true,...(process.env.PLAYWRIGHT_CHROMIUM_PATH?{executablePath:process.env.PLAYWRIGHT_CHROMIUM_PATH}:{})});}catch{throw new Blocked('Chromium binary unavailable or browser launch failed');}}
 page=await browser.newPage({viewport:{width:1024,height:900}});page.setDefaultTimeout(5000);await check();
}catch(e){status=e instanceof Blocked?'BLOCKED':'FAIL';reason=e instanceof Blocked?e.message:String(e.message).split('\n')[0].slice(0,160);}
finally{if(cleanup){try{await cleanup();restoration={status:'PASS'};}catch{restoration={status:'FAIL',reason:'Fixture restoration failed; discard isolated candidate deployment'};if(status==='PASS'){status='BLOCKED';reason='Required restoration failed after product observation';}}}if(browser)await browser.close().catch(()=>{});}
console.log(JSON.stringify({status:status.toLowerCase(),restoration,assertions:Object.fromEntries(step.assertions.map(a=>[a.id,{status,reason}]))}));
