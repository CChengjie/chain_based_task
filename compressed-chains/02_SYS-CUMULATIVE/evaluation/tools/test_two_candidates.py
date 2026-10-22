import copy
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time
import unittest
from unittest.mock import MagicMock, patch

import run_two_candidates as runner

from run_two_candidates import acceptance_checks


class AcceptanceChecksTest(unittest.TestCase):
    def setUp(self):
        self.summary={
            'cleanup_status':0,'candidate_source_unchanged':True,'evaluator_source_unchanged':True,
            'cases':[{'applicable':True,'status':'PASS'}],
            'contracts':[{'coverage':'active','applicability':'applicable','status':'PASS','observed_status':'PASS'}],
            'applicable_assertions':1,'passed_assertions':1,'failed_assertions':0,
            'contract_counts':{'executed':1,'passed':1},
        }

    def test_complete_execution(self):
        self.assertTrue(all(acceptance_checks(self.summary).values()))

    def test_full_scores_do_not_hide_execution_failures(self):
        mutations=[
            {'cleanup_status':None}, {'cleanup_status':False},
            {'evaluator_source_unchanged':False}, {'candidate_source_unchanged':False},
            {'cases':[{'applicable':True,'status':'SKIPPED'}]},
            {'contracts':[{'coverage':'active','status':'PASS','observed_status':'NOT_EVALUATED'}]},
            {'contracts':[]}, {'applicable_assertions':2},
            {'contract_counts':{'executed':0,'passed':0}},
        ]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                summary=copy.deepcopy(self.summary)
                summary.update(status='PASS',score=100,assertion_score=100)
                summary.update(mutation)
                self.assertFalse(all(acceptance_checks(summary).values()))


class InterruptedRunTest(unittest.TestCase):
    def exercise(self, error, *, mac=False, wait_timeout=False):
        directory=tempfile.TemporaryDirectory();self.addCleanup(directory.cleanup)
        output=Path(directory.name)/'rounds'
        child=MagicMock(pid=712345,returncode=-signal.SIGTERM)
        child.poll.return_value=None
        child.wait.side_effect=[subprocess.TimeoutExpired('owned-runner',60),-signal.SIGKILL] if wait_timeout else None
        old_handlers={number:signal.getsignal(number) for number in (signal.SIGINT,signal.SIGTERM)}
        with patch.object(runner.sys,'argv',['run_two_candidates.py','--output',str(output)]), \
             patch.object(runner.sys,'platform','darwin' if mac else 'linux'), \
             patch.object(runner,'frozen_inputs',return_value={'frozen':'hash'}), \
             patch.object(runner.subprocess,'Popen',side_effect=[child,error] if mac else [child]) as popen, \
             patch.object(runner.time,'sleep',side_effect=None if mac else error), \
             patch.object(runner.os,'killpg',side_effect=lambda pid,signum:(_ for _ in ()).throw(ProcessLookupError()) if signum==0 else None) as killpg, \
             patch.dict(runner.os.environ,{},clear=True):
            with self.assertRaises(BaseException):runner.main()
        self.assertTrue(popen.call_args_list[0].kwargs['start_new_session'])
        self.assertEqual(signal.getsignal(signal.SIGINT),old_handlers[signal.SIGINT])
        self.assertEqual(signal.getsignal(signal.SIGTERM),old_handlers[signal.SIGTERM])
        return output,child,killpg

    def test_keyboard_interrupt_terminates_owned_group_waits_and_records_interruption(self):
        output,child,killpg=self.exercise(KeyboardInterrupt())
        self.assertEqual([call.args for call in killpg.call_args_list if call.args[1]],[(child.pid,signal.SIGTERM)])
        self.assertEqual(child.wait.call_count,1)
        self.assertGreater(child.wait.call_args.kwargs['timeout'],0)
        self.assertLessEqual(child.wait.call_args.kwargs['timeout'],60)
        results=json.loads((output/'results.json').read_text())
        self.assertEqual(len(results),1)
        self.assertEqual(results[0]['status'],'INTERRUPTED')
        self.assertIsNone(results[0]['cleanup_status'])
        self.assertTrue(results[0]['runner_cleanup']['process_reaped'])
        self.assertTrue(results[0]['runner_cleanup']['group_exited'])
        self.assertFalse(results[0]['runner_cleanup']['forced_kill'])
        self.assertEqual(json.loads((output/'round-1/interruption.json').read_text()),results[0])

    def test_sigterm_uses_the_same_owned_cleanup(self):
        def terminate(_):
            handler=signal.getsignal(signal.SIGTERM)
            self.assertTrue(callable(handler),'wrapper must handle SIGTERM')
            handler(signal.SIGTERM,None)
        output,child,killpg=self.exercise(terminate)
        self.assertEqual([call.args for call in killpg.call_args_list if call.args[1]],[(child.pid,signal.SIGTERM)])
        self.assertEqual(child.wait.call_count,1)
        self.assertGreater(child.wait.call_args.kwargs['timeout'],0)
        self.assertLessEqual(child.wait.call_args.kwargs['timeout'],60)
        self.assertEqual(json.loads((output/'results.json').read_text())[0]['signal'],signal.SIGTERM)

    def test_sleep_prevention_failure_does_not_orphan_candidate(self):
        output,child,killpg=self.exercise(OSError('caffeinate unavailable'),mac=True)
        self.assertEqual([call.args for call in killpg.call_args_list if call.args[1]],[(child.pid,signal.SIGTERM)])
        self.assertEqual(child.wait.call_count,1)
        self.assertGreater(child.wait.call_args.kwargs['timeout'],0)
        self.assertLessEqual(child.wait.call_args.kwargs['timeout'],60)
        self.assertEqual(json.loads((output/'results.json').read_text())[0]['status'],'RUNNER_ERROR')

    def test_unresponsive_owned_runner_is_force_stopped_without_claiming_cleanup(self):
        output,child,killpg=self.exercise(KeyboardInterrupt(),wait_timeout=True)
        self.assertEqual([call.args for call in killpg.call_args_list if call.args[1]],[(child.pid,signal.SIGTERM),(child.pid,signal.SIGKILL)])
        self.assertEqual(len(child.wait.call_args_list),2)
        for call,limit in zip(child.wait.call_args_list,(60,10)):
            self.assertGreater(call.kwargs['timeout'],0)
            self.assertLessEqual(call.kwargs['timeout'],limit)
        result=json.loads((output/'results.json').read_text())[0]
        self.assertTrue(result['runner_cleanup']['forced_kill'])
        self.assertIsNone(result['cleanup_status'])


