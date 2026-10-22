import hashlib
import hmac
import http.server
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest

E = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
from sink_request_observation import observation

class SinkSignatureTiming(unittest.TestCase):
    def sign(self, mode, body=b'{"message_id":"timing-test"}\n'):
        secret='controlled-unit-test-signing-key'
        before=time.time()
        result=subprocess.run(['ruby',str(E/'runtime/sink-signature.rb'),mode],input=body,capture_output=True,check=True,env={**os.environ,'GATEWAY_SINK_SECRET':secret})
        headers=json.loads(result.stdout)
        return before,headers,body,secret

    def test_future_remains_outside_server_window_after_normal_request_delay(self):
        before,headers,_,_=self.sign('future')
        # Model the server's actual validation time after signing, including
        # ordinary transport and transaction-queue delays. No product clock moves.
        for delay in (2.5,15):
            with self.subTest(delay_seconds=delay):
                self.assertGreater(int(headers['X-Sink-Timestamp'])-(before+delay),300)

    def test_signature_still_binds_exact_transmitted_bytes(self):
        _,headers,body,secret=self.sign('future')
        expected=hmac.new(secret.encode(),headers['X-Sink-Timestamp'].encode()+b'.'+body,hashlib.sha256).hexdigest()
        self.assertEqual(headers['X-Sink-Signature'],expected)

    def test_expired_input_remains_invalid_after_delay(self):
        before,headers,_,_=self.sign('expired')
        self.assertGreater(before+2.5-int(headers['X-Sink-Timestamp']),300)

    def test_receipt_keeps_only_numeric_and_parsed_date_evidence(self):
        raw='HTTP/1.1 401 Unauthorized\r\nDate: Fri, 16 Oct 2026 10:52:54 GMT\r\nX-Sink-Signature: do-not-export\r\nSet-Cookie: private-token\r\n'
        result=observation('future',1234,1000,raw,1002.5)
        self.assertEqual(result['client_wall_elapsed_seconds'],2.5)
        self.assertEqual(result['response_date_utc'],'2026-10-16T10:52:54+00:00')
        self.assertEqual(result['signed_timestamp'],1234)
        self.assertNotIn('do-not-export',json.dumps(result))
        self.assertNotIn('private-token',json.dumps(result))

    def test_malformed_date_cannot_echo_arbitrary_header_content(self):
        result=observation('future',1234,1000,'Date: private-token',1001)
        self.assertIsNone(result['response_date_utc'])
        self.assertNotIn('private-token',json.dumps(result))

    def test_actual_shell_request_keeps_future_invalid_and_receipt_secret_free(self):
        observed={}
        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_POST(self):
                self.rfile.read(int(self.headers.get('Content-Length','0')))
                observed['signature']=self.headers['X-Sink-Signature']
                observed['timestamp']=int(self.headers['X-Sink-Timestamp'])
                time.sleep(2.5)
                status=401 if observed['timestamp']-time.time()>300 else 202
                self.send_response(status);self.send_header('Content-Type','application/json');self.end_headers()
                self.wfile.write(b'{"error":"INVALID_SIGNATURE"}')
        server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
        self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        runner=(E/'run.sh').read_text()
        function='http_request() {'+runner.split('  http_request() {',1)[1].split('\n  run_entrypoint()',1)[0]
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            script='''set -e
EVAL_ROOT="$1"; work_dir="$2/work"; requests_dir="$2/evidence"; port="$3"; sequence=0
mkdir -p "$work_dir" "$requests_dir"
export C311_PRODUCT_BASE_URL="http://127.0.0.1:$port"
export GATEWAY_SINK_SECRET=controlled-shell-test-signing-key
expand_runtime_value() { printf '%s' "$1"; }
register_product_output() { :; }
redact() { cat; }
redact_json() { cat; }
note_failure() { return 1; }
'''+function+'\nhttp_request "$4"\n'
            request={'request':{'method':'POST','path':'/api/gateway/sink/records-office','body':'{}','sink_signature':'future'}}
            result=subprocess.run(['bash','-c',script,'probe',str(E),str(root),str(server.server_port),json.dumps(request)],capture_output=True,text=True,timeout=15)
            self.assertEqual(result.returncode,0,result.stderr)
            raw=(root/'evidence/1.json').read_text();receipt=json.loads(raw)
            self.assertEqual(receipt['http_status'],'401')
            self.assertEqual(receipt['sink_observation']['signed_timestamp'],observed['timestamp'])
            self.assertEqual(receipt['sink_observation']['signing_mode'],'future')
            self.assertGreaterEqual(receipt['sink_observation']['client_wall_elapsed_seconds'],2.5)
            self.assertIsNotNone(receipt['sink_observation']['response_date_utc'])
            self.assertNotIn(observed['signature'],raw)
            self.assertNotIn('controlled-shell-test-signing-key',raw)

if __name__=='__main__':unittest.main()
