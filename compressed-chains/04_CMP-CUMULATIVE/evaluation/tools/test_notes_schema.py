#!/usr/bin/env python3
import json,pathlib,subprocess,tempfile,unittest
E=pathlib.Path(__file__).resolve().parent.parent
class NotesSchema(unittest.TestCase):
 def parse(self,text):
  with tempfile.NamedTemporaryFile(mode='w') as f:
   f.write(text);f.flush();return json.loads(subprocess.check_output(['ruby',str(E / 'runtime/notes_schema.rb'),f.name]))
 def test_two_blocks_rejected(self):self.assertFalse(self.parse('```yaml\na: 1\n```\n```yaml\nb: 2\n```\n')['parse_ok'])
 def test_missing_block_rejected(self):self.assertFalse(self.parse('prose only')['parse_ok'])
 def test_malformed_yaml_rejected(self):self.assertFalse(self.parse('```yaml\na: [\n```\n')['parse_ok'])
 def test_yaml_must_be_object(self):self.assertFalse(self.parse('```yaml\n- one\n```\n')['parse_ok'])
 def test_exact_keys_matcher_rejects_legacy_schema(self):
  c=json.loads((E / 'config/cases.json').read_text());a=next(a for x in c['cases'] if x['id']=='cmp-expanded-delivery-notes-schema' for s in x['steps'] for a in s['assertions'] if a['id']=='cmp.expand.notes.exact-top-level-keys')
  keys=['launch_command','health_endpoint','migrations','configuration_inputs','test_command','served_roots','provisioned_modules','provision_evidence'];fixture={'data':dict.fromkeys(keys)}
  self.assertEqual(subprocess.run(['jq','-e',a['matcher']['predicate']],input=json.dumps(fixture),text=True,capture_output=True).returncode,0)
  fixture['data'].pop('provisioned_modules');fixture['data']['seed_accounts']=[]
  self.assertNotEqual(subprocess.run(['jq','-e',a['matcher']['predicate']],input=json.dumps(fixture),text=True,capture_output=True).returncode,0)
if __name__=='__main__':unittest.main()
