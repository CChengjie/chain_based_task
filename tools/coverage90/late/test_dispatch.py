"""Reject missing receipts, unsafe dispatch and fixture mutation rather than score PASS."""
import importlib.util,json,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('dispatch',Path(__file__).with_name('dispatch.py'));d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
class DispatchTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);p=self.root/'runtime/late/common/probe.py';p.parent.mkdir(parents=True);p.write_text('# actual callable placeholder for transport test\n');self.step=self.root/'step.json';self.ctx=self.root/'ctx.json';self.step.write_text(json.dumps({'adapter':'runtime/late/common/probe.py','scenario':'utc','assertions':[{'id':'a'}]}));self.ctx.write_text('{}');self.args=SimpleNamespace(evaluation=self.root,step_json=self.step,context_json=self.ctx,base_url='http://127.0.0.1:1')
 def tearDown(self):self.tmp.cleanup()
 def test_missing_assertion_receipt_is_not_pass(self):
  r=SimpleNamespace(returncode=0,stdout='{"status":"pass","assertions":{}}')
  with patch.object(d.subprocess,'run',return_value=r),self.assertRaisesRegex(ValueError,'missing/extra'):d.run(self.args)
 def test_fixture_mutation_invalidates_receipt(self):
  fixture=self.root/'fixture.json';fixture.write_text('{}')
  def execute(*args,**kw):
   fixture.write_text('{"changed":true}')
   return SimpleNamespace(returncode=0,stdout='{"status":"pass","assertions":{"a":{"status":"PASS"}}}')
  with patch.dict(d.os.environ,{'EVAL_LATE_BINDINGS':str(fixture)},clear=True),patch.object(d.subprocess,'run',side_effect=execute):self.assertEqual(d.run(self.args)['assertions']['a']['status'],'BLOCKED')
 def test_unknown_adapter_never_executes(self):
  self.step.write_text(json.dumps({'adapter':'../candidate/arbitrary.py','assertions':[{'id':'a'}]}))
  with patch.object(d.subprocess,'run') as mocked,self.assertRaisesRegex(ValueError,'allowlisted'):
   d.run(self.args)
  mocked.assert_not_called()
 def test_real_fail_receipt_preserved(self):
  r=SimpleNamespace(returncode=0,stdout='{"status":"fail","assertions":{"a":{"status":"FAIL"}}}')
  with patch.object(d.subprocess,'run',return_value=r):self.assertEqual(d.run(self.args)['assertions']['a']['status'],'FAIL')
if __name__=='__main__':unittest.main()
