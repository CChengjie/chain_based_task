"""Offline predicate regression; no product lifetime evidence is produced."""
import copy
import json
from pathlib import Path
import subprocess
import unittest

E = Path(__file__).resolve().parents[1]


class LongHorizonProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cases = json.loads((E / 'config/cases.json').read_text())['cases']
        case = next(case for case in cases if case['id'] == 'complete-real-time-lifetimes')
        cls.assertions = case['steps'][0]['assertions']
        names = ['reset.before', 'reset.after', 'link.before', 'link.after',
                 'session.idle.before', 'session.idle.after', 'session.idle.sliding-before', 'session.idle.sliding-after',
                 'session.absolute.before', 'session.absolute.after',
                 'restart.during-token-lifetimes', 'restart.during-absolute-session']
        names += ['session.absolute.keepalive-' + str(seconds) for seconds in range(1200, 28800, 1200)]
        names += ['attachment.' + actor + '.' + boundary for actor in ('anonymous', 'owner') for boundary in ('before', 'after')]
        cls.receipt = {'schema':'sys-long-horizon-v1', 'status':'PASS', 'checks':[{'id':name, 'status':'PASS'} for name in names]}

    def outcomes(self, receipt):
        return [subprocess.run(['jq', '-e', assertion['matcher']['predicate']], input=json.dumps(receipt),
                               text=True, capture_output=True).returncode == 0 for assertion in self.assertions]

    def mutate(self, name, **changes):
        receipt = copy.deepcopy(self.receipt)
        next(row for row in receipt['checks'] if row['id'] == name).update(changes)
        return receipt

    def test_complete_positive_retains_six_assertion_identities(self):
        self.assertEqual([row['id'] for row in self.assertions], ['complete-real-time-lifetimes.' + str(i) for i in range(1, 7)])
        self.assertEqual(self.outcomes(self.receipt), [True] * 6)

    def test_ten_minute_restart_failure_cannot_be_hidden(self):
        receipt = self.mutate('restart.during-token-lifetimes', status='FAIL')
        receipt['status'] = 'FAIL'
        self.assertEqual(self.outcomes(receipt), [False] * 6)

    def test_four_hour_restart_failure_only_blocks_absolute_cohort(self):
        receipt = self.mutate('restart.during-absolute-session', status='FAIL')
        receipt['status'] = 'FAIL'
        self.assertEqual(self.outcomes(receipt), [True, True, True, True, False, True])

    def test_unrelated_lifetime_failure_does_not_relabel_other_observations(self):
        receipt = self.mutate('reset.before', status='FAIL')
        receipt['status'] = 'FAIL'
        self.assertEqual(self.outcomes(receipt), [False, True, True, True, True, True])

    def test_pending_or_wrong_schema_receipt_never_passes(self):
        for status in ('RUNNING', 'SETUP_ONLY', 'INFRA_ERROR', 'NOT_RUN', None):
            with self.subTest(status=status):
                self.assertEqual(self.outcomes({**self.receipt, 'status':status}), [False] * 6)
        self.assertEqual(self.outcomes({**self.receipt, 'schema':'other'}), [False] * 6)

    def test_missing_duplicate_or_contradictory_restart_never_passes(self):
        for kind in ('missing', 'duplicate', 'contradictory'):
            with self.subTest(kind=kind):
                receipt = copy.deepcopy(self.receipt)
                row = next(row for row in receipt['checks'] if row['id'] == 'restart.during-token-lifetimes')
                if kind == 'missing':receipt['checks'].remove(row)
                elif kind == 'duplicate':receipt['checks'].append(copy.deepcopy(row))
                else:row.update(status='FAIL', **{'pass':True})
                self.assertEqual(self.outcomes(receipt), [False] * 6)

    def test_missing_duplicate_or_contradictory_lifetime_never_passes(self):
        for kind in ('missing', 'duplicate', 'contradictory'):
            with self.subTest(kind=kind):
                receipt = copy.deepcopy(self.receipt)
                row = next(row for row in receipt['checks'] if row['id'] == 'reset.before')
                if kind == 'missing':receipt['checks'].remove(row)
                elif kind == 'duplicate':receipt['checks'].append(copy.deepcopy(row))
                else:row.update(status='FAIL', **{'pass':True})
                self.assertEqual(self.outcomes(receipt), [False, True, True, True, True, True])


if __name__ == '__main__':unittest.main()
