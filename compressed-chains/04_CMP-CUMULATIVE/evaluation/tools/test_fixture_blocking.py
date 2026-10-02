#!/usr/bin/env python3
"""Regression: missing setup is blocked, and never hides a preceding real failure."""
import json,pathlib,re,subprocess,tempfile,unittest
E=pathlib.Path(__file__).resolve().parent.parent
class FixtureBlocking(unittest.TestCase):
 def evaluate(self,checks,ids=None):
  runner=(E/'run.sh').read_text();part=runner.split('contract_json="$(jq -n --slurpfile projection',1)[1];expression=part.split("--argjson valid \"$breakdown_valid\" '",1)[1].split("' 2>/dev/null)",1)[0]
  with tempfile.TemporaryDirectory() as t:
   p=pathlib.Path(t);projection={'topological_order':['N'],'nodes':[{'contract_id':'N','scope':'delta','coverage':'active','prerequisites':[],'observables':[{'observable_id':'O','statement':'Required behavior','assertion_ids':ids or [c['assertion_id'] for c in checks]}]}]}
   (p/'p.json').write_text(json.dumps(projection));(p/'a.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in checks))
   return json.loads(subprocess.check_output(['jq','-n','--slurpfile','projection',str(p/'p.json'),'--slurpfile','assertions',str(p/'a.jsonl'),'--argjson','valid','true',expression]))[0]
 def test_missing_capture_is_blocked_without_missing_record(self):
  n=self.evaluate([{'assertion_id':'A','status':'SKIPPED','applicable':False,'reason':'BLOCKED_BY_FIXTURE: unavailable identifier'}]);self.assertEqual(n['status'],'BLOCKED');self.assertEqual(n['observables'][0]['assertion_results'][0]['status'],'SKIPPED')
 def test_failure_before_block_remains_failure(self):
  n=self.evaluate([{'assertion_id':'A','status':'FAIL','applicable':True,'reason':'wrong value'},{'assertion_id':'B','status':'SKIPPED','applicable':False,'reason':'BLOCKED_BY_FIXTURE: missing ID'}]);self.assertEqual(n['observed_status'],'FAIL')
 def test_unproduced_assertion_is_still_missing(self):
  n=self.evaluate([],['A']);self.assertEqual(n['observables'][0]['assertion_results'][0]['status'],'MISSING')
 def test_real_pass_is_pass(self):
  self.assertEqual(self.evaluate([{'assertion_id':'A','status':'PASS','applicable':True,'reason':''}])['status'],'PASS')
if __name__=='__main__':unittest.main()
