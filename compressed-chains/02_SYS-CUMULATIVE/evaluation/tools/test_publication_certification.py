"""Certification assembly must use complete positives and the named core fault."""
import json
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import certify_publication as certification


class CertificationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve() / 'evaluation'
        for directory in ('config', 'review', 'positive', 'negative/accepts-unsupported-font'):
            (self.root / directory).mkdir(parents=True)
        (self.root.parent / 'R').mkdir()
        for module, attribute in ((certification, 'E'), (certification.gate, 'EVALUATION')):
            location = patch.object(module, attribute, self.root)
            location.start()
            self.addCleanup(location.stop)
        self.evaluator_snapshot={'schema':'evaluator-source-v1','tree_sha256':'frozen'}
        snapshot=patch.object(certification.gate.evaluator_source,'snapshot',return_value=self.evaluator_snapshot)
        snapshot.start();self.addCleanup(snapshot.stop)
        (self.root/'runtime').mkdir()
        (self.root/'runtime/publication_matrix.py').write_text('known probe')
        source=self.root.parent/'ref-answer/customer-system/cmd/app/sys_content.go'
        source.parent.mkdir(parents=True)
        source.write_text('good')
        mutation_patch=patch.object(certification.ast,'literal_eval',return_value={'positive':('',''),'accepts-unsupported-font':('good','bad'),'omits-font':('good','bad')})
        mutation_patch.start();self.addCleanup(mutation_patch.stop)
        self.cid = 'SYS-BRANDING-FONTS'
        self.oid = 'sys-branding-fonts.13-4'
        node = {'contract_id': self.cid, 'observables': [{'id': self.oid, 'statement': 'The three prescribed fonts are supported.'}]}
        (self.root.parent / 'R/contract-dag.yaml').write_text(json.dumps({'nodes': [node]}))
        predicate = '["font"] as $wanted | [.checks[]|select(.id as $id | $wanted|index($id))] as $actual | ($actual|map(.id)|sort)==($wanted|sort) and all($actual[]; .status=="PASS" or .pass==true)'
        case = {'id': 'publication', 'steps': [{'op': 'sys_probe', 'probe': 'publication-lifecycle', 'assertions': [{'id': 'fonts', 'matcher': {'predicate': predicate}}]}]}
        self.write('config/cases.json', {'cases': [case]})
        self.write('review/assertion-bindings.json', {'bindings': [{'assertion_id': 'fonts', 'observable_id': self.oid, 'contract_id': self.cid}]})
        self.run = self.root / 'assertions.jsonl'
        self.run.write_text('')
        self.receipt = {'schema': 'sys-publication-matrix-v1', 'mode': 'lifecycle', 'status': 'PASS', 'coverage_gaps': [], 'checks': [{'id': 'font', 'status': 'PASS'}]}
        self.write('positive/lifecycle.json', self.receipt)
        self.run.write_text(json.dumps({'assertion_id': 'fonts', 'case_id': 'publication', 'contract_id': self.cid,
            'observable_id': self.oid, 'matcher': {'predicate': predicate}, 'applicable': True, 'status': 'PASS',
            'evidence': str(self.root / 'positive/lifecycle.json')}) + '\n')
        self.write('negative/accepts-unsupported-font/lifecycle.json', {**self.receipt, 'status': 'FAIL', 'checks': [{'id': 'font', 'status': 'FAIL'}]})
        self.attest('positive')
        self.attest('negative/accepts-unsupported-font', 'good', 'bad')
        files=certification.tree(self.root.parent/'ref-answer/customer-system')
        self.write('candidate-source.json',{'schema':'candidate-source-v1','files':files,'tree_sha256':certification.tree_hash(files)})
        self.write('summary.json',{'status':'DIAGNOSTIC_NOT_FULL_EVIDENCE','build_ok':True,'transport_ok':True,'cleanup_status':0,
            'candidate_source_unchanged':True,'candidate_source_sha256':certification.source_writer_digest(json.loads((self.root/'candidate-source.json').read_text())),
            'evaluator_source_unchanged':True,'evaluator_source_sha256':certification.source_writer_digest(json.loads((self.root/'evaluator-source.json').read_text()))})

    def write(self, path, value):
        (self.root / path).write_text(json.dumps(value))

    def attest(self, name, before='', after=''):
        folder=self.root/name
        (folder.parent/'executed-probe.py').write_text('known probe')
        (folder.parent/'executed-calibrator.py').write_text('known runner')
        (folder.parent/'evaluator-source.json').write_text(json.dumps(self.evaluator_snapshot))
        baseline=certification.tree(self.root.parent/'ref-answer/customer-system')
        variant=dict(baseline)
        module='cmd/app/sys_content.go'
        variant[module]=hashlib.sha256(('good'.replace(before,after) if before else 'good').encode()).hexdigest()
        self.write(name+'/reference-tree.json',baseline)
        self.write(name+'/variant-tree.json',variant)
        self.write(name+'/mutation.json',{'before':before,'after':after})
        for log in ('build.log','cleanup.log','network-cleanup.log'):
            (folder/log).write_text('completed\n')
        receipt=json.loads((folder/'lifecycle.json').read_text())
        self.write(name+'/results.json',{'schema':'sys-publication-calibration-v2','variant':folder.name,'status':'DETECTED' if before else 'PASS',
            'evaluator_source_unchanged':True,'evaluator_source_sha256':certification.gate.sha256(folder.parent/'evaluator-source.json'),
            'cleanup':True,'probe_sha256':certification.gate.sha256(folder.parent/'executed-probe.py'),
            'calibrator_sha256':certification.gate.sha256(folder.parent/'executed-calibrator.py'),
            'reference_tree_sha256':certification.tree_hash(baseline),'variant_tree_sha256':certification.tree_hash(variant),
            'module_path':module,'original_module_sha256':baseline[module],'variant_module_sha256':variant[module],
            'mutation_sha256':certification.gate.sha256(folder/'mutation.json'),
            'probe_results':{'lifecycle':{'sha256':certification.gate.sha256(folder/'lifecycle.json'),'status':receipt['status']}}})

    def assemble(self):
        return certification.assemble(self.run, self.root / 'positive', [self.root / 'negative'], [self.cid])

    def test_complete_evidence_generates_bound_semantic_review(self):
        contract = self.assemble()['contracts'][self.cid]
        self.assertEqual(contract['verified_observable_ids'], [self.oid])
        self.assertEqual(contract['semantic_reviews'][self.oid]['assertion_ids'], ['fonts'])
        self.assertTrue(contract['negative_evidence'][0]['path'].startswith('negative/accepts-unsupported-font/'))

    def test_runner_snapshot_reformatting_preserves_exact_source_binding(self):
        summary=json.loads((self.root/'summary.json').read_text())
        for kind in ('candidate','evaluator'):
            path=self.root/(kind+'-source.json')
            value=json.loads(path.read_text())
            # The source helper emits sorted/indented JSON; publication may
            # reformat it without changing any hash-bound field value.
            original=json.dumps(value,sort_keys=True,indent=2)+'\n'
            summary[kind+'_source_sha256']=hashlib.sha256(original.encode()).hexdigest()
            path.write_text(json.dumps(value,separators=(',',':')))
        self.write('summary.json',summary)
        self.assertIn('reference_source',certification.runner_source_binding(self.run))
        value['tree_sha256']='changed'
        self.write('evaluator-source.json',value)
        with self.assertRaisesRegex(ValueError,'stale or changed'):
            certification.runner_source_binding(self.run)

    def test_diagnostic_wrapper_cannot_hide_invalid_run_or_cleanup(self):
        path=self.root/'summary.json'
        original=json.loads(path.read_text())
        for changes in ({'diagnostic_original_status':'INFRA_ERROR'},
                        {'diagnostic_original_status':'CONFIG_ERROR'},
                        {'error':'aggregation failed'}, {'cleanup_status':False}):
            with self.subTest(changes=changes):
                self.write('summary.json',{**original,**changes})
                with self.assertRaises(ValueError):
                    certification.runner_source_binding(self.run)

    def test_missing_positive_check_cannot_certify(self):
        self.write('positive/lifecycle.json', {**self.receipt, 'checks': []})
        with self.assertRaises(ValueError):
            self.assemble()

    def test_current_runner_must_execute_probe_even_with_standalone_positive(self):
        self.run.write_text('')
        with self.assertRaisesRegex(ValueError, 'current evaluator run'):
            self.assemble()

    def test_collateral_failure_from_another_fault_cannot_certify(self):
        (self.root / 'negative/accepts-unsupported-font').rename(self.root / 'negative/accepts-missing-version')
        with self.assertRaisesRegex(ValueError, 'no core negative'):
            self.assemble()

    def test_every_required_core_fault_must_have_actual_detection(self):
        with patch.dict(certification.CORE_FAULTS, {self.oid: ['accepts-unsupported-font', 'omits-font']}):
            with self.assertRaisesRegex(ValueError, 'omits-font'):
                self.assemble()
            (self.root / 'negative/omits-font').mkdir()
            self.write('negative/omits-font/lifecycle.json', {**self.receipt, 'status': 'FAIL', 'checks': [{'id': 'font', 'status': 'FAIL'}]})
            self.attest('negative/omits-font','good','bad')
            contract = self.assemble()['contracts'][self.cid]
            self.assertEqual(len(contract['negative_evidence']), 2)

    def test_old_probe_or_reference_tree_cannot_certify(self):
        (self.root/'runtime/publication_matrix.py').write_text('changed probe')
        with self.assertRaisesRegex(ValueError,'probe differs'):
            self.assemble()
        (self.root/'runtime/publication_matrix.py').write_text('known probe')
        (self.root.parent/'ref-answer/customer-system/cmd/app/sys_content.go').write_text('different source')
        with self.assertRaisesRegex(ValueError,'different candidate source tree'):
            self.assemble()

    def test_cleanup_and_mutation_attestation_are_required(self):
        location=self.root/'negative/accepts-unsupported-font/results.json'
        result=json.loads(location.read_text());result['cleanup']=False
        location.write_text(json.dumps(result))
        with self.assertRaisesRegex(ValueError,'cleanup did not succeed'):
            self.assemble()
        self.attest('negative/accepts-unsupported-font','good','bad')
        (self.root/'negative/accepts-unsupported-font/mutation.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'mutation definition hash mismatch'):
            self.assemble()


if __name__ == '__main__':
    unittest.main()
