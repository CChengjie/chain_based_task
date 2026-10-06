import importlib.util,json,tempfile,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('scan',root/'runtime/sentinel_scan.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan)
class RegistryScan(unittest.TestCase):
 def setup_paths(self,root,register=True):
  work=root/'work';evidence=root/'evidence';work.mkdir();evidence.mkdir();name='run-owned-restore-abcdef1234';f=work/(name+'.json');f.write_text(json.dumps({'services':{},'value':'owned-sensitive-value'}))
  if register:(work/'ops-owned-projects.json').write_text(json.dumps([{'project':name,'compose_file':str(f)}]))
  return work,evidence,f
 def test_only_registered_private_config_exempted(self):
  with tempfile.TemporaryDirectory() as d:
   work,evidence,f=self.setup_paths(Path(d));(evidence/f.name).write_bytes(f.read_bytes());(work/'application.log').write_text('owned-sensitive-value');r=scan.scan(work,evidence,['owned-sensitive-value'],'run-owned');self.assertEqual(r['raw_hit_count'],2);self.assertEqual(len(r['owned_input_hits']),1);self.assertEqual(r['ops_registry_status'],'validated')
 def test_unregistered_same_name_is_scanned(self):
  with tempfile.TemporaryDirectory() as d:
   work,evidence,f=self.setup_paths(Path(d),False);r=scan.scan(work,evidence,['owned-sensitive-value'],'run-owned');self.assertEqual(r['raw_hit_count'],1)
 def test_foreign_config_path_cannot_exempt_work_artifact(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);work,evidence,f=self.setup_paths(root);external=root/f.name;external.write_bytes(f.read_bytes());(work/'ops-owned-projects.json').write_text(json.dumps([{'project':'run-owned-restore-abcdef1234','compose_file':str(external)}]));r=scan.scan(work,evidence,['owned-sensitive-value'],'run-owned');self.assertEqual(r['raw_hit_count'],1);self.assertEqual(r['ops_registry_status'],'invalid_no_exemption')
if __name__=='__main__':unittest.main()
