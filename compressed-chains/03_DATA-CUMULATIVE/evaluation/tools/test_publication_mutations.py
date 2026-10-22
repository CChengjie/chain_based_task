"""Calibrations bind current producers and mutate the effective DATA boundary."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

E = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(E / 'runtime'), str(E / 'tools')]
import calibrate_publication as producer
import certify_publication as certifier


class PublicationMutationTests(unittest.TestCase):
    def test_old_producer_is_rejected_even_when_archive_and_record_agree(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / 'executed-calibrator.py'
            archive.write_bytes(Path(producer.__file__).read_bytes() + b'\n# changed workflow\n')
            old = hashlib.sha256(archive.read_bytes()).hexdigest()
            with self.assertRaises(ValueError):
                certifier.validate_current_producer(archive, {'calibrator_sha256': old})
            archive.write_bytes(Path(producer.__file__).read_bytes())
            certifier.validate_current_producer(archive, {'calibrator_sha256': hashlib.sha256(archive.read_bytes()).hexdigest()})

    def test_every_fixed_plan_applies_to_current_reference(self):
        source = E.parent / 'ref-answer/customer-system'
        for variant in producer.VARIANTS:
            with self.subTest(variant=variant):
                plan = producer.mutation_plan(variant)
                modules = producer.mutated_modules(source, variant)
                self.assertEqual(set(modules), {row['path'] for row in plan})
                for name, text in modules.items():
                    self.assertTrue(name.startswith('cmd/app/'))
                    self.assertNotEqual(text, (source / name).read_text())

    def test_shadowed_faults_are_bound_to_effective_layers(self):
        for variant in ('accepts-stale-version', 'accepts-missing-version', 'accepts-malformed-version',
                        'invalid-record-version', 'stale-updated-time', 'unchanged-updated-time',
                        'publish-keeps-updated-time', 'rollback-keeps-updated-time'):
            self.assertEqual({row['path'] for row in producer.mutation_plan(variant)}, {'cmd/app/data_versions.go'})
        for variant in ('publish-keeps-version', 'rollback-keeps-version'):
            self.assertEqual({row['path'] for row in producer.mutation_plan(variant)},
                             {'cmd/app/data_versions.go', 'cmd/app/sys_content.go'})
        for variant in ('denied-patch-applies-body', 'conflict-patch-applies-body'):
            self.assertEqual({row['path'] for row in producer.mutation_plan(variant)}, {'cmd/app/sys_storage.go'})

    def test_unknown_variant_and_nonunique_anchor_are_rejected(self):
        with self.assertRaises(ValueError):
            producer.mutation_plan('arbitrary')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); path = root / 'cmd/app/sys_content.go'; path.parent.mkdir(parents=True)
            path.write_text('unrelated source')
            with self.assertRaises(ValueError):
                producer.mutated_modules(root, 'patch-publishes-draft')

    def test_authority_mutant_targets_reachable_preview(self):
        from publication_matrix import calibration_selection
        self.assertEqual(calibration_selection('publication-allows-nonadmin')['target_checks'],
                         ['authority.streets.agent.content.TERMS.POST.preview'])

    def test_certifier_rejects_unexplained_files_and_noncontrolled_patch(self):
        from publication_matrix import calibration_selection
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve(); evaluation = root / 'evaluation'
            source = root / 'ref-answer/customer-system'; source.mkdir(parents=True)
            module = source / 'cmd/app/sys_content.go'; module.parent.mkdir(parents=True)
            module.write_text('package main\n\t\trecord.Draft = draft\n')
            variant = 'patch-publishes-draft'; folder = evaluation / 'evidence/calibration' / variant; folder.mkdir(parents=True)
            probe = evaluation / 'runtime/publication_matrix.py'; probe.parent.mkdir(); probe.write_text('# unit-test producer fixture\n')
            digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
            write = lambda p, value: p.write_text(json.dumps(value, indent=2) + '\n')
            write(folder.parent / 'evaluator-source.json', {})
            (folder.parent / 'executed-probe.py').write_bytes(probe.read_bytes())
            (folder.parent / 'executed-calibrator.py').write_bytes(Path(producer.__file__).read_bytes())
            for name in ('city-startup.log', 'build.log', 'cleanup.log', 'network-cleanup.log'):
                (folder / name).write_text('unit-test log fixture, not runtime evidence\n')
            baseline = certifier.tree(source); changed = producer.mutated_modules(source, variant)
            hashes = {p: {'original_sha256': baseline[p], 'variant_sha256': hashlib.sha256(text.encode()).hexdigest()} for p, text in changed.items()}
            tree = {**baseline, **{p: row['variant_sha256'] for p, row in hashes.items()}}
            write(folder / 'reference-tree.json', baseline); write(folder / 'variant-tree.json', tree)
            write(folder / 'mutation.json', {'patches': producer.mutation_plan(variant)})
            selection = calibration_selection(variant)
            observation = {'schema': 'sys-publication-matrix-v1', 'mode': 'lifecycle', 'status': 'FAIL', 'coverage_gaps': [],
                           'calibration': {'selection': selection, 'setup_status': 'PASS', 'termination': 'completed'},
                           'checks': [{'id': name, 'status': 'FAIL'} for name in selection['target_checks']]}
            receipt = folder / 'lifecycle.json'; write(receipt, observation)
            result = {'schema': 'sys-publication-calibration-v3', 'variant': variant, 'status': 'DETECTED', 'cleanup': True,
                      'evaluator_source_sha256': digest(folder.parent / 'evaluator-source.json'), 'evaluator_source_unchanged': True,
                      'probe_sha256': digest(probe), 'calibrator_sha256': digest(folder.parent / 'executed-calibrator.py'),
                      'reference_tree_sha256': certifier.tree_hash(baseline), 'variant_tree_sha256': certifier.tree_hash(tree),
                      'mutation_sha256': digest(folder / 'mutation.json'), 'module_hashes': hashes,
                      'calibration_selection': selection, 'detected_target_checks': selection['target_checks'],
                      'probe_results': {'lifecycle': {'sha256': digest(receipt), 'status': 'FAIL'}}}
            write(folder / 'results.json', result)
            with patch.object(certifier, 'E', evaluation), patch.object(certifier.gate.evaluator_source, 'snapshot', return_value={}):
                certifier.validate_calibration(receipt, 'negative')
                extra = {**tree, 'cmd/app/unexplained.go': '0' * 64}
                write(folder / 'variant-tree.json', extra)
                result['variant_tree_sha256'] = certifier.tree_hash(extra); write(folder / 'results.json', result)
                with self.assertRaisesRegex(ValueError, 'unexplained candidate changes'):
                    certifier.validate_calibration(receipt, 'negative')
                write(folder / 'variant-tree.json', tree); result['variant_tree_sha256'] = certifier.tree_hash(tree)
                write(folder / 'mutation.json', {'patches': [{'path': 'cmd/app/sys_storage.go', 'before': 'x', 'after': 'y', 'expected_count': 1}]})
                result['mutation_sha256'] = digest(folder / 'mutation.json'); write(folder / 'results.json', result)
                with self.assertRaisesRegex(ValueError, 'mutation definition'):
                    certifier.validate_calibration(receipt, 'negative')


if __name__ == '__main__':
    unittest.main()
