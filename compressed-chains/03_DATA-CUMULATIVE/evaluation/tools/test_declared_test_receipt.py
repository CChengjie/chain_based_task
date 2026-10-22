"""Exercise public receipt retention with the runner's actual redaction path."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DeclaredTestReceiptTests(unittest.TestCase):
    def test_receipt_survives_private_cleanup_and_redacts_secrets(self):
        runner = (ROOT/'run.sh').read_text()
        redaction = runner[runner.index('redact() {'):runner.index('write_config_error() {')]
        start = runner.index('        if [[ ! -f "$work_dir/declared-test-result.json" ]]; then')
        last = '        cp "$work_dir/declared-test-result.json" "$last_static_target"'
        end = runner.index(last, start) + len(last)
        fragment = runner[start:end]
        secret = 'synthetic-declared-test-credential'
        for status, infra in [('dependency_error', True), ('failed', False), ('passed', False)]:
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                root = Path(directory); work = root/'work'; public = root/'public'
                work.mkdir(); public.mkdir()
                receipt = {'parse_ok':True, 'test_status':status, 'dependency_status':'timeout' if infra else 'passed',
                           'exit_code':None if infra else 1 if status == 'failed' else 0,
                           'run_ok':status == 'passed', 'tests_executed':not infra,
                           'document':{'test_command':'go test ./...', 'password':secret},
                           'dependency_attempts':[{'attempt':1, 'status':'timeout' if infra else 'passed',
                                                   'elapsed_seconds':180 if infra else 2}]}
                fixture = root/'fixture.json'; fixture.write_text(json.dumps(receipt))
                script = '''set -e
EVAL_ROOT="$1"; work_dir="$2/work"; evidence_dir="$2/public"; fixture="$2/fixture.json"
candidate_physical=/unused; last_static_target="$work_dir/last.json"; current_case=prod-delivery-notes
register_product_output() { :; }
note_failure() { printf '%s\n' "$*" >> "$evidence_dir/failure.txt"; }
python3() {
  if [[ "$1" == "$EVAL_ROOT/runtime/go_test_probe.py" ]]; then
    cp "$fixture" "$work_dir/declared-test-result.json"
    mkdir -p "$work_dir/declared-tests"
    printf 'controlled preparation output\n' > "$work_dir/declared-tests/dependencies.log"
  else command python3 "$@"; fi
}
''' + redaction + fragment + '\ncp "$last_static_target" "$2/private-comparison.json"\nrm -rf "$work_dir"\n'
                environment = {key:value for key,value in os.environ.items() if key != 'C311_SECRET_REGISTRY_DIR'}
                completed = subprocess.run(['/bin/bash', '-c', script, 'test', str(ROOT), str(root)],
                                           env=environment, capture_output=True, text=True, timeout=15)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                path = public/'declared-tests/result.json'
                self.assertTrue(path.is_file(), 'structured result was lost when private work_dir was removed')
                observed = json.loads(path.read_text())
                self.assertNotIn(secret, path.read_text())
                self.assertEqual(observed['document']['password'], '<REDACTED>')
                self.assertEqual(observed['test_status'], status)
                self.assertEqual(observed['dependency_attempts'], receipt['dependency_attempts'])
                self.assertEqual(json.loads((root/'private-comparison.json').read_text()), receipt)
                self.assertEqual((public/'failure.txt').exists(), infra)


if __name__ == '__main__':
    unittest.main()
