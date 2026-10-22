#!/usr/bin/env python3
import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
from sys_foundation_probe import Probe, ProbeError


class PersistenceRepresentationTests(unittest.TestCase):
    selectors={'accounts/0':['public-account','changed display'],'help/HOME':['HOME','published help']}

    def snapshot(self,rows):
        probe=object.__new__(Probe)
        probe.schema=lambda:[{'table_schema':'arbitrary','table_name':'candidate_records','column_name':'data'}]
        probe.sql=lambda query:'\n'.join(json.dumps(row) for row in rows)
        return probe.class_snapshot(self.selectors)

    def aggregate(self):
        return {'id':'aggregate-root','payload':{
            'users':{'public-account':{'id':'public-account','display':'changed display','version':7,'updated_at':'2026-10-16T05:00:00Z'}},
            'content':[{'id':'help-id','key':'HOME','body':'published help','version':3}]}}

    def test_aggregate_and_independent_rows_both_expose_whole_records(self):
        row=self.aggregate()
        aggregate=self.snapshot([row])
        relational=self.snapshot([row['payload']['users']['public-account'],row['payload']['content'][0]])
        for snapshot in (aggregate,relational):
            self.assertTrue(all(snapshot['classes'][name] for name in self.selectors))

    def test_version_and_timestamp_loss_are_detectable_in_aggregate(self):
        row=self.aggregate();before=self.snapshot([row])
        row['payload']['users']['public-account']['version']=1
        row['payload']['users']['public-account']['updated_at']='2026-10-16T06:00:00Z'
        after=self.snapshot([row])
        self.assertNotEqual(before['classes']['accounts/0'],after['classes']['accounts/0'])
        self.assertEqual(before['classes']['help/HOME'],after['classes']['help/HOME'])

    def test_anchors_across_unrelated_records_cannot_establish_one_record(self):
        with self.assertRaises(ProbeError):
            self.snapshot([{'left':{'id':'public-account'},'right':{'display':'changed display'},'help':{'key':'HOME','body':'published help'}}])

    def test_identity_in_dictionary_key_is_retained(self):
        row=self.aggregate();before=self.snapshot([row])
        account=row['payload']['users'].pop('public-account')
        row['payload']['users']['replacement-physical-id']=account
        self.assertNotEqual(before['classes']['accounts/0'],self.snapshot([row])['classes']['accounts/0'])


if __name__=='__main__':
    unittest.main()
