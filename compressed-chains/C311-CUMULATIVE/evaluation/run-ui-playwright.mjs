import { chromium } from '/Users/xiang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
import { spawn, execFileSync } from 'node:child_process';
import { resolve } from 'node:path';
import { mkdirSync, writeFileSync } from 'node:fs';
const root=resolve(import.meta.dirname,'..'), port=Number(process.env.C311_UI_PORT||19981);
function start(kind,p){const dir=resolve(root,kind,'customer-system'),bin=`/tmp/c311-ui-${kind}`;execFileSync('go',['build','-o',bin,'./cmd/app'],{cwd:dir});return spawn(bin,{env:{...process.env,HTTP_ADDR:`127.0.0.1:${p}`},stdio:'ignore'})}
const wait=async p=>{for(let i=0;i<60;i++){try{if((await fetch(`http://127.0.0.1:${p}/`)).ok)return}catch{} await new Promise(r=>setTimeout(r,100))}throw Error('server not ready')};
const b=start('B',port), ref=start('ref-answer',port+1), browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'}), out=[];
try {
 await wait(port); await wait(port+1);
 async function step(id,fn){try{await fn();out.push({id,status:'PASS'})}catch(e){out.push({id,status:'FAIL',error:String(e)});throw e}}
 const bp=await browser.newPage();
 await step('C311-B-UI-01',async()=>{await bp.goto(`http://127.0.0.1:${port}/`,{waitUntil:'domcontentloaded',timeout:5000});if(await bp.locator('[data-c311-page="home"]').count()!==1)throw Error('home missing');const r=await bp.request.post(`http://127.0.0.1:${port}/api/v1/service-requests`,{data:{}});if(r.status()!==404)throw Error('B increment unexpectedly available')});
 const p=await browser.newPage();
 await step('C311-UI-01',async()=>{await p.goto(`http://127.0.0.1:${port+1}/`,{waitUntil:'domcontentloaded',timeout:5000});for(const id of ['c311-service-type','c311-summary','c311-description','c311-requester-name','c311-requester-email','c311-consent'])if(await p.locator('#'+id).count()!==1)throw Error(id+' missing')});
 await step('C311-UI-02',async()=>{await p.locator('#c311-consent').check();const resp=p.waitForResponse(r=>r.url().endsWith('/api/v1/service-requests')&&r.request().method()==='POST');await p.locator('[data-c311-action="submit-request"]').click();if((await (await resp).status())!==201)throw Error('submit failed');if(!(await p.locator('#result').textContent()).includes('HTTP 201'))throw Error('result missing')});
 await p.locator('#c311-status-request-number').fill('SR-000001');
 await step('C311-UI-03',async()=>{const resp=p.waitForResponse(r=>r.url().includes('/api/v1/service-requests/')&&r.request().method()==='GET');await p.locator('[data-c311-action="lookup-status"]').click();if((await (await resp).status())!==200)throw Error('lookup failed');if(!(await p.locator('#result').textContent()).includes('"Status":"NEW"'))throw Error('status missing')});
 await browser.close(); mkdirSync(resolve(root,'evaluation/artifacts'),{recursive:true}); writeFileSync(resolve(root,'evaluation/artifacts/c311-ui-playwright-results.json'),JSON.stringify(out,null,2)); console.table(out); process.exitCode=out.some(x=>x.status==='FAIL')?1:0;
} finally {b.kill();ref.kill()}
