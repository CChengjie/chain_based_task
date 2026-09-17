import { request } from '/Users/xiang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs'
import { execFileSync, spawn } from 'node:child_process'
import { mkdtempSync, mkdirSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'

const chain=resolve(import.meta.dirname,'..'), repo=resolve(chain,'../..'), work=mkdtempSync(join(tmpdir(),'c311-e2e-'))
const appPort=Number(process.env.C311_APP_PORT||19941), mockPort=Number(process.env.C311_MOCK_PORT||19942)
const runID='c311-external-integration', consumer='c311-consumer-token', control='c311-control-token', secret='c311-webhook-secret'
function build(dir,pkg,name){const bin=join(work,name);execFileSync('go',['build','-o',bin,pkg],{cwd:dir});return bin}
async function ready(ctx,url){for(let i=0;i<100;i++){try{if((await ctx.get(url,{timeout:300})).status()===200)return}catch{}await new Promise(r=>setTimeout(r,100))}throw new Error(`service not ready: ${url}`)}
async function main(){
 const mockDir=resolve(repo,'external-customer-mock'), appDir=resolve(chain,'ref-answer/customer-system')
 const mock=spawn(build(mockDir,'./cmd/mock','mock'),[],{cwd:mockDir,env:{...process.env,MOCK_ADDR:`127.0.0.1:${mockPort}`,MOCK_DATA_PATH:join(work,'mock-data'),CIVICWORKS_API_TOKEN:consumer,CIVICWORKS_CONTROL_TOKEN:control,BENCHMARK_RUN_ID:runID,CIVICWORKS_WEBHOOK_SECRET:secret},stdio:'ignore'})
 const app=spawn(build(appDir,'./cmd/app','app'),[],{cwd:appDir,env:{...process.env,HTTP_ADDR:`127.0.0.1:${appPort}`,CIVICWORKS_BASE_URL:`http://127.0.0.1:${mockPort}/civicworks`,CIVICWORKS_API_TOKEN:consumer,CUSTOMER_MOCK_RUN_ID:runID,CIVICWORKS_WEBHOOK_SECRET:secret},stdio:'ignore'})
 const ctx=await request.newContext(); const rows=[]
 try{
  await ready(ctx,`http://127.0.0.1:${mockPort}/healthz`);await ready(ctx,`http://127.0.0.1:${appPort}/healthz`)
  const created=await ctx.post(`http://127.0.0.1:${appPort}/api/v1/service-requests`,{headers:{Authorization:'Bearer fixture','Idempotency-Key':'request-1'},data:{sourceChannel:'WEB',originClass:'EXTERNAL'}});const service=await created.json()
  const assigned=await ctx.post(`http://127.0.0.1:${appPort}/api/v1/civicworks/assign`,{headers:{'Idempotency-Key':'assignment-1'},data:{request_id:service.ID||service.id,service_request_number:service.Number||service.number,service_type:'POTHOLE',summary:'Main Street pothole',department_code:'PW',callback_url:`http://127.0.0.1:${appPort}/api/v1/civicworks/callback`}});const order=await assigned.json()
  const controlHeaders={Authorization:`Bearer ${control}`,'X-Benchmark-Run-Id':runID,'Content-Type':'application/json'}
  const advance=await ctx.post(`http://127.0.0.1:${mockPort}/__fixture/v1/work-orders/${order.work_order_id}/advance`,{headers:controlHeaders,data:{status:'IN_PROGRESS'}});const advanced=await advance.json()
  const observed=await ctx.get(`http://127.0.0.1:${appPort}/api/v1/service-requests/${service.ID||service.id}`);const product=await observed.json()
  const snapshot=await ctx.get(`http://127.0.0.1:${mockPort}/__fixture/v1/snapshot`,{headers:controlHeaders});const fixture=await snapshot.json()
  rows.push(
   {id:'C311-EXT-01',expected:'product creates external work order',actual:{http:assigned.status(),work_order_id:order.work_order_id},status:assigned.status()===201&&!!order.work_order_id?'PASS':'FAIL'},
   {id:'C311-EXT-02',expected:'signed callback acknowledged',actual:advanced.delivery,status:advanced.delivery?.acknowledged?'PASS':'FAIL'},
   {id:'C311-EXT-03',expected:'product request becomes IN_PROGRESS',actual:product,status:product.Status==='IN_PROGRESS'||product.status==='IN_PROGRESS'?'PASS':'FAIL'},
   {id:'C311-EXT-04',expected:'Mock snapshot contains exactly one order and delivery',actual:{orders:Object.keys(fixture.orders||{}).length,deliveries:(fixture.deliveries||[]).length},status:Object.keys(fixture.orders||{}).length===1&&(fixture.deliveries||[]).some(x=>x.acknowledged)?'PASS':'FAIL'}
  )
  mkdirSync(resolve(chain,'evaluation/artifacts'),{recursive:true});writeFileSync(resolve(chain,'evaluation/artifacts/c311-external-integration-results.json'),JSON.stringify({run_id:runID,rows},null,2));console.table(rows);if(rows.some(x=>x.status==='FAIL'))process.exitCode=1
 }finally{await ctx.dispose();app.kill('SIGTERM');mock.kill('SIGTERM')}
}
main().catch(e=>{console.error(e);process.exitCode=1})
