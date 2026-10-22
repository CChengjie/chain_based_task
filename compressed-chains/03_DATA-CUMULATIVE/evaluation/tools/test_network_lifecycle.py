"""Lifecycle segmentation must retain every observed connection attempt."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
import network_probe as probe
import observed_compose as controlled
import subprocess


class NetworkLifecycleTests(unittest.TestCase):
    def test_network_window_finishes_after_all_cases_including_real_lifetimes(self):
        manifest = json.loads((Path(__file__).resolve().parents[1] / 'config/manifest.json').read_text())
        self.assertEqual(manifest['case_order'][-1], 'complete-network-observation')
        self.assertIn('complete-real-time-lifetimes', manifest['case_order'][:-1])

    def segment(self, allowed, number):
        return {'segment': number, 'status': 'PASS' if allowed else 'FAIL',
                'attempts': [{'kind': 'tcp_syn', 'allowed': allowed, 'destination': '192.0.2.1', 'port': 5432}],
                'started_at': number, 'completed_at': number + .5,
                'packet_statistics': {'captured': 1, 'received': 1, 'dropped': 0}}

    def test_finished_segments_preserve_an_earlier_forbidden_attempt(self):
        with tempfile.TemporaryDirectory() as directory:
            state, output = Path(directory) / 'state.json', Path(directory) / 'result.json'
            state.write_text(json.dumps({'gate_opened_at': 1, 'monitor': None,
                                         'segments': [self.segment(False, 1), self.segment(True, 2)],
                                         'transitions': [], 'exclusions': []}))
            with patch.object(probe, 'command', side_effect=AssertionError('completed segments need no stale container inspection')):
                probe.finish(state, output)
            result = json.loads(output.read_text())
            self.assertEqual(result['status'], 'FAIL')
            self.assertEqual(len(result['segments']), 2)
            self.assertEqual(result['checks'][0]['actual']['forbidden_attempts'], 1)
            self.assertEqual(result['checks'][0]['actual']['attempts'], 2)

    def test_incomplete_transition_cannot_finish_as_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            state, output = Path(directory) / 'state.json', Path(directory) / 'result.json'
            state.write_text(json.dumps({'gate_opened_at': 1, 'monitor': None,
                                         'segments': [self.segment(True, 1)],
                                         'pending_transition': {'operation': 'restart'}}))
            with patch.object(probe, 'command', side_effect=AssertionError('pending transition must be rejected first')):
                with self.assertRaises(probe.ProbeError):
                    probe.finish(state, output)

    def state(self, root):
        gate = root / 'gate'; gate.mkdir(); (gate / 'open').touch()
        path = root / 'state.json'
        value = {'project': 'c311-eval-regression', 'compose': str(root / 'compose.json'),
                 'scratch': str(root), 'gate': str(gate), 'monitor': 'old-observer',
                 'container': 'old', 'container_started_at': 'before', 'segments': [],
                 'transitions': [], 'exclusions': []}
        path.write_text(json.dumps(value))
        return path, value

    def test_recreation_covers_shutdown_before_attaching_and_releasing_new_process(self):
        with tempfile.TemporaryDirectory() as directory:
            path, state = self.state(Path(directory)); events = []
            replacement = {'Id': 'new', 'State': {'StartedAt': 'after', 'Running': True},
                           'Config': {'Entrypoint': ['/evaluation-gate/gate', '/app']}}
            def execute(args):
                self.assertFalse((Path(state['gate']) / 'open').exists())
                self.assertEqual(json.loads(path.read_text())['monitor'], 'old-observer')
                events.append('old-process-stops-new-process-waits')
                return subprocess.CompletedProcess(args, 0)
            def close(target, controlled=False):
                self.assertTrue(controlled); events.append('close-old-segment')
                value = json.loads(target.read_text()); value['monitor'] = None
                value['segments'].append(self.segment(True, 1)); target.write_text(json.dumps(value))
            def attach(target):
                self.assertFalse((Path(state['gate']) / 'open').exists())
                events.append('attach-new-before-release')
                value = json.loads(target.read_text()); value['monitor'] = 'new-observer'
                value.update(container='new', container_started_at='after'); target.write_text(json.dumps(value))
                (Path(state['gate']) / 'open').touch()
            with patch.object(probe, 'verify_current'), patch.object(controlled.subprocess, 'run', side_effect=execute), \
                    patch.object(controlled, 'current_application', return_value=replacement), \
                    patch.object(probe, 'close_segment', side_effect=close), patch.object(probe, 'attach', side_effect=attach):
                self.assertEqual(controlled.run(path, ['up', '-d', '--force-recreate', 'application']), 0)
            self.assertEqual(events, ['old-process-stops-new-process-waits', 'close-old-segment', 'attach-new-before-release'])
            result = json.loads(path.read_text())
            self.assertNotIn('pending_transition', result)
            self.assertEqual(len(result['segments']), 1)

    def test_unknown_restart_is_rejected_before_any_controlled_operation(self):
        with tempfile.TemporaryDirectory() as directory:
            path, _ = self.state(Path(directory))
            with patch.object(probe, 'verify_current', side_effect=probe.ProbeError('unknown restart')), \
                    patch.object(controlled.subprocess, 'run') as execute:
                with self.assertRaises(probe.ProbeError):
                    controlled.run(path, ['restart', 'application'])
                execute.assert_not_called()

    def test_signal_does_not_wait_for_exit_or_close_observer(self):
        with tempfile.TemporaryDirectory() as directory:
            path, state = self.state(Path(directory))
            with patch.object(probe, 'verify_current'), \
                    patch.object(controlled.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0)), \
                    patch.object(controlled, 'current_application', side_effect=AssertionError('signal must return asynchronously')), \
                    patch.object(probe, 'close_segment', side_effect=AssertionError('draining remains observed')):
                self.assertEqual(controlled.run(path, ['kill', '-s', 'SIGTERM', 'application']), 0)
            self.assertEqual(json.loads(path.read_text())['monitor'], 'old-observer')
            self.assertFalse((Path(state['gate']) / 'open').exists())

    def test_failed_lifecycle_retains_missing_segment_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path, _ = self.state(Path(directory))
            with patch.object(probe, 'verify_current'), \
                    patch.object(controlled.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1)):
                self.assertEqual(controlled.run(path, ['restart', 'application']), 1)
            with self.assertRaises(probe.ProbeError):
                probe.finish(path, Path(directory) / 'result.json')

    def test_one_off_process_neither_uses_nor_opens_main_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            path, state = self.state(Path(directory))
            (Path(state['gate']) / 'open').unlink()
            Path(state['compose']).write_text(json.dumps({'services': {'application': {
                'entrypoint': ['/evaluation-gate/gate', '/app'], 'volumes': [
                    {'type': 'bind', 'source': state['gate'], 'target': '/evaluation-gate', 'read_only': True}]}}}))
            def execute(args):
                app = json.loads(Path(args[5]).read_text())['services']['application']
                self.assertEqual(app['entrypoint'], ['/app']); self.assertEqual(app['volumes'], [])
                self.assertFalse((Path(state['gate']) / 'open').exists())
                return subprocess.CompletedProcess(args, 0)
            with patch.object(controlled.subprocess, 'run', side_effect=execute):
                self.assertEqual(controlled.run(path, ['run', '--rm', 'application', 'version']), 0)
            self.assertEqual(json.loads(path.read_text())['monitor'], 'old-observer')

    def test_cleanup_does_not_certify_or_block_real_compose_down(self):
        with tempfile.TemporaryDirectory() as directory:
            path, state = self.state(Path(directory))
            state.update(cleanup=True, pending_transition={'operation': 'restart'})
            path.write_text(json.dumps(state))
            with patch.object(controlled.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0)) as execute, \
                    patch.object(probe, 'verify_current', side_effect=AssertionError('cleanup is not certification')):
                self.assertEqual(controlled.run(path, ['down', '--volumes']), 0)
                self.assertEqual(execute.call_args.args[0][-2:], ['down', '--volumes'])
            with self.assertRaises(probe.ProbeError):
                probe.finish(path, Path(directory) / 'result.json')

    def test_gate_keeps_entrypoint_and_default_command_separate(self):
        image = {'Entrypoint': ['/app'], 'Cmd': ['serve']}
        for supplied, entry, cmd in [({}, ['/app'], ['serve']),
                                    ({'entrypoint': [], 'command': ['/app', 'serve']}, [], ['/app', 'serve']),
                                    ({'entrypoint': ['/custom']}, ['/custom'], []),
                                    ({'entrypoint': None, 'command': None}, ['/app'], ['serve'])]:
            with self.subTest(supplied=supplied), tempfile.TemporaryDirectory() as directory:
                root = Path(directory); compose = root / 'compose.json'; state = root / 'state.json'
                compose.write_text(json.dumps({'services': {'application': {'image': 'candidate', **supplied}}}))
                def docker(args, timeout=45):
                    if args[1:3] == ['image', 'inspect']:
                        return json.dumps([{'Config': image}])
                    if args[1] == 'compose':
                        return 'candidate'
                    if args[1] == 'create':
                        return 'gate-copy'
                    if args[1] == 'cp':
                        Path(args[3]).write_bytes(b'gate')
                    return ''
                env = {'DATABASE_URL': 'postgresql://postgresql:5432/db', 'OIDC_ISSUER_URL': 'http://identity:8080',
                       'SAML_METADATA_URL': 'http://identity:8080', 'MAIL_SMTP_ADDR': 'mail:2525'}
                with patch.object(probe, 'command', side_effect=docker):
                    probe.prepare(compose, 'c311-eval-regression', state, env)
                gated = json.loads(compose.read_text())['services']['application']
                self.assertEqual(gated['entrypoint'], ['/evaluation-gate/gate'] + entry)
                self.assertEqual(gated['command'], cmd)
                ungated = controlled.ungated_compose(compose)['services']['application']
                self.assertEqual(ungated['entrypoint'], entry)
                self.assertEqual(ungated['command'], cmd)


if __name__ == '__main__':
    unittest.main()
