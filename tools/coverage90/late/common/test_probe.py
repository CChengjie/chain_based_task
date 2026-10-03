import importlib.util,json,tempfile,threading,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
spec=importlib.util.spec_from_file_location('probe',Path(__file__).with_name('probe.py'));p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
class PublicTimestampTests(unittest.TestCase):
 def probe(self,timestamp):
  class Handler(BaseHTTPRequestHandler):
   def log_message(self,*args):pass
   def do_GET(self):
    if self.path!='/api/v1/public/help/public_request_submission':self.send_error(404);return
    self.send_response(200);self.end_headers();self.wfile.write(json.dumps({'updated_at':timestamp}).encode())
  server=ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=threading.Thread(target=server.serve_forever);thread.start()
  try:return p.run('http://127.0.0.1:'+str(server.server_port),'utc',{'assertions':[{'id':'case.instant'}]},{'candidate':'unused'})['assertions']['case.instant']['status']
  finally:server.shutdown();thread.join();server.server_close()
 def test_utc_valid(self):self.assertEqual(self.probe('2026-10-03T01:02:03Z'),'PASS')
 def test_non_utc_negative(self):self.assertEqual(self.probe('2026-10-03T09:02:03+08:00'),'FAIL')
 def test_calendar_invalid_negative(self):self.assertEqual(self.probe('2026-02-30T01:02:03Z'),'FAIL')
if __name__=='__main__':unittest.main()
