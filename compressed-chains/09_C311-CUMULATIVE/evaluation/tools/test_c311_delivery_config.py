import json,pathlib,re,subprocess,unittest
EVAL=pathlib.Path(__file__).resolve().parents[1]
ROOT=EVAL.parent
ADDED={'MAP_BASE_URL','MAP_API_TOKEN','CIVICWORKS_CALLBACK_BASE_URL'}
class CumulativeInputs(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cases=json.loads((EVAL/'config/cases.json').read_text())['cases']
  case=next(c for c in cases if c['id']=='prod-delivery-notes')
  cls.predicate=next(a['matcher']['predicate'] for s in case['steps'] for a in s.get('assertions',[]) if a['id']=='prod.notes.configuration-field')
  cls.expected=json.loads(re.search(r'\)==(\[.*\])$',cls.predicate).group(1))
  cls.document=json.loads(subprocess.check_output(['ruby',str(EVAL/'runtime/parse_delivery_notes.rb'),str(ROOT/'ref-answer/customer-system/DELIVERY-NOTES.md')]))
 def accepts(self,values):
  response={'parse_ok':True,'document':{**self.document,'configuration_inputs':values}}
  return subprocess.run(['jq','-e',self.predicate],input=json.dumps(response),text=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE).returncode==0
 def test_actual_document_declares_all_required_inputs(self):
  self.assertEqual(len(self.expected),48);self.assertTrue(self.accepts(self.document['configuration_inputs']))
 def test_deleting_any_inherited_field_still_fails(self):
  inherited=set(self.expected)-ADDED;self.assertEqual(len(inherited),45)
  for removed in sorted(inherited):
   with self.subTest(removed=removed):self.assertFalse(self.accepts([v for v in self.expected if v!=removed]))
 def test_each_new_input_is_read_by_real_application_and_required(self):
  source='\n'.join(p.read_text() for p in (ROOT/'ref-answer/customer-system/cmd/app').glob('*.go') if not p.name.endswith('_test.go'))
  for name in ADDED:
   with self.subTest(name=name):
    self.assertIn('os.Getenv("'+name+'")',source)
    self.assertFalse(self.accepts([v for v in self.expected if v!=name]))
 def test_duplicate_or_undeclared_input_still_fails(self):
  self.assertFalse(self.accepts(self.expected+[self.expected[0]]));self.assertFalse(self.accepts(self.expected+['UNDECLARED_FIXTURE_CONTROL']))
if __name__=='__main__':unittest.main()
