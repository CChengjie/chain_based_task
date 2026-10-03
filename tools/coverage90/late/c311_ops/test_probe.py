#!/usr/bin/env python3
"""Negative calibration of the adapter, independent of reference product behavior."""
import importlib.util,json,threading,unittest,tempfile
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
spec=importlib.util.spec_from_file_location('probe',Path(__file__).with_name('probe.py'));probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
bundle=json.loads(Path(__file__).with_name('bundle.json').read_text())
class ProbeTests(unittest.TestCase):
    def test_missing_capabilities_never_pass(self):
        for case in bundle['cases']:
            step=case['steps'][0];r=probe.run(step['scenario'],step,{},'http://127.0.0.1:1')
            self.assertEqual(r['status'],'blocked');self.assertTrue(all(x['status']=='BLOCKED' for x in r['assertions'].values()))
    def test_scope_is_concrete_and_unique(self):
        ids=[a['id'] for c in bundle['cases'] for a in c['steps'][0]['assertions']]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(set(probe.SCENARIOS),{c['steps'][0]['scenario'] for c in bundle['cases']})
    def test_mutant_create_cannot_pass(self):
        class Broken(BaseHTTPRequestHandler):
            def do_POST(self):
                self.send_response(200);self.end_headers();self.wfile.write(b'{"request_id":"id","status":"SUBMITTED"}')
            def log_message(self,*args):pass
        server=ThreadingHTTPServer(('127.0.0.1',0),Broken);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            with tempfile.TemporaryDirectory() as directory:
                f=Path(directory)/'fixture.json';f.write_text(json.dumps({'bearer_token':'evaluator-local-token','service_request_body':{'summary':'valid','description':'description','service_type':'POTHOLE','requester':{'email':'fixture@example.test'}}}))
                step=next(c['steps'][0] for c in bundle['cases'] if c['id'].endswith('-service-request'))
                r=probe.run(step['scenario'],step,{'env':{'LATE_C311_OPS_FIXTURE_JSON':str(f)}},'http://127.0.0.1:'+str(server.server_port))
                self.assertEqual(r['status'],'fail');self.assertEqual(next(v for k,v in r['assertions'].items() if k.endswith('.create'))['status'],'FAIL')
                self.assertEqual(next(v for k,v in r['assertions'].items() if k.endswith('.replay'))['status'],'BLOCKED')
        finally:server.shutdown();server.server_close()
if __name__=='__main__':unittest.main()
