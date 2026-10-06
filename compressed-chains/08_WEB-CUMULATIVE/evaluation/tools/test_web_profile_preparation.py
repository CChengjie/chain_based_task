#!/usr/bin/env python3
"""Native helper calibration: real HTTP operations, private output, fail closed."""
import http.server, importlib.util,json,os,sys,tempfile,threading,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'runtime'))
import provision_web_profile as helper

class Product(http.server.BaseHTTPRequestHandler):
    requests=[];reject_registration=False
    def log_message(self,*args):pass
    def do_POST(self):
        data=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))));self.__class__.requests.append((self.path,data,self.headers.get('Cookie')))
        if self.path=='/api/v1/session':
            if len(self.requests)==1 and self.headers.get('Cookie'):raise AssertionError('initial login must be anonymous')
            self.send_response(200);self.send_header('Set-Cookie','city311_session=opaque-secret-session; HttpOnly; Path=/');body={'actor_id':'real-actor','csrf_token':'csrf-secret'}
        elif self.path=='/api/v1/accounts':
            self.send_response(422 if self.reject_registration else 202);body={'status':'accepted'}
        else:self.send_response(404);body={'error':'NOT_FOUND'}
        self.end_headers();self.wfile.write(json.dumps(body).encode())
    def do_GET(self):
        self.send_response(200 if self.path=='/api/v1/account/profile' else 404);self.end_headers();self.wfile.write(json.dumps({'display_name':'actual saved profile','preferred_language':'EN'}).encode())

class TestPreparation(unittest.TestCase):
    def setUp(self):
        Product.requests=[];Product.reject_registration=False
        self.server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Product);threading.Thread(target=self.server.serve_forever,daemon=True).start()
        self.temp=tempfile.TemporaryDirectory();self.work=Path(self.temp.name);self.base='http://127.0.0.1:'+str(self.server.server_port)
        (self.work/'coverage90-compose.json').write_text(json.dumps({'services':{'app':{'environment':{'SEED_STAFF_PASSWORD':'Real-Seed-Password123!','APP_BASE_URL':self.base}}}}))
        self.ctx={'work_dir':str(self.work),'app_service':'app'}
    def tearDown(self):self.server.shutdown();self.server.server_close();self.temp.cleanup()
    def test_profile_is_real_registered_account_and_private(self):
        output=self.work/'web-profile.json';receipt=helper.provision(self.base,self.ctx,'late-web-refresh-state',output);profile=json.loads(output.read_text())
        self.assertEqual(os.stat(output).st_mode&0o777,0o600)
        self.assertEqual([r[0] for r in Product.requests],['/api/v1/session','/api/v1/accounts','/api/v1/session'])
        self.assertIsNone(Product.requests[0][2]);self.assertEqual(profile['refresh']['role'],'constituent')
        public=json.dumps(receipt);self.assertNotIn('Real-Seed-Password',public);self.assertNotIn('opaque-secret-session',public);self.assertNotIn('csrf-secret',public)
        self.assertFalse(receipt['coverage_credit']);self.assertNotIn('clients',profile)
    def test_registration_failure_cannot_emit_profile(self):
        Product.reject_registration=True;output=self.work/'web-profile.json'
        with self.assertRaises(helper.WebFixtureBlocked):helper.provision(self.base,self.ctx,'late-web-unsaved-confirm',output)
        self.assertFalse(output.exists())
    def test_public_origin_and_symlink_rejected_before_calls(self):
        output=self.work/'web-profile.json'
        with self.assertRaises(helper.WebFixtureBlocked):helper.provision('https://outside.invalid',self.ctx,'late-web-shell',output)
        target=self.work/'target';target.write_text('unchanged');output.symlink_to(target)
        with self.assertRaises(helper.WebFixtureBlocked):helper.provision(self.base,self.ctx,'late-web-shell',output)
        self.assertEqual(target.read_text(),'unchanged');self.assertEqual(Product.requests,[])
if __name__=='__main__':unittest.main()