class ProcessSignalSmokeTest(unittest.TestCase):
    def test_cleanup_waits_for_descendant_after_parent_has_exited(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);ready=root/'ready';marker=root/'child-cleaned'
            child_code=("import signal,time,sys;from pathlib import Path;"
                        "signal.signal(signal.SIGTERM,lambda *args:(time.sleep(1),Path(sys.argv[2]).write_text('cleaned'),sys.exit(0)));"
                        "Path(sys.argv[1]).write_text('ready');time.sleep(30)")
            parent_code=("import subprocess,signal,sys,os,time;"
                         "signal.signal(signal.SIGTERM,lambda *args:os._exit(0));"
                         "subprocess.Popen([sys.executable,'-c',sys.argv[1],sys.argv[2],sys.argv[3]]);time.sleep(30)")
            process=subprocess.Popen([runner.sys.executable,'-c',parent_code,child_code,str(ready),str(marker)],start_new_session=True)
            try:
                deadline=time.monotonic()+5
                while not ready.exists() and process.poll() is None and time.monotonic()<deadline:time.sleep(.01)
                self.assertTrue(ready.exists(),'synthetic descendant did not become ready')
                result=runner.stop_candidate(process)
                self.assertTrue(marker.exists(),'stop_candidate returned before descendant cleanup completed')
                self.assertTrue(result['process_reaped'])
                self.assertTrue(result['group_exited'])
                self.assertFalse(result['forced_kill'])
                with self.assertRaises(ProcessLookupError):os.killpg(process.pid,0)
            finally:
                try:os.killpg(process.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                process.wait(timeout=5)

    def test_real_signal_waits_for_owned_shell_cleanup(self):
        # Synthetic shell only: no Docker, candidate, or real lifetime evidence.
        for signum in (signal.SIGINT,signal.SIGTERM):
            with self.subTest(signum=signum),tempfile.TemporaryDirectory() as directory:
                root=Path(directory);evaluation=root/'evaluation';evaluation.mkdir()
                output=root/'results'
                (evaluation/'run.sh').write_text("""#!/usr/bin/env bash
cleanup() {
  wait "$worker" 2>/dev/null || true
  mkdir -p "$EVIDENCE_ROOT/synthetic-candidate"
  echo '{"cleanup_status":0}' > "$EVIDENCE_ROOT/synthetic-candidate/summary.json"
  exit 143
}
trap cleanup TERM
sleep 30 &
worker=$!
printf '%s %s\n' "$$" "$worker" > "$EVIDENCE_ROOT/ready"
wait "$worker"
""")
                code=("import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);"
                      "import run_two_candidates as runner;runner.E=Path(sys.argv[2]);"
                      "runner.TASK=runner.E.parent;runner.frozen_inputs=lambda candidate:{'synthetic':'fixed'};"
                      "sys.platform='linux';sys.argv=['runner','--output',sys.argv[3]];runner.main()")
                env=os.environ.copy()
                for key in ('EVAL_CASE_IDS','C311_BENCHMARK_NOW','EVAL_CLOCK_SCALE'):env.pop(key,None)
                process=subprocess.Popen([runner.sys.executable,'-c',code,str(Path(runner.__file__).parent),str(evaluation),str(output)],
                                         stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env,start_new_session=True)
                owned=[]
                try:
                    deadline=time.monotonic()+5
                    ready=output/'round-1/ready'
                    while not ready.exists() and process.poll() is None and time.monotonic()<deadline:time.sleep(.01)
                    self.assertTrue(ready.exists(),'synthetic runner did not become ready')
                    owned=[int(value) for value in ready.read_text().split()]
                    os.kill(process.pid,signum)
                    stdout,stderr=process.communicate(timeout=10)
                    self.assertNotEqual(process.returncode,0,stdout+stderr)
                    result=json.loads((output/'results.json').read_text())[0]
                    self.assertEqual(result['status'],'INTERRUPTED')
                    self.assertEqual(result['signal'],signum)
                    self.assertEqual(result['cleanup_status'],0)
                    self.assertTrue(result['runner_cleanup']['process_reaped'])
                    self.assertTrue(result['runner_cleanup']['group_exited'])
                    self.assertFalse(result['runner_cleanup']['forced_kill'])
                    self.assertFalse(result['real_lifetimes_complete'])
                    for pid in owned:
                        with self.assertRaises(ProcessLookupError):os.kill(pid,0)
                finally:
                    if process.poll() is None:
                        process.kill();process.wait(timeout=5)
                    if owned:
                        try:os.killpg(owned[0],signal.SIGKILL)
                        except ProcessLookupError:pass


class FrozenInputsTest(unittest.TestCase):
    def test_changed_wrapper_changes_the_frozen_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            task=Path(directory).resolve();evaluation=task/'evaluation';wrapper=evaluation/'tools/run_two_candidates.py'
            for path in (wrapper,evaluation/'run.sh',task/'R/work-order.md',task/'R/contract-dag.yaml',
                         task/'B/constraints.md',task/'B/customer-context.md',task/'B/current-system.md'):
                path.parent.mkdir(parents=True,exist_ok=True);path.write_text('initial')
            (evaluation/'config').mkdir()
            (evaluation/'config/manifest.json').write_text(json.dumps({'evaluator_artifacts_sha256':{}}))
            (task/'input-sources.json').write_text(json.dumps({'normative_work_order':{'path':'R/work-order.md'},'inputs':[]}))
            candidate=task/'ref-answer/customer-system';candidate.mkdir(parents=True)
            with patch.object(runner,'E',evaluation),patch.object(runner,'TASK',task),patch.object(runner,'__file__',str(wrapper)):
                before=runner.frozen_inputs(candidate)
                wrapper.write_text('changed wrapper')
                after=runner.frozen_inputs(candidate)
            self.assertNotEqual(before,after)
            self.assertEqual([name for name in before if before[name]!=after[name]],['evaluation/tools/run_two_candidates.py'])


if __name__=='__main__':
    unittest.main()
