#!/usr/bin/env python3
import importlib.util,json,os,tempfile,unittest
from pathlib import Path
P=Path(__file__).with_name('compose_clock.py');spec=importlib.util.spec_from_file_location('compose_clock',P);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
BASE='2026-09-23T00:00:00Z'
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name).resolve();self.file=self.root/'resolved-compose.json'
  self.doc={'services':{'application':{'environment':{'BENCHMARK_NOW':BASE,'SECRET':'unchanged'}},'postgresql':{'environment':{'BENCHMARK_NOW':'do-not-touch'}}},'volumes':{'persistent':{}}};self.write()
 def tearDown(self):self.tmp.cleanup()
 def write(self):self.file.write_text(json.dumps(self.doc))
 def call(self):return M.advance(self.file,'application',BASE,100,self.root,now_monotonic=105.5)
 def test_elapsed_baseline_and_margin(self):
  r=self.call();self.assertEqual(r['status'],'advanced');self.assertEqual(r['value'],'2026-09-23T00:00:07.500000Z');self.assertEqual(r['elapsed_monotonic_seconds'],5.5)
 def test_absent_is_not_created(self):
  del self.doc['services']['application']['environment']['BENCHMARK_NOW'];self.write();before=self.file.read_bytes();self.assertEqual(self.call()['status'],'unchanged');self.assertEqual(self.file.read_bytes(),before)
 def test_malformed_is_not_repaired(self):
  self.doc['services']['application']['environment']['BENCHMARK_NOW']='not-an-instant';self.write();before=self.file.read_bytes();self.assertEqual(self.call()['status'],'unchanged');self.assertEqual(self.file.read_bytes(),before)
 def test_other_services_and_inputs_preserved(self):
  self.call();out=json.loads(self.file.read_text());self.assertEqual(out['services']['postgresql'],self.doc['services']['postgresql']);self.assertEqual(out['services']['application']['environment']['SECRET'],'unchanged');self.assertEqual(out['volumes'],self.doc['volumes'])
 def test_future_valid_clock_not_rewound(self):
  self.doc['services']['application']['environment']['BENCHMARK_NOW']='2026-09-24T00:00:00Z';self.write();before=self.file.read_bytes();self.assertEqual(self.call()['status'],'unchanged');self.assertEqual(self.file.read_bytes(),before)
 def test_candidate_outside_owned_root_refused(self):
  with tempfile.TemporaryDirectory() as other:
   p=Path(other)/'candidate-compose.json';p.write_text(json.dumps(self.doc));before=p.read_bytes()
   with self.assertRaises(M.OwnershipError):M.advance(p,'application',BASE,100,self.root,105)
   self.assertEqual(p.read_bytes(),before)
 def test_parent_traversal_refused(self):
  with self.assertRaises(M.OwnershipError):M.advance(self.root/".."/self.root.name/self.file.name,"application",BASE,100,self.root,105)
 def test_symlink_refused(self):
  target=self.root/'original.json';self.file.rename(target);self.file.symlink_to(target)
  with self.assertRaises(M.OwnershipError):self.call()
 def test_symlink_parent_refused(self):
  child=self.root/"real";child.mkdir();(child/"compose.json").write_text(json.dumps(self.doc));(self.root/"link").symlink_to(child,target_is_directory=True)
  with self.assertRaises(M.OwnershipError):M.advance(self.root/"link/compose.json","application",BASE,100,self.root,105)
 def test_hardlink_refused(self):
  os.link(self.file,self.root/'candidate-link.json')
  with self.assertRaises(M.OwnershipError):self.call()
 def test_monotonic_origin_must_not_be_wall_clock(self):
  with self.assertRaises(ValueError):M.advance(self.file,'application',BASE,200,self.root,105)
 def test_startup_variant_not_advanced(self):
  self.assertFalse(M.should_advance(['run','--rm','-e','BENCHMARK_NOW=2026-01-01T00:00:00Z','application'],'application'));self.assertFalse(M.should_advance(['restart','postgresql'],'application'));self.assertTrue(M.should_advance(['restart','application'],'application'));self.assertTrue(M.should_advance(['up','-d','--no-deps','--force-recreate','application'],'application'))
if __name__=='__main__':unittest.main()
