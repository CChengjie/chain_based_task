import importlib.util,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('prepare',root/'runtime/prepare_compose.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class OwnedWorkflowCredential(unittest.TestCase):
 def test_public_defaults_replace_and_observer_matches_candidate(self):
  for old in ('evaluation-only-secret','WORKFLOW_CLIENT_SECRET'):
   value=module.prepare({'services':{'application':{'build':'.','environment':{'WORKFLOW_CLIENT_ID':'owned-client','WORKFLOW_CLIENT_SECRET':old}}}},'owned-project',root/'runtime/workflow_target.py');app=value['services']['application']['environment'];observer=value['services']['cov90-workflow-target']['environment'];self.assertNotEqual(app['WORKFLOW_CLIENT_SECRET'],old);self.assertGreater(len(app['WORKFLOW_CLIENT_SECRET']),40);self.assertEqual(observer['EXPECTED_CLIENT_SECRET'],app['WORKFLOW_CLIENT_SECRET']);self.assertEqual(observer['EXPECTED_CLIENT_ID'],app['WORKFLOW_CLIENT_ID'])
 def test_explicit_credential_preserved(self):
  value=module.prepare({'services':{'application':{'build':'.','environment':{'WORKFLOW_CLIENT_SECRET':'explicit-private-deployment-value'}}}},'owned-project',root/'runtime/workflow_target.py');self.assertEqual(value['services']['application']['environment']['WORKFLOW_CLIENT_SECRET'],'explicit-private-deployment-value')
if __name__=='__main__':unittest.main()
