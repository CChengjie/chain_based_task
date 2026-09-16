import { chromium, request } from '/Users/xiang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
import { spawn, execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
const root=resolve(import.meta.dirname,'..'); const port=Number(process.env.CHAIN_EVAL_PORT||19931);
const cases=[['CMP-B-01',port,'GET','/api/v1/service-requests',404,{}],['CMP-R-01',port+1,'POST','/api/v1/service-requests',422,{}],['CMP-R-02',port+1,'POST','/api/v1/service-requests',201,{'Idempotency-Key':'manual-cmp-1'}],['CMP-R-03',port+1,'GET','/api/v1/custom-fields',200,{}]];
function run(candidate,p){ const dir=resolve(root,candidate,'customer-system'); const bin=`/tmp/c311-${candidate.replace('/','-')}-${p}`; execFileSync('go',['build','-o',bin,'./cmd/app'],{cwd:dir}); return spawn(bin,[],{cwd:dir,env:{...process.env,HTTP_ADDR:`127.0.0.1:${p}`},stdio:'ignore'}); }
async function waitReady(ctx,target){for(let i=0;i<30;i++){try{await ctx.get(`http://127.0.0.1:${target}/healthz`);return}catch{} await new Promise(x=>setTimeout(x,100));}}
async function main(){ const b=run('B',port); const r=run('ref-answer',port+1); const ctx=await request.newContext(); await waitReady(ctx,port); await waitReady(ctx,port+1); const out=[]; for(const [id,target,m,path,expected,headers] of cases){ const res=await ctx.fetch(`http://127.0.0.1:${target}${path}`,{method:m,headers:{'Content-Type':'application/json',...headers},data:m==='POST'?'{}':undefined}); const body=await res.text(); out.push({id,expected,actual:res.status(),body,status:res.status()===expected?'PASS':'FAIL'}); } b.kill(); r.kill(); mkdirSync(resolve(root,'evaluation/artifacts'),{recursive:true}); writeFileSync(resolve(root,'evaluation/artifacts/cmp-results.json'),JSON.stringify(out,null,2)); console.table(out); }
main().catch(e=>{console.error(e);process.exitCode=1});
