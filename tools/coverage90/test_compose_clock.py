#!/usr/bin/env python3
import importlib.util,json,os,tempfile,unittest,subprocess,sys,time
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
 def test_empty_variant_adopts_host_mode_without_rewinding_persisted_time(self):
  result=M.adopt_host_clock(self.file,'application',self.root,now_wall='2026-10-04T00:00:00Z',now_monotonic=108)
  self.assertEqual(result['reason'],'successful_explicit_empty_benchmark_variant')
  # Restore the original older normal deployment after the real-time variant.
  result=M.advance(self.file,'application',BASE,100,self.root,now_monotonic=115)
  self.assertEqual(result['value'],'2026-10-04T00:00:09.000000Z')
  self.assertEqual(result['anchor_source'],'explicit_empty_variant_host_anchor')
  self.assertEqual((self.root/'.coverage90-clock-anchor.json').stat().st_mode&0o777,0o600)
 def test_adoption_preserves_explicit_negative_override(self):
  M.adopt_host_clock(self.file,'application',self.root,now_wall='2026-10-04T00:00:00Z',now_monotonic=108)
  self.assertFalse(M.should_advance(['run','--env','BENCHMARK_NOW=2000-01-01T00:00:00Z','application'],'application'))
  self.assertEqual(M.compose_commands(['run','--env','BENCHMARK_NOW=2000-01-01T00:00:00Z','application'],'application',self.doc),[['run','--env','BENCHMARK_NOW=2000-01-01T00:00:00Z','application']])
 def test_owned_ledger_cannot_be_a_candidate_symlink(self):
  target=self.root/'candidate-owned';target.write_text('{}')
  (self.root/'.coverage90-clock-anchor.json').symlink_to(target)
  with self.assertRaises(M.OwnershipError):M.adopt_host_clock(self.file,'application',self.root,now_wall=BASE,now_monotonic=108)
 def test_ledger_rejects_wrong_app_and_future_monotonic_origin(self):
  M.adopt_host_clock(self.file,'another-app',self.root,now_wall=BASE,now_monotonic=108)
  with self.assertRaises(ValueError):self.call()
  M.adopt_host_clock(self.file,'application',self.root,now_wall=BASE,now_monotonic=108)
  with self.assertRaises(ValueError):M.advance(self.file,'application',BASE,100,self.root,now_monotonic=107)
 def test_restart_and_start_apply_new_environment_by_recreating_only_app(self):
  for verb in ('restart','start'):
   self.assertTrue(M.should_advance([verb,'application'],'application'))
   self.assertEqual(M.compose_commands([verb,'application'],'application',self.doc),[['up','--detach','--force-recreate','--no-deps','application']])
   self.assertEqual(M.compose_commands([verb,'postgresql'],'application',self.doc),[[verb,'postgresql']])
  self.assertEqual(M.compose_commands(['restart'],'application',self.doc),[['restart','postgresql'],['up','--detach','--force-recreate','--no-deps','application']])

 def test_future_controlled_clock_not_rewound_by_empty_real_time_mode(self):
  self.doc['services']['application']['environment']['BENCHMARK_NOW']='2030-01-01T00:00:00Z';self.write()
  M.adopt_host_clock(self.file,'application',self.root,now_wall='2026-10-04T00:00:00Z',now_monotonic=108)
  result=M.advance(self.file,'application','2030-01-01T00:00:00Z',100,self.root,now_monotonic=115)
  self.assertEqual(result['value'],'2030-01-01T00:00:17.000000Z')
  self.assertEqual(result['anchor_source'],'initial_controlled_anchor')

 def test_monotonic_is_shared_across_separate_interpreters(self):
  first=float(subprocess.check_output([sys.executable,str(P),'--read-monotonic'],text=True))
  time.sleep(.2)
  second=float(subprocess.check_output([sys.executable,str(P),'--read-monotonic'],text=True))
  self.assertGreaterEqual(second-first,.18,'new interpreter reset the monotonic origin')
  self.assertLess(second-first,5)
 def test_mode_transition_anchor_is_read_by_later_interpreter(self):
  origin=float(subprocess.check_output([sys.executable,str(P),'--read-monotonic'],text=True))
  args=[sys.executable,str(P),'--project','isolated-probe','--file',str(self.file),'--app','application','--benchmark-base',BASE,'--started-at-monotonic',str(origin),'--owned-root',str(self.root)]
  adopted=json.loads(subprocess.check_output(args+['--adopt-host-clock'],text=True))
  time.sleep(.2)
  result=json.loads(subprocess.check_output(args+['--advance-only'],text=True))
  self.assertIn(result['status'],['advanced','unchanged'])
  if result['status']=='advanced':self.assertGreaterEqual(result['elapsed_monotonic_seconds'],.18)

if __name__=='__main__':unittest.main()
