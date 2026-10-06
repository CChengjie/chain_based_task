#!/usr/bin/env python3
"""Real HTTP regressions for the inherited curl CSRF control transport."""
import http.server,json,pathlib,subprocess,tempfile,threading,unittest
PATCH=pathlib.Path(__file__).parent
RUN_SH=next(p for p in (PATCH/'run.sh',PATCH.parent/'run.sh',PATCH.parent.parent/'run.sh') if p.exists())
source=RUN_SH.read_text()
start=source.index('      local -a csrf_control_args')
end=source.index('\n      csrf_token=',start)
BLOCK=source[start:end].replace('"http://127.0.0.1:$port/api/v1/session"','"$control_url"')
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):
  identified=self.headers.get('Cookie')=='city311_session=fixture-session' or self.headers.get('X-Session')=='fixture-session'
  result={'actor_id':'fixture-actor','csrf_token':'fixture-csrf'} if identified else {'actor_id':None}
  raw=json.dumps(result).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(raw)
 def do_PATCH(self):
  raw=b'{}';self.send_response(200 if self.headers.get('X-CSRF-Token')=='fixture-csrf' else 401);self.end_headers();self.wfile.write(raw)
class ProbeTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
  cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
 @classmethod
 def tearDownClass(cls):cls.server.shutdown();cls.server.server_close()
 def execute(self,session_args,fixture='session_if_present'):
  with tempfile.TemporaryDirectory() as directory:
   d=pathlib.Path(directory)
   (d/'cookies').write_text('# Netscape HTTP Cookie File\n#HttpOnly_127.0.0.1\tFALSE\t/\tFALSE\t0\tcity311_session\tfixture-session\n')
   env=dict(__import__('os').environ,probe_dir=str(d),control_url=f'http://127.0.0.1:{self.server.server_port}/api/v1/session',fixture=fixture)
   script='''set -eu
work_dir="$probe_dir";sequence=1;csrf_file="$probe_dir/control.body";csrf_headers="$probe_dir/control.headers"
set -- --silent --show-error --output "$probe_dir/main.body" --dump-header "$probe_dir/main.headers" --write-out '%{http_code}' --request PATCH --max-time 15 '''+session_args+'''
printf '%s\\0' "$@" > "$probe_dir/args.before"
if [[ "$fixture" == session_if_present ]]; then
'''+BLOCK+'''
fi
printf '%s\\0' "$@" > "$probe_dir/args.after"
'''
   subprocess.run(['bash','-c','control_test() {\n'+script+'\n}; control_test'],env=env,check=True,capture_output=True)
   out={'args_before':(d/'args.before').read_bytes(),'args_after':(d/'args.after').read_bytes(),'main_exists':(d/'main.body').exists(),'control_exists':(d/'control.body').exists()}
   if out['control_exists']:out['control']=json.loads((d/'control.body').read_text())
   return out
 def test_real_cookie_control_output_is_not_lost_to_main_response(self):
  result=self.execute('--cookie "$probe_dir/cookies" --cookie-jar "$probe_dir/cookies"')
  self.assertEqual(result['control']['csrf_token'],'fixture-csrf')
  self.assertFalse(result['main_exists'])
  self.assertEqual(result['args_before'],result['args_after'])
 def test_real_header_session_control_reads_genuine_projection(self):
  result=self.execute('--header "X-Session: fixture-session"')
  self.assertEqual(result['control']['actor_id'],'fixture-actor')
  self.assertFalse(result['main_exists'])
 def test_explicit_csrf_negative_does_not_run_probe_or_change_arguments(self):
  result=self.execute('--cookie "$probe_dir/cookies" --header "X-CSRF-Token: deliberately-invalid"',fixture='')
  self.assertFalse(result['control_exists'])
  self.assertEqual(result['args_before'],result['args_after'])
  response=subprocess.run(['curl','--silent','--output','/dev/null','--write-out','%{http_code}','--request','PATCH','--header','X-CSRF-Token: deliberately-invalid',f'http://127.0.0.1:{self.server.server_port}/mutation'],capture_output=True,text=True,check=True)
  self.assertEqual(response.stdout,'401')
if __name__=='__main__':unittest.main()
