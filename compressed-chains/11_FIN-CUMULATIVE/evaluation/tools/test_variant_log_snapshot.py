#!/usr/bin/env python3
"""Verify repeated startup-log reads remain bound to their case and service."""
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


class VariantLogSnapshotTest(unittest.TestCase):
    def test_repeated_reads_and_scope(self):
        runner = (Path(__file__).resolve().parents[1] / 'run.sh').read_text()
        body = re.search(r'  run_log_scan\(\) \{(.*?)\n  \}\n\n  run_log_json', runner, re.S)
        self.assertIsNotNone(body)
        with tempfile.TemporaryDirectory(prefix='fed-log-snapshot-test-') as directory:
            root = Path(directory)
            (root / 'variant.log').write_text('{"level":"error","component":"bootstrap","event":"config_invalid","input":"APP_BASE_URL"}\n')
            harness = '''set -e
work_dir="$1"
requests_dir="$1"
app_service=application
current_case=base-invalid-app_base_url
last_variant_log_file="$1/variant.log"
last_variant_log_case="$current_case"
last_variant_log_service=application
redact() { cat; }
compose_run() { printf '%s\\n' '{"event":"request_completed"}'; }
run_log_scan() {''' + body.group(1) + '''
}
sequence=1
run_log_scan '{"service":"application"}'
cp "$last_response_file" "$work_dir/first.log"
sequence=2
run_log_scan '{"service":"application"}'
cmp "$work_dir/first.log" "$last_response_file"
jq -e '.event=="config_invalid" and .input=="APP_BASE_URL" and ([..|strings|select(contains("not-an-origin"))]|length)==0' "$last_response_file" >/dev/null
sequence=3
current_case=another-case
run_log_scan '{"service":"application"}'
jq -e '.event=="request_completed"' "$last_response_file" >/dev/null
sequence=4
current_case=base-invalid-app_base_url
run_log_scan '{"service":"postgresql"}'
jq -e '.event=="request_completed"' "$last_response_file" >/dev/null
'''
            script = root / 'test.sh'
            script.write_text(harness)
            result = subprocess.run(['bash', str(script), directory], capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
