import sys, os, json, time, subprocess, traceback, hashlib
from pathlib import Path
ROOT=Path('/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE')
sys.path.insert(0,str(ROOT/'evaluation/runtime/foundation/sys-body'))
import evaluate as ev
import external_cases as ec
import runtime_fixture as rf
EVIDENCE=ROOT/'evaluation/review'/('identity-city-'+time.strftime('%Y%m%dT%H%M%S'))
EVIDENCE.mkdir()
project='sys-identity-check-'+str(os.getpid())
network=project+'-net'
env=os.environ.copy()
for line in (ROOT/'runtime/compose.env').read_text().splitlines():
 if line and not line.startswith('#') and '=' in line:
  k,v=line.split('=',1);env[k]=v
port=ev.free_port()
env.update(APP_PORT=str(port), APP_BASE_URL=f'http://127.0.0.1:{port}',CITY_NETWORK=network)
compose=['docker','compose','--project-name',project,'--env-file',str(ROOT/'runtime/compose.env'),'-f',str(ROOT/'ref-answer/customer-system/docker-compose.yml')]
fixture=None
results=[]
print('evidence:',EVIDENCE,flush=True)
print('project:',project,flush=True)
def run(args,log,timeout=600):
 with (EVIDENCE/log).open('w') as f:
  subprocess.run(args,env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=timeout)
try:
 run(['docker','network','create',network],'network-create.log',30)
 print('starting City services',flush=True)
 fixture=rf.start_services(ROOT,network,env,project,ev.free_port)
 print('building candidate and launching application',flush=True)
 run(compose+['up','--build','-d'],'build-launch.log')
 client=ev.Client(env['APP_BASE_URL'])
 deadline=time.monotonic()+120
 while time.monotonic()<deadline:
  try:
   if client.request('GET','/healthz')[0]==200:break
  except Exception:pass
  time.sleep(1)
 else:raise RuntimeError('health timeout')
 context={'client':client,'env':env,**fixture}
 for name in ('oidc_success','oidc_unverified','oidc_link','oidc_constituent','saml_success','saml_missing_claim','saml_tampered_signature','identity_outage'):
  begin=time.monotonic()
  try:
   getattr(ec,name)(context)
   result={'case':name,'status':'PASS'}
  except Exception as exc:
   result={'case':name,'status':'FAIL','error':ev.redact(str(exc),context),'error_type':type(exc).__name__}
  result['seconds']=round(time.monotonic()-begin,3)
  results.append(result);print(json.dumps(result),flush=True)
 (EVIDENCE/'results.json').write_text(json.dumps({'status':'PASS' if all(x['status']=='PASS' for x in results) else 'FAIL','cases':results},indent=2)+'\n')
finally:
 try:run(compose+['logs','--no-color'],'application.log',30)
 except Exception:pass
 print('cleaning isolated resources',flush=True)
 ev.cleanup(compose,network,env,fixture)
 print('done',flush=True)
