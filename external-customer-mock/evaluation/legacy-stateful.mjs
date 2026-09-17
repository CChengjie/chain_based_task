import {spawn, execFileSync} from 'node:child_process'
import {resolve} from 'node:path'
const root=resolve(import.meta.dirname,'..'), port=Number(process.env.LEGACY_STATEFUL_PORT||28185), token='state-token', run='state-run', bin='/tmp/civicworks-stateful'
execFileSync('go',['build','-o',bin,'./cmd/mock'],{cwd:root})
const p=spawn(bin,{cwd:root,env:{...process.env,MOCK_ADDR:`127.0.0.1:${port}`,CIVICWORKS_API_TOKEN:token,BENCHMARK_RUN_ID:run,MOCK_DATA_PATH:'/tmp/civicworks-stateful-data'}})
const h={Authorization:`Bearer ${token}`,'X-Benchmark-Run-Id':run,'Content-Type':'application/json'}
const c={Authorization:'Bearer mock-control-token','X-Benchmark-Run-Id':run,'Content-Type':'application/json'}
const base=`http://127.0.0.1:${port}`
async function get(path,opts={}){return fetch(base+path,opts)}
try { for(let i=0;i<80;i++){try{if((await get('/healthz')).ok)break}catch{} await new Promise(r=>setTimeout(r,50))}
 await get('/__fixture/v1/reset',{method:'POST',headers:c})
 let r=await get('/api/v1/work-orders',{method:'POST',headers:{...h,'Idempotency-Key':'legacy-tree-case-1'},body:JSON.stringify({source_case_id:'tree-case-1',service_request_number:'SR-1',service_type:'TREE',summary:'tree',department_code:'PARKS'})}); let o=await r.json(); if(r.status!==201) throw Error('create failed')
 r=await get('/treekeeper/v1/open-cases',{headers:h}); let open=await r.json(); if(!open.items.some(x=>x.case_id==='tree-case-1')) throw Error('open batch omitted CRM order')
 r=await get('/treekeeper/v1/completions',{method:'POST',headers:h,body:JSON.stringify({case_id:'tree-case-1'})}); let done=await r.json(); if(done.crm_update_required!==false) throw Error('completion did not update CRM')
 r=await get('/api/v1/work-orders/'+o.work_order_id,{headers:h}); let closed=await r.json(); if(closed.status!=='COMPLETED') throw Error('CRM order not closed')
 await get('/user-fee/v1/billing/case-1',{method:'PUT',headers:h,body:JSON.stringify({balance:12.5})}); r=await get('/user-fee/v1/billing/case-1',{headers:h}); let bill=await r.json(); if(bill.balance!==12.5) throw Error('billing update not persistent')
 console.log('LEGACY-STATEFUL 5/5 PASS')
} finally {p.kill()}
