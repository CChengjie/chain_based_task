import json,subprocess,tempfile,unittest
from pathlib import Path
from predicate_adapter import bind
class PredicateTests(unittest.TestCase):
    def test_values_remain_data_including_quotes_and_jq_syntax(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);value='id" | error("injected") | "'
            (p/'save-id').write_text(json.dumps(value));expr,values=bind('.id=="{{saved.id}}"',p,{})
            (p/'bindings').write_text(json.dumps(values))
            r=subprocess.run(['jq','-e','--slurpfile','bindings',str(p/'bindings'),expr],input=json.dumps({'id':value}),text=True,capture_output=True)
            self.assertEqual(r.returncode,0,r.stderr)
    def test_missing_and_null_values_are_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            with self.assertRaises(ValueError):bind('.id=="{{saved.id}}"',p,{})
            (p/'save-id').write_text('null')
            with self.assertRaises(ValueError):bind('.id=="{{saved.id}}"',p,{})
    def test_generated_url_bound_as_value(self):
        expr,values=bind('.url=="{{generated.app_base_url}}"',Path('/tmp'),{'app_base_url':'http://localhost:1234'})
        self.assertNotIn('localhost',expr);self.assertIn('http://localhost:1234',values.values())
if __name__=='__main__':unittest.main()
