"""Reject unrelated, skipped, stale, and semantically incomplete certification receipts."""
import hashlib
import json
import tempfile
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch
import build_projection as projection


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.location = patch.object(projection, 'EVALUATION', self.root)
        self.location.start()
        self.addCleanup(self.location.stop)
        self.addCleanup(self.temporary.cleanup)
        self.binding = {'contract_id': 'CONTRACT', 'observable_id': 'observable'}
        self.assertion = {'id': 'assertion', 'matcher': {'predicate': '["one", "two"] as $wanted | [.checks[]|select(.id as $id | $wanted|index($id))] as $actual | ($actual|map(.id)|sort)==($wanted|sort) and all($actual[]; .status=="PASS" or .pass==true)'}}
        self.definition = {'assertion': ({'id': 'case'}, {'op': 'sys_probe', 'probe': 'shutdown'}, self.assertion)}
        self.allowed = {'assertion': self.binding}
        self.receipt = {'schema': 'sys-foundation-probe-v1', 'case_id': 'shutdown', 'status': 'pass',
                        'checks': [{'id': 'one', 'pass': True}, {'id': 'two', 'pass': True}], 'coverage_gaps': []}

    def evidence(self, kind='positive'):
        path = self.root / 'probe.json'
        path.write_text(json.dumps(self.receipt))
        return {'path': path.name, 'sha256': projection.sha256(path), 'format': 'probe-json',
                'result': 'PASS' if kind == 'positive' else 'DETECTED', 'assertion_ids': ['assertion']}

    def check(self, record, kind='positive'):
        return projection.checked_evidence([record], kind, self.allowed, self.definition)

    def test_exact_positive_and_targeted_negative(self):
        self.assertEqual(self.check(self.evidence()), {'assertion'})
        self.receipt['checks'][0]['pass'] = False
        self.receipt['status'] = 'fail'
        self.assertEqual(self.check(self.evidence('negative'), 'negative'), {'assertion'})

    def test_label_pass_cannot_replace_receipt(self):
        record = self.evidence()
        (self.root / record['path']).write_text('{"status":"PASS"}')
        record['sha256'] = projection.sha256(self.root / record['path'])
        with self.assertRaises(ValueError): self.check(record)

    def test_unrelated_failure_is_not_a_negative_detection(self):
        self.receipt['status'] = 'fail'
        self.receipt['checks'].append({'id': 'other-contract', 'pass': False})
        with self.assertRaises(ValueError): self.check(self.evidence('negative'), 'negative')

    def test_missing_and_duplicate_check_cannot_hide_gap(self):
        self.receipt['checks'] = [{'id': 'one', 'pass': True}, {'id': 'one', 'pass': True}]
        with self.assertRaises(ValueError): self.check(self.evidence())

    def test_negative_may_stop_after_explicit_target_failure(self):
        self.receipt['status'] = 'fail'
        self.receipt['checks'] = [{'id': 'one', 'pass': False}]
        self.assertEqual(self.check(self.evidence('negative'), 'negative'), {'assertion'})
        self.receipt['checks'] = []
        with self.assertRaises(ValueError): self.check(self.evidence('negative'), 'negative')
        self.receipt['checks'] = [{'id': 'one', 'pass': True}]
        with self.assertRaises(ValueError): self.check(self.evidence())

    def test_stale_hash(self):
        record = self.evidence()
        (self.root / record['path']).write_text('{}')
        with self.assertRaises(ValueError): self.check(record)

    def test_other_contract_assertion_rejected(self):
        record = self.evidence()
        record['assertion_ids'] = ['unrelated']
        with self.assertRaises(ValueError): self.check(record)

    def test_wrong_case_and_coverage_gap_rejected(self):
        self.receipt['case_id'] = 'database-persistence'
        with self.assertRaises(ValueError): self.check(self.evidence())
        self.receipt['case_id'] = 'shutdown'
        self.receipt['coverage_gaps'] = ['handler-entry-not-observed']
        with self.assertRaises(ValueError): self.check(self.evidence())

    def test_scoped_gap_blocks_exact_observable_not_unrelated_mail_clause(self):
        (self.root / 'R').mkdir()
        dag = {'task_id': '02_SYS-CUMULATIVE', 'nodes': [{'scope': 'delta',
               'observables': [{'id': 'sys-smtp.16-2'}, {'id': 'sys-smtp.16-12'}],
               'behavior_refs': [{'task_id': '02_SYS-CUMULATIVE', 'provisions': ['16.2', '16.12']}]}]}
        (self.root / 'R/contract-dag.yaml').write_text(json.dumps(dag))
        self.definition['assertion'][1]['probe'] = 'mail'
        self.receipt['schema'] = 'sys-mail-probe-v1'
        self.receipt['coverage_gaps'] = [{'provision': '16.12', 'reason': 'Missing-template fallback has no observer.'}]
        with patch.object(projection, 'TASK', self.root):
            self.binding['observable_id'] = 'sys-smtp.16-2'
            self.assertEqual(self.check(self.evidence()), {'assertion'})
            self.binding['observable_id'] = 'sys-smtp.16-12'
            with self.assertRaises(ValueError): self.check(self.evidence())
            self.binding['observable_id'] = 'sys-unknown.16-2'
            with self.assertRaises(ValueError): self.check(self.evidence())

    def test_unscoped_and_malformed_gaps_remain_conservative(self):
        with patch.object(projection, 'observable_source_provisions', return_value={'16.2'}):
            for gaps in (['unknown-layout'], [{'reason': 'No clause given'}], [{'provision': '16.12'}], 'unknown'):
                self.receipt['coverage_gaps'] = gaps
                with self.assertRaises(ValueError): self.check(self.evidence())

    def test_parent_gap_blocks_child_and_long_horizon_keeps_unrelated_checks(self):
        with patch.object(projection, 'observable_source_provisions', return_value={'17.9(a)'}):
            self.assertTrue(projection.relevant_coverage_gap([{'provision': '17.9', 'reason': 'Lifetime unobservable'}], 'bound'))
        self.definition['assertion'][1]['probe'] = 'long-horizon'
        self.receipt['schema'] = 'sys-long-horizon-v1'
        self.receipt['coverage_gaps'] = [{'provision': '17.9', 'reason': 'Attachment lifetime unobservable'}]
        with patch.object(projection, 'observable_source_provisions', return_value={'11.27'}):
            self.assertEqual(self.check(self.evidence()), {'assertion'})

    def test_infra_and_not_run_are_not_product_detections(self):
        for status in ('INFRA_ERROR', 'NOT_RUN', 'BLOCKED'):
            self.receipt['checks'][0] = {'id': 'one', 'status': status}
            with self.assertRaises(ValueError): self.check(self.evidence('negative'), 'negative')

    def assertion_receipt(self):
        raw = self.evidence()
        observation = {'path': raw['path'], 'sha256': raw['sha256']}
        row = {'assertion_id': 'assertion', 'case_id': 'case', **self.binding,
               'matcher': self.assertion['matcher'], 'applicable': True, 'status': 'PASS',
               'evidence': str(self.root / raw['path'])}
        path = self.root / 'assertions.jsonl'
        path.write_text(json.dumps(row)+'\n')
        record = {'path': path.name, 'sha256': projection.sha256(path), 'format': 'assertions-jsonl',
                  'result': 'PASS', 'assertion_ids': ['assertion'], 'observations': {'assertion': observation}}
        return row, record

    def test_assertion_receipt_requires_matching_definition_and_raw_checks(self):
        row, record = self.assertion_receipt()
        self.assertEqual(self.check(record), {'assertion'})
        row['observable_id'] = 'other'
        (self.root / record['path']).write_text(json.dumps(row)+'\n')
        record['sha256'] = projection.sha256(self.root / record['path'])
        with self.assertRaises(ValueError): self.check(record)

    def test_redacted_matcher_requires_exact_current_digest(self):
        row, record = self.assertion_receipt()
        original=row['matcher'];row['matcher']={'predicate':'<REDACTED>'}
        for digest in (None,'0'*64,projection.matcher_sha256(original)):
            row['matcher_sha256']=digest
            (self.root/record['path']).write_text(json.dumps(row)+'\n')
            record['sha256']=projection.sha256(self.root/record['path'])
            if digest==projection.matcher_sha256(original):self.assertEqual(self.check(record),{'assertion'})
            else:
                with self.assertRaises(ValueError):self.check(record)

    def test_valid_matcher_digest_does_not_bypass_changed_raw_observation(self):
        row,record=self.assertion_receipt();row['matcher_sha256']=projection.matcher_sha256(row['matcher']);row['matcher']={'predicate':'<REDACTED>'}
        (self.root/record['path']).write_text(json.dumps(row)+'\n');record['sha256']=projection.sha256(self.root/record['path'])
        (self.root/record['observations']['assertion']['path']).write_text('{}')
        with self.assertRaises(ValueError):self.check(record)

    def test_runner_digest_matches_gate_with_nested_unicode_and_json_escapes(self):
        runner_path=Path(__file__).resolve().parent/'run.sh'
        if not runner_path.is_file():runner_path=runner_path.parent.parent/'run.sh'
        runner=runner_path.read_text()
        line=next(line for line in runner.splitlines() if line.strip().startswith('matcher_sha256='))
        matcher={'predicate':'contains("合成\\\\value") and test("city311_session=")','options':{'z':False,'a':1}}
        result=subprocess.run(['/bin/bash','-c','current_matcher="$1"\n'+line+'\nprintf "%s" "$matcher_sha256"','probe',json.dumps(matcher)],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(result.stdout,projection.matcher_sha256(matcher))

    def test_assertion_pass_with_failing_raw_check_rejected(self):
        self.receipt['checks'][0]['pass'] = False
        row, record = self.assertion_receipt()
        with self.assertRaises(ValueError): self.check(record)

    def test_duplicate_assertion_receipts_rejected(self):
        row, record = self.assertion_receipt()
        (self.root / record['path']).write_text((json.dumps(row)+'\n') * 2)
        record['sha256'] = projection.sha256(self.root / record['path'])
        with self.assertRaises(ValueError): self.check(record)

    def test_semantic_review_is_separate_from_passing_test(self):
        node = {'observables': [{'id': 'observable', 'statement': 'A complete obligation.'}]}
        with self.assertRaises(ValueError):
            projection.checked_semantic_review(node, {}, {'observable'}, {'observable': ['assertion']})
        review = {'statement_sha256': hashlib.sha256(b'A complete obligation.').hexdigest(),
                  'complete': True, 'assertion_ids': ['assertion'], 'rationale': 'Every specified branch exercised.',
                  'scenarios': ['normal', 'boundary', 'fault'], 'limitations': []}
        calibration = {'semantic_reviews': {'observable': review}}
        projection.checked_semantic_review(node, calibration, {'observable'}, {'observable': ['assertion']})
        review['limitations'] = ['unverified branch']
        with self.assertRaises(ValueError):
            projection.checked_semantic_review(node, calibration, {'observable'}, {'observable': ['assertion']})


if __name__ == '__main__': unittest.main()
