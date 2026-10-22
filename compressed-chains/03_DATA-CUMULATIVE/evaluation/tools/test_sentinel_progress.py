import contextlib
import io
import itertools
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
import sentinel_scan


class SentinelProgressTests(unittest.TestCase):
    def test_long_single_file_scan_reports_only_safe_counts_without_changing_results(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'private-filename-secret.json'
            source.write_text(json.dumps({'debug': 'actual-secret-1234'}))
            outputs = [{'path': str(source), 'source': 'application_log'}]
            values = {'password': 'actual-secret-1234', **{'test' + str(i): 'nonmatching-secret-' + str(i) for i in range(20)}}
            with contextlib.redirect_stderr(io.StringIO()):
                baseline = sentinel_scan.scan(outputs, values, root / 'absent')
            progress = io.StringIO()
            with patch('time.monotonic', side_effect=itertools.count(0, 5)), contextlib.redirect_stderr(progress):
                observed = sentinel_scan.scan(outputs, values, root / 'absent')
            self.assertEqual(observed, baseline)
            self.assertEqual(observed['product_hit_count'], 1)
            lines = progress.getvalue().splitlines()
            self.assertGreaterEqual(len(lines), 3)
            self.assertLess(len(lines), 20)
            self.assertTrue(any('phase=scan ' in line for line in lines))
            for line in lines:
                self.assertRegex(line, r'^\[secrecy\] phase=(scan_start|scan|scan_complete) completed_files=\d+ elapsed=\d+s$')
                self.assertNotIn('actual-secret', line)
                self.assertNotIn('private-filename', line)
            self.assertIn('phase=scan_complete completed_files=1', lines[-1])

    def test_redaction_phase_is_explicit_and_preserves_redaction(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / 'evidence'; evidence.mkdir()
            (root / 'index.jsonl').write_text('')
            (root / 'secrets.json').write_text(json.dumps({'password': 'actual-secret-1234'}))
            source = evidence / 'private-filename-secret.json'
            source.write_text(json.dumps({'debug': 'actual-secret-1234'}))
            output = root / 'scan.json'
            args = ['sentinel_scan.py', '--index', str(root / 'index.jsonl'), '--secrets', str(root / 'secrets.json'),
                    '--evidence', str(evidence), '--output', str(output), '--redact-evidence']
            progress, stdout = io.StringIO(), io.StringIO()
            with patch.object(sys, 'argv', args), contextlib.redirect_stderr(progress), contextlib.redirect_stdout(stdout):
                sentinel_scan.main()
            self.assertEqual(stdout.getvalue(), '')
            self.assertEqual(json.loads(output.read_text())['evidence_hit_count'], 1)
            self.assertNotIn('actual-secret-1234', source.read_text())
            self.assertIn('[REDACTED_RUNTIME_SECRET]', source.read_text())
            self.assertIn('phase=redaction_start completed_files=0', progress.getvalue())
            self.assertIn('phase=redaction_complete completed_files=1', progress.getvalue())
            for line in progress.getvalue().splitlines():
                self.assertRegex(line, r'^\[secrecy\] phase=(scan_start|scan|scan_complete|redaction_start|redaction|redaction_complete) completed_files=\d+ elapsed=\d+s$')


if __name__ == '__main__':
    unittest.main()
