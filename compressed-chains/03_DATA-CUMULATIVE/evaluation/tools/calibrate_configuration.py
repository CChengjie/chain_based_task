#!/usr/bin/env python3
"""Run real targeted configuration mutants through the unchanged candidate runner."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
E=Path(__file__).resolve().parents[1];TASK=E.parent
DIAGNOSTIC='if invalid := validateSYSConfig(); invalid != "" {\n\t\t_ = json.NewEncoder(os.Stderr).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": invalid}'
MUTATIONS={
 'accepts-invalid-sys-input':('12_sys_config.go','if !input.valid(os.Getenv(input.name)) {','if false && !input.valid(os.Getenv(input.name)) {'),
 'wrong-bootstrap-diagnostic':('main.go',DIAGNOSTIC,DIAGNOSTIC.replace('"config_invalid"','"wrong_event"')),
 'bootstrap-leaks-credentials':('main.go',DIAGNOSTIC,DIAGNOSTIC[:-1]+', "unsafe_session": os.Getenv("SESSION_SECRET"), "unsafe_metrics": os.Getenv("HTTP_METRICS_PASSWORD")}'),
}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True,type=Path);p.add_argument('--variants',nargs='+',choices=MUTATIONS,default=list(MUTATIONS));a=p.parse_args();a.output=a.output.resolve();a.output.mkdir(parents=True,exist_ok=False)
 cases=json.loads((E/'config/cases.json').read_text())['cases']
 keys=['session-secret','seed-staff-password','mail-smtp-addr','mail-smtp-username','mail-smtp-password','mail-sender','oidc-issuer-url','oidc-client-id','oidc-client-secret','saml-metadata-url','saml-entity-id']
 selected=[c['id'] for c in cases if c['id'].startswith('config-boundary-') and any(c['id']=='config-boundary-'+key+'-missing' for key in keys)]
 if len(selected)!=11:raise ValueError('expected all eleven SYS missing-input cases')
 results=[]
 for name in a.variants:
  output=a.output/name;output.mkdir();filename,old,new=MUTATIONS[name];started=time.monotonic()
  with tempfile.TemporaryDirectory(prefix='sys-config-calibration-') as tmp:
   candidate=Path(tmp)/'customer-system';shutil.copytree(TASK/'ref-answer/customer-system',candidate)
   source=candidate/'cmd/app'/filename;original=source.read_text()
   if original.count(old)!=1:raise ValueError('ambiguous mutation: '+name)
   changed=original.replace(old,new);source.write_text(changed)
   (output/'mutation.json').write_text(json.dumps({'file':filename,'before':old,'after':new,'original_sha256':hashlib.sha256(original.encode()).hexdigest(),'mutant_sha256':hashlib.sha256(changed.encode()).hexdigest()},indent=2)+'\n')
   env=dict(os.environ,EVAL_CASE_IDS=','.join(selected),EVIDENCE_ROOT=str(output))
   with (output/'runner.log').open('w') as log:
    process=subprocess.run(['bash','./run.sh','--candidate',str(candidate)],cwd=E,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=1200)
   summaries=list(output.glob('*-candidate/summary.json'))
   if len(summaries)!=1:raise ValueError('calibration lacks one actual runner summary: '+name)
   result=json.loads(summaries[0].read_text());entry={'variant':name,'exit_code':process.returncode,'summary':str(summaries[0].relative_to(E)),'status':result.get('status'),'seconds':round(time.monotonic()-started,3)}
   results.append(entry);print(json.dumps(entry),flush=True)
 (a.output/'results.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':main()
