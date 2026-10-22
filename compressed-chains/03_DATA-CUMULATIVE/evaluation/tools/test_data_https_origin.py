import importlib
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime/foundation/sys-body'))
module=importlib.import_module('ops_cases')


class HttpsOriginObservationTests(unittest.TestCase):
    def test_https_cookie_probe_uses_configured_origin_without_sending_secure_cookie_over_http(self):
        requests=[]
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_GET(self):
                requests.append((self.command,self.path,self.headers.get('Origin'),self.headers.get('Cookie')))
                self.send_response(200);self.end_headers();self.wfile.write(b'{}')
            def do_POST(self):
                self.rfile.read(int(self.headers.get('Content-Length','0')))
                requests.append((self.command,self.path,self.headers.get('Origin'),self.headers.get('Cookie')))
                valid=self.headers.get('Origin')=='https://127.0.0.1:'+str(self.server.server_port)
                self.send_response(200 if valid else 403)
                if valid:self.send_header('Set-Cookie','city311_session=unit-cookie; Path=/; Secure; HttpOnly; SameSite=Lax')
                self.end_headers();self.wfile.write(json.dumps({'actor_id':'unit-account'} if valid else {'error':'ORIGIN_DENIED'}).encode())
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        clients=[];original=module.Client
        def construct(*args,**kwargs):
            client=original(*args,**kwargs);clients.append(client);return client
        context={'client':object(),'compose':['docker','compose'],'env':{'SEED_STAFF_PASSWORD':'unit-password'}}
        try:
            with patch.object(module,'command'),patch.object(module.subprocess,'run'),\
                    patch.object(module,'free_port',return_value=server.server_port),patch.object(module,'Client',side_effect=construct):
                module.run_ops_case('SYS-OPS-HTTPS-COOKIE',context)
            self.assertEqual(requests[1][2],'https://127.0.0.1:'+str(server.server_port))
            cookie=next(iter(clients[0].jar))
            self.assertTrue(cookie.secure)
            clients[0].request('GET','/cookie-check')
            self.assertIsNone(requests[-1][3])
        finally:
            server.shutdown();server.server_close();thread.join(timeout=2)


if __name__=='__main__':unittest.main()
