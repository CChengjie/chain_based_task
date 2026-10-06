import importlib.util,json,pathlib,tempfile,unittest
from unittest.mock import patch
BASE=pathlib.Path(__file__).parent
if not (BASE/'runtime').is_dir():BASE=BASE.parent

def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
clock=module('owned_diagnostic_clock',BASE/'runtime/compose_clock.py')
binder=module('owned_diagnostic_binder',BASE/'runtime/bind_city_services.py')
class DiagnosticFixtureTests(unittest.TestCase):
 def test_only_owned_https_child_advances_clock(self):
  owned=['run','--no-deps','-d','--name','sys-https-cookie-'+'a'*16,'-p','127.0.0.1:19000:8080','application']
  self.assertTrue(clock.should_advance(owned,'application'))
  self.assertFalse(clock.should_advance(['run','--no-deps','--name','startup-variant','application'],'application'))
  self.assertFalse(clock.should_advance(owned[:-1]+['postgresql'],'application'))
  self.assertEqual(clock.compose_commands(owned,'application',{}),[owned])
 def test_seed_positive_requests_and_first_publish_order(self):
  c=json.loads((BASE/'config/cases.json').read_text())['cases']
  nohistory=next(i for i,item in enumerate(c) if 'SYS-ADMIN-ROLLBACK-NO-HISTORY' in json.dumps(item))
  publish=next(i for i,item in enumerate(c) if '/api/v1/admin/content/HOME/publish' in json.dumps(item))
  self.assertLess(nohistory,publish)
  manifest=json.loads((BASE/'config/manifest.json').read_text());password=manifest['runtime']['env_defaults']['SEED_STAFF_PASSWORD']
  self.assertGreaterEqual(len(password),12);self.assertLessEqual(len(password),128)
 def test_cleanup_refuses_unowned_or_in_use_network(self):
  class Result:
   returncode=0;stderr=''
   def __init__(self,doc):self.stdout=json.dumps([doc])
  with tempfile.TemporaryDirectory() as root:
   context=pathlib.Path(root)/'private.json';context.write_text(json.dumps({'network':'owned-default','network_project':'owned'}))
   for doc in ({'Labels':{},'Containers':{}},{'Labels':{'io.srs-bench.evaluator-project':'owned'},'Containers':{'attached':{}}}):
    with patch.object(binder.subprocess,'run',return_value=Result(doc)) as called:
     with self.assertRaises((ValueError,RuntimeError)):binder.cleanup_network(context)
     self.assertEqual(called.call_count,1)
   with patch.object(binder.subprocess,'run',return_value=Result({'Labels':{'io.srs-bench.evaluator-project':'owned'},'Containers':{}})) as called:
    binder.cleanup_network(context);self.assertEqual(called.call_args_list[-1].args[0],['docker','network','rm','owned-default'])
if __name__=='__main__':unittest.main()
