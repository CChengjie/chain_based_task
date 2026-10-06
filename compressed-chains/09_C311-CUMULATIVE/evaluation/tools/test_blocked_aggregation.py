#!/usr/bin/env python3
"""Exercise blocked/missing receipt distinctions through the runner's actual jq."""
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


class ReceiptAggregationTest(unittest.TestCase):
    def test_blocked_and_missing_receipts(self):
        runner = (Path(__file__).resolve().parents[1] / 'run.sh').read_text()
        match = re.search(r'contract_json="\$\(jq -n .*?--argjson valid "\$breakdown_valid" \'(.*?)\' 2>/dev/null\)"', runner, re.S)
        self.assertIsNotNone(match, 'Production aggregation expression missing')
        projection = {'topological_order': ['TEST'], 'nodes': [{
            'contract_id': 'TEST', 'scope': 'delta', 'coverage': 'active',
            'prerequisites': [], 'weight': 1,
            'observables': [{'observable_id': 'test', 'assertion_ids': ['a']}]}]}
        scenarios = [
            ('pass', [{'status': 'PASS', 'applicable': True}], 'PASS', 'PASS'),
            ('lowercase fixture', [{'status': 'SKIPPED', 'applicable': False, 'reason': 'blocked_by_fixture: absent', 'failure_category': 'precondition_blocked'}], 'BLOCKED', 'SKIPPED'),
            ('mixed legacy prefix', [{'status': 'SKIPPED', 'applicable': False, 'reason': 'Blocked_By_Fixture: absent'}], 'BLOCKED', 'SKIPPED'),
            ('structured category', [{'status': 'SKIPPED', 'applicable': False, 'reason': None, 'failure_category': 'precondition_blocked'}], 'BLOCKED', 'SKIPPED'),
            ('product precondition', [{'status': 'SKIPPED', 'applicable': False, 'reason': 'BLOCKED_BY_PRODUCT_PRECONDITION: login failed'}], 'BLOCKED', 'SKIPPED'),
            ('truly absent', [], 'FAIL', 'MISSING'),
            ('nonapplicable unrelated skip', [{'status': 'SKIPPED', 'applicable': False, 'reason': 'role not applicable'}], 'FAIL', 'MISSING'),
            ('not evaluated', [{'status': 'NOT_EVALUATED', 'applicable': False}], 'NOT_EVALUATED', 'NOT_EVALUATED'),
            ('product failure', [{'status': 'FAIL', 'applicable': True}], 'FAIL', 'FAIL'),
        ]
        with tempfile.TemporaryDirectory(prefix='fed-aggregation-regression-') as directory:
            root = Path(directory)
            projection_path = root / 'projection.json'
            projection_path.write_text(json.dumps(projection))
            assertions_path = root / 'assertions.jsonl'
            for name, receipts, status, receipt_status in scenarios:
                with self.subTest(scenario=name):
                    assertions_path.write_text(''.join(json.dumps({'assertion_id': 'a', **row}) + '\n' for row in receipts))
                    result = subprocess.run(['jq', '-n', '--slurpfile', 'projection', str(projection_path),
                                             '--slurpfile', 'assertions', str(assertions_path),
                                             '--argjson', 'valid', 'true', match.group(1)],
                                            capture_output=True, text=True, timeout=10)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    row = json.loads(result.stdout)[0]
                    self.assertEqual(row['status'], status)
                    self.assertEqual(row['observables'][0]['assertion_results'][0]['status'], receipt_status)
                    if receipt_status != 'PASS':
                        self.assertNotEqual(row['score'], 100)


if __name__ == '__main__':
    unittest.main()
