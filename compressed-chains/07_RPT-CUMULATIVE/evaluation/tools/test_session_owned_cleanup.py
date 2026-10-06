#!/usr/bin/env python3
"""Check the actual session driver's bounded cleanup and fail-closed evidence."""
import ast,json,subprocess,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
DRIVER=Path(__file__).resolve().parents[1]/'runtime/late/fed_rpt/session_driver.py'
function=next(n for n in ast.parse(DRIVER.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='cleanup')
class CleanupTests(unittest.TestCase):
 def run_cleanup(self,mode='ok'):
  with tempfile.TemporaryDirectory(prefix='sys-city-runtime-') as directory:
   folder=Path(directory);config=folder/'services.json';config.write_text('{}')
   co=['docker','compose','--project-name','sys-pilot-1234abcd','-f','/private/product.yml'];fi={'services_compose':['docker','compose','--project-name','sys-pilot-1234abcd-city','-f',str(config)],'fixture_root':folder}
   calls=[];ns={'Path':Path,'time':time,'subprocess':subprocess,'cleanup_receipts':[]}
   exec(compile(ast.Module(body=[function],type_ignores=[]),str(DRIVER),'exec'),ns)
   def command(argv,**kw):
    calls.append((argv,kw));self.assertGreater(kw['timeout'],0);self.assertLessEqual(kw['timeout'],45)
    if 'down' in argv and mode=='timeout' and 'sys-pilot-1234abcd' in argv:raise subprocess.TimeoutExpired(['SECRET-SHOULD-NOT-LEAK'],kw['timeout'])
    if 'down' in argv and mode=='provider-fails' and 'sys-pilot-1234abcd-city' in argv:return subprocess.CompletedProcess(argv,7,'','SECRET-SHOULD-NOT-LEAK')
    if argv[:3]==['docker','network','inspect']:return subprocess.CompletedProcess(argv,1,'','Error response from daemon: network sys-pilot-net-1234abcd not found')
    if argv[:3]==['docker','ps','-aq'] and mode=='residue' and 'label=com.docker.compose.project=sys-pilot-1234abcd' in argv:return subprocess.CompletedProcess(argv,0,'owned-container\n','')
    if argv[:3]==['docker','rm','-f'] and mode=='residue':return subprocess.CompletedProcess(argv,1,'','SECRET-SHOULD-NOT-LEAK')
    return subprocess.CompletedProcess(argv,0,'','')
   failure=None
   with patch('subprocess.run',side_effect=command):
    try:ns['cleanup'](co,'sys-pilot-net-1234abcd',{},fi)
    except RuntimeError as error:failure=str(error)
   return ns['cleanup_receipts'][-1],calls,failure
 def test_success_requires_actual_label_and_network_absence(self):
  receipt,calls,error=self.run_cleanup();self.assertIsNone(error);self.assertEqual(receipt['status'],'PASS');self.assertFalse(receipt['remaining_resources']['network_present']);self.assertEqual(len([x for x in calls if x[0][:3]==['docker','ps','-aq']]),4)
 def test_provider_nonzero_cannot_be_pass(self):
  receipt,calls,error=self.run_cleanup('provider-fails');self.assertEqual(receipt['status'],'FAIL');self.assertIn('provider-down',error);self.assertNotIn('SECRET',json.dumps(receipt)+error);self.assertTrue(any('inspect' in x[0] for x in calls))
 def test_residue_cannot_be_pass(self):
  receipt,calls,error=self.run_cleanup('residue');self.assertEqual(receipt['status'],'FAIL');self.assertEqual(receipt['remaining_resources']['sys-pilot-1234abcd-containers'],1);self.assertNotIn('SECRET',json.dumps(receipt)+error)
 def test_timeout_continues_other_owned_cleanup(self):
  receipt,calls,error=self.run_cleanup('timeout');self.assertEqual(receipt['status'],'FAIL');self.assertNotIn('SECRET',json.dumps(receipt)+error);self.assertTrue(any('sys-pilot-1234abcd-city' in x[0] and 'down' in x[0] for x in calls));self.assertTrue(any('inspect' in x[0] for x in calls))
if __name__=='__main__':unittest.main()
