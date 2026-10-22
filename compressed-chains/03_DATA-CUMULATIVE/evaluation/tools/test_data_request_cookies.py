import http.server
import importlib.util
from pathlib import Path
import tempfile
import subprocess
import threading
import unittest
from unittest.mock import patch

RUNTIME=Path(__file__).resolve().parents[1]/'runtime'


class RequestCookieTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location('data_request_headers',RUNTIME/'data_request_headers.py')
        cls.module=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.module)

    def test_curl_session_cookie_survives_header_preparation(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);cookies=root/'cookies.txt';headers=root/'headers.txt';output=root/'result.json'
            cookies.write_text('# Netscape HTTP Cookie File\n#HttpOnly_127.0.0.1\tFALSE\t/\tFALSE\t0\tcity311_language\tES\n127.0.0.1\tFALSE\t/\tFALSE\t1\texpired\told\n')
            headers.write_text('')
            args=['data_request_headers.py','--base-url','http://127.0.0.1:43210','--method','GET',
                  '--path','/api/v1/public/vocabularies','--request-headers-file',str(headers),
                  '--cookie-file',str(cookies),'--output',str(output)]
            with patch('sys.argv',args):self.module.main()
            rows=[line.split('\t') for line in cookies.read_text().splitlines() if not line.startswith('#') and line]
            self.assertEqual([(row[5],row[6],row[4]) for row in rows],[('city311_language','ES','0')])

    def test_cookie_written_by_curl_is_sent_by_curl_after_adapter(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_PATCH(self):
                self.send_response(200)
                self.send_header('Set-Cookie','city311_language=VI; Path=/; HttpOnly; SameSite=Lax')
                self.end_headers()
            def do_GET(self):
                self.send_response(200);self.end_headers()
                self.wfile.write(self.headers.get('Cookie','').encode())
            def log_message(self,*args):pass
        server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            with tempfile.TemporaryDirectory() as directory:
                root=Path(directory);cookies=root/'cookies.txt';headers=root/'headers.txt';output=root/'result.json'
                base='http://127.0.0.1:'+str(server.server_address[1]);headers.write_text('')
                subprocess.run(['curl','--silent','--show-error','--noproxy','*','-X','PATCH','-c',str(cookies),base],check=True,capture_output=True,timeout=5)
                args=['data_request_headers.py','--base-url',base,'--method','GET','--path','/api/v1/public/vocabularies',
                      '--request-headers-file',str(headers),'--cookie-file',str(cookies),'--output',str(output)]
                with patch('sys.argv',args):self.module.main()
                observed=subprocess.run(['curl','--silent','--show-error','--noproxy','*','-b',str(cookies),base],check=True,capture_output=True,text=True,timeout=5)
                self.assertEqual(observed.stdout,'city311_language=VI')
        finally:
            server.shutdown();server.server_close();thread.join(timeout=2)


if __name__=='__main__':unittest.main()
