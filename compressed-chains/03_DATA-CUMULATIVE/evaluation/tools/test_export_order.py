"""Offline integration-export order regressions; no candidate evidence."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
import data_probe


def rows(identifiers):
    return [{'event_id':identifier, 'occurred_at':'2026-01-01T00:00:00Z'} for identifier in identifiers]


class ExportOrderTests(unittest.TestCase):
    def observed(self, first, second):
        return data_probe.export_order_comparison(first, second, 'event_id')

    def test_new_smaller_and_middle_identifiers_are_allowed(self):
        first = rows(['b', 'd'])
        second = rows(['a', 'b', 'c', 'd', 'e'])
        self.assertNotEqual(first[:1], second[:1])  # The previous first-page rule rejects this legal insertion.
        result = self.observed(first, second)
        self.assertTrue(result['stable_identifier_order'])
        self.assertEqual((result['first_count'], result['second_count'], result['missing_original_count']), (2, 5, 0))
        self.assertNotEqual(result['first_identifiers_sha256'], result['second_identifiers_sha256'])

    def test_identifier_order_does_not_impose_csv_timestamp_order(self):
        ordered = [{'event_id':'a', 'occurred_at':'2026-02-01T00:00:00Z'},
                   {'event_id':'b', 'occurred_at':'2026-01-01T00:00:00Z'}]
        self.assertTrue(self.observed(ordered, ordered)['stable_identifier_order'])
        self.assertFalse(self.observed(ordered, sorted(ordered, key=lambda row:row['occurred_at']))['stable_identifier_order'])

    def test_shared_records_may_have_new_fields_without_changing_identifier_order(self):
        first = rows(['b', 'd']);second = rows(['a', 'b', 'd'])
        second[1]['display_name'] = 'Updated independently'
        self.assertTrue(self.observed(first, second)['stable_identifier_order'])

    def test_missing_original_or_empty_intersection_is_rejected(self):
        for second in (['b', 'e'], ['a', 'c'], []):
            with self.subTest(second=second):
                result = self.observed(rows(['b', 'd']), rows(second))
                self.assertFalse(result['stable_identifier_order'])

    def test_duplicate_or_reverse_across_pages_is_rejected(self):
        first = rows(['b', 'd'])
        for second in (rows(['a', 'b']) + rows(['b', 'd']), rows(['a', 'd']) + rows(['b', 'e'])):
            with self.subTest(second=second):
                self.assertFalse(self.observed(first, second)['stable_identifier_order'])
        self.assertFalse(self.observed(rows(['d', 'b']), rows(['a', 'b', 'd']))['stable_identifier_order'])
        self.assertFalse(self.observed(rows(['b', 'b']), rows(['a', 'b', 'd']))['stable_identifier_order'])

    def test_empty_or_malformed_identifier_cannot_vacuously_pass(self):
        for first, second in (([], []), ([], rows(['a'])), (rows(['b']), rows([None])),
                              (rows(['b']), rows([''])), (rows(['b']), rows([7])), (rows(['b']), [None])):
            with self.subTest(first=first, second=second):
                self.assertFalse(self.observed(first, second)['stable_identifier_order'])

    def test_same_order_uses_only_ids_and_records_digests_not_rows(self):
        first = rows(['b', 'd'])
        result = self.observed(first, first)
        self.assertTrue(result['stable_identifier_order'])
        self.assertEqual(result['first_identifiers_sha256'], result['second_identifiers_sha256'])
        self.assertNotIn('occurred_at', str(result))
        self.assertTrue(all(not isinstance(value, (list, dict)) for value in result.values()))


if __name__ == '__main__':unittest.main()
