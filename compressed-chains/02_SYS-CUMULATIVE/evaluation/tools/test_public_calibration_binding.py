import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import certify_public_api as certification


class CalibrationBindingTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve() / 'evaluation'
        self.folder = self.root / 'calibration/wrong-status-label'
        self.folder.mkdir(parents=True)
        self.product = self.root.parent / 'ref-answer/customer-system'
        module, before, after = certification.calibrate_public_api.VARIANTS['wrong-status-label']
        self.module = 'cmd/app/' + module
        path = self.product / self.module
        path.parent.mkdir(parents=True)
        path.write_text(before)
        (self.root / 'runtime').mkdir()
        (self.root / 'runtime/semantic_matrix.py').write_text('controlled probe')
        for name, value in (('executed-probe.py', 'controlled probe'),
                            ('executed-calibrator.py', 'controlled calibrator'),
                            ('executed-harness.py', 'controlled harness')):
            (self.folder.parent / name).write_text(value)
        for name in ('build.log', 'cleanup.log', 'network-cleanup.log'):
            (self.folder / name).write_text('completed')
        self.write('mutation.json', {'before': before, 'after': after})
        self.write('semantic.json', {'status': 'FAIL', 'checks': [{'id': 'label', 'status': 'FAIL'}]})
        original = certification.tree(self.product)
        changed = {self.module: hashlib.sha256(after.encode()).hexdigest()}
        self.write('reference-tree.json', original)
        self.write('variant-tree.json', changed)
        digest = certification.gate.sha256
        self.result = {
            'schema': 'sys-public-calibration-v2', 'variant': 'wrong-status-label', 'status': 'DETECTED',
            'cleanup': {'compose': True, 'network': True},
            'probe_sha256': digest(self.root / 'runtime/semantic_matrix.py'),
            'calibrator_sha256': digest(self.folder.parent / 'executed-calibrator.py'),
            'harness_sha256': digest(self.folder.parent / 'executed-harness.py'),
            'mutation_sha256': digest(self.folder / 'mutation.json'),
            'mutation_file': self.module, 'original_product_hashes': original, 'variant_product_hashes': changed,
            'original_module_sha256': original[self.module], 'variant_module_sha256': changed[self.module],
            'probe_results': {'semantic': {'sha256': digest(self.folder / 'semantic.json'), 'status': 'FAIL'}},
        }
        self.write('results.json', self.result)
        self.result.update(evaluator_unchanged=True,reference_unchanged=True,evaluator_source_sha256='frozen')
        self.write('evaluator-source.json',{'tree_sha256':'frozen'})
        self.write('results.json',self.result)
        evaluator=patch.object(certification,'evaluator_snapshot',return_value={'tree_sha256':'frozen'})
        evaluator.start()
        self.addCleanup(evaluator.stop)
        binding = patch.object(certification, 'E', self.root)
        binding.start()
        self.addCleanup(binding.stop)

    def write(self, name, value):
        (self.folder / name).write_text(json.dumps(value))

    def validate(self):
        return certification.validate_calibration(self.folder / 'semantic.json')

    def test_valid_receipt_binds_source_and_execution_metadata(self):
        self.assertIn('reference_source', self.validate())

    def test_wrong_mutation_module_is_rejected(self):
        self.result['mutation_file'] = 'cmd/app/variant-tree.json'
        self.write('results.json', self.result)
        with self.assertRaisesRegex(ValueError, 'unexplained candidate'):
            self.validate()

    def test_source_or_probe_changes_invalidate_receipt(self):
        (self.product / self.module).write_text('changed source')
        with self.assertRaisesRegex(ValueError, 'current tree'):
            self.validate()
        (self.root / 'runtime/semantic_matrix.py').write_text('changed probe')
        with self.assertRaisesRegex(ValueError, 'probe differs'):
            self.validate()

    def test_unrelated_executable_change_invalidates_receipt(self):
        self.write('evaluator-source.json',{'tree_sha256':'different'})
        with self.assertRaisesRegex(ValueError,'evaluator or reference changed'):
            self.validate()

    def test_failed_cleanup_and_rewritten_observation_are_rejected(self):
        self.result['cleanup']['network'] = False
        self.write('results.json', self.result)
        with self.assertRaisesRegex(ValueError, 'cleanup'):
            self.validate()
        self.result['cleanup']['network'] = True
        self.write('results.json', self.result)
        self.write('semantic.json', {'status': 'FAIL', 'checks': []})
        with self.assertRaisesRegex(ValueError, 'recorded executed result'):
            self.validate()


if __name__ == '__main__':
    unittest.main()
