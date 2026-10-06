#!/usr/bin/env python3
"""Real process regressions for ordinary/release timeout and signal forwarding."""
import json,os,signal,subprocess,tempfile,time,unittest
from pathlib import Path
SOURCE=(Path(__file__).resolve().parent.parent/'run.sh').read_text()
WATCHDOG='run_single_with_timeout() {'+SOURCE.split('run_single_with_timeout() {',1)[1].split('\nif [[ "$MODE" == release ]]',1)[0]
INTERRUPT='  interrupted_cleanup() {'+SOURCE.split('  interrupted_cleanup() {',1)[1].split('\n\n  record_lifecycle()',1)[0]
BODY='''single_run() (
  cleanup_running=false
  failure_priority=0
  cases_completed=true
  cleanup() {
    [[ "$cleanup_running" == false ]] || return 0
    cleanup_running=true
    printf '%s' "$cases_completed" > "$release_evidence_root/cases-completed"
    printf '%s' "$first_failure" > "$release_evidence_root/failure"
    printf started > "$release_evidence_root/cleanup-start"
    sleep 1
    printf finished > "$release_evidence_root/cleanup-finish"
    exit 20
  }
'''+INTERRUPT+'''
  python3 -c 'import os,signal,time; signal.signal(signal.SIGTERM,signal.SIG_IGN); print(os.getpid(),flush=True); time.sleep(60)' > "$release_evidence_root/stubborn-pid" &
  printf ready > "$release_evidence_root/ready"
  wait
)
'''
class Tests(unittest.TestCase):
 def script(self,base,body=BODY,variables='EVAL_RUN_TIMEOUT=120\nEVAL_WATCHDOG_GRACE=4'):
  p=base/'probe.sh';p.write_text('set -u\nrelease_evidence_root='+repr(str(base))+'\n'+variables+'\n'+body+'\n'+WATCHDOG+'\nrun_single_with_timeout candidate candidate\n');return p
 def wait_ready(self,base,process):
  deadline=time.monotonic()+3
  while time.monotonic()<deadline:
   if (base/'ready').exists() and (base/'stubborn-pid').exists() and (base/'stubborn-pid').read_text().strip():return
   if process.poll() is not None:raise AssertionError('probe exited before ready')
   time.sleep(.02)
  raise AssertionError('probe not ready')
 def check_descendant_gone(self,base):
  pid=int((base/'stubborn-pid').read_text());state=subprocess.run(['ps','-o','stat=','-p',str(pid)],capture_output=True,text=True).stdout.strip()
  self.assertTrue(not state or state.startswith('Z'),f'descendant survived: {state}')
 def test_success_and_candidate_failure_exit_codes(self):
  for status in [0,7,11,20]:
   with tempfile.TemporaryDirectory() as d:
    p=self.script(Path(d),body='single_run() { return '+str(status)+'; }')
    r=subprocess.run(['bash',str(p)],capture_output=True,text=True,timeout=5);self.assertEqual(r.returncode,status,r.stderr)
 def test_timeout_completes_cleanup_without_promoting_unexecuted_assertions(self):
  with tempfile.TemporaryDirectory() as d:
   base=Path(d);p=self.script(base,variables='EVAL_RUN_TIMEOUT=1\nEVAL_WATCHDOG_GRACE=4')
   tick=time.monotonic();r=subprocess.run(['bash',str(p)],capture_output=True,text=True,timeout=10)
   self.assertEqual(r.returncode,124,r.stderr);self.assertEqual((base/'cleanup-finish').read_text(),'finished')
   self.assertEqual((base/'cases-completed').read_text(),'false');self.assertEqual((base/'failure').read_text(),'evaluator.interrupted')
   self.assertLess(time.monotonic()-tick,8);self.check_descendant_gone(base)
 def test_term_and_int_to_outer_shell_reach_owned_descendants_only(self):
  unrelated=subprocess.Popen(['sleep','30'])
  try:
   for sig,status in [(signal.SIGTERM,143),(signal.SIGINT,130)]:
    with tempfile.TemporaryDirectory() as d:
     base=Path(d);p=self.script(base);process=subprocess.Popen(['bash',str(p)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
     self.wait_ready(base,process);tick=time.monotonic();process.send_signal(sig);out,err=process.communicate(timeout=10)
     self.assertEqual(process.returncode,status,err);self.assertEqual((base/'cleanup-finish').read_text(),'finished')
     self.assertEqual((base/'cases-completed').read_text(),'false');self.assertLess(time.monotonic()-tick,8);self.check_descendant_gone(base)
     self.assertIsNone(unrelated.poll(),'unrelated process killed')
  finally:unrelated.terminate();unrelated.wait(timeout=5)
 def test_well_behaved_cleanup_does_not_wait_full_zombie_grace(self):
  body='''single_run() ( trap 'sleep 1; exit 20' TERM; printf ready > "$release_evidence_root/ready"; sleep 30 & wait )'''
  with tempfile.TemporaryDirectory() as d:
   base=Path(d);p=self.script(base,body=body,variables='EVAL_RUN_TIMEOUT=1\nEVAL_WATCHDOG_GRACE=7')
   tick=time.monotonic();r=subprocess.run(['bash',str(p)],capture_output=True,text=True,timeout=10)
   self.assertEqual(r.returncode,124,r.stderr);self.assertLess(time.monotonic()-tick,5)
if __name__=='__main__':unittest.main()
