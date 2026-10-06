import ast,http.cookiejar,http.server,importlib.util,json,pathlib,threading,unittest,urllib.error,urllib.request
BASE=pathlib.Path(__file__).parent
FOUNDATION=pathlib.Path('/Users/xiang/Documents/SRS-bench/chain_based_task/compressed-chains/06_FED-CUMULATIVE/evaluation/runtime/foundation')
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
if (BASE.parent/'runtime/foundation').is_dir():FOUNDATION=BASE.parent/'runtime/foundation'
CASE_SOURCE=BASE if (BASE/'external_cases.py').is_file() else FOUNDATION/'sys-body'
fixture=load('sys_origin_fixture_test',FOUNDATION/'sys_csrf_fixture.py')
evaluate=load('sys_public_fixture_test',FOUNDATION/'sys-body/evaluate.py')
class Handler(http.server.BaseHTTPRequestHandler):
 observations=[]
 def log_message(self,*args):pass
 def do_POST(self):
  self.rfile.read(int(self.headers.get('Content-Length',0)))
  self.observations.append((self.path,self.headers.get('Origin'),self.headers.get('Cookie')))
  if self.path=='/child-session':status=200 if self.headers.get('Origin')=='https://child.example' else 403;body={'actor_id':'owned-admin'}
  elif self.path=='/api/v1/auth/password-reset/confirm':status=401 if self.headers.get('Cookie') else 422;body={'error':'INVALID_RESET_TOKEN'}
  else:status=200;body={'actor_id':'reset-owner'}
  raw=json.dumps(body).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
class PublicFixtureRegression(unittest.TestCase):
 def setUp(self):
  self.server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=self.server.serve_forever,daemon=True).start();self.url='http://127.0.0.1:'+str(self.server.server_address[1]);Handler.observations=[]
 def tearDown(self):self.server.shutdown();self.server.server_close()
 def test_explicit_child_https_origin_is_preserved_and_wrong_origin_rejected(self):
  module=ast.parse((FOUNDATION/'sys-body/service_cases.py').read_text());helper=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name=='_request_with_headers');namespace={'urllib':urllib,'json':json};exec(compile(ast.Module(body=[helper],type_ignores=[]),'actual_http_headers','exec'),namespace)
  client=evaluate.Client(self.url);client.opener=fixture.SessionFixtureOpener(client,'http://wrong-main.example',[])
  actual=namespace['_request_with_headers'](client,'POST','/child-session',{}, {'Origin':'https://child.example'});self.assertEqual(actual[0],200)
  wrong=namespace['_request_with_headers'](client,'POST','/child-session',{}, {'Origin':'http://wrong-main.example'});self.assertEqual(wrong[0],403)
  self.assertEqual([r[1] for r in Handler.observations],['https://child.example','http://wrong-main.example'])
 def test_reset_replay_and_new_login_are_sent_by_an_independent_anonymous_client(self):
  text=(CASE_SOURCE/'external_cases.py').read_text();start=text.index('    reset_public = client.__class__(client.url)');end=text.index('    wait_messages(context, email, 3)',start)
  class BoundClient(evaluate.Client):
   def __init__(self,*args):super().__init__(*args);self.opener=fixture.SessionFixtureOpener(self,self.url,[])
  stale=BoundClient(self.url)
  # A real old cookie must remain in the old client, and never be copied to a
  # new public client after the product revoked that session.
  cookie=http.cookiejar.Cookie(0,'city311_session','revoked',None,False,'127.0.0.1',False,False,'/',True,False,None,True,None,None,{})
  stale.jar.set_cookie(cookie)
  namespace={'client':stale,'latest':'one-used-token','new_password':'Reset-Completed-2026!','identifier':'reset-owner','check':evaluate.check}
  exec(compile(text[start:end].replace('\n    ','\n').lstrip(),'actual_reset_public_fixture','exec'),namespace)
  self.assertIsNot(namespace['reset_public'],stale);self.assertEqual(len(list(stale.jar)),1)
  self.assertEqual([(r[0],r[2]) for r in Handler.observations],[('/api/v1/auth/password-reset/confirm',None),('/api/v1/session',None)])
if __name__=='__main__':unittest.main()
