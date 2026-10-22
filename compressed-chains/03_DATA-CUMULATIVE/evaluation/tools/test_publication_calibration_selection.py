"""Focused mutants must execute their named defect, never masquerade as positives."""
import copy
import importlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

E = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(E / 'runtime'), str(E / 'tools')]
import publication_matrix as probe
from test_publication_matrix import Fixture


class PublicationSelectionTests(unittest.TestCase):
    def receipt(self, variant='denied-patch-applies-body'):
        selection = probe.calibration_selection(variant)
        return {'schema': 'sys-publication-matrix-v1', 'mode': selection['mode'],
                'status': 'FAIL', 'coverage_gaps': [],
                'calibration': {'selection': selection, 'setup_status': 'PASS', 'termination': 'completed'},
                'checks': [{'id': name, 'status': 'FAIL'} for name in selection['target_checks']]}

    def test_all_and_only_negative_variants_have_fixed_scenarios(self):
        producer = importlib.import_module('calibrate_publication')
        self.assertEqual(set(probe.CALIBRATION_SCENARIOS),
                         {name for name in producer.VARIANTS if not name.startswith('positive')})
        for name in producer.VARIANTS:
            if name.startswith('positive'):
                with self.assertRaises(ValueError):
                    probe.calibration_selection(name)
        with self.assertRaises(ValueError):
            probe.calibration_selection({'records': []})

    def test_full_positive_has_no_selection_and_all_records(self):
        value = probe.Matrix('http://localhost', {}, 'lifecycle')
        self.assertEqual(len(value.records), 14)
        self.assertIsNone(value.calibration_variant)

    def test_authority_mutant_reuses_real_denial_and_unchanged_record_checks(self):
        fixture = Fixture('denied-patch-applies-body')
        with patch.object(probe, 'Client', fixture.client), \
                patch.object(probe.time, 'time', lambda: fixture.now), \
                patch.object(probe.time, 'monotonic', lambda: fixture.now), \
                patch.object(probe.time, 'sleep', fixture.sleep):
            result = probe.Matrix('http://localhost', {'env': {'SEED_STAFF_PASSWORD': 'test'}},
                                  'lifecycle', calibration_variant='denied-patch-applies-body').run()
        detected = probe.validate_calibration_selection(result, 'negative')
        self.assertEqual(detected, {'authority.streets.agent.content.TERMS.PATCH.record'})
        self.assertEqual(result['calibration']['setup_status'], 'PASS')
        self.assertEqual(result['calibration']['termination'], 'completed')
        self.assertTrue(any(method == 'PATCH' for method, path in fixture.calls))
        self.assertFalse(any('/branding' in path or '/help/' in path for _, path in fixture.calls))

    def test_unknown_or_wrong_phase_selector_is_rejected_before_http(self):
        for variant, mode in [('unknown', 'initial'), ('denied-patch-applies-body', 'initial')]:
            with self.assertRaises(ValueError):
                probe.Matrix('http://localhost', {}, mode, calibration_variant=variant)

    def test_seeded_help_history_reaches_older_payload_and_metadata_faults(self):
        for variant, fault in [('history-discards-older-payload', 'old-payload-omitted'),
                               ('history-drops-older-only', 'old-history-omitted'),
                               ('history-rewrites-older-actor', 'old-history-actor'),
                               ('history-rewrites-older-time', 'old-history-time'),
                               ('conflict-patch-applies-body', 'conflict-patch-applies-body')]:
            with self.subTest(variant=variant):
                fixture = Fixture(fault)
                with patch.object(probe, 'Client', fixture.client), \
                        patch.object(probe.time, 'time', lambda: fixture.now), \
                        patch.object(probe.time, 'monotonic', lambda: fixture.now), \
                        patch.object(probe.time, 'sleep', fixture.sleep):
                    result = probe.Matrix('http://localhost', {'env': {'SEED_STAFF_PASSWORD': 'test'}},
                                          'lifecycle', calibration_variant=variant).run()
                self.assertTrue(probe.validate_calibration_selection(result, 'negative'))

    def test_selected_correct_product_is_not_a_detected_fault(self):
        fixture = Fixture()
        with patch.object(probe, 'Client', fixture.client), \
                patch.object(probe.time, 'time', lambda: fixture.now):
            result = probe.Matrix('http://localhost', {'env': {'SEED_STAFF_PASSWORD': 'test'}},
                                  'lifecycle', calibration_variant='denied-patch-applies-body').run()
        self.assertEqual(result['status'], 'PASS')
        with self.assertRaises(ValueError):
            probe.validate_calibration_selection(result, 'negative')

    def test_only_named_executed_failure_is_detection(self):
        value = self.receipt()
        name = value['checks'][0]['id']
        self.assertEqual(probe.validate_calibration_selection(value, 'negative', [name]), {name})
        for change in ('missing', 'unrelated', 'passing', 'infrastructure', 'setup', 'gap', 'tampered', 'duplicate'):
            with self.subTest(change=change):
                value = self.receipt()
                if change == 'missing': value['checks'] = []
                if change == 'unrelated': value['checks'] = [{'id': 'unrelated', 'status': 'FAIL'}]
                if change == 'passing': value['checks'][0]['status'] = 'PASS'
                if change == 'infrastructure': value['status'] = 'INFRA_ERROR'
                if change == 'setup': value['calibration']['setup_status'] = 'FAIL'
                if change == 'gap': value['coverage_gaps'] = ['observer unavailable']
                if change == 'tampered': value['calibration']['selection']['records'] = []
                if change == 'duplicate': value['checks'] *= 2
                with self.assertRaises(ValueError):
                    probe.validate_calibration_selection(value, 'negative')
        with self.assertRaises(ValueError):
            probe.validate_calibration_selection(self.receipt(), 'negative', ['other-observable'])

    def test_focused_receipt_cannot_certify_positive(self):
        value = self.receipt(); value['status'] = 'PASS'
        for check in value['checks']: check['status'] = 'PASS'
        with self.assertRaises(ValueError):
            probe.validate_calibration_selection(value, 'positive')
        self.assertEqual(probe.validate_calibration_selection({'checks': []}, 'positive'), set())

    def test_gate_rejects_focus_as_positive_and_unrelated_failure(self):
        import build_projection as gate
        value = self.receipt(); name = value['checks'][0]['id']
        assertion = {'matcher': {'predicate': '["' + name + '"] as $required | all($required[]; . as $id | any(.checks[]; .id == $id and .status == "PASS"))'}}
        with patch.object(gate, 'probe_check_spec', return_value=([name], True)):
            gate.check_probe_receipt(value, {'op': 'sys_probe', 'probe': 'publication-lifecycle'}, assertion, 'negative')
            value['status'] = 'PASS'; value['checks'][0]['status'] = 'PASS'
            with self.assertRaises(ValueError):
                gate.check_probe_receipt(value, {'op': 'sys_probe', 'probe': 'publication-lifecycle'}, assertion, 'positive')


if __name__ == '__main__':
    unittest.main()
