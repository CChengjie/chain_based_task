import importlib.util, unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('prepare',Path(__file__).with_name('prepare_compose.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class TestIsolation(unittest.TestCase):
    def test_shared_network_becomes_owned_without_mutating_other_service(self):
        cfg={'name':'customer','networks':{'city':{'external':True,'name':'shared'}},'services':{'application':{'build':{'context':'/candidate'},'networks':{'city':{}}},'postgresql':{'image':'postgres:16'}}}
        result=m.prepare(cfg,'test-owned','/tmp/server.py')
        self.assertEqual(result['networks']['city'],{'name':'test-owned-city'})
        self.assertNotIn('name',result)
        self.assertNotIn('environment',result['services']['postgresql'])
        self.assertEqual(result['services']['application']['environment']['WORKFLOW_API_BASE_URL'],'http://cov90-workflow-target:8090')
        observer=result['services']['cov90-workflow-target']
        self.assertIn('city',observer['networks']);self.assertEqual(observer['ports'][0]['host_ip'],'127.0.0.1')
    def test_no_fixture(self):
        self.assertNotIn('cov90-workflow-target',m.prepare({'services':{}},'owned')['services'])
if __name__=='__main__':unittest.main()
