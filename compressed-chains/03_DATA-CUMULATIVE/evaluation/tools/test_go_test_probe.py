import importlib.util
import contextlib
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

path = Path(__file__).resolve().parents[1]/'runtime/go_test_probe.py'
spec = importlib.util.spec_from_file_location('probe', path)
probe = importlib.util.module_from_spec(spec); spec.loader.exec_module(probe)

class Tests(unittest.TestCase):
    def test_candidate_shell_is_never_executed(self):
        result = probe.probe(Path('/not-read'), {'parse_ok':True,'document':{'test_command':'go test ./...; touch /owned'}}, Path('/not-created'))
        self.assertFalse(result['test_command_supported'])

    def test_test_container_has_no_network_or_writable_source(self):
        command = probe.container_command('/candidate', '/modules', False)
        self.assertEqual(command[command.index('--network')+1], 'none')
        self.assertIn('type=bind,src=/candidate,dst=/src,readonly', command)
        self.assertIn('type=bind,src=/modules,dst=/go/pkg/mod,readonly', command)
        self.assertIn('--read-only', command)
        self.assertIn('--memory', command)
        self.assertEqual(command[-5:], ['go','test','-json','-count=1','./...'])

    def test_skip_does_not_count_as_test_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            events = Path(directory)/'events'
            events.write_text('{"Test":"TestDatabase","Action":"skip"}\n{"Action":"pass"}\n')
            self.assertEqual(probe.inspect_test_events(events), {'passed_tests':0,'failed_tests':0,'skipped_tests':1})

    def test_dependency_timeout_retains_attempt_and_never_runs_tests(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root/'go.mod').write_text('module example\n')
            clock = [0.0]
            def run(args, log, timeout, **kwargs):
                self.assertEqual(args[-3:], ['go', 'mod', 'download'])
                self.assertEqual(timeout, 180)
                log.write_text('')
                clock[0] = 180.0
                return 'timeout', None
            output = io.StringIO()
            with mock.patch.object(probe, 'run_container', side_effect=run) as launch, \
                    mock.patch.object(probe.time, 'monotonic', side_effect=lambda: clock[0]), \
                    contextlib.redirect_stderr(output):
                result = probe.probe(root, {'parse_ok':True, 'document':{'test_command':'go test ./...'}}, root/'logs')
            self.assertEqual(launch.call_count, 1)
            self.assertEqual(result['test_status'], 'dependency_error')
            self.assertEqual(result['dependency_status'], 'timeout')
            self.assertFalse(result['run_ok'])
            self.assertFalse(result['tests_executed'])
            self.assertEqual(result['dependency_attempts'], [
                {'attempt':1, 'status':'timeout', 'exit_code':None, 'elapsed_seconds':180.0,
                 'timeout_seconds':180.0, 'log':'dependencies-attempt-1.log'}])
            self.assertIn('dependencies attempt 1 started', output.getvalue())
            self.assertIn('dependencies attempt 1 timeout', output.getvalue())

    def test_success_keeps_preparation_distinct_from_product_test_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root/'go.mod').write_text('module example\n')
            clock = [0.0]
            def run(args, log, timeout, **kwargs):
                if args[-3:] == ['go', 'mod', 'download']:
                    log.write_text(''); clock[0] += 2
                    return 'passed', 0
                self.assertEqual(timeout, 240)
                log.write_text('{"Test":"TestBehavior","Action":"fail"}\n')
                clock[0] += 3
                return 'failed', 1
            with mock.patch.object(probe, 'run_container', side_effect=run), \
                    mock.patch.object(probe.time, 'monotonic', side_effect=lambda: clock[0]), \
                    contextlib.redirect_stderr(io.StringIO()):
                result = probe.probe(root, {'parse_ok':True, 'document':{'test_command':'go test ./...'}}, root/'logs')
            self.assertEqual(result['dependency_status'], 'passed')
            self.assertEqual(result['test_status'], 'failed')
            self.assertEqual(result['test_elapsed_seconds'], 3.0)
            self.assertEqual(result['test_timeout_seconds'], 240)
            self.assertEqual(result['failed_tests'], 1)
            self.assertTrue(result['tests_executed'])
            self.assertFalse(result['run_ok'])

    def test_silent_wait_emits_bounded_progress_without_candidate_data(self):
        done = mock.Mock()
        done.wait.side_effect = [False, True]
        output = io.StringIO()
        with mock.patch.object(probe.time, 'monotonic', return_value=30.0), contextlib.redirect_stderr(output):
            probe.wait_progress(done, 'dependencies attempt 1', 0.0, 180)
        self.assertEqual(done.wait.call_args_list, [mock.call(30), mock.call(30)])
        self.assertIn('dependencies attempt 1 waiting; elapsed 30s; wait limit 180s', output.getvalue())

    def test_wait_timeout_keeps_budget_and_removes_only_its_container(self):
        calls = []
        def run(args, **kwargs):
            calls.append((args, kwargs.get('timeout')))
            if args == ['docker', 'run', '-d']:
                return subprocess.CompletedProcess(args, 0, 'owned-probe-id\n', '')
            if args == ['docker', 'wait', 'owned-probe-id']:
                raise subprocess.TimeoutExpired(args, kwargs['timeout'])
            return subprocess.CompletedProcess(args, 0, '', '')
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(probe.subprocess, 'run', side_effect=run):
            result = probe.run_container(['docker', 'run', '-d'], Path(directory)/'output.log', 17,
                                         phase='dependencies attempt 1')
        self.assertEqual(result, ('timeout', None))
        self.assertEqual(calls, [(['docker', 'run', '-d'], 45),
                                 (['docker', 'wait', 'owned-probe-id'], 17),
                                 (['docker', 'logs', 'owned-probe-id'], 30),
                                 (['docker', 'rm', '-f', 'owned-probe-id'], 30)])

if __name__=='__main__': unittest.main()
