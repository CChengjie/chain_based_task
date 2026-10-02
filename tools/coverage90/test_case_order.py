"""Regression tests for destructive runtime fixtures in assembled bundles."""
import unittest
from integrate import isolate_destructive_cases


def case(case_id, op='request'):
    return {'id':case_id,'steps':[{'op':op}]}


class CaseOrderTests(unittest.TestCase):
    def test_reused_outage_does_not_contaminate_healthy_case(self):
        cases=[case('base-database-down','service_control'),case('base-initial-health'),
               case('base-database-up','service_control'),case('ops-shutdown-final','signal'),
               case('new-durable-write')]
        result=isolate_destructive_cases(cases)
        self.assertEqual([c['id'] for c in result],['base-database-down','base-database-up',
                         'base-initial-health','new-durable-write','ops-shutdown-final'])
        self.assertEqual({c['id'] for c in result},{c['id'] for c in cases})

    def test_outage_without_recovery_is_rejected(self):
        with self.assertRaises(ValueError):
            isolate_destructive_cases([case('base-database-down','service_control')])

    def test_ordering_is_idempotent(self):
        cases=[case('base-database-down'),case('base-database-up'),case('healthy'),
               case('ops-shutdown-final','signal')]
        self.assertEqual(isolate_destructive_cases(isolate_destructive_cases(cases)),cases)


if __name__=='__main__':unittest.main()
