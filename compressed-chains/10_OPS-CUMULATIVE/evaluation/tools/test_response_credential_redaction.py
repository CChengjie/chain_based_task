#!/usr/bin/env python3
import importlib.util,json,pathlib,unittest,subprocess,tempfile,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('redact_response_credentials',ROOT/'runtime/redact_response_credentials.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class RuntimeCredentialEvidence(unittest.TestCase):
 def test_utf8_boundary_keeps_serializable_preview(self):
  with tempfile.TemporaryDirectory() as temporary:
   response=pathlib.Path(temporary)/'response';response.write_text('甲乙丙')
   result=subprocess.run([sys.executable,str(ROOT/'runtime/redact_response_credentials.py'),'--response',str(response),'--max-bytes','4'],capture_output=True,check=True)
   preview=result.stdout.decode('utf-8');self.assertEqual(preview,'甲');self.assertEqual(json.loads(json.dumps({'response_summary':preview}))['response_summary'],'甲')
 def test_large_response_under_real_pipefail_pipeline(self):
  with tempfile.TemporaryDirectory() as temporary:
   path=pathlib.Path(temporary);response=path/'response.json';owned=path/'owned.json';credential='owned-large-private-identifier'
   response.write_text(json.dumps({'configuration':{'username':credential},'items':['x'*1000]*200}));owned.write_text(json.dumps({'env':{'MAIL_SMTP_USERNAME':credential}}))
   script='set -Eeuo pipefail; python3 "$1" --response "$2" --input "$3" --max-bytes 1024 | cat'
   result=subprocess.run(['bash','-c',script,'test',str(ROOT/'runtime/redact_response_credentials.py'),str(response),str(owned)],capture_output=True,check=True)
   self.assertEqual(len(result.stdout),1024);self.assertNotIn(credential.encode(),result.stdout);self.assertEqual(result.stderr,b'')
 def test_integration_username_inside_serialized_response_summary(self):
  credential='owned-smtp-private-identifier'
  response={'items':[{'configuration':{'username':credential}},{'configuration':{'username':'resident-business-name'}}],'username':'staff-business-name'}
  owned={'services':{'application':{'environment':{'MAIL_SMTP_USERNAME':credential}}}}
  summary=m.scrub(json.dumps(response),[owned]);outer=json.loads(json.dumps({'response_summary':summary}));inner=json.loads(outer['response_summary'])
  self.assertNotIn(credential,json.dumps(outer));self.assertEqual(inner['items'][0]['configuration']['username'],'<REDACTED>');self.assertEqual(inner['items'][1]['configuration']['username'],'resident-business-name');self.assertEqual(inner['username'],'staff-business-name')
 def test_escaped_credential_and_unrelated_business_clock(self):
  credential='owned-user-"private'
  owned={'env':{'MAIL_SMTP_USERNAME':credential},'backup_restore':{'business':{'session_clock':'2026-10-05T10:00:00Z','username':'business-fixture'}}}
  response=json.dumps({'configuration':{'username':credential},'date':'2026-10-05T10:00:00Z','username':'business-fixture'})
  result=m.scrub(response,[owned]);self.assertNotIn(json.dumps(credential)[1:-1],result);self.assertIn('2026-10-05T10:00:00Z',result);self.assertIn('business-fixture',result)

if __name__=='__main__':unittest.main()
