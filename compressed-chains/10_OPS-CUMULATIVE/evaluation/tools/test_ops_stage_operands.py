"""Real HTTP observations with a store-adapter mutation; no product score credit."""
import json,subprocess,unittest
from unittest.mock import patch
import test_ops_external_probe as external
probe=external.probe

class StageOperands(unittest.TestCase):
 setUp=external.OPSProbe.setUp
 tearDown=external.OPSProbe.tearDown
 def execute_operational(self,mutate):
  baseline={'business':{'values':{},'users':{'private-identity':{'email':'private-original@example.invalid'}}}}
  changed={'business':{'values':{},'users':{'private-identity':{'email':'private-mutant@example.invalid'}}}}
  prefix=['docker','compose','-p','owned','-f','owned.json'];self.fixture.update({'public_seed':{'path':'/actual','expected':self.target_record},'state_snapshot':{'path':'/actual','expected':self.target_record},'operational_controls':{'isolated_owned_stores':True,'postgres_business_expected':baseline,**{key:prefix+['restart','application'] for key in ['provision','migrate','restart']}}})
  profile=self.dir/'profile.json';profile.write_text(json.dumps(self.fixture));calls=[]
  def snapshot(*args,**kwargs):
   calls.append(True);return changed if mutate and len(calls)>1 else baseline
  ctx={'candidate_path':str(self.dir),'compose_project':'owned','app_service':'application','env':{'LATE_C311_OPS_FIXTURE_JSON':str(profile)}};step={'assertions':[{'id':'stage.'+key} for key in ['seed','migration','restart']]}
  with patch.object(probe,'sql',side_effect=snapshot),patch.object(probe.subprocess,'run',return_value=subprocess.CompletedProcess([],0,b'',b'')):
   return probe.run('10_OPS-CUMULATIVE:seed-migrate',step,ctx,self.base)
 def test_real_http_and_equal_business_keep_original_pass_conditions(self):
  result=self.execute_operational(False);self.assertEqual([r['status'] for r in result['assertions'].values()],['PASS']*3);self.assertEqual(len(result['operational_stage_observations']),3)
  for observation in result['operational_stage_observations']:self.assertTrue(observation['business_equal']);self.assertTrue(observation['snapshot_equal']);self.assertEqual(observation['control']['exit_code'],0)
 def test_changed_durable_value_fails_all_original_predicates_and_redacts_diffs(self):
  result=self.execute_operational(True);self.assertEqual([r['status'] for r in result['assertions'].values()],['FAIL']*3);text=json.dumps(result['operational_stage_observations'])
  for value in ['private-identity','private-original@example.invalid','private-mutant@example.invalid']:self.assertNotIn(value,text)
  self.assertTrue(result['operational_stage_observations'][0]['before_vs_fixture']['equal']);self.assertFalse(result['operational_stage_observations'][0]['business_equal']);self.assertFalse(result['operational_stage_observations'][1]['before_vs_fixture']['equal'])

if __name__=='__main__':unittest.main()
