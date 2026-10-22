"""Exercise the runner's unavailable-probe branch and real JSON recorder."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProbeErrorContextTests(unittest.TestCase):
    def test_unavailable_probe_records_each_own_matcher_without_previous_context(self):
        runner = (ROOT / 'run.sh').read_text()
        record = 'record() {' + runner.split('  record() {', 1)[1].split('\n\n\n  http_request()', 1)[0]
        branch = runner.split('            infra_error|error|unsupported)', 1)[1].split('            *)', 1)[0].rsplit(';;', 1)[0]
        assertions = [{'id': 'first', 'contract': 'invariant', 'matcher': {'predicate': '.checks | length > 0'}},
                      {'id': 'second', 'contract': 'invariant', 'matcher': {'predicate': '.status == "PASS"'}}]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'contracts.json').write_text('{"nodes":[]}')
            (root / 'assertion-contract-map.json').write_text('{}')
            script = '''set -e
work_dir="$1"; CONTRACT_EVALUATORS_FILE="$1/contracts.json"; assertions_file="$1/assertions.jsonl"
step="$2"; id=probe-case; stage=observations; current_case=probe-case; last_request_file=probe-receipt.json
current_matcher='{"predicate":"stale previous predicate"}'; current_contract=stale
current_branch=7; current_assertion_context=first; current_failure_category=stale; current_effective_hard=true
applicable_count=0; pass_count=0
redact() { cat; }; redact_json() { cat; }; note_failure() { :; }
''' + record + '\n' + branch
            result = subprocess.run(['/bin/bash', '-c', script, 'test', str(root), json.dumps({'assertions': assertions})],
                                    capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            rows = [json.loads(line) for line in (root / 'assertions.jsonl').read_text().splitlines()]
        self.assertEqual(len(rows), 2)
        for row, assertion in zip(rows, assertions):
            with self.subTest(assertion=assertion['id']):
                self.assertEqual(row['assertion_id'], assertion['id'])
                self.assertEqual(row['matcher'], assertion['matcher'])
                encoded = json.dumps(assertion['matcher'], sort_keys=True, separators=(',', ':')).encode()
                self.assertEqual(row['matcher_sha256'], hashlib.sha256(encoded).hexdigest())
                self.assertEqual(row['contract'], assertion['contract'])
                self.assertIsNone(row['matched_branch'])
                self.assertIsNone(row['failure_category'])
                self.assertFalse(row['hard'])
                self.assertEqual(row['status'], 'ERROR')


if __name__ == '__main__':
    unittest.main()
