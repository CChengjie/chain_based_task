#!/usr/bin/env python3
"""Run inherited public API probes against isolated temporary product variants."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
E=Path(__file__).resolve().parents[1]
TASK=E.parent
PROBE_SOURCE=E/'runtime/semantic_matrix.py'
PROBE_MODE='semantic'
CALIBRATOR_SOURCE=Path(__file__).resolve()
sys.path.insert(0,str(E/'runtime'))
from semantic_matrix import Matrix
from semantic_matrix import Client
from evaluator_source import snapshot as evaluator_snapshot

sys.path.insert(0,str(E/'runtime/foundation/sys-body'))
from runtime_fixture import start_services, stop_services


def free_port():
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0));return sock.getsockname()[1]

VARIANTS={
 'positive':('05_fnd05.go','',''),
 'wrong-status-label':('05_fnd05.go','"label": label,','"label": "wrong label",'),
 'duplicate-status':('05_fnd05.go','"RESOLVED", "CLOSED", "REOPENED"','"RESOLVED", "CLOSED", "CLOSED"'),
 'unknown-help-success':('sys_content.go','apiError(w, 404, "NOT_FOUND", "published record not found", false)','apiError(w, 200, "NOT_FOUND", "published record not found", false)'),
 'missing-language-error-code':('11_sys_accounts.go','sysValidationError(w, "language", "REQUIRED")','sysValidationError(w, "language", "INVALID_VALUE")'),
 'unsupported-language-error-code':('11_sys_accounts.go','sysValidationError(w, "language", "INVALID_VALUE")','sysValidationError(w, "language", "REQUIRED")'),
}

def product_hashes(root):
 return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and '.git' not in p.parts}


def execute_probe(base,context):
 return Matrix(base,context).run()


def run(name,output):
 folder=output/name;folder.mkdir()
 project='c311-eval-data-public-api-'+str(os.getpid())+'-'+name[:14]
 network=project+'-net'
 env=os.environ.copy()
 for line in (TASK/'runtime/compose.env').read_text().splitlines():
  if line and not line.startswith('#') and '=' in line:
   k,v=line.split('=',1);env[k]=v
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 env.update(APP_PORT=str(port),APP_BASE_URL=f'http://127.0.0.1:{port}',CITY_NETWORK=network)
 started=time.monotonic()
 result={'schema':'sys-public-calibration-v2','variant':name,'status':'INFRA_ERROR','probe_results':{},'probe_sha256':hashlib.sha256(PROBE_SOURCE.read_bytes()).hexdigest(),'calibrator_sha256':hashlib.sha256(CALIBRATOR_SOURCE.read_bytes()).hexdigest(),'harness_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 evaluator_before=evaluator_snapshot(E)
 (folder/'evaluator-source.json').write_text(json.dumps(evaluator_before,sort_keys=True,indent=2)+'\n')
 result['evaluator_source_sha256']=evaluator_before['tree_sha256']
 with tempfile.TemporaryDirectory(prefix='sys-public-api-calibration-') as temp:
  product=Path(temp)/'customer-system';shutil.copytree(TASK/'ref-answer/customer-system',product)
  result['original_product_hashes']=product_hashes(product)
  filename,old,new=VARIANTS[name];source=product/'cmd/app'/filename;original=source.read_text()
  if old and (original.count(old)!=1 if name!='unsupported-language-error-code' else original.count(old)!=2):raise ValueError('mutation location ambiguous: '+name)
  changed=original.replace(old,new) if old else original;source.write_text(changed)
  result['variant_product_hashes']=product_hashes(product)
  for key,manifest_name in (('original_product_hashes','reference-tree.json'),('variant_product_hashes','variant-tree.json')):
   (folder/manifest_name).write_text(json.dumps(result[key],sort_keys=True,indent=2)+'\n')
  result['mutation_file']='cmd/app/'+filename
  result['original_module_sha256']=hashlib.sha256(original.encode()).hexdigest()
  result['variant_module_sha256']=hashlib.sha256(changed.encode()).hexdigest()
  (folder/'mutation.json').write_text(json.dumps({'before':old,'after':new},indent=2)+'\n')
  result['mutation_sha256']=hashlib.sha256((folder/'mutation.json').read_bytes()).hexdigest()
  compose=['docker','compose','--project-name',project,'--file',str(product/'docker-compose.yml')]
  def command(args,log,timeout=600):
   with (folder/log).open('w') as f:subprocess.run(args,env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=timeout)
  fixture=None
  try:
   command(['docker','network','create',network],'network.log',30)
   fixture=start_services(TASK,network,env,project,free_port)
   shutil.copyfile(Path(fixture['fixture_root'])/'startup.log',folder/'city-startup.log')
   command(compose+['up','--build','-d'],'build.log')
   client=Client(env['APP_BASE_URL']);deadline=time.monotonic()+120
   while time.monotonic()<deadline:
    try:
     if client.request('/healthz')[0]==200:break
    except OSError:pass
    time.sleep(1)
   else:raise RuntimeError('readiness timeout')
   for mode in (PROBE_MODE,):
    receipt=execute_probe(env['APP_BASE_URL'],{'env':env,'compose':compose,'candidate':str(product),'network':network,**fixture})
    (folder/(mode+'.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    result['probe_results'][mode]={'status':receipt['status'].upper(),'sha256':hashlib.sha256((folder/(mode+'.json')).read_bytes()).hexdigest(),'checks':len(receipt['checks']),'failed':[c['id'] for c in receipt['checks'] if c.get('status')=='FAIL' or c.get('pass') is False],'coverage_gaps':receipt.get('coverage_gaps',[])}
    print(name,mode,receipt['status'],'checks',len(receipt['checks']),'failures',len(result['probe_results'][mode]['failed']),flush=True)
   statuses=[v['status'] for v in result['probe_results'].values()]
   result['status']='INFRA_ERROR' if 'INFRA_ERROR' in statuses else ('PASS' if all(s=='PASS' for s in statuses) else 'FAIL') if name=='positive' else 'DETECTED' if 'FAIL' in statuses else 'NOT_DETECTED'
  except Exception as error:result['error']=type(error).__name__+': isolated build/launch/probe incomplete'
  finally:
   try:command(compose+['logs','--no-color'],'application.log',30)
   except Exception:pass
   command(compose+['down','--volumes','--remove-orphans'],'cleanup.log',60)
   if fixture:stop_services(fixture,env)
   command(['docker','network','rm',network],'network-cleanup.log',30)
   result['cleanup']={'compose':True,'network':True}
   result['evaluator_unchanged']=evaluator_snapshot(E)==evaluator_before
   result['reference_unchanged']=product_hashes(TASK/'ref-answer/customer-system')==result['original_product_hashes']
   if not result['evaluator_unchanged'] or not result['reference_unchanged']:result['status']='INFRA_ERROR'
   result['seconds']=round(time.monotonic()-started,3)
   (folder/'results.json').write_text(json.dumps(result,indent=2)+'\n')
   print(json.dumps({k:result[k] for k in ('variant','status','seconds','cleanup')}),flush=True)
 return result


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True,type=Path);p.add_argument('--variants',nargs='+',choices=VARIANTS,default=list(VARIANTS));a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 shutil.copyfile(E/'runtime/semantic_matrix.py',a.output/'executed-probe.py')
 shutil.copyfile(CALIBRATOR_SOURCE,a.output/'executed-calibrator.py')
 shutil.copyfile(Path(__file__),a.output/'executed-harness.py')
 results=[run(name,a.output) for name in a.variants]
 (a.output/'results.json').write_text(json.dumps({'results':results,'certifies_contracts':False},indent=2)+'\n')
 return 0 if all(r['status'] in ('PASS','DETECTED') for r in results) else 1
if __name__=='__main__':raise SystemExit(main())
