import importlib.util
import hashlib
import os
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))

class Tests(unittest.TestCase):
    def test_inventory_preserves_rows_and_partitions_selected_nested_assertions(self):
        import network_interruption as module
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'config').mkdir();assertions=root/'assertions.jsonl';receipt=root/'network.json'
            cases=[{'id':'one','applies_to':['candidate'],'steps':[{'assertions':[{'id':'one.1'}]},{'op':'sequence','requests':[{'assertions':[{'id':'one.2'}]}]}]},
                   {'id':'omitted','applies_to':['candidate'],'steps':[{'assertions':[{'id':'omitted.1'}]}]}]
            (root/'config/cases.json').write_text(json.dumps({'cases':cases}))
            (root/'config/contract-evaluators.json').write_text(json.dumps({'controls':{'assertions':[{'assertion_id':'lifecycle.startup','applies_to':['candidate']}]}}))
            records=[{'assertion_id':'lifecycle.startup','status':'PASS','applicable':True},{'assertion_id':'one.1','status':'SKIPPED','applicable':False},{'assertion_id':'omitted.1','status':'NOT_EVALUATED','applicable':False}]
            assertions.write_text(''.join(json.dumps(row)+'\n' for row in records));original=assertions.read_bytes();receipt.write_text('{"status":"INFRA_ERROR"}')
            result=module.inventory(root,assertions,'candidate',['one'],'',receipt,'one')
            self.assertEqual(result['unexecuted_assertion_ids'],['one.2'])
            self.assertEqual(result['produced_selected_assertion_ids'],['one.1'])
            self.assertEqual(result['produced_lifecycle_control_ids'],['lifecycle.startup'])
            self.assertEqual(result['excluded_case_ids'],['omitted'])
            self.assertEqual(result['excluded_assertion_ids'],['omitted.1'])
            self.assertEqual(result['produced_excluded_assertion_ids'],['omitted.1'])
            self.assertTrue(result['inventory_partition_valid'])
            self.assertFalse(result['observed_inventory_complete'])
            self.assertEqual(assertions.read_bytes(),original)
    def test_summary_preserves_invalid_run_status_and_null_scores_in_both_modes(self):
        source=(E/'run.sh').read_text();start=source.index('    if [[ "$DIAGNOSTIC_CASE_SELECTION" == true && -f "$summary_file" ]]');end=source.index('\n    if [[ "$role" == candidate ]]',start)
        for diagnostic,status in ((d,s) for d in ('true','false') for s in ('INFRA_ERROR','CONFIG_ERROR','UNSUPPORTED')):
            with self.subTest(diagnostic=diagnostic,status=status),tempfile.TemporaryDirectory() as folder:
                root=Path(folder);summary=root/'summary.json';summary.write_text(json.dumps({'status':status,'score':88,'assertion_score':77,'case_selection':{'complete_inventory':True},'score_breakdown':{'inherited':{'score':1},'current':{'score':1}}}))
                (root/'execution-interruption.json').write_text('{"unexecuted_assertion_ids":["one.2"]}')
                script='file_hash() { printf test-hash; }\n'+source[start:end]
                env={'PATH':__import__('os').environ['PATH'],'DIAGNOSTIC_CASE_SELECTION':diagnostic,'DIAGNOSTIC_CASE_IDS_JSON':'["one"]','summary_file':str(summary),'evidence_dir':str(root)}
                result=subprocess.run(['bash','-c',script],env=env,capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stderr);value=json.loads(summary.read_text())
                self.assertEqual(value['status'],status);self.assertIsNone(value['score']);self.assertIsNone(value['assertion_score'])
                self.assertFalse(value['case_selection']['complete_inventory']);self.assertFalse(value['observed_inventory_complete'])
                self.assertEqual(value['execution_interruption']['unexecuted_assertions'],1)
    def test_final_bindings_follow_actual_public_redaction(self):
        import network_interruption as module
        source=(E/'run.sh').read_text()
        start=source.index('    if ! python3 "$EVAL_ROOT/runtime/sentinel_scan.py"')
        end=source.index('    sentinel_hits=',start)
        for leak in (False,True):
            with self.subTest(leak=leak),tempfile.TemporaryDirectory() as folder:
                root=Path(folder);evidence=root/'evidence';evidence.mkdir()
                assertions=evidence/'assertions.jsonl';receipt=evidence/'network-window-failure.json';output=evidence/'execution-interruption.json'
                secret='C311_TEST_CREDENTIAL_FOR_REDACTION'
                row={'assertion_id':'complete-attachment-receipts.1','status':'ERROR','applicable':True,'reason':secret if leak else 'observer failed'}
                assertions.write_text(json.dumps(row,separators=(',',':'))+'\n')
                receipt.write_text(json.dumps({'status':'INFRA_ERROR','state_snapshot':{'gate_open':False,'note':secret if leak else 'closed'}},indent=4)+'\n')
                (root/'sentinel-values.json').write_text(json.dumps({'test_secret':secret}))
                (root/'product-output-index.jsonl').write_text('')
                initial=module.inventory(E,assertions,'candidate',['complete-attachment-receipts'],'',receipt,'complete-attachment-receipts')
                output.write_text(json.dumps(initial,indent=2)+'\n')
                env={**os.environ,'EVAL_ROOT':str(E),'work_dir':str(root),'evidence_dir':str(evidence),'assertions_file':str(assertions),
                     'role':'candidate','current_case':'complete-attachment-receipts','DIAGNOSTIC_CASE_SELECTION':'true','DIAGNOSTIC_CASE_IDS_JSON':'["complete-attachment-receipts"]'}
                script='mark_aggregation_failure() { exit 30; }\n'+source[start:end]
                process=subprocess.run(['bash','-c',script],env=env,capture_output=True,text=True)
                self.assertEqual(process.returncode,0,process.stderr)
                final=json.loads(output.read_text());scan=json.loads((evidence/'sentinel-scan.json').read_text())
                receipt_hash=hashlib.sha256(receipt.read_bytes()).hexdigest();assertions_hash=hashlib.sha256(assertions.read_bytes()).hexdigest()
                self.assertNotEqual(initial['network_receipt']['sha256'],receipt_hash)
                self.assertNotEqual(initial['recorded_assertions_sha256'],assertions_hash)
                self.assertEqual(final['network_receipt']['sha256'],receipt_hash)
                self.assertEqual(final['recorded_assertions_sha256'],assertions_hash)
                self.assertEqual(final['binding_phase'],'post_evidence_redaction')
                self.assertEqual(final['unexecuted_assertion_ids'],initial['unexecuted_assertion_ids'])
                self.assertEqual(json.loads(receipt.read_text())['state_snapshot']['gate_open'],False)
                self.assertEqual(scan['raw_hit_count']>0,leak)
                self.assertNotIn(secret,assertions.read_text()+receipt.read_text()+output.read_text())
                summary=evidence/'summary.json';summary.write_text(json.dumps({'status':'INFRA_ERROR','assertion_score':0,'case_selection':{'complete_inventory':True}}))
                start2=source.index('    if [[ -f "$evidence_dir/execution-interruption.json" && -f "$summary_file" ]]')
                end2=source.index('    if [[ "$role" == candidate ]]',start2)
                env['summary_file']=str(summary)
                script2="file_hash() { shasum -a 256 \"$1\" | awk '{print $1}'; }\n"+source[start2:end2]
                process=subprocess.run(['bash','-c',script2],env=env,capture_output=True,text=True)
                self.assertEqual(process.returncode,0,process.stderr)
                self.assertEqual(json.loads(summary.read_text())['execution_interruption']['sha256'],hashlib.sha256(output.read_bytes()).hexdigest())

    def test_pending_window_exits_twenty_runs_exit_trap_and_does_not_run_next_step(self):
        source=(E/'run.sh').read_text()
        start=source.index('  guard_network_window() {');end=source.index('\n  ensure_app_ready() {',start)
        function=source[start:end]
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'network-state.json').write_text('{"pending_transition":{"operation":"restart"}}')
            (root/'assertions.jsonl').write_text('')
            (root/'guard.sh').write_text(function+'\n'+r'''
note_failure() { printf '%s\n' "$*" > "$work_dir/noted"; }
trap 'printf cleanup > "$work_dir/trap"' EXIT
guard_network_window
printf invalid-next-step > "$work_dir/next"
''')
            env={'PATH':__import__('os').environ['PATH'],'EVAL_ROOT':str(E),'work_dir':str(root),'evidence_dir':str(root),'assertions_file':str(root/'assertions.jsonl'),
                 'role':'candidate','current_case':'complete-attachment-receipts','DIAGNOSTIC_CASE_SELECTION':'true','DIAGNOSTIC_CASE_IDS_JSON':'["complete-attachment-receipts"]'}
            result=subprocess.run(['bash',str(root/'guard.sh')],env=env,capture_output=True,text=True)
            self.assertEqual(result.returncode,20,result.stderr)
            self.assertTrue((root/'trap').exists());self.assertFalse((root/'next').exists())
            self.assertIn('3 lifecycle.network-observer',(root/'noted').read_text())
            receipt=json.loads((root/'execution-interruption.json').read_text())
            self.assertEqual(receipt['status'],'INFRA_ERROR');self.assertTrue(receipt['unexecuted_assertion_ids'])
            self.assertEqual((root/'assertions.jsonl').read_bytes(),b'')

if __name__=='__main__':unittest.main()
