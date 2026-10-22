#!/usr/bin/env python3
import pathlib
import sys
import unittest

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'runtime'))
import data_list_matrix as matrix


class ListOracleTests(unittest.TestCase):
    def test_instant_operators_compare_instants_not_spelling(self):
        row={'occurred_at':'2026-10-16T14:00:00+08:00'}
        for op,wanted in [('eq',True),('ne',False),('lt',False),('le',True),('gt',False),('ge',True)]:
            self.assertEqual(matrix.matches(row,'occurred_at',op,'2026-10-16T06:00:00Z','instant'),wanted)

    def test_rfc3339_nanoseconds_keep_order_and_equivalent_offsets(self):
        first='2026-10-16T06:00:00.123456781Z'
        second='2026-10-16T06:00:00.123456789Z'
        self.assertLess(matrix.instant(first),matrix.instant(second))
        self.assertEqual(matrix.instant(second),matrix.instant('2026-10-16T14:00:00.123456789+08:00'))

    def test_presence_is_independent_of_false_and_empty_values(self):
        for value in (False,'',0):
            self.assertTrue(matrix.matches({'x':value},'x','present',True,'text'))
        for row in ({},{'x':None}):
            self.assertTrue(matrix.matches(row,'x','present',False,'text'))

    def test_sort_ties_use_ascending_identity_even_for_descending_field(self):
        rows=[{'event_id':'b','event_type':'z'},{'event_id':'a','event_type':'z'},{'event_id':'c','event_type':'a'}]
        self.assertEqual([r['event_id'] for r in matrix.ordered(rows,'audit',['-event_type'])],['a','b','c'])

    def test_escape_keeps_colon_and_escapes_only_comma_and_backslash(self):
        self.assertEqual(matrix.escaped('a,b\\c:d'),r'a\,b\\c:d')

    def test_fixed_inventory_keeps_all_lists_before_any_execution(self):
        checks=matrix.checks()
        for name in matrix.LISTS:
            self.assertIn('matrix.'+name+'.truth',checks)
            self.assertIn('matrix.'+name+'.all-pages',checks)
        self.assertNotIn('data-list-cursors.6-24',checks['matrix.events.all-pages'])
        self.assertIn('data-domain-event-cursor.10-9-a',checks['matrix.events.all-pages'])

    def test_comparisons_do_not_impose_unspecified_null_semantics(self):
        self.assertEqual(matrix.comparison_filters(['time:present:true'],'x','ne','a'),
                         ['time:present:true','x:present:true','x:ne:a'])
        self.assertEqual(matrix.comparison_filters([],'x','present','false'),
                         ['x:present:false'])


if __name__=='__main__':
    unittest.main()
