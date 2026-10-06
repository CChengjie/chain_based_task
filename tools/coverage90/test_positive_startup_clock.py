#!/usr/bin/env python3
import argparse,json,os,shutil,subprocess,tempfile,time
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('--evaluation', type=Path, required=True)
parser.add_argument('--runner', type=Path)
args=parser.parse_args()
EVAL=args.evaluation.resolve()
RUN=args.runner or EVAL/'run.sh'
source=RUN.read_text(); function=source[source.index('  run_startup_variant() {'):source.index('  run_log_scan() {')]
DOCKER='''#!/usr/bin/env python3
import json,os,sys
from pathlib import Path
a=sys.argv[1:];root=Path(os.environ['PROBE_ROOT'])
if a[0]=='inspect':
 print('running' if '.Status' in a[2] else '0');sys.exit()
if 'config' in a: print((root/'source.json').read_text());sys.exit()
if 'up' in a:
 f=Path(a[a.index('--file')+1]);c=json.loads(f.read_text());(root/'up.json').write_text(json.dumps(c));
 events=(root/'events').read_text();assert events.strip()=='stopped',events
 print('created');sys.exit()
raise SystemExit('unexpected docker call '+repr(a))
'''
HARNESS='''set -e
EVAL_ROOT="$PROBE_ROOT/eval"
work_dir="$PROBE_ROOT/work"
evidence_dir="$PROBE_ROOT/evidence"
requests_dir="$PROBE_ROOT/requests"
project=owned-clock-probe
sequence=1
current_case=positive-variant
app_service=application
runtime_mode=source
generated_compose=false
compose_file="$PROBE_ROOT/work/base.json"
runtime_source_compose_file="$PROBE_ROOT/source.json"
port=18080
HTTP_ADDR=:8080
initial_benchmark_now=2030-01-01T00:00:00Z
benchmark_clock_origin="$PROBE_ORIGIN"
first_failure=
first_failure_reason=
expand_runtime_value() { printf '%s' "$1"; }
direct_image_container_port() { printf '%s' "${1##*:}"; }
redact() { cat; }
wait_transport() { return 0; }
wait_readiness() { return 0; }
note_failure() { printf '%s\\n' "$*" >> "$PROBE_ROOT/failure"; }
compose_run() {
 case "$1" in
 rm) printf 'stopped\\n' >> "$PROBE_ROOT/events" ;;
 ps) printf 'owned-container\\n' ;;
 logs) printf 'startup probe\\n' ;;
 *) return 2 ;;
 esac
}
sleep() { :; }
'''
passed=[]
for name,override,failure in [('alternate-port',None,False),('explicit-empty','',False),('explicit-malformed','nonsense',False),('explicit-rollback','2000-01-01T00:00:00Z',False),('helper-error',None,True)]:
 with tempfile.TemporaryDirectory() as temp:
  root=Path(temp)
  for p in ['bin','work','evidence','requests','eval/runtime']: (root/p).mkdir(parents=True)
  for name2 in ['compose_clock.py','prepare_startup_variant.py']: shutil.copy2(EVAL/'runtime'/name2,root/'eval/runtime'/name2)
  (root/'eval/runtime/prepare_compose.py').write_text('import shutil,sys\nshutil.copyfile(sys.argv[1],sys.argv[2])\n')
  if failure: (root/'eval/runtime/compose_clock.py').write_text('raise SystemExit(42)\n')
  config={'services':{'application':{'environment':{'BENCHMARK_NOW':'2030-01-01T00:00:00Z'},'ports':[{'published':18080,'target':8080}]}}}
  for dest in ['source.json','work/base.json']: (root/dest).write_text(json.dumps(config))
  docker=root/'bin/docker';docker.write_text(DOCKER);docker.chmod(0o755)
  step={'environment':{'HTTP_ADDR':':8099'},'expect_exit':'zero'}
  if override is not None: step['environment']['BENCHMARK_NOW']=override
  origin=time.clock_gettime(time.CLOCK_MONOTONIC)-20
  script=HARNESS+function+'\nset +e\nif run_startup_variant "$PROBE_STEP"; then rc=0; else rc=$?; fi\nprintf "%s %s\\n" "$rc" "$last_process_state" > "$PROBE_ROOT/result"\n'
  script_file=root/'probe.sh';script_file.write_text(script)
  env={**os.environ,'PATH':str(root/'bin')+':'+os.environ['PATH'],'PROBE_ROOT':str(root),'PROBE_ORIGIN':str(origin),'PROBE_STEP':json.dumps(step)}
  res=subprocess.run(['bash',str(script_file)],env=env,capture_output=True,text=True,timeout=15)
  assert res.returncode==0,(name,res.stdout,res.stderr)
  if failure:
   assert not (root/'up.json').exists()
   assert (root/'result').read_text().strip()=='1 fixture_clock_failed'
   assert 'fixture.clock' in (root/'failure').read_text()
  else:
   deployed=json.loads((root/'up.json').read_text())['services']['application']
   assert deployed['ports'][0]['target']==8099
   value=deployed['environment']['BENCHMARK_NOW']
   if override is not None: assert value==override,(name,value)
   else:
    assert value>'2030-01-01T00:00:19Z',value
    observations=[json.loads(x) for x in (root/'evidence/business-clock-observations.jsonl').read_text().splitlines()]
    assert len(observations)==1 and observations[0]['value']==value
   assert json.loads((root/'source.json').read_text())==config
  passed.append(name)
print(json.dumps({'actual_runner_function':True,'actual_clock_helper':True,'passed':passed}))
