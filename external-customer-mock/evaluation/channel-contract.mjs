import {spawn,execFileSync} from 'node:child_process';
import {resolve} from 'node:path';
const root=resolve(import.meta.dirname,'..'); const port=process.env.CHANNEL_CONTRACT_PORT||28184; const token='channel-token'; const run='channel-run'; const bin=`/tmp/civicworks-channel-${port}`; const data=`/tmp/civicworks-channel-data-${port}-${Date.now()}`;
execFileSync('go',['build','-o',bin,'./cmd/mock'],{cwd:root}); const p=spawn(bin,[],{cwd:root,env:{...process.env,MOCK_ADDR:`127.0.0.1:${port}`,CIVICWORKS_API_TOKEN:token,BENCHMARK_RUN_ID:run,MOCK_DATA_PATH:data},stdio:'ignore'}); const base=`http://127.0.0.1:${port}`; const h={Authorization:`Bearer ${token}`,'X-Benchmark-Run-Id':run,'Content-Type':'application/json'}; const out=[];
async function req(path,method='GET',body,headers=h){const r=await fetch(base+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});let b;try{b=await r.json()}catch{b=await r.text()};return {status:r.status,body:b}}
async function ready(){for(let i=0;i<30;i++){try{if((await fetch(base+'/healthz')).ok)return}catch{} await new Promise(x=>setTimeout(x,100))};throw Error('not ready')}
function check(id,ok,actual,expect){out.push({id,status:ok?'PASS':'FAIL',expected:expect,actual})}
try { await ready();
 let r=await req('/sms/v1/messages','POST',{to:'+15550001',body:'311 update'}); check('COMM-01-SMS-send',r.status===201&&r.body.channel==='sms'&&r.body.status==='SENT',r,'201 SENT sms');
 r=await req('/sms/v1/messages'); check('COMM-02-SMS-list',r.status===200&&r.body.items?.length===1,r,'200 one message');
 r=await req('/cti/v1/calls','POST',{phone:'+15550002'}); check('COMM-03-CTI-call',r.status===201&&r.body.status==='RINGING',r,'201 RINGING');
 r=await req('/ivr/v1/sessions','POST',{phone:'+15550003',digits:'1'}); check('COMM-04-IVR',r.status===201&&r.body.selection==='1'&&r.body.session.status==='COMPLETED',r,'201 completed selection');
 r=await req('/chat/v1/sessions','POST',{customer:'resident-1',channel:'web-chat'}); const sid=r.body.session_id; check('COMM-05-chat-open',r.status===201&&r.body.status==='OPEN',r,'201 OPEN');
 r=await req('/chat/v1/sessions/'+sid,'POST',{body:'Where is my case?'}); check('COMM-06-chat-message',r.status===201&&r.body.status==='RECEIVED',r,'201 RECEIVED');
 r=await req('/chatbot/v1/sessions','POST',{customer:'resident-2',channel:'chatbot'}); check('COMM-06b-chatbot-open',r.status===201&&r.body.status==='OPEN'&&r.body.channel==='chatbot',r,'201 OPEN chatbot session');
 r=await req('/social/v1/requests','POST',{platform:'facebook',external_id:'post-1',text:'pothole'}); check('COMM-07-social-request',r.status===201&&r.body.status==='RECEIVED',r,'201 RECEIVED');
 r=await req('/notifications/v1/templates'); check('COMM-08-templates',r.status===200&&r.body.items?.some(x=>x.template_id==='status-update'),r,'200 status-update template');
 r=await req('/notifications/v1/deliveries','POST',{channel:'sms',to:'+15550001',template:'status-update',case_id:'C-1',status:'COMPLETED'}); check('COMM-09-notification',r.status===202&&r.body.status==='QUEUED'&&r.body.body.includes('C-1'),r,'202 QUEUED rendered body');
 r=await req('/notifications/v1/deliveries','POST',{channel:'sms',to:'+1',template:'missing'}); check('COMM-10-template-error',r.status===404&&r.body.error==='TEMPLATE_NOT_FOUND',r,'404 TEMPLATE_NOT_FOUND');
 r=await req('/sms/v1/messages','POST',{to:''}); check('COMM-11-validation',r.status===422&&r.body.error==='VALIDATION_ERROR',r,'422 VALIDATION_ERROR');
 r=await req('/sms/v1/messages','GET',undefined,{...h,Authorization:'Bearer wrong'}); check('COMM-12-auth',r.status===401&&r.body.error==='UNAUTHORIZED',r,'401 UNAUTHORIZED');
 r=await req('/__fixture/v1/faults','POST',{sms:true},{Authorization:'Bearer mock-control-token','X-Benchmark-Run-Id':run,'Content-Type':'application/json'}); check('COMM-13-fault-set',r.status===200&&r.body.sms===true,r,'200 fault enabled');
 r=await req('/sms/v1/messages','POST',{to:'+1',body:'x'}); check('COMM-14-fault-behavior',r.status===503&&r.body.error==='TEMPORARILY_UNAVAILABLE'&&r.body.retryable===true,r,'503 retryable');
 r=await req('/notifications/v1/templates','GET',undefined,{Authorization:`Bearer ${token}`,'X-Benchmark-Run-Id':run}); check('COMM-15-read-needs-no-content-type',r.status===200&&Array.isArray(r.body.items),r,'200 authenticated GET without Content-Type');
} finally {p.kill(); await new Promise(x=>setTimeout(x,100)); const fs=await import('node:fs');fs.mkdirSync(resolve(root,'evaluation/artifacts'),{recursive:true});fs.writeFileSync(resolve(root,'evaluation/artifacts/channel-contract-results.json'),JSON.stringify(out,null,2))}; console.table(out); if(out.some(x=>x.status!=='PASS'))process.exitCode=1;
