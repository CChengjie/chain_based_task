"""Exercise the runner's actual aggregation program on blocked and failed evidence."""
import json,tempfile,subprocess,unittest
from pathlib import Path
text=(Path(__file__).resolve().parent.parent / 'run.sh').read_text();start=text.index('      reduce $projection[0].topological_order[]');end=text.index("\n    ' 2>/dev/null)",start);PROGRAM=text[start:end]
class FixtureAggregationTest(unittest.TestCase):
 def aggregate(self,rows):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);projection={'topological_order':['probe'],'nodes':[{'contract_id':'probe','scope':'delta','coverage':'active','prerequisites':[],'observables':[{'observable_id':'value','assertion_ids':[r['assertion_id'] for r in rows]}]}]}
   (p/'projection.json').write_text(json.dumps(projection));(p/'assertions.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
   return json.loads(subprocess.check_output(['jq','-n','--slurpfile','projection',str(p/'projection.json'),'--slurpfile','assertions',str(p/'assertions.jsonl'),'--argjson','valid','true',PROGRAM],text=True))[0]
 def test_missing_fixture_is_blocked_not_missing_or_fail(self):
  x=self.aggregate([{'assertion_id':'a','applicable':False,'status':'SKIPPED','reason':'BLOCKED_BY_FIXTURE: prerequisite capture unavailable'}]);self.assertEqual(x['status'],'BLOCKED');self.assertEqual(x['observed_status'],'NOT_EVALUATED');self.assertEqual(x['observables'][0]['assertion_results'][0]['status'],'SKIPPED')
 def test_real_failure_retained_when_later_assertion_blocked(self):
  x=self.aggregate([{'assertion_id':'a','applicable':True,'status':'FAIL'},{'assertion_id':'b','applicable':False,'status':'SKIPPED','reason':'BLOCKED_BY_FIXTURE: prerequisite capture unavailable'}]);self.assertEqual(x['status'],'FAIL')
 def test_failed_product_precondition_is_blocked(self):
  x=self.aggregate([{'assertion_id':'a','applicable':False,'status':'SKIPPED','reason':'BLOCKED_BY_PRODUCT_PRECONDITION: upstream firing assertion failed'}]);self.assertEqual(x['status'],'BLOCKED')
 def test_observation_budget_is_blocked(self):
  x=self.aggregate([{'assertion_id':'a','applicable':False,'status':'SKIPPED','reason':'BLOCKED_BY_OBSERVATION_BUDGET: terminal state not yet observed'}]);self.assertEqual(x['status'],'BLOCKED')
 def test_pass_unchanged(self):self.assertEqual(self.aggregate([{'assertion_id':'a','applicable':True,'status':'PASS'}])['status'],'PASS')
if __name__=='__main__':unittest.main()
