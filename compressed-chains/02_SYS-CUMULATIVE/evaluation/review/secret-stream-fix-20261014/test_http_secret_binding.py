"""Exercise the actual shell HTTP adapter against a local controlled server."""
import base64
import http.server
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import unittest

EVAL_ROOT = Path(__file__).resolve().parents[1]
RUNTIME = Path(os.environ.get('C311_TEST_RUNTIME', str(EVAL_ROOT/'runtime')))
RUNNER = Path(os.environ.get('C311_TEST_RUNNER', str(EVAL_ROOT/'run.sh')))
sys.path.insert(0, str(RUNTIME))
import secret_registry
import sentinel_scan


class Tests(unittest.TestCase):
    def test_actual_basic_and_bearer_headers_enter_private_registry(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def do_GET(self):
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                # The product emits only the encoded credential. Its cleartext
                # username/password cannot identify this leakage by themselves.
                credential = self.headers.get('Authorization', '').split(' ', 1)[-1]
                self.wfile.write(json.dumps({'debug':credential}).encode())
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        runner = RUNNER.read_text()
        function = 'http_request() {'+runner.split('  http_request() {', 1)[1].split('\n  run_entrypoint()', 1)[0]
        cases = [
            ('basic', {'basic_auth':{'username':'probe-user', 'password':'probe-pass-123'}},
             base64.b64encode(b'probe-user:probe-pass-123').decode()),
            ('bearer', {'auth_fixture':'city311-records-office'}, 'probe-real-fixture-bearer-token'),
        ]
        for name, request, credential in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root=Path(directory);runtime=root/'runtime';runtime.mkdir()
                for path in RUNTIME.glob('*.py'):
                    shutil.copyfile(path,runtime/path.name)
                token=root/'fixture-token';token.write_text(credential);token.chmod(0o600)
                script='''set -e
EVAL_ROOT="$1"; work_dir="$1/work"; requests_dir="$1/evidence"; port="$2"; sequence=0
mkdir -p "$work_dir" "$requests_dir"
export C311_PRODUCT_BASE_URL="http://127.0.0.1:$port"
export C311_SECRET_REGISTRY_DIR="$work_dir/dynamic-secrets"
export EVAL_RECORDS_OFFICE_TOKEN_FILE="$1/fixture-token"
expand_runtime_value() { printf '%s' "$1"; }
register_product_output() { :; }
redact() { python3 "$EVAL_ROOT/runtime/secret_registry.py" redact --registry "$C311_SECRET_REGISTRY_DIR"; }
redact_json() { redact; }
note_failure() { printf '%s\\n' 'controlled observer failure' >&2; return 1; }
'''+function+'\nhttp_request "$3"\n'
                result=subprocess.run(['/bin/bash','-c',script,'probe',str(root),str(server.server_port),json.dumps({'request':request})],capture_output=True,text=True,timeout=30)
                self.assertEqual(result.returncode,0,result.stderr)
                header_file=root/'work/request-1.headers'
                self.assertEqual(stat.S_IMODE(header_file.stat().st_mode),0o600)
                self.assertIn('Authorization: '+('Basic ' if name=='basic' else 'Bearer ')+credential,header_file.read_text())
                private=root/'work/dynamic-secrets'
                self.assertIn(credential,{entry['value'] for entry in secret_registry.load_registry(private)})
                scan=sentinel_scan.scan([],{},root/'evidence',private)
                self.assertEqual(scan['product_hit_count'],1)
                self.assertEqual(scan['evidence_hit_count'],0)
                self.assertNotIn(credential,json.dumps(scan))
                self.assertNotIn(credential,(root/'evidence/1.json').read_text())


if __name__ == '__main__':
    unittest.main()
