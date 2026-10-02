import json,subprocess,tempfile,unittest
from pathlib import Path
PARSER=Path(__file__).resolve().parent.parent / 'runtime/parse_delivery_notes.rb'
class NotesParserTest(unittest.TestCase):
 def parse(self,text):
  with tempfile.NamedTemporaryFile('w',suffix='.md') as f:
   f.write(text);f.flush();p=subprocess.run(['ruby',str(PARSER),f.name],text=True,capture_output=True);return p.returncode,json.loads(p.stdout)
 def test_valid_fence_prose_is_not_document(self):self.assertEqual(self.parse('outside: fake\n```yaml\naction_kinds: [HTTP_CALL]\n```\n'),(0,{'action_kinds':['HTTP_CALL']}))
 def test_two_blocks_rejected(self):self.assertEqual(self.parse('```yaml\nx: 1\n```\n```yaml\nx: 2\n```\n')[0],1)
 def test_duplicate_keys_rejected(self):self.assertEqual(self.parse('```yaml\nx: 1\nx: 2\n```\n')[0],1)
 def test_alias_rejected(self):self.assertEqual(self.parse('```yaml\nx: &a 1\ny: *a\n```\n')[0],1)
 def test_non_mapping_rejected(self):self.assertEqual(self.parse('```yaml\n- item\n```\n')[0],1)
if __name__=='__main__':unittest.main()
