import { chromium } from '/Users/xiang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
import { spawn, execFileSync } from 'node:child_process';
import { resolve } from 'node:path'; import { mkdirSync, writeFileSync } from 'node:fs';
const root=resolve(import.meta.dirname,'..'), dir=resolve(root,'ref-answer/customer-system'), bdir=resolve(root,'B/customer-system'), port=Number(process.env.AUT_UI_PORT||19971), bin='/tmp/aut-ui-ref', bbin='/tmp/aut-ui-b';
execFileSync('go',['build','-o',bin,'./cmd/app'],{cwd:dir}); execFileSync('go',['build','-o',bbin,'./cmd/app'],{cwd:bdir});
const p=spawn(bin,{env:{...process.env,HTTP_ADDR:`127.0.0.1:${port}`},stdio:'ignore'}), bp=spawn(bbin,{env:{...process.env,HTTP_ADDR:`127.0.0.1:${port+1}`},stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try { for(let i=0;i<50;i++){try{const x=await fetch(`http://127.0.0.1:${port}/`);if(x.ok)break}catch{} await sleep(100)} for(let i=0;i<50;i++){try{const x=await fetch(`http://127.0.0.1:${port+1}/`);if(x.ok)break}catch{} await sleep(100)}
 const browser=await chromium.launch({headless:true, executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'}); const page=await browser.newPage(); const out=[];
 async function step(id,fn){try{await fn();out.push({id,status:'PASS'})}catch(e){out.push({id,status:'FAIL',error:String(e)});throw e}}
 await step('AUT-B-UI-01',async()=>{await page.goto(`http://127.0.0.1:${port+1}/`); if(!(await page.locator('#capability').textContent()).includes('unavailable'))throw Error('baseline banner missing'); const r=await page.request.post(`http://127.0.0.1:${port+1}/api/v1/automation/workflows`,{data:{id:'b-ui',trigger:'service-request.created'}}); if(r.status()!==404)throw Error('baseline endpoint unexpectedly available')});
 await step('AUT-UI-01',async()=>{await page.goto(`http://127.0.0.1:${port}/`); if(await page.getByRole('heading',{name:'Automation workflows'}).count()!==1)throw Error('heading missing')});
 await step('AUT-UI-02',async()=>{const resp=page.waitForResponse(r=>r.url().includes('/api/v1/automation/workflows')&&r.request().method()==='POST'); await page.getByRole('button',{name:'Create'}).click(); if((await resp).status()!==201)throw Error('create failed'); if(!(await page.locator('#result').textContent()).includes('HTTP 201'))throw Error('create result missing')});
 await step('AUT-UI-03',async()=>{const resp=page.waitForResponse(r=>r.url().includes('/activate')); await page.getByRole('button',{name:'Activate'}).click(); if((await resp).status()!==200)throw Error('activate failed')});
 await step('AUT-UI-04',async()=>{const resp=page.waitForResponse(r=>r.url().includes('/trigger')); await page.getByRole('button',{name:'Trigger'}).click(); if((await resp).status()!==200)throw Error('trigger failed'); const t=await page.locator('#result').textContent(); if(!t.includes('executed'))throw Error('trigger result missing')});
 await step('AUT-UI-05',async()=>{const resp=page.waitForResponse(r=>r.url().includes('/api/v1/automation/reminders')); await page.getByRole('button',{name:'Schedule'}).click(); if((await resp).status()!==201)throw Error('reminder failed')});
 await browser.close(); mkdirSync(resolve(root,'artifacts'),{recursive:true}); writeFileSync(resolve(root,'artifacts/aut-ui-playwright-results.json'),JSON.stringify(out,null,2)); console.table(out); process.exitCode=out.some(x=>x.status==='FAIL')?1:0;
} finally {p.kill(); bp.kill()}
