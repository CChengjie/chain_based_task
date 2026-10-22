#!/usr/bin/env python3
"""Meaningful bridge gate tests, isolated HTTP observation; never label these product validation."""
import json,subprocess,tempfile,threading,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
HERE=Path(__file__).parent
class Handler(BaseHTTPRequestHandler):
 valid=True
 def log_message(self,*args):pass
 def do_GET(self):
  body={'actor_id':None,'application_roles':['public_visitor'] if self.valid else ['administrator'],'display_name':'Public visitor','department_codes':[],'district_codes':[],'capabilities':[]}
  self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(json.dumps(body).encode())
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
 @classmethod
 def tearDownClass(cls):cls.server.shutdown();cls.server.server_close()
 def run_case(self,id):
  with tempfile.TemporaryDirectory() as t:
   context=Path(t)/'context.json';context.write_text(json.dumps({'env':{'SEED_STAFF_PASSWORD':'Bridge-Testing-Secret!'}}))
   r=subprocess.run(['python3',str(HERE/'sys_case_adapter.py'),'--case-id',id,'--base-url',f'http://127.0.0.1:{self.server.server_port}','--context-json',str(context)],capture_output=True,text=True)
   return r,json.loads(r.stdout)
 def test_actual_public_projection_pass(self):
  Handler.valid=True;r,b=self.run_case('SYS-PUBLIC-SESSION');self.assertEqual(r.returncode,0);self.assertEqual(b['status'],'pass');self.assertEqual(b['observations'][0]['status'],200);self.assertTrue(b['implementation_sha256']);self.assertNotIn('Bridge-Testing-Secret!',r.stdout)
 def test_actual_bad_projection_fail(self):
  Handler.valid=False;r,b=self.run_case('SYS-PUBLIC-SESSION');self.assertEqual(b['status'],'fail');self.assertTrue(b['observations']);Handler.valid=True
 def test_missing_city_fixture_is_infrastructure_error(self):
  r,b=self.run_case('SYS-SMTP-OBSERVATION');self.assertEqual(r.returncode,0);self.assertEqual(b['status'],'infra_error');self.assertEqual(b['observations'],[]);self.assertIn('FIXTURE',b['detail'])
 def test_unknown_identifier_rejected(self):
  r,b=self.run_case('../candidate.py');self.assertEqual(r.returncode,30);self.assertEqual(b['status'],'error')
 def test_original_source_snapshot_pinned(self):
  r,b=self.run_case('SYS-PUBLIC-SESSION');self.assertEqual(b['source_binding']['workorder_sha256'],'cb8bd909a025ff50d5c146b3512d93939dfce76456d8ba390fd31568266213ce')
 def test_unexpected_runtime_error_is_not_a_product_block(self):
  import sys
  sys.path.insert(0,str(HERE))
  from sys_case_adapter import classify_error
  self.assertEqual(classify_error(RuntimeError('unexpected bug')), ('error','evaluator_error'))
  self.assertEqual(classify_error(RuntimeError('prerequisite SYS-REGISTRATION-LOGIN did not pass')), ('blocked','product_precondition'))
  self.assertEqual(classify_error(KeyError('missing_setting')), ('error','configuration_error'))
if __name__=='__main__':unittest.main()
