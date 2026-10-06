#!/usr/bin/env python3
"""Exercise actual early failure helper and diagnostic summary transition."""
import json
import pathlib
import re
import subprocess
import unittest

RUNNER=pathlib.Path(__file__).resolve().parents[1]/'run.sh'
SOURCE=RUNNER.read_text()

class EarlyFailureRegression(unittest.TestCase):
    def test_startup_failure_is_recorded_before_all_calls(self):
        definition=SOURCE.index('  note_failure() {\n')
        calls=[m.start() for m in re.finditer(r'\bnote_failure\s+[1-5]\s',SOURCE)]
        self.assertTrue(calls)
        self.assertLess(definition,min(calls),'startup failure recorder must already exist')
        end=SOURCE.index('\n  mkdir -p "$requests_dir"',definition)
        function=SOURCE[definition:end]
        script='set -Eeuo pipefail\nfailure_priority=0;first_failure=;first_failure_reason=;hard_failure=;current_scope=;inherited_hard_failure=false;current_hard_failure=false\n'+function+'\nnote_failure 3 runtime.city-services "supplied City fixture failed to start"\nnote_failure 1 later-case "candidate mismatch"\nprintf "%s\\n" "$failure_priority" "$first_failure" "$first_failure_reason"\n'
        result=subprocess.run(['bash','-c',script],capture_output=True,text=True,check=True)
        self.assertEqual(result.stdout.splitlines(),['3','runtime.city-services','supplied City fixture failed to start'])
    def summary(self,status):
        match=re.search(r'jq --argjson selected "\$DIAGNOSTIC_CASE_IDS_JSON" \'([\s\S]*?)\'\s*"\$summary_file"',SOURCE)
        self.assertIsNotNone(match)
        document={'status':status,'score':12,'assertion_score':75,'score_breakdown':{'inherited':{'score':20},'current':{'score':1}}}
        result=subprocess.run(['jq','--argjson','selected','["one-case"]',match.group(1)],input=json.dumps(document),capture_output=True,text=True,check=True)
        return json.loads(result.stdout)
    def test_infrastructure_failure_remains_infrastructure_in_subset(self):
        result=self.summary('INFRA_ERROR')
        self.assertEqual(result['status'],'INFRA_ERROR')
        self.assertEqual(result['diagnostic_original_status'],'INFRA_ERROR')
        self.assertEqual(result['selected_case_ids'],['one-case'])
        self.assertIsNone(result['score'])
        self.assertFalse(result['full_evidence'])
        self.assertFalse(result['release_eligible'])
    def test_normal_subset_remains_diagnostic(self):
        for status in ('PASS','CANDIDATE_FAIL','HARD_FAIL'):
            with self.subTest(status=status):
                result=self.summary(status)
                self.assertEqual(result['status'],'DIAGNOSTIC_NOT_FULL_EVIDENCE')
                self.assertEqual(result['diagnostic_original_status'],status)
                self.assertIsNone(result['score'])
                self.assertFalse(result['full_evidence'])

if __name__=='__main__':unittest.main()
