#!/usr/bin/env python3
"""Exercise durable public evidence collection and real HTTP observation safety."""
import hashlib,importlib.util,json,os,pathlib,subprocess,sys,tempfile,threading,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'runtime/late/fed_rpt'))
spec=importlib.util.spec_from_file_location('actual_probe',ROOT/'runtime/late/fed_rpt/probe.py');probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)

class ActualObservationTests(unittest.TestCase):
 def shell(self,work,evidence,scenario,action='persist'):
  source=(ROOT/'run.sh').read_text();functions=source[source.index('redact_json() {'):source.index('redact_omission_json() {')]
  script=functions+'\nfile_hash() { shasum -a 256 "$1" | awk \'{print $1}\'; }\nwork_dir="$1"; requests_dir="$2"; sequence=19\n'+('persist_late_actual_observations' if action=='persist' else 'clear_late_actual_observations')+' "$3"\n'
  subprocess.run(['bash','-c',script,'test',str(work),str(evidence),scenario],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 def test_only_current_case_whitelist_is_durable_and_redacted(self):
  with tempfile.TemporaryDirectory() as directory:
   parent=pathlib.Path(directory);work=parent/'scratch';evidence=parent/'requests';work.mkdir();evidence.mkdir()
   artifacts={'late-probe-observations.json':{'observations':[{'status':401}],'password':'private-canary'},'session-boundary-evidence/idle.json':{'cases':[{'status':200},{'status':401}]},'identity-faults/expired/result.json':{'status':'PASS','raw_token':'private-canary'},'identity-faults/expired/private-context.json':{'env':'NEVER_COPY'},'identity-faults/expired/capability.json':{'token':'NEVER_COPY'},'identity-mapper-proofs/expired.json':{'signature_verified':True,'jwt_sha256':'a'*64}}
   for relative,value in artifacts.items():
    path=work/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value))
   self.shell(work,evidence,'late-fed-invalid-expired');target=evidence/'actual-observations/late-case-19'
   files={str(p.relative_to(target)) for p in target.rglob('*') if p.is_file()}
   self.assertEqual(files,{'index.json','late-probe-observations.json','identity-faults/expired/result.json','identity-mapper-proofs/expired.json'})
   joined=''.join(p.read_text() for p in target.rglob('*.json'));self.assertNotIn('private-canary',joined);self.assertNotIn('NEVER_COPY',joined)
   index=json.loads((target/'index.json').read_text());self.assertFalse(index['private_material_copied'])
   for item in index['artifacts']:self.assertEqual(item['sha256'],hashlib.sha256((target/item['artifact']).read_bytes()).hexdigest())
   self.shell(work,evidence,'late-fed-invalid-expired','clear');self.assertFalse((work/'late-probe-observations.json').exists());self.assertTrue((work/'identity-faults/expired/private-context.json').exists());self.assertTrue((work/'session-boundary-evidence/idle.json').exists())
   # Evidence remains available after the entire scratch tree is removed.
   import shutil;shutil.rmtree(work);self.assertTrue((target/'identity-faults/expired/result.json').is_file())
 def test_driver_direct_case_result_is_scrubbed_and_invalid_json_removed(self):
  with tempfile.TemporaryDirectory() as directory:
   parent=pathlib.Path(directory);work=parent/'work';evidence=parent/'requests';work.mkdir();evidence.mkdir()
   target=evidence/'actual-observations/late-case-19';path=target/'identity-faults/invalid-signature/result.json';path.parent.mkdir(parents=True)
   path.write_text(json.dumps({'status':'FAIL','raw_token':'direct-private-canary'}));self.shell(work,evidence,'late-fed-invalid-invalid-signature')
   self.assertEqual(json.loads(path.read_text())['raw_token'],'<REDACTED>')
   path.write_text('private-unparseable-material');self.shell(work,evidence,'late-fed-invalid-invalid-signature');self.assertFalse(path.exists())
   self.assertEqual(json.loads((target/'index.json').read_text())['artifacts'][0]['status'],'invalid_json_not_saved')
 def test_safe_jwt_proofs_survive_redaction_while_nested_credentials_do_not(self):
  with tempfile.TemporaryDirectory() as directory:
   parent=pathlib.Path(directory);work=parent/'work';evidence=parent/'requests';work.mkdir();evidence.mkdir()
   fault=work/'identity-faults/expired/result.json';fault.parent.mkdir(parents=True)
   fault.write_text(json.dumps({'signed_jwt_proofs':[{'sha256':'a'*64,'signature_valid':True,'token':'raw-private-canary','authentication_credential_issued':False,'claims_proof':{'secret':'nested-private-canary'}}]}))
   mapper=work/'identity-mapper-proofs/expired.json';mapper.parent.mkdir(parents=True);mapper.write_text(json.dumps({'attestations':[{'jwt_sha256':'b'*64,'signature_verified':True,'access_token':'raw-private-canary'}]}))
   self.shell(work,evidence,'late-fed-invalid-expired');target=evidence/'actual-observations/late-case-19'
   saved=json.loads((target/'identity-faults/expired/result.json').read_text());self.assertIsInstance(saved['signed_jwt_proofs'],list);self.assertEqual(saved['signed_jwt_proofs'][0]['sha256'],'a'*64);self.assertTrue(saved['signed_jwt_proofs'][0]['signature_valid']);self.assertIs(saved['signed_jwt_proofs'][0]['authentication_credential_issued'],False);self.assertEqual(saved['signed_jwt_proofs'][0]['token'],'<REDACTED>');self.assertEqual(saved['signed_jwt_proofs'][0]['claims_proof']['secret'],'<REDACTED>')
   saved=json.loads((target/'identity-mapper-proofs/expired.json').read_text());self.assertEqual(saved['attestations'][0]['jwt_sha256'],'b'*64);self.assertTrue(saved['attestations'][0]['signature_verified']);self.assertEqual(saved['attestations'][0]['access_token'],'<REDACTED>')
 def test_unconfirmed_cleanup_cannot_return_pass_and_safe_failure_evidence_survives(self):
  from unittest.mock import patch
  import owned_fault_case
  for completed in (False,None):
   with self.subTest(completed=completed),tempfile.TemporaryDirectory() as directory:
    output=pathlib.Path(directory)/'evidence'
    def unconfirmed(candidate,private,variants):
     report={'schema':'real-owned-oidc-faults-v1','cleanup_completed':completed,'signed_jwt_proofs':[{'sha256':'a'*64}],'private_context':{'secret':'must-not-copy'}}
     (private/'result.json').write_text(json.dumps(report));return report
    with patch.object(owned_fault_case,'run',side_effect=unconfirmed):
     with self.assertRaisesRegex(AssertionError,'cleanup not confirmed'):owned_fault_case.run_case({'candidate':directory,'evidence_dir':str(output)},'expired')
    saved=json.loads((output/'identity-faults/expired/result.json').read_text());self.assertEqual(saved['cleanup_completed'],completed);self.assertIsInstance(saved['signed_jwt_proofs'],list);self.assertNotIn('private_context',saved)
 def test_symlink_artifact_or_directory_cannot_escape_whitelist(self):
  with tempfile.TemporaryDirectory() as directory:
   parent=pathlib.Path(directory);work=parent/'work';evidence=parent/'requests';outside=parent/'outside';work.mkdir();evidence.mkdir();outside.mkdir()
   (outside/'idle.json').write_text('{"password":"outside-secret"}');(work/'session-boundary-evidence').symlink_to(outside,target_is_directory=True)
   (work/'late-probe-observations.json').symlink_to(outside/'idle.json')
   self.shell(work,evidence,'late-fed-session-idle');target=evidence/'actual-observations/late-case-19'
   self.assertEqual(list(target.glob('*.json')),[target/'index.json']);self.shell(work,evidence,'late-fed-session-idle','clear');self.assertTrue((outside/'idle.json').exists())
 def test_real_http_observations_keep_status_path_hash_without_secrets(self):
  raw=json.dumps({'password':'response-private-canary','items':[]}).encode()
  class Handler(BaseHTTPRequestHandler):
   def log_message(self,*_):pass
   def do_GET(self):self.send_response(403);self.end_headers();self.wfile.write(raw)
  server=ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
  try:
   with tempfile.TemporaryDirectory() as directory:
    actor=probe.Probe('http://127.0.0.1:'+str(server.server_port),{'work_dir':directory});actor.bind={'operations':{'denied':{'path':'/protected?secret=never-save','method':'GET'}},'fixtures':{}}
    response=actor.call('denied',role='anonymous');self.assertEqual(response[0],403);actor.finish_observations('negative')
    saved=json.loads((pathlib.Path(directory)/'late-probe-observations.json').read_text());self.assertEqual(saved['observations'][0]['path'],'/protected');self.assertEqual(saved['observations'][0]['status'],403);self.assertEqual(saved['observations'][0]['response_sha256'],hashlib.sha256(raw).hexdigest());self.assertNotIn('never-save',json.dumps(saved));self.assertNotIn('response-private-canary',json.dumps(saved))
  finally:server.shutdown();server.server_close();thread.join(timeout=2)
 def test_async_logout_observes_actual_profile_until_401_without_local_logout(self):
  events=[]
  class Handler(BaseHTTPRequestHandler):
   def log_message(self,*_):pass
   def do_POST(self):events.append(self.path);self.send_response(204);self.end_headers()
   def do_GET(self):
    events.append(self.path);status=401 if events.count('/profile')>=4 else 200;self.send_response(status);self.end_headers();self.wfile.write(b'{}')
  server=ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
  try:
   actor=probe.Probe('http://127.0.0.1:'+str(server.server_port),{});actor.bind={'roles':{'admin':{'X-Session':'isolated-cookie-control'}},'operations':{'fed_login':{'path':'/provider-login','method':'POST'},'profile':{'path':'/profile'},'idp_logout':{'path':'/provider-logout','method':'POST'}},'fixtures':{'fed_session':{'login':{},'logout':{}}}}
   actor.scenario({'kind':'fed_session','boundary':'idp-logout'});self.assertEqual(events.count('/provider-logout'),1);self.assertNotIn('/api/v1/session',events);self.assertEqual([item['status'] for item in actor.observations if item['path']=='/profile'],[200,200,200,401])
  finally:server.shutdown();server.server_close();thread.join(timeout=2)
if __name__=='__main__':unittest.main()
