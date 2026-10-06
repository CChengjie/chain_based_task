#!/usr/bin/env python3
"""Exercise the real runner wait functions against an actual exited Docker process."""
import json,os,subprocess,tempfile,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
RUNNER=ROOT/'compressed-chains/06_FED-CUMULATIVE/evaluation/run.sh'
def main():
 name='srs-terminal-probe-'+uuid.uuid4().hex[:12]
 try:
  started=subprocess.run(['docker','run','--detach','--name',name,'--network','none','python:3.12-alpine','python','-c','raise SystemExit(2)'],capture_output=True,text=True,timeout=30)
  if started.returncode:raise RuntimeError('owned process fixture did not start')
  cid=started.stdout.strip()
  deadline=time.monotonic()+10
  while time.monotonic()<deadline:
   state=subprocess.check_output(['docker','inspect','--format','{{.State.Status}} {{.State.ExitCode}}',cid],text=True).strip()
   if state=='exited 2':break
   time.sleep(.1)
  else:raise RuntimeError('real owned process never reached nonzero exited state')
  source=RUNNER.read_text();begin=source.index('  application_process_terminal() {');end=source.index('  if ! wait_ready;',begin)
  functions=source[begin:end]
  with tempfile.TemporaryDirectory() as temporary:
   path=Path(temporary);manifest=path/'manifest.json';manifest.write_text(json.dumps({'health_path':'/healthz','readiness_path':'/healthz'}))
   env={**os.environ,'PROBE_CONTAINER':cid,'PROBE_WORK':temporary,'PROBE_MANIFEST':str(manifest),'EVAL_STARTUP_TIMEOUT':'120'}
   prefix='''set -e
app_service=application
work_dir="$PROBE_WORK"
MANIFEST_FILE="$PROBE_MANIFEST"
port=1
compose_run() { printf '%s\n' "$PROBE_CONTAINER"; }
'''
   for function in ['wait_transport','wait_readiness']:
    tick=time.monotonic()
    result=subprocess.run(['bash','-c',prefix+functions+'\n'+function],env=env,capture_output=True,text=True,timeout=8)
    elapsed=time.monotonic()-tick
    if result.returncode!=1 or elapsed>=5:raise AssertionError(f'{function}: did not stop for actual exited process within 5 seconds')
    print(json.dumps({'probe':function,'process_status':'exited','process_exit':2,'configured_wait_seconds':120,'elapsed_seconds':round(elapsed,3),'passed':True}))
 finally:
  subprocess.run(['docker','rm','--force',name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=15)
if __name__=='__main__':main()
