import sys
import importlib.util
from pathlib import Path
import unittest
from datetime import datetime, timezone
from email.utils import formatdate

location = Path(__file__).resolve().parents[1] / 'runtime/publication_matrix.py'
sys.path.insert(0, str(location.parent))
spec = importlib.util.spec_from_file_location('staged_publication_matrix', location)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 10, 14, 12, 0, 0, 300000, tzinfo=timezone.utc).timestamp()

    def test_second_resolution_and_nine_fraction_digits(self):
        window = module.operation_window(self.start, self.start + .05, formatdate(self.start, usegmt=True))
        self.assertTrue(module.in_window('2026-10-14T12:00:00Z', window))
        self.assertTrue(module.in_window('2026-10-14T19:00:00.312345678+07:00', window))

    def test_historical_instants_preserve_all_fractional_precision(self):
        original=module.history_instant('2026-10-14T12:00:00.312345678Z')
        self.assertEqual(original,module.history_instant('2026-10-14t19:00:00.312345678000+07:00'))
        self.assertNotEqual(original,module.history_instant('2026-10-14T12:00:00.312345679Z'))
        self.assertEqual(module.history_instant('2026-10-14T12:00:00Z'),module.history_instant('2026-10-14T12:00:00.000000000Z'))

    def test_second_resolution_crossing_date_second_is_valid(self):
        window = module.operation_window(1791968679.981523, 1791968680.005068, 'Wed, 14 Oct 2026 09:04:40 GMT')
        self.assertTrue(module.in_window('2026-10-14T09:04:39Z', window))

    def test_response_clock_skew_is_observed_without_allowing_ancient_time(self):
        window = module.operation_window(self.start, self.start + .05, formatdate(self.start + 90, usegmt=True))
        self.assertTrue(module.in_window('2026-10-14T12:01:30Z', window))
        self.assertFalse(module.in_window('2000-01-01T00:00:00Z', window))
        self.assertFalse(module.in_window('2026-10-14T12:00:00Z', window))

    def test_absent_optional_date_uses_host_window_and_excess_skew_is_gap(self):
        window = module.operation_window(self.start, self.start + .05, None)
        self.assertTrue(module.in_window('2026-10-14T12:00:00Z', window))
        with self.assertRaises(module.ProbeGap):
            module.operation_window(self.start, self.start + .05, formatdate(self.start + 600, usegmt=True))
        with self.assertRaises(module.ProbeGap):
            module.operation_window(self.start, self.start + .05, 'invalid-clock')

    def test_forbidden_fields_have_only_normative_constraints(self):
        body = {'error': 'FORBIDDEN', 'message': '', 'retryable': True}
        self.assertTrue(module.forbidden(body))
        for missing in ('error', 'message', 'retryable'):
            self.assertFalse(module.forbidden({key: value for key, value in body.items() if key != missing}))

    def test_unknown_history_fields_need_observation_adapter(self):
        for function, record in ((module.history_time, {'opaque_time': 'value'}), (module.history_actor, {'opaque_actor': 'value'}), (module.history_state, {'opaque_state': {}})):
            with self.assertRaises(module.ProbeGap):
                function(record)


if __name__ == '__main__':
    unittest.main()
