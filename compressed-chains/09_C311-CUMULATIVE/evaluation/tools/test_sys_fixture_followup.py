import ast
import importlib.util
import pathlib
import unittest
from datetime import timedelta
from fractions import Fraction
BASE=pathlib.Path(__file__).parent
if not (BASE/"sys-body").is_dir():BASE=BASE.parent/"runtime"/"foundation"
spec=importlib.util.spec_from_file_location('sys_evaluate_fixture_test',BASE/'sys-body/evaluate.py')
evaluate=importlib.util.module_from_spec(spec);spec.loader.exec_module(evaluate)
class FixtureFollowupTests(unittest.TestCase):
 def test_rfc3339_precision(self):
  for digits in ('1','12','123','1234','12345','123456','1234567','12345678','123456789','123456789123456789'):
   value='2026-10-04T06:09:16.'+digits+'Z'
   parsed=evaluate.parse_rfc3339(value)
   self.assertEqual(parsed.microsecond,int((digits+'000000')[:6]))
   self.assertEqual(evaluate.rfc3339_instant(value)-evaluate.rfc3339_instant('2026-10-04T06:09:16Z'),Fraction(int(digits),10**len(digits)))
 def test_offset_and_calendar(self):
  self.assertEqual(evaluate.parse_rfc3339('2024-02-29T12:00:00.123456789+05:30').utcoffset(),timedelta(hours=5,minutes=30))
  self.assertEqual(evaluate.rfc3339_instant('2026-10-04T12:00:00.000000001+05:30'),evaluate.rfc3339_instant('2026-10-04T06:30:00.000000001Z'))
  self.assertLess(evaluate.rfc3339_instant('2026-10-04T00:00:00.000000001Z'),evaluate.rfc3339_instant('2026-10-04T00:00:00.000000002Z'))
  for bad in (None,123,'2026-02-29T00:00:00Z','2026-10-04 00:00:00Z','2026-10-04T24:00:00Z','2026-10-04T00:60:00Z','2026-10-04T00:00:00','2026-10-04T00:00:00.Z','2026-10-04T00:00:00+24:00','2026-10-04T00:00:00+01:60','2026-10-04T00:00:00Zjunk'):
   with self.assertRaises(ValueError,msg=str(bad)):evaluate.parse_rfc3339(bad)
 def test_nested_service_context_uses_bound_runner_secret(self):
  module=ast.parse((BASE/'sys_case_adapter.py').read_text())
  main=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name=='main')
  login=next(n for n in main.body if isinstance(n,ast.FunctionDef) and n.name=='login')
  class Client:
   def request(self,method,path,body):
    self.actual=(method,path,body)
    return (200,{'actor_id':'real-owner'}, {})
  client=Client();namespace={'bound_fixture_env':{'SEED_STAFF_PASSWORD':'runner-bound-test-secret'},'evaluate':evaluate}
  exec(compile(ast.Module(body=[login],type_ignores=[]),'fixture_login','exec'),namespace)
  context={'client':client}
  result=namespace['login'](context,'rosa.alvarez')
  self.assertEqual(client.actual,('POST','/api/v1/session',{'login_identifier':'rosa.alvarez','password':'runner-bound-test-secret'}))
  self.assertEqual(result['actor_id'],'real-owner')
 def test_email_signin_keeps_all_noncredential_projection_assertions(self):
  module=ast.parse((BASE/'sys-body/identity_cases.py').read_text())
  body=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name=='case_email_signin')
  class Client:
   def request(self,*args):return (200,{'display_name':'Resident','preferred_language':'EN','actor_type':'constituent','login_identifier':'id','contact_category':'resident','email_opt_out':False,'verified_email':'resident@example.test'}, {})
  def run(second_actor='opaque-account'):
   responses=iter([(200,{'actor_id':'opaque-account','roles':['resident'],'csrf_token':'first-challenge'},{}),(200,{'actor_id':second_actor,'roles':['resident'],'csrf_token':'second-challenge'}, {})])
   namespace={'_new_account':lambda *args:('id','resident@example.test','password'),'_login':lambda *args:next(responses),'_fresh':lambda client:Client(),'_check':evaluate.check}
   exec(compile(ast.Module(body=[body],type_ignores=[]),'email_normalization','exec'),namespace)
   namespace['case_email_signin'](Client(),{})
  run()
  with self.assertRaises(AssertionError):run('wrong-account')
 def test_owned_child_exit_fails_immediately_without_disclosing_logs(self):
  import json,time,urllib.error
  module=ast.parse((BASE/'sys-body/ops_cases.py').read_text())
  healthy=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name=='_healthy')
  class Client:
   calls=0
   def request(self,*args):self.calls+=1;return (200,{}, {})
  child=Client();commands=[]
  def command(args,**kwargs):
   commands.append(args)
   return json.dumps({'Status':'exited','ExitCode':12,'OOMKilled':False,'Error':'secret-canary'})
  namespace={'time':time,'json':json,'command':command,'urllib':urllib}
  exec(compile(ast.Module(body=[healthy],type_ignores=[]),'child_readiness','exec'),namespace)
  started=time.monotonic()
  with self.assertRaises(AssertionError) as error:
   namespace['_healthy']({'client':child,'env':{},'health_container':'sys-https-cookie-owned'})
  self.assertLess(time.monotonic()-started,1)
  self.assertEqual(child.calls,0)
  self.assertNotIn('secret-canary',str(error.exception))
  self.assertEqual(commands[0][-1],'sys-https-cookie-owned')
  self.assertEqual(namespace['_healthy']({'client':child})[0],200)
if __name__=='__main__':unittest.main()
