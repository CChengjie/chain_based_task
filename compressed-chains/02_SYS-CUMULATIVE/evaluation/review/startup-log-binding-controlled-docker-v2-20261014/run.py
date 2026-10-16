import hashlib,json,os,shlex,shutil,subprocess,tempfile,time,uuid
from pathlib import Path

E=Path.cwd();OUT=Path(__file__).parent
RUNNER=(E/'run.sh').read_text();DIGEST=hashlib.sha256(RUNNER.encode()).hexdigest()
def function(name):
 start=RUNNER.index('  '+name+'() {');end=RUNNER.index('\n  }\n',start)+5
 return RUNNER[start:end]
REAL_DOCKER=shutil.which('docker')
PRODUCT='''import json,sys,time
mode=sys.argv[1]
print(json.dumps({'event':'config_invalid','input':'TEST_INPUT',**({'unsafe':'synthetic-only-password'} if mode=='leak' else {})}),file=sys.stderr,flush=True)
if mode=='timeout':time.sleep(60)
sys.exit(42 if mode=='reject' else 1)
'''
results=[]
for number,mode in enumerate(('reject','leak','timeout'),1):
 project='c311-eval-output-smoke-'+uuid.uuid4().hex[:10]
 name=project+'-startup-1'
 destination=OUT/mode;destination.mkdir()
 with tempfile.TemporaryDirectory(prefix='sys-startup-output-smoke-') as temporary:
  root=Path(temporary);(root/'bin').mkdir()
  (root/'manifest.json').write_text(json.dumps({'runtime':{'allowed_environment_keys':[]},'health_path':'/healthz'}))
  (root/'compose.json').write_text(json.dumps({'services':{'application':{'environment':{}}}}))
  adapter='''#!/usr/bin/env python3
import os,subprocess,sys
args=sys.argv[1:]
if args and args[0]=='compose':
 name=args[args.index('--name')+1]
 project=args[args.index('--project-name')+1]
 print(' Container '+name+' Creating',file=sys.stderr,flush=True)
 code=subprocess.call([DOCKER,'run','--name',name,'--label','com.docker.compose.project='+project,'--label','com.docker.compose.service=application','--network','none','--read-only','--memory','128m','--pids-limit','32','--cap-drop','ALL','--pull=never','python:3.12-alpine','python3','-u','-c',PRODUCT,MODE])
 sys.exit(47)
os.execv(DOCKER,[DOCKER]+args)
'''.replace('DOCKER',repr(REAL_DOCKER)).replace('PRODUCT',repr(PRODUCT)).replace('MODE',repr(mode))
  (root/'bin/docker').write_text(adapter);(root/'bin/docker').chmod(0o700)
  import socket
  with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
  env={**os.environ,'PATH':str(root/'bin')+':'+os.environ['PATH'],'EVAL_VARIANT_TIMEOUT':'2','EVAL_VARIANT_GRACE':'1'}
  env['SYNTHETIC_ASSERTION']=json.dumps({'matcher':{'predicate':'[..|strings]|any(.[];contains("synthetic-only-password"))','expect':'absent'}})
  variables={'work_dir':str(root),'requests_dir':str(root),'project':project,'sequence':'1','app_service':'application',
             'MANIFEST_FILE':str(root/'manifest.json'),'compose_file':str(root/'compose.json'),'runtime_source_compose_file':str(root/'compose.json'),
             'runtime_mode':'compose','port':str(port),'cleanup_status':'0','failure_priority':'0','first_failure':'','first_failure_reason':'',
             'current_case':'synthetic-'+mode,'current_contract':'invariant','last_process_elapsed':'','last_error':''}
  header='\n'.join(key+'='+shlex.quote(value) for key,value in variables.items())+'\n'
  header+='''
expand_runtime_value() { printf '%s' "$1"; }
compose_run() { :; }
redact() { cat; }
register_product_output() { :; }
note_failure() { (( $1 > failure_priority )) && failure_priority=$1; return 0; }
record() { printf '%s' "$2" > "$work_dir/assertion-status"; }
'''
  script=header+function('run_startup_variant')+'\n'+function('assert_log_json')+'''
if run_startup_variant '{"environment":{},"expect_exit":"nonzero"}'; then operation_status=0; else operation_status=$?; fi
assert_log_json synthetic inherited "$SYNTHETIC_ASSERTION" false
jq -n --arg state "$last_process_state" --argjson exit_code "$last_process_exit_code" --argjson rejected "$last_startup_rejected" --argjson priority "$failure_priority" --argjson cleanup "$cleanup_status" --argjson status "$operation_status" --rawfile assertion "$work_dir/assertion-status" '{state:$state,product_exit_code:$exit_code,rejected:$rejected,failure_priority:$priority,cleanup_status:$cleanup,operation_exit_code:$status,secrecy_assertion:$assertion}' > "$work_dir/result.json"
'''
  (destination/'executed.sh').write_text(script)
  try:
   completed=subprocess.run(['/bin/bash','-c',script],env=env,capture_output=True,text=True,timeout=45)
   (destination/'harness.log').write_text(completed.stdout+completed.stderr)
   receipt=json.loads((root/'result.json').read_text())
   for source in root.glob('startup-*'):
    if source.is_file() and source.suffix not in ('.env',):shutil.copyfile(source,destination/source.name)
   remaining=subprocess.run([REAL_DOCKER,'inspect',name],capture_output=True,text=True,timeout=10)
   receipt.update(mode=mode,runner_sha256=DIGEST,helper_exit=completed.returncode,container_removed=remaining.returncode!=0)
   expected=(receipt['product_exit_code']==42 and receipt['rejected'] and receipt['secrecy_assertion']=='PASS' and receipt['failure_priority']==0) if mode=='reject' else (receipt['product_exit_code']==1 and receipt['secrecy_assertion']=='FAIL' and receipt['failure_priority']==1) if mode=='leak' else (receipt['state']=='timeout' and not receipt['rejected'] and receipt['failure_priority']==3)
   receipt['status']='PASS' if expected and receipt['container_removed'] and receipt['cleanup_status']==0 else 'FAIL'
   results.append(receipt)
  finally:
   subprocess.run([REAL_DOCKER,'rm','-f',name],capture_output=True,text=True,timeout=15)
  (destination/'result.json').write_text(json.dumps(results[-1],indent=2)+'\n')
(OUT/'results.json').write_text(json.dumps({'status':'PASS' if all(r['status']=='PASS' for r in results) else 'FAIL','runner_unchanged':hashlib.sha256((E/'run.sh').read_bytes()).hexdigest()==DIGEST,'cases':results},indent=2)+'\n')
print(json.dumps({'status':'PASS' if all(r['status']=='PASS' for r in results) else 'FAIL','cases':len(results)}))
