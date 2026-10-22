import copy
from pathlib import Path
import sys
import unittest
import urllib.parse
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
import data_probe


class EventHistoryProbe(data_probe.Probe):
    def __init__(self, defect=None):
        super().__init__('http://127.0.0.1', {})
        self.group = 'events'
        self.admin = object()
        self.name = 'Original'
        self.version = 1
        self.rows = [self.row(i) for i in range(1, 22)]
        self.sequence = 21
        self.defect = defect
        self.read_sizes = []
        self.restarted = False

    @staticmethod
    def row(number):
        return {'event_id': 'event-' + str(number), 'resource_type': 'account',
                'resource_id': 'account-one', 'change_kind': 'UPDATED',
                'actor': 'administrator', 'occurred_at': '2026-01-01T00:00:00Z'}

    def authenticate(self):
        pass

    def profile(self, client=None):
        return {'display_name': self.name, 'version': self.version}

    def update_profile(self, name, client=None, csrf=None):
        before = self.profile()
        self.name = name
        self.version += 1
        self.sequence += 1
        self.rows.append(self.row(self.sequence))
        return before, self.profile()

    def request(self, client, path, method='GET', body=None, headers=None, raw=None):
        if method == 'PATCH':
            return {'status': 409, 'body': {'error': 'VERSION_CONFLICT'}}
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(path).query)
        size = int(query.get('page_size', ['100'])[0])
        token_parts = query.get('page_token', ['0'])[0].split(':')
        start = int(token_parts[-1])
        if len(token_parts) == 2 and int(token_parts[0]) != size:
            return {'status': 400, 'body': {'error': 'INVALID_PAGE_TOKEN'}}
        if self.restarted and self.defect == 'old-cursor-invalid' and size == 100 and start == 21:
            return {'status': 400, 'body': {'error': 'INVALID_PAGE_TOKEN'}}
        self.read_sizes.append(size)
        rows = [row for row in self.rows if int(row['event_id'].split('-')[-1]) > start][:size]
        if self.restarted and self.defect == 'cursor-loses-later-commits' and size == 100 and 21 <= start < 29:
            rows = [row for row in rows if row['event_id'] == 'event-22']
        token = str(int(rows[-1]['event_id'].split('-')[-1])) if rows else str(start)
        return {'status': 200, 'body': {'items': copy.deepcopy(rows), 'next_page_token': str(size) + ':' + token}}

    def restart(self):
        self.restarted = True
        if self.defect == 'drop-old-history':
            self.rows = self.rows[10:]
        elif self.defect == 'alter-old-history':
            self.rows[0]['resource_id'] = 'different-record'
        elif self.defect == 'append':
            self.sequence += 1
            self.rows.append(self.row(self.sequence))


class EventHistoryTests(unittest.TestCase):
    def outcome(self, defect=None):
        probe = EventHistoryProbe(defect)
        probe.events()
        result = next(row for row in probe.checks if row['id'] == 'events.restart-retains-log')
        return probe, result

    def test_history_survives_restart(self):
        probe, result = self.outcome()
        self.assertEqual(result['status'], 'PASS')
        self.assertGreater(result['actual']['before_pages'], 1)
        self.assertGreater(result['actual']['before_records'], 7)
        self.assertEqual(probe.name, 'Original')

    def test_old_history_loss_cannot_hide_behind_retained_tail(self):
        self.assertEqual(self.outcome('drop-old-history')[1]['status'], 'FAIL')

    def test_old_history_content_change_is_detected(self):
        self.assertEqual(self.outcome('alter-old-history')[1]['status'], 'FAIL')

    def test_legitimate_new_events_after_restart_are_allowed(self):
        self.assertEqual(self.outcome('append')[1]['status'], 'PASS')

    def test_old_cursor_cannot_lose_later_commits_while_full_history_survives(self):
        self.assertEqual(self.outcome('cursor-loses-later-commits')[1]['status'], 'FAIL')

    def test_lost_cursor_is_a_direct_persistence_failure(self):
        result = self.outcome('old-cursor-invalid')[1]
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(result['actual']['read_error'], 'required event-log read failed')

    def test_comparison_rejects_duplicates_reordering_and_changed_content(self):
        before = [EventHistoryProbe.row(i) for i in range(1, 4)]
        for after in (before[1:], before + before[-1:], list(reversed(before)),
                      [{**before[0], 'actor': 'different'}] + before[1:]):
            with self.subTest(after=after):
                self.assertFalse(data_probe.event_history_prefix(before, after))

    def test_comparison_accepts_equivalent_instants_and_identifier_alias(self):
        before = [EventHistoryProbe.row(1)]
        after = copy.deepcopy(before)
        after[0]['id'] = after[0].pop('event_id')
        after[0]['occurred_at'] = '2026-01-01T08:00:00+08:00'
        self.assertTrue(data_probe.event_history_prefix(before, after))

    def test_comparison_preserves_submicrosecond_event_instant(self):
        before = [{**EventHistoryProbe.row(1), 'occurred_at': '2026-01-01T00:00:00.123456789Z'}]
        after = [{**before[0], 'occurred_at': '2026-01-01T00:00:00.123456780Z'}]
        self.assertFalse(data_probe.event_history_prefix(before, after))

    def test_history_rejects_cycle_and_null_tail(self):
        probe = EventHistoryProbe()
        for token in (None, '', 'repeat'):
            response = {'status': 200, 'body': {'items': [probe.row(1)], 'next_page_token': token}}
            with self.subTest(token=token), patch.object(probe, 'request', return_value=response):
                with self.assertRaises(data_probe.ProductBlocked):
                    probe.event_history(probe.admin)

    def test_history_bound_is_an_explicit_probe_gap(self):
        probe = EventHistoryProbe()
        probe.rows = [probe.row(i) for i in range(1, 3202)]
        with self.assertRaisesRegex(data_probe.ProbeGap, '3200'):
            probe.event_history(probe.admin)

    def test_exact_limit_can_reach_empty_tail(self):
        probe = EventHistoryProbe()
        probe.rows = [probe.row(i) for i in range(1, 3201)]
        result = probe.event_history(probe.admin)
        self.assertEqual(len(result['items']), 3200)
        self.assertEqual(result['pages'], 32)


if __name__ == '__main__':
    unittest.main()
