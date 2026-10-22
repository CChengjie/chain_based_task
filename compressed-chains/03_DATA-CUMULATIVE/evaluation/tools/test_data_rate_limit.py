"""Offline rate-probe calibration; fake time is never product evidence."""
from pathlib import Path
import json
import base64
import sys
import tempfile
import unittest
import urllib.parse
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
import data_probe


class RateProbeTests(unittest.TestCase):
    def run_probe(self, *, late_validation=False, ignore_invalid=False, fixed_window=False, slow=False,
                  delay=0.01, snapshot_cost=0, token_delay=0, empty_fault=None, retry_value='60', output=None, limit=60, next_group=None, short_teardown=False):
        probe = data_probe.Probe('http://unused', {}, output=output)
        probe.group = probe.requested_group = 'integration'
        probe.groups['integration'] = {'completed':True}
        now, monotonic = [1201.0], [5000.0]
        attempts, quota, waits = [], [], []
        issued = {'Authorization':'Bearer controlled-valid-fixture-token'}
        def advance(seconds):
            now[0] += seconds
            monotonic[0] += seconds
        def response(status, error=None):
            body = {'items':[], 'next_page_token':None, 'generated_at':'2026-10-19T00:00:00Z'}
            if empty_fault == 'items':body['items'] = [{'account_id':'unexpected'}]
            if empty_fault == 'cursor':body['next_page_token'] = 'unexpected-private-cursor'
            if empty_fault == 'instant':body['generated_at'] = 'not-an-instant'
            if empty_fault == 'missing-cursor':del body['next_page_token']
            return {'status':status, 'body':{'error':error, 'message':'observed', 'retryable':status == 429} if error else body,
                    'headers':{'Retry-After':retry_value} if status == 429 else {}, 'raw':b'private response data'}
        def request(client, path, method='GET', body=None, headers=None, raw=None):
            if path == '/healthz':return response(200)
            self.assertEqual(headers, issued)
            query = urllib.parse.parse_qs(urllib.parse.urlsplit(path).query)
            advance((1 if slow else delay) + (snapshot_cost if 'updated_since' not in query else 0))
            cutoff = int(now[0] // 60) * 60 if fixed_window else now[0] - 60
            quota[:] = [stamp for stamp in quota if stamp > cutoff]
            invalid = 'updated_since=not-an-instant' in path
            limited = len(quota) >= limit
            attempts.append((path, limited))
            if invalid and late_validation:return response(422, 'INVALID_FILTER')
            if limited:return response(429, 'RATE_LIMITED')
            if not (invalid and ignore_invalid):quota.append(now[0])
            return response(422, 'INVALID_FILTER') if invalid else response(200)
        def wait(deadline, operation):
            seconds = deadline - now[0]
            waits.append((seconds, operation))
            if short_teardown and 'teardown' in operation:
                now[0] += seconds
                monotonic[0] += 1
            else:
                advance(seconds)
        def token():
            advance(token_delay)
            return 'controlled-valid-fixture-token', {'exp':now[0] + 300}
        with patch.object(data_probe.time, 'time', side_effect=lambda:now[0]), \
             patch.object(data_probe.time, 'monotonic', side_effect=lambda:monotonic[0]), \
             patch.object(probe, 'request', side_effect=request), patch.object(probe, 'wait_until', side_effect=wait), \
             patch.object(probe, 'token', side_effect=token), \
             patch.object(data_probe, 'Client', return_value=object()):
            probe.rate_limit(object())
            if next_group:
                # Model a new process with a fresh JWT, but the same client-ID quota.
                successor = data_probe.Probe('http://unused', {})
                successor.group = successor.requested_group = 'import'
                successor.groups['import'] = {}
                claims = base64.urlsafe_b64encode(json.dumps({'exp': now[0] + 300}).encode()).decode().rstrip('=')
                issued['Authorization'] = 'Bearer successor.' + claims + '.new-signature'
                self.assertFalse(successor.export_times)
                def next_request(*args, **kwargs):
                    value = request(*args, **kwargs)
                    if next_group == 'limited':
                        return response(429, 'RATE_LIMITED')
                    if next_group == 'malformed':
                        value = {'status': 200, 'body': {'items': 'private body', 'next_page_token': None}, 'headers': {}}
                    return value
                with patch.object(successor, 'request', side_effect=next_request):
                    try:
                        successor.export_pages(object(), 'accounts', dict(issued))
                        probe.successor_result = 'PASS'
                    except data_probe.ProductBlocked:
                        probe.successor_result = 'BLOCKED'
                probe.successor_group = successor.groups['import']
        return probe, attempts, waits

    def test_compliant_fixed_and_sliding_windows_keep_original_checks(self):
        for fixed in (False, True):
            with self.subTest(fixed=fixed):
                probe, attempts, waits = self.run_probe(fixed_window=fixed)
                self.assertTrue(all(row['status'] == 'PASS' for row in probe.checks))
                self.assertFalse(probe.gaps)
                self.assertEqual(len(attempts), 123)
                self.assertEqual(len(waits), 3)
                self.assertTrue(all(seconds >= 61 for seconds, _ in waits))
                names = {row['id'] for row in probe.checks}
                self.assertTrue({'integration.rate.threshold', 'integration.rate.retry-after',
                                 'integration.rate.health-exempt', 'integration.rate.recovers'} <= names)

    def test_handler_validation_before_limit_is_detected(self):
        probe, _, _ = self.run_probe(late_validation=True)
        rows = {row['id']:row['status'] for row in probe.checks}
        self.assertEqual(rows['integration.rate.invalid-filter-before-limit'], 'PASS')
        self.assertEqual(rows['integration.rate.invalid-filter-after-limit.1'], 'FAIL')
        self.assertEqual(rows['integration.rate.invalid-filter-after-limit.2'], 'FAIL')
        self.assertEqual(rows['integration.rate.invalid-filter-retry-after'], 'FAIL')

    def test_invalid_request_not_counted_is_detected_even_when_precedence_is_correct(self):
        probe, _, _ = self.run_probe(ignore_invalid=True)
        rows = {row['id']:row['status'] for row in probe.checks}
        self.assertEqual(rows['integration.rate.invalid-filter-after-limit.1'], 'PASS')
        self.assertEqual(rows['integration.rate.invalid-filter-counts'], 'FAIL')

    def test_off_by_one_quotas_are_detected(self):
        for limit in (59, 61):
            with self.subTest(limit=limit):
                probe, attempts, _ = self.run_probe(limit=limit)
                self.assertEqual(len(attempts), 123)
                self.assertFalse(probe.gaps)
                rows = {row['id']:row['status'] for row in probe.checks}
                self.assertEqual(rows['integration.rate.threshold'], 'FAIL')
                self.assertEqual(rows['integration.rate.invalid-filter-counts'], 'FAIL')

    def test_crossed_minute_is_observation_gap_never_threshold_pass(self):
        probe, _, _ = self.run_probe(slow=True)
        self.assertTrue(probe.gaps)
        passed = {row['id'] for row in probe.checks if row['status'] == 'PASS'}
        self.assertNotIn('integration.rate.threshold', passed)
        self.assertNotIn('integration.rate.invalid-filter-counts', passed)

    def test_snapshot_setup_cost_does_not_consume_measurement_window(self):
        probe, attempts, _ = self.run_probe(snapshot_cost=1)
        self.assertFalse(probe.gaps)
        self.assertTrue(all(row['status'] == 'PASS' for row in probe.checks))
        valid_paths = [path for path, _ in attempts if 'not-an-instant' not in path]
        self.assertEqual(len(valid_paths), 121)
        for path in valid_paths:
            query = urllib.parse.parse_qs(urllib.parse.urlsplit(path).query)
            self.assertEqual(query['page_size'], ['1'])
            self.assertEqual(query['updated_since'], ['9999-01-01T00:00:00Z'])
            self.assertIsNotNone(data_probe.instant(query['updated_since'][0]))

    def test_empty_export_representation_is_verified_not_only_status(self):
        for fault in ('items', 'cursor', 'instant', 'missing-cursor'):
            with self.subTest(fault=fault):
                probe, _, _ = self.run_probe(empty_fault=fault)
                rows = {row['id']:row['status'] for row in probe.checks}
                self.assertEqual(rows['integration.rate.threshold'], 'FAIL')
                self.assertEqual(rows['integration.rate.recovers'], 'FAIL')
                self.assertEqual(rows['integration.rate.invalid-filter-counts'], 'FAIL')

    def test_success_keeps_unrounded_request_and_cohort_timing(self):
        probe, _, _ = self.run_probe()
        evidence = probe.groups['integration']['rate_cohorts']
        self.assertEqual(set(evidence), {'threshold', 'mixed'})
        for name, count in (('threshold', 62), ('mixed', 61)):
            cohort = evidence[name]
            self.assertEqual(len(cohort['requests']), count)
            self.assertFalse(cohort['duration_guard'])
            self.assertFalse(cohort['minute_guard'])
            self.assertEqual(cohort['duration_seconds'], cohort['wall_end'] - cohort['wall_start'])
            self.assertEqual(cohort['monotonic_duration_seconds'], cohort['monotonic_end'] - cohort['monotonic_start'])
            self.assertNotEqual(cohort['duration_seconds'], round(cohort['duration_seconds'], 3))
            for index, row in enumerate(cohort['requests'], 1):
                self.assertEqual(row['index'], index)
                self.assertEqual(set(row), {'index','kind','wall_start','wall_end','monotonic_start',
                                           'monotonic_end','status','retry_after_seconds','retry_after_present',
                                           'retry_after_integer','empty_export_valid'})
                self.assertGreater(row['monotonic_end'], row['monotonic_start'])
                self.assertGreater(row['wall_end'], row['wall_start'])
                if row['status'] == 429:self.assertEqual(row['retry_after_seconds'], 60)
                if row['status'] == 200:self.assertTrue(row['empty_export_valid'])
        self.assertEqual([row['status'] for row in evidence['threshold']['requests']], [200]*60+[429,429])
        self.assertEqual([row['status'] for row in evidence['mixed']['requests']], [200,422]+[200]*58+[429])

    def test_gap_keeps_timing_and_reports_actual_guard(self):
        for options, duration_guard, minute_guard in (
                ({'delay':0.82}, True, False),
                ({'delay':0.03, 'token_delay':58}, False, True),
                ({'slow':True}, True, True)):
            with self.subTest(options=options):
                probe, _, _ = self.run_probe(**options)
                evidence = probe.groups['integration']['rate_cohorts']
                for name, count in (('threshold', 62), ('mixed', 61)):
                    cohort = evidence[name]
                    self.assertEqual(len(cohort['requests']), count)
                    self.assertEqual(cohort['duration_guard'], duration_guard)
                    self.assertEqual(cohort['minute_guard'], minute_guard)
                reason = ' '.join(row['reason'] for row in probe.gaps)
                self.assertEqual('50-second observation guard' in reason, duration_guard)
                self.assertEqual('crossed a UTC minute boundary' in reason, minute_guard)
                passed = {row['id'] for row in probe.checks if row['status'] == 'PASS'}
                self.assertNotIn('integration.rate.threshold', passed)
                self.assertNotIn('integration.rate.invalid-filter-counts', passed)

    def test_trace_never_records_token_response_body_or_arbitrary_header(self):
        probe, _, _ = self.run_probe(retry_value='private-header-secret')
        evidence = probe.groups['integration']['rate_cohorts']
        encoded = json.dumps(evidence)
        for secret in ('controlled-valid-fixture-token','private response data','private-header-secret'):
            self.assertNotIn(secret, encoded)
        for cohort in evidence.values():
            for row in cohort['requests']:
                if row['status'] == 429:
                    self.assertIsNone(row['retry_after_seconds'])
                    self.assertTrue(row['retry_after_present'])
                    self.assertFalse(row['retry_after_integer'])

    def test_successor_group_with_fresh_token_retains_shared_client_quota_isolation(self):
        for fixed in (False, True):
            for delay in (0.01, 0.55):
                with self.subTest(fixed_window=fixed, delay=delay):
                    probe, attempts, waits = self.run_probe(fixed_window=fixed, delay=delay, next_group='normal')
                    self.assertEqual(probe.successor_result, 'PASS')
                    self.assertEqual(len(attempts), 124)
                    self.assertEqual(len(waits), 3)
                    self.assertTrue(all(row['status'] == 'PASS' for row in probe.checks))

    def test_teardown_follows_complete_measurement_and_records_real_elapsed_time(self):
        probe, attempts, waits = self.run_probe()
        cohorts = probe.groups['integration']['rate_cohorts']
        teardown = probe.groups['integration']['rate_teardown']
        self.assertGreaterEqual(teardown['wall_start'], cohorts['mixed']['wall_end'])
        self.assertGreaterEqual(teardown['monotonic_start'], cohorts['mixed']['monotonic_end'])
        self.assertGreaterEqual(teardown['wall_end'] - teardown['wall_start'], 61)
        self.assertGreaterEqual(teardown['monotonic_end'] - teardown['monotonic_start'], 61)
        self.assertEqual(len(attempts), 123)
        self.assertIn('teardown', waits[-1][1])
        self.assertEqual([r['status'] for r in cohorts['mixed']['requests']], [200, 422] + [200] * 58 + [429])

    def test_successor_permanent_rate_limit_or_malformed_success_is_still_blocked_once(self):
        for fault, status in (('limited', 429), ('malformed', 200)):
            with self.subTest(fault=fault):
                probe, attempts, _ = self.run_probe(next_group=fault)
                self.assertEqual(probe.successor_result, 'BLOCKED')
                self.assertEqual(len(attempts), 124)
                diagnostic = probe.successor_group['invalid_export_response']
                self.assertEqual(diagnostic['status'], status)
                self.assertTrue(diagnostic['body_is_object'])
                self.assertFalse(diagnostic['items_is_list'])
                self.assertEqual(diagnostic['next_page_token_present'], fault == 'malformed')
                self.assertNotIn('private', json.dumps(diagnostic))
                self.assertNotIn('successor.', json.dumps(diagnostic))

    def test_wall_clock_jump_cannot_certify_short_real_teardown(self):
        with self.assertRaisesRegex(data_probe.ProbeGap, '61 real seconds'):
            self.run_probe(short_teardown=True)

    def test_teardown_does_not_turn_rate_fail_or_gap_into_pass(self):
        for options, expected in (({'ignore_invalid': True}, 'FAIL'), ({'slow': True}, 'GAP')):
            with self.subTest(options=options):
                probe, _, waits = self.run_probe(**options)
                self.assertEqual(len(waits), 3)
                if expected == 'FAIL':
                    self.assertEqual(next(c for c in probe.checks if c['id'] == 'integration.rate.invalid-filter-counts')['status'], 'FAIL')
                else:
                    self.assertTrue(probe.gaps)
                    self.assertNotIn('integration.rate.invalid-filter-counts', {c['id'] for c in probe.checks})

    def test_gap_trace_is_saved_in_actual_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in ('R/work-order.md', 'R/acceptance-behavior.md', 'annexes/integration-boundary.md'):
                source = root / relative
                source.parent.mkdir(exist_ok=True)
                source.write_text('controlled unit-test source')
            output = root / 'receipt.json'
            with patch.object(data_probe, 'TASK', root):
                probe, _, _ = self.run_probe(delay=0.82, output=output)
                receipt = probe.receipt()
            saved = json.loads(output.read_text())
            self.assertEqual(saved['groups']['integration']['rate_cohorts'], receipt['groups']['integration']['rate_cohorts'])
            self.assertEqual(len(saved['groups']['integration']['rate_cohorts']['mixed']['requests']), 61)
            self.assertEqual(receipt['status'], 'UNSUPPORTED')
            self.assertEqual(saved['status'], 'RUNNING')
            self.assertTrue(receipt['coverage_gaps'])


if __name__ == '__main__':unittest.main()
