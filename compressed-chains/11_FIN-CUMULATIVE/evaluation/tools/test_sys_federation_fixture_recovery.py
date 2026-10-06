import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
import http.client
import json
from unittest.mock import MagicMock
BASE=Path(__file__).resolve().parents[1]/'runtime/foundation/sys-body'
def load(name):
 spec=importlib.util.spec_from_file_location(name,BASE/(name+'.py'));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
external=load('external_cases')
fixture=load('runtime_fixture')
class Client:
 def __init__(self,url):self.url=url
 def request(self,method,path):
  if path.endswith('/start'):return 503,{'error':'TEMPORARILY_UNAVAILABLE','retryable':True,'message':'Unavailable'},{}
  if path=='/api/v1/account/profile':return 401,{},{}
  if path=='/healthz':return 200,{},{}
  raise AssertionError(path)
class RecoveryTests(unittest.TestCase):
 def test_generated_constituent_retains_all_required_signed_claim_sources(self):
  ports=iter([38125,38126]);ready=MagicMock();ready.__enter__.return_value.status=200
  episode=BASE.parent
  if not (episode/'runtime/city-services.yml').is_file():
   episode=Path(__file__).resolve().parents[3]/'06_FED-CUMULATIVE/evaluation/runtime/foundation'
  with patch.object(fixture.subprocess,'run'),patch.object(fixture.urllib.request,'urlopen',return_value=ready):
   created=fixture.start_services(episode,'owned-network',{'APP_BASE_URL':'http://127.0.0.1:38127'},'owned-project',lambda:next(ports))
  try:
   realm=json.loads((created['fixture_root']/'realm/city311-realm.json').read_text())
   resident=next(u for u in realm['users'] if u['username']=='oidc.resident')
   self.assertEqual(resident['attributes']['actor_type'],['constituent'])
   for key in ['department_codes','district_codes','city_roles']:
    self.assertTrue(resident['attributes'][key])
   self.assertTrue(created['identity_user_passwords']['oidc.resident'])
  finally:
   with patch.object(fixture.subprocess,'run'):fixture.stop_services(created,{})

 def test_restart_disconnect_and_oserror_retry_until_real_readiness(self):
  context={'services_compose':['owned-city'],'env':{},'identity_origin':'http://identity.city.example:38126','client':Client('http://127.0.0.1:38127')}
  with patch.object(external.subprocess,'run') as run,patch.object(external,'json_url',side_effect=[http.client.RemoteDisconnected('startup disconnect'),ConnectionResetError('startup reset'),{'issuer':'ready'}]) as probe,patch.object(external.time,'sleep'):
   external.identity_outage(context)
   self.assertEqual(probe.call_count,3)
   self.assertEqual([c.args[0] for c in run.call_args_list],[['owned-city','stop','identity'],['owned-city','start','identity']])
 def test_recovery_remains_bounded_and_does_not_turn_missing_provider_into_pass(self):
  context={'services_compose':['owned-city'],'env':{},'identity_origin':'http://identity.city.example:38126','client':Client('http://127.0.0.1:38127')}
  with patch.object(external.subprocess,'run'),patch.object(external,'json_url',side_effect=http.client.RemoteDisconnected('never ready')),patch.object(external.time,'sleep'),patch.object(external.time,'monotonic',side_effect=[0,1,2,123]):
   with self.assertRaisesRegex(RuntimeError,'did not recover'):
    external.identity_outage(context)
if __name__=='__main__':unittest.main()
