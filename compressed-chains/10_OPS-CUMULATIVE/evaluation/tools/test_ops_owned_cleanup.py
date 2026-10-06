import importlib.util,json,tempfile,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('cleanup',root/'runtime/cleanup_ops_projects.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class OwnedCleanup(unittest.TestCase):
 def test_exact_owned_project(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);name='eval-run-restore-abcdef1234';f=p/(name+'.json');f.write_text('{"services":{}}');(p/'ops-owned-projects.json').write_text(json.dumps([{'project':name,'compose_file':str(f)}]));self.assertEqual(module.commands(p,'eval-run')[0][3],name)
 def test_foreign_project_is_rejected_before_command(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);f=p/'other-restore-negative.json';f.write_text('{"services":{}}');(p/'ops-owned-projects.json').write_text(json.dumps([{'project':'other-restore-negative','compose_file':str(f)}]));self.assertRaises(ValueError,module.commands,p,'eval-run')
 def test_symlink_compose_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);f=p/'actual.json';f.write_text('{"services":{}}');link=p/'eval-run-restore-negative.json';link.symlink_to(f);(p/'ops-owned-projects.json').write_text(json.dumps([{'project':'eval-run-restore-negative','compose_file':str(link)}]));self.assertRaises(ValueError,module.commands,p,'eval-run')
if __name__=='__main__':unittest.main()
