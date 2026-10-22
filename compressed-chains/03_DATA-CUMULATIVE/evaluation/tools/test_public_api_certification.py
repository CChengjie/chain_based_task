"""Reject self-consistent archives from stale public calibration workflows."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

E = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(E / 'runtime'), str(E / 'tools')]
import calibrate_public_api
import calibrate_public_foundation
import calibrate_shutdown
import certify_public_api as certifier
import certify_public_foundation


class PublicCalibrationCertificationTests(unittest.TestCase):
    def fixture(self, root, producer, variant):
        root = root.resolve()
        evaluation = root / 'evaluation'
        folder = evaluation / 'evidence/calibration' / variant
        folder.mkdir(parents=True)
        filename, before, after = producer.VARIANTS[variant]
        source = root / 'ref-answer/customer-system'
        module = source / 'cmd/app' / filename
        module.parent.mkdir(parents=True)
        module.write_text('package main\n' + before + '\n')
        mode = 'shutdown' if producer is calibrate_shutdown else 'semantic'
        probe = evaluation / 'runtime' / ('sys_foundation_probe.py' if mode == 'shutdown' else 'semantic_matrix.py')
        probe.parent.mkdir()
        probe.write_text('# unit-test fixture, not runtime evidence\n')
        for archive, current in (('executed-probe.py', probe),
                                 ('executed-calibrator.py', Path(producer.__file__)),
                                 ('executed-harness.py', Path(calibrate_public_api.__file__))):
            (folder.parent / archive).write_bytes(current.read_bytes())
        write = lambda path, value: path.write_text(json.dumps(value, indent=2) + '\n')
        baseline = certifier.tree(source)
        mutated = dict(baseline)
        mutated['cmd/app/' + filename] = hashlib.sha256(module.read_text().replace(before, after).encode()).hexdigest()
        write(folder / 'reference-tree.json', baseline)
        write(folder / 'variant-tree.json', mutated)
        write(folder / 'mutation.json', {'before': before, 'after': after})
        snapshot = {'tree_sha256': 'unit-test-evaluator'}
        write(folder / 'evaluator-source.json', snapshot)
        for name in ('city-startup.log', 'build.log', 'cleanup.log', 'network-cleanup.log'):
            (folder / name).write_text('unit-test fixture, not runtime evidence\n')
        receipt = folder / (mode + '.json')
        write(receipt, {'status': 'FAIL', 'checks': []})
        digest = certifier.gate.sha256
        result = {
            'schema': 'sys-public-calibration-v2', 'variant': variant, 'status': 'DETECTED',
            'cleanup': {'compose': True, 'network': True},
            'evaluator_unchanged': True, 'reference_unchanged': True,
            'evaluator_source_sha256': snapshot['tree_sha256'],
            'probe_sha256': digest(probe),
            'calibrator_sha256': digest(folder.parent / 'executed-calibrator.py'),
            'harness_sha256': digest(folder.parent / 'executed-harness.py'),
            'original_product_hashes': baseline, 'variant_product_hashes': mutated,
            'mutation_file': 'cmd/app/' + filename, 'mutation_sha256': digest(folder / 'mutation.json'),
            'original_module_sha256': baseline['cmd/app/' + filename],
            'variant_module_sha256': mutated['cmd/app/' + filename],
            'probe_results': {mode: {'sha256': digest(receipt), 'status': 'FAIL'}},
        }
        write(folder / 'results.json', result)
        return evaluation, receipt, result, snapshot

    def test_current_sources_pass_and_stale_self_consistent_archives_fail(self):
        for producer, variant in ((calibrate_public_api, 'wrong-status-label'),
                                  (calibrate_public_foundation, 'preference-wrong-response'),
                                  (calibrate_shutdown, 'late-sigterm')):
            for field, name in (('calibrator_sha256', 'executed-calibrator.py'),
                                ('harness_sha256', 'executed-harness.py')):
                with self.subTest(producer=producer.__name__, field=field), tempfile.TemporaryDirectory() as directory:
                    evaluation, receipt, result, snapshot = self.fixture(Path(directory), producer, variant)
                    with patch.object(certifier, 'E', evaluation), patch.object(certifier, 'evaluator_snapshot', return_value=snapshot):
                        certifier.validate_calibration(receipt)
                        archive = receipt.parent.parent / name
                        archive.write_bytes(archive.read_bytes() + b'\n# obsolete execution workflow\n')
                        result[field] = certifier.gate.sha256(archive)
                        (receipt.parent / 'results.json').write_text(json.dumps(result))
                        with self.assertRaisesRegex(ValueError, 'current controlled execution'):
                            certifier.validate_calibration(receipt)

    def test_foundation_uses_the_same_source_gate(self):
        self.assertIs(certify_public_foundation.validate_calibration, certifier.validate_calibration)


if __name__ == '__main__':
    unittest.main()
