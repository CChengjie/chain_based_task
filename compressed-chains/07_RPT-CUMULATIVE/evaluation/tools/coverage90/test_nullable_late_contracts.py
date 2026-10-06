#!/usr/bin/env python3
"""Exercise real jq/shell resolution and late HTTP timestamp predicates."""
import argparse,importlib.util,json,pathlib,subprocess,sys,tempfile,unittest
p=argparse.ArgumentParser(add_help=False);p.add_argument('--evaluation');opts,rest=p.parse_known_args();sys.argv=[sys.argv[0]]+rest
E=pathlib.Path(opts.evaluation).resolve() if opts.evaluation else pathlib.Path(__file__).resolve().parents[2]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
class References(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.d=pathlib.Path(self.tmp.name)
  self.response=self.d/'response.json';self.response.write_text('{"published":null,"flag":false,"a":[null,2],"nested":null}')
  (self.d/'save-item').write_text(self.response.read_text())
  script=(E/'run.sh').read_text();start=script.index('  resolve_json_reference() {');end=script.index('\n  assert_relational()',start)
  self.functions=script[start:end]
 def tearDown(self):self.tmp.cleanup()
 def resolve(self,kind,path):
  env={'EVAL_ROOT':str(E),'work_dir':str(self.d),'last_response_file':str(self.response),'last_request_body_json':self.response.read_text(),'APP_BASE_URL':'http://127.0.0.1'}
  script=self.functions+'\nresolve_ref "$1"\n'
  import os
  return subprocess.run(['bash','-c',script,'resolver',json.dumps({'kind':kind,'path':path,'key':'item'})],env={**os.environ,**env},text=True,capture_output=True)
 def test_all_json_sources_distinguish_null_from_missing(self):
  for source in ['response','saved','request']:
   for expr,expected in [('.published','null'),('.missing',''),('.nested.missing',''),('.a[0]','null'),('.a[-2]','null'),('.a[2]',''),('.a[-3]',''),('.flag','false'),('.a[1] + 1','3'),('.a[]','')]:
    with self.subTest(source=source,expr=expr):
     r=self.resolve(source,expr);self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(r.stdout.strip(),expected)
 def test_explicit_root_null_is_available(self):
  self.response.write_text('null');self.assertEqual(self.resolve('response','.').stdout.strip(),'null')
 def test_invalid_selector_remains_error(self):self.assertNotEqual(self.resolve('response','.[invalid').returncode,0)
 def test_missing_saved_file_remains_error(self):
  (self.d/'save-item').unlink();self.assertNotEqual(self.resolve('saved','.').returncode,0)
 def test_null_and_false_are_valid_saved_json_not_missing(self):
  script=(E/'run.sh').read_text();self.assertIn("! jq -e 'type'",script)
  for value in ['null','false']:
   result=subprocess.run(['jq','-e','type'],input=value,text=True,capture_output=True);self.assertEqual(result.returncode,0)
@unittest.skipUnless((E/'runtime/rfc3339.py').is_file(),'Late probes apply only to FED')
class Timestamps(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.m=load('tested_rfc3339',E/'runtime/rfc3339.py')
 def test_nanoseconds_preserved(self):
  from fractions import Fraction
  a=self.m.rfc3339_instant('2026-10-04T06:00:00.123456789Z');b=self.m.rfc3339_instant('2026-10-04T06:00:00.123456788Z');self.assertEqual(a-b,Fraction(1,10**9))
 def test_offset_normalization(self):self.assertEqual(self.m.rfc3339_instant('2026-10-04T14:00:00.123456789+08:00'),self.m.rfc3339_instant('2026-10-04T06:00:00.123456789Z'))
 def test_invalid_calendar_and_missing_offset(self):
  for v in ['2026-02-29T00:00:00Z','2026-10-04T00:00:00','2026-10-04T24:00:00Z','2026-10-04T00:00:00+24:00','2026-10-04T00:00:00.Z']:
   with self.subTest(value=v),self.assertRaises(ValueError):self.m.parse_rfc3339(v)
 def test_calendar_retention_preserves_submicrosecond(self):
  self.assertEqual(self.m.calendar_years_instant('2024-02-29T12:03:04.123456789+08:00',7),self.m.rfc3339_instant('2031-02-28T12:03:04.123456789+08:00'))
 def test_real_utc_probe_predicate(self):
  module=load('late_fed_rpt',E/'runtime/late/fed_rpt/probe.py');module.utc('2026-10-04T06:00:00.123456789Z')
  with self.assertRaises(AssertionError):module.utc('2026-10-04T14:00:00+08:00')
  with self.assertRaises(ValueError):module.utc('2026-02-29T06:00:00Z')
 def test_real_common_http_probe_accepts_nanoseconds(self):
  import http.server,threading
  module=load('late_common',E/'runtime/late/common/probe.py')
  class Handler(http.server.BaseHTTPRequestHandler):
   def do_GET(self):
    self.send_response(200);self.end_headers();self.wfile.write(b'{"updated_at":"2026-10-04T06:00:00.123456789Z"}')
   def log_message(self,*args):pass
  server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
  try:
   result=module.run('http://127.0.0.1:'+str(server.server_port),'utc',{'assertions':[{'id':'utc.instant'}]},{'candidate':'.','evaluation':str(E)})
   self.assertEqual(result['assertions']['utc.instant']['status'],'PASS')
  finally:server.shutdown();server.server_close();thread.join()
if __name__=='__main__':unittest.main()
