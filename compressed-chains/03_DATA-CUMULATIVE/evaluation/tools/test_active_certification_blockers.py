"""Regression fixtures for final projection gates; not product compliance evidence."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import yaml

TOOLS = Path(__file__).resolve().parent
EVALUATION = TOOLS.parent
sys.path[:0] = [str(EVALUATION / 'runtime'), str(TOOLS)]
spec = importlib.util.spec_from_file_location('review_projection', TOOLS / 'build_projection.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
DAG = yaml.load((EVALUATION.parent / 'R/contract-dag.yaml').read_text(), Loader=yaml.CSafeLoader)
NODES = {n['contract_id']: n for n in DAG['nodes']}
READINESS = json.loads((EVALUATION / 'review/data-certification-readiness.json').read_text())
BLOCKED = ('DATA-AUTHENTICATION-MODES', 'CURRENT-OPS-CORRELATION')


class SemanticBlockerTests(unittest.TestCase):
    def build(self, calibration, evidence=None):
        original = gate.read
        def read(path):
            if path.name == 'data-certification-readiness.json':
                return copy.deepcopy(READINESS)
            if path.name == 'contract-calibration.json':
                return {'contracts': calibration}
            return original(path)
        exists = Path.exists
        with patch.object(Path, 'exists', lambda path: True if path == EVALUATION / 'review/contract-calibration.json' else exists(path)), patch.object(gate, 'read', side_effect=read), patch.object(gate.yaml, 'safe_load', return_value=copy.deepcopy(DAG)), patch.object(gate, 'checked_semantic_review'), patch.object(gate, 'checked_evidence', side_effect=evidence or (lambda records, kind, allowed, definitions: set(allowed))):
            built = gate.build()
            return built[EVALUATION / 'config/contract-evaluators.json'], built[EVALUATION / 'review/requirement-validation-ledger.json']

    def test_both_reviewed_nodes_cannot_promote_even_with_other_gates_satisfied(self):
        for cid in BLOCKED:
            with self.subTest(cid=cid):
                candidate = {cid: {'verified_observable_ids': [o['id'] for o in NODES[cid]['observables']], 'semantic_reviews': {}, 'positive_evidence': ['fixture'], 'negative_evidence': ['fixture']}}
                with self.assertRaisesRegex(ValueError, 'unresolved semantic certification blocker: ' + cid):
                    self.build(candidate)

    def test_unverified_partial_evidence_is_preserved(self):
        candidate = {cid: {'verified_observable_ids': [], 'positive_evidence': ['partial fixture']} for cid in BLOCKED}
        before = copy.deepcopy(candidate)
        projection, ledger = self.build(candidate)
        states = {n['contract_id']: n['coverage'] for n in projection['nodes']}
        self.assertTrue(all(states[cid] == 'partial' for cid in BLOCKED))
        self.assertEqual(before, candidate)

    def test_unblocked_claim_still_requires_complete_positive_inventory(self):
        cid = 'DATA-CONFIG-OAUTH-AUDIENCE'
        candidate = {cid: {'verified_observable_ids': [o['id'] for o in NODES[cid]['observables']]}}
        def incomplete(records, kind, allowed, definitions):
            return set(sorted(allowed)[1:]) if kind == 'positive' else set(allowed)
        with self.assertRaisesRegex(ValueError, 'positive receipts do not pass every verified assertion'):
            self.build(candidate, incomplete)

    def test_unblocked_claim_requires_core_negative_for_every_observable(self):
        cid = 'DATA-CONFIG-OAUTH-AUDIENCE'
        candidate = {cid: {'verified_observable_ids': [o['id'] for o in NODES[cid]['observables']]}}
        def incomplete(records, kind, allowed, definitions):
            return set(allowed) if kind == 'positive' else {sorted(allowed)[0]}
        with self.assertRaisesRegex(ValueError, 'negative receipts do not detect a core defect in every verified observable'):
            self.build(candidate, incomplete)

    def test_unblocked_claim_can_pass_unchanged_inventory_rules(self):
        cid = 'DATA-CONFIG-OAUTH-AUDIENCE'
        projection, ledger = self.build({cid: {'verified_observable_ids': [o['id'] for o in NODES[cid]['observables']]}})
        self.assertEqual('active', next(n['coverage'] for n in projection['nodes'] if n['contract_id'] == cid))

    def test_stale_unknown_or_malformed_blocker_is_rejected(self):
        for defect in ('unknown', 'statement', 'empty', 'reason'):
            changed = copy.deepcopy(READINESS)
            if defect == 'unknown':
                changed['active_certification_blockers']['UNKNOWN'] = changed['active_certification_blockers'].pop(BLOCKED[0])
            elif defect == 'statement':
                changed['active_certification_blockers'][BLOCKED[0]]['observable_statement_sha256']['data-authentication-modes.12-7'] = 'stale'
            elif defect == 'empty':
                changed['active_certification_blockers'][BLOCKED[0]]['observable_statement_sha256'] = {}
            else:
                changed['active_certification_blockers'][BLOCKED[0]]['reason'] = ''
            with self.subTest(defect=defect), self.assertRaisesRegex(ValueError, 'stale or malformed'):
                gate.checked_certification_blockers(changed, NODES, {})


class CurrentEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.reference = {'main.go': 'current-product-hash'}
        self.evaluator = {'schema': 'evaluator-source-v1', 'files': {'run.sh': 'current-evaluator-hash'}}
        self.source = {'schema': 'candidate-source-v1', 'files': self.reference}
        self.source['tree_sha256'] = hashlib.sha256(json.dumps(self.reference, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        self.record = {'reference_source': {**self.write('reference.json', self.source), 'tree_sha256': self.source['tree_sha256']}, 'evaluator_source': self.write('evaluator.json', self.evaluator), 'producer': self.write('producer.json', {'fixed': True}), 'execution_metadata': [self.write('metadata.json', {'executed': True})]}
        self.case = {'id': 'current.case'}
        self.step = {'op': 'request'}
        self.assertion = {'id': 'current.a', 'matcher': {'predicate': '.value == true'}}
        self.binding = {'contract_id': 'C', 'observable_id': 'C.o'}
        self.observation = self.write('raw.json', {'value': True})
        self.row = {'assertion_id': 'current.a', 'case_id': 'current.case', 'contract_id': 'C', 'observable_id': 'C.o', 'applicable': True, 'status': 'PASS', 'matcher': self.assertion['matcher'], 'evidence': str(self.root / 'raw.json')}

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, value):
        path = self.root / name
        path.write_text(json.dumps(value) + '\n')
        return {'path': name, 'sha256': gate.sha256(path)}

    def evidence(self, kind='positive'):
        path = self.root / 'assertions.jsonl'
        path.write_text(json.dumps(self.row) + '\n')
        record = {**self.record, 'path': 'assertions.jsonl', 'sha256': gate.sha256(path), 'format': 'assertions-jsonl', 'result': 'PASS' if kind == 'positive' else 'DETECTED', 'assertion_ids': ['current.a'], 'observations': {'current.a': self.observation}}
        with patch.object(gate, 'EVALUATION', self.root), patch.object(gate, 'reference_files', return_value=self.reference), patch.object(gate.evaluator_source, 'snapshot', return_value=self.evaluator):
            return gate.checked_evidence([record], kind, {'current.a': self.binding}, {'current.a': (self.case, self.step, self.assertion)})

    def test_current_bound_actual_row_passes(self):
        self.assertEqual({'current.a'}, self.evidence())

    def test_changed_reference_or_evaluator_is_rejected_even_with_rehashed_descriptor(self):
        for name in ('reference_source', 'evaluator_source'):
            original = copy.deepcopy(self.record[name])
            if name == 'reference_source':
                changed = dict(self.source, files={'main.go': 'old-product'})
                self.record[name] = {**self.write('reference.json', changed), 'tree_sha256': original['tree_sha256']}
            else:
                self.record[name] = self.write('evaluator.json', {'schema': 'evaluator-source-v1', 'files': {'run.sh': 'old-evaluator'}})
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'no longer matches'):
                self.evidence()
            self.record[name] = original
            self.write('reference.json', self.source)
            self.write('evaluator.json', self.evaluator)

    def test_missing_current_source_or_producer_cannot_pass(self):
        for field in ('reference_source', 'evaluator_source', 'producer', 'execution_metadata'):
            original = self.record.pop(field)
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.evidence()
            self.record[field] = original

    def test_infrastructure_failure_is_not_core_negative(self):
        self.row.update(status='FAIL', failure_category='INFRA_ERROR')
        with self.assertRaisesRegex(ValueError, 'not a detected product defect'):
            self.evidence('negative')

    def test_changed_raw_observation_is_rejected(self):
        (self.root / 'raw.json').write_text('{"value":false}\n')
        with self.assertRaisesRegex(ValueError, 'stale calibration evidence'):
            self.evidence()

    def test_changed_matcher_is_rejected(self):
        self.row['matcher'] = {'predicate': 'true'}
        with self.assertRaisesRegex(ValueError, 'matcher does not match'):
            self.evidence()


if __name__ == '__main__':
    unittest.main()
