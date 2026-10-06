"""Evaluator boundary regressions: real HTTP observations; mocked store adapter only.

These receipts never contribute product score. Real candidate store recovery is
separately exercised by verification/test_ops_archive.py with actual PostgreSQL.
"""
import hashlib,importlib.util,io,json,pathlib,socket,subprocess,tarfile,tempfile,threading,time,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from unittest.mock import patch
EVAL=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('ops_probe',EVAL/'runtime/late/c311_ops/probe.py');probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
class OPSProbe(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.dir=pathlib.Path(self.tmp.name);self.target_status=200;self.wrong_published=False;self.target_record={'id':'restored-id','value':'accepted'};self.health_disconnects=0;self.business_disconnects=0;self.health_status=200
  owner=self
  class Handler(BaseHTTPRequestHandler):
   def log_message(self,*args):pass
   def do_GET(self):
    target=self.server is owner.servers[1]
    attribute='health_disconnects' if self.path=='/healthz' else 'business_disconnects'
    if target and getattr(owner,attribute)>0:
     setattr(owner,attribute,getattr(owner,attribute)-1);self.connection.shutdown(socket.SHUT_RDWR);self.connection.close();return
    status=owner.health_status if self.path=='/healthz' else owner.target_status;body={'ready':True} if self.path=='/healthz' else owner.target_record
    self.send_response(status);self.end_headers();self.wfile.write(json.dumps(body).encode())
  self.servers=[ThreadingHTTPServer(('127.0.0.1',0),Handler) for _ in range(3)]
  self.threads=[threading.Thread(target=s.serve_forever,daemon=True) for s in self.servers]
  for t in self.threads:t.start()
  self.base,self.restored,self.negative=['http://127.0.0.1:'+str(s.server_port) for s in self.servers]
  for name in ['backup','restore']:(self.dir/name).write_text('#!/bin/sh\nexit 0\n')
  (self.dir/'DELIVERY-NOTES.md').write_text('Backup ./backup; restore ./restore')
  self.business={'business':{'records':['restored-id']}};self.recovery={'queues':[{'id':'queued'}],'reminders':[{'id':'reminder'}],'integration_clients':{'id':'mapping'}}
  files=io.BytesIO()
  with tarfile.open(fileobj=files,mode='w') as t:
   row=tarfile.TarInfo('./real-file');row.size=4;t.addfile(row,io.BytesIO(b'real'))
  self.members={'postgres/database.dump':b'PGDMPfake-regression-only','attachments/files.tar':files.getvalue(),'recovery/state.json':json.dumps(self.recovery).encode()}
  self.archive=self.dir/'archive.tar.gz'
  prefix=['docker','compose','-p','owned','-f','owned.json'];target=['docker','compose','-p','owned-restore-a1b2c3d4e5','-f','target.json'];negative=['docker','compose','-p','owned-restore-negative','-f','negative.json']
  obs={k:{'path':'/actual','expected':self.target_record.copy()} for k in ['accounts','records','attachments','audit','workflows','recovery']}
  self.fixture={'runtime_only_secret_canaries':['not-persisted-canary'],'backup_restore':{'isolated_owned_stores':True,'archive_path':str(self.archive),'invalid_archive_path':str(self.dir/'missing'),'backup_documented_command':'./backup','restore_documented_command':'./restore','backup_argv':[str(self.dir/'backup')],'backup_invalid_argv':[str(self.dir/'backup'),'invalid'],'restore_argv':[str(self.dir/'restore')],'restore_invalid_argv':[str(self.dir/'restore'),'invalid'],'source_compose':prefix,'restore_compose':target,'restore_base_url':self.restored,'postgres_business_expected':self.business,'recovery_expected':self.recovery,'attachment_file_hashes':{'real-file':hashlib.sha256(b'real').hexdigest()},'restore_observations':obs,'restore_invalid_target_project':'owned-restore-negative'},'negative_restore':{'base_url':self.negative,'cleanup_argv':negative+['down']}}
 def tearDown(self):
  for s in self.servers:s.shutdown();s.server_close()
  for t in self.threads:t.join()
  self.tmp.cleanup()
 def execute(self,scenario,store_error=False,wrong_business=False):
  with tarfile.open(self.archive,'w:gz') as t:
   for name,body in self.members.items():
    row=tarfile.TarInfo(name);row.size=len(body);t.addfile(row,io.BytesIO(body))
  f=self.dir/'profile.json';f.write_text(json.dumps(self.fixture))
  keys=['command','postgres','attachments','recovery','secrets','failure'] if scenario=='backup' else ['command','accounts','records','attachments','audit','workflows','recovery','failure']
  step={'assertions':[{'id':'test.'+k} for k in keys]};ctx={'candidate_path':str(self.dir),'compose_project':'owned','app_service':'application','env':{'LATE_C311_OPS_FIXTURE_JSON':str(f)}}
  def executor(argv,*args,**kwargs):
   if 'port' in argv:return ('127.0.0.1:'+str(self.servers[1].server_port+(1 if self.wrong_published else 0))).encode()
   if store_error and 'pg_restore' in ' '.join(argv):raise RuntimeError('real-adapter failure mutant')
   return b''
  def command(argv,*args,**kwargs):return subprocess.CompletedProcess(argv,2 if 'invalid' in argv else 0,b'',b'')
  with patch.object(probe,'execute',side_effect=executor),patch.object(probe,'sql',return_value={} if wrong_business else self.business),patch.object(probe.subprocess,'run',side_effect=command):
   return probe.run('10_OPS-CUMULATIVE:'+scenario,step,ctx,self.base)['assertions']
 def test_invalid_dump_never_passes_postgres(self):self.assertEqual(self.execute('backup',store_error=True)['test.postgres']['status'],'FAIL')
 def test_wrong_restored_sql_never_passes_postgres(self):self.assertEqual(self.execute('backup',wrong_business=True)['test.postgres']['status'],'FAIL')
 def test_missing_attachment_member_never_passes(self):
  self.members.pop('attachments/files.tar');self.assertEqual(self.execute('backup')['test.attachments']['status'],'FAIL')
 def test_missing_recovery_member_fails(self):
  self.members.pop('recovery/state.json');self.assertEqual(self.execute('backup')['test.recovery']['status'],'FAIL')
 def test_source_endpoint_cannot_masquerade_as_restore(self):
  self.fixture['backup_restore']['restore_base_url']=self.base
  r=self.execute('restore')
  for key in ['accounts','records','attachments','audit','workflows','recovery']:self.assertNotEqual(r['test.'+key]['status'],'PASS')
 def test_equal_400_bodies_cannot_pass_restore(self):
  self.target_status=400;self.target_record={'error':'VALIDATION_ERROR'}
  for obs in self.fixture['backup_restore']['restore_observations'].values():obs['expected']=self.target_record
  r=self.execute('restore')
  for key in ['accounts','records','attachments','audit','workflows','recovery']:self.assertEqual(r['test.'+key]['status'],'FAIL')
 def test_wrong_real_restored_representation_fails(self):
  self.target_record={'id':'different-id','value':'accepted'};self.assertEqual(self.execute('restore')['test.records']['status'],'FAIL')
 def test_source_compose_project_cannot_masquerade_as_restore(self):
  self.fixture['backup_restore']['restore_compose']=self.fixture['backup_restore']['source_compose']
  self.assertNotEqual(self.execute('restore')['test.records']['status'],'PASS')
 def test_unpublished_http_endpoint_cannot_masquerade_as_restore(self):
  self.wrong_published=True;self.assertNotEqual(self.execute('restore')['test.records']['status'],'PASS')
 def test_initial_http_disconnect_is_retried_only_for_readiness(self):
  self.health_disconnects=2
  result=self.execute('restore')
  self.assertEqual(result['test.accounts']['status'],'PASS');self.assertEqual(result['test.records']['status'],'PASS')
 def test_persistently_not_ready_is_bounded_and_cannot_pass(self):
  self.health_status=503;started=time.monotonic()
  observation=probe.wait_restored_readiness(self.restored,budget=.3)
  self.assertFalse(observation['ready']);self.assertEqual(observation['last_status'],503);self.assertLess(time.monotonic()-started,2)
 def test_business_disconnect_is_not_swallowed_by_readiness_retry(self):
  self.business_disconnects=1
  self.assertNotEqual(self.execute('restore')['test.accounts']['status'],'PASS')
if __name__=='__main__':unittest.main()
