"""Compose defaults and failed evaluator helpers must not become product failures."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
import observed_compose


class Tests(unittest.TestCase):
    def test_ungating_preserves_legal_entrypoint_and_command_semantics(self):
        for entry in ({},{'entrypoint':None},{'entrypoint':''},{'entrypoint':[]},
                      {'entrypoint':'/app --serve'},{'entrypoint':['/app','--serve']},
                      {'entrypoint':'/evaluation-gate/gate'},
                      {'entrypoint':['/app','/evaluation-gate/gate']}):
            for command in ({},{'command':None},{'command':'serve'},{'command':['serve']}):
                with self.subTest(entry=entry,command=command),tempfile.TemporaryDirectory() as folder:
                    path=Path(folder)/'compose.json';app={**entry,**command,'volumes':[{'target':'/data','source':'data'}]}
                    path.write_text(json.dumps({'services':{'application':app}}));before=path.read_bytes()
                    actual=observed_compose.ungated_compose(path)['services']['application']
                    self.assertEqual(actual,app);self.assertEqual(path.read_bytes(),before)

    def test_only_controlled_list_gate_is_removed(self):
        for tail in ([],['/app'],['/app','serve']):
            with self.subTest(tail=tail),tempfile.TemporaryDirectory() as folder:
                path=Path(folder)/'compose.json';app={'entrypoint':['/evaluation-gate/gate',*tail],'command':['version'],
                    'volumes':[{'target':'/evaluation-gate','source':'owned-gate'},{'target':'/data','source':'data'}]}
                path.write_text(json.dumps({'services':{'application':app}}))
                actual=observed_compose.ungated_compose(path)['services']['application']
                self.assertEqual(actual,{**app,'entrypoint':tail,'volumes':[{'target':'/data','source':'data'}]})

    def test_failed_helper_cannot_reuse_previous_product_exit_or_evidence(self):
        source=(E/'run.sh').read_text()
        def function(name,next_name):
            return source[source.index('  '+name+'() {'):source.index('\n  '+next_name+'() {',source.index('  '+name+'() {'))]
        startup=function('run_startup_variant','run_log_scan')
        one=function('assert_one','restart_service')
        process=function('assert_process','assert_status_range')
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'network-state.json').write_text('{}')
            (root/'compose.json').write_text('{"services":{"application":{"entrypoint":null,"environment":{}}}}')
            (root/'manifest.json').write_text('{"runtime":{"allowed_environment_keys":[]}}')
            (root/'prior.log').write_text('previous HTTP_METRICS_PASSWORD diagnostic')
            script=r'''
work_dir="$1"; requests_dir="$1"; EVAL_ROOT="$2"; MANIFEST_FILE="$1/manifest.json"
project=c311-eval-unit; compose_file="$1/compose.json"; sequence=7; app_service=application; current_case=current-startup; current_operation=startup_variant
runtime_mode=compose; generated_compose=false; last_process_state=exited; last_process_exit_code=2; last_status=2; last_process_elapsed=19
last_response_file="$1/prior.log"; last_request_file="$1/prior.log"; last_variant_log_file="$1/prior.log"; last_body="previous HTTP_METRICS_PASSWORD diagnostic"
last_startup_rejected=true; last_process_listener_open=true; last_error=; failure_priority=0
expand_runtime_value() { printf '%s' "$1"; }
redact() { sed 's/unit-secret-credential/<REDACTED>/g'; }
file_hash() { shasum -a 256 "$1" | awk '{print $1}'; }
python3() { printf 'controlled helper diagnostic unit-secret-credential\n' >&2; return 20; }
docker() { printf forbidden-docker >> "$work_dir/invalid-docker-call"; return 99; }
record() { jq -nc --arg id "$1" --arg status "$2" --arg evidence "$last_request_file" --arg actual "$5" '{id:$id,status:$status,evidence:$evidence,actual:$actual}' >> "$work_dir/rows.jsonl"; }
note_failure() { if (( $1 > failure_priority )); then failure_priority=$1; fi; }
assert_text() { record "$1" FAIL "$2" text stale prior true; }
'''
            script+='\n'+startup+'\n'+process+'\n'+one+'\n'+r'''
run_startup_variant '{"environment":{"HTTP_METRICS_PASSWORD":"bad"},"expect_exit":"nonzero"}' || result=$?
assert_one '{"id":"current.process","type":"process","contract":"exact","matcher":{"exit":"zero","listener":"open"}}' current
assert_one '{"id":"current.stdout","type":"text","contract":"exact","source":{"kind":"process_stdout"},"matcher":{"pattern":"expected"}}' current
jq -n --arg state "$last_process_state" --arg exit "$last_process_exit_code" --arg body "$last_body" --arg variant_log "$last_variant_log_file" --arg evidence "$last_request_file" --argjson priority "$failure_priority" '{state:$state,exit:$exit,body:$body,variant_log:$variant_log,evidence:$evidence,priority:$priority}' > "$work_dir/result.json"
'''
            result=subprocess.run(['bash','-c',script,'test',str(root),str(E)],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            observed=json.loads((root/'result.json').read_text());rows=[json.loads(line) for line in (root/'rows.jsonl').read_text().splitlines()]
            self.assertEqual([r['status'] for r in rows],['ERROR','ERROR'])
            self.assertEqual(observed['state'],'observation_failed');self.assertEqual(observed['exit'],'-1')
            self.assertEqual(observed['variant_log'],'');self.assertEqual(observed['priority'],3)
            receipt=Path(observed['evidence']);self.assertNotEqual(receipt,root/'prior.log')
            self.assertTrue(all(r['evidence']==str(receipt) for r in rows))
            binding=json.loads(receipt.read_text());self.assertEqual(binding['case_id'],'current-startup')
            self.assertEqual(binding['sequence'],7);self.assertEqual(binding['status'],'INFRA_ERROR')
            self.assertEqual(binding['helper_exit_code'],20)
            self.assertNotIn('unit-secret-credential',receipt.read_text())
            self.assertNotIn('HTTP_METRICS_PASSWORD',observed['body'])
            self.assertFalse((root/'invalid-docker-call').exists())


if __name__=='__main__':unittest.main()
