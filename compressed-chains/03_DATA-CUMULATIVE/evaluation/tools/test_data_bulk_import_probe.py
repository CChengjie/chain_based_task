import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
from data_bulk_import_probe import complete_contents, account_snapshot, snapshot_matches_export

class BulkVerificationTests(unittest.TestCase):
    def setUp(self):
        self.docs = [{'email': 'one@resident.example', 'login_identifier': 'one', 'display_name': 'One'},
                     {'email': 'two@resident.example', 'login_identifier': 'two', 'display_name': 'Two'}]
        self.rows = [dict(doc, account_id=str(i), actor_type='constituent', roles=['constituent'],
                          department_codes=[], district_codes=[], active=True) for i, doc in enumerate(self.docs)]

    def test_complete_alternate_ids_and_unrelated_existing_rows(self):
        self.assertTrue(complete_contents([{'email': 'existing@resident.example'}] + self.rows, self.docs))

    def test_missing_or_duplicate_rows_cannot_mask_each_other(self):
        self.assertFalse(complete_contents(self.rows[:1], self.docs))
        self.assertFalse(complete_contents([self.rows[0], self.rows[0]], self.docs))
        self.assertFalse(complete_contents([self.rows[0], dict(self.rows[1], account_id='0')], self.docs))

    def test_values_and_authority_are_verified(self):
        for field, value in [('display_name', 'wrong'), ('roles', ['platform_administrator']),
                             ('department_codes', ['SANITATION']), ('active', False)]:
            with self.subTest(field=field):
                self.assertFalse(complete_contents([dict(self.rows[0], **{field: value}), self.rows[1]], self.docs))

    def test_admin_snapshot_compares_every_identity_value_version_and_time(self):
        rows = [dict(row, preferred_language='EN', email_opt_out=False, contact_category='GENERAL',
                     version=1, created_at='2026-10-16T00:00:00Z', updated_at='2026-10-16T00:00:00Z')
                for row in self.rows]
        first = account_snapshot({'items': rows})
        self.assertEqual(first, account_snapshot(list(reversed(rows))))
        exported = [{key: value for key, value in row.items() if key != 'version'} for row in rows]
        self.assertTrue(snapshot_matches_export(first, exported))
        for key, value in [('version', 2), ('created_at', '2026-10-16T00:00:01Z'),
                           ('updated_at', '2026-10-16T00:00:01Z'), ('display_name', 'changed'),
                           ('roles', ['platform_administrator']), ('account_id', 'changed')]:
            with self.subTest(key=key):
                self.assertNotEqual(first, account_snapshot({'items': [dict(rows[0], **{key: value}), rows[1]]}))
        self.assertNotEqual(first, account_snapshot({'items': rows[:1]}))
        self.assertFalse(snapshot_matches_export(first, exported[:1]))

    def test_admin_snapshot_rejects_unsupported_incomplete_or_duplicate_collections(self):
        row = dict(self.rows[0], preferred_language='EN', email_opt_out=False, contact_category='GENERAL',
                   version=1, created_at='2026-10-16T00:00:00Z', updated_at='2026-10-16T00:00:00Z')
        for body in ({'items': [row], 'next_cursor': 'more'}, {'items': [row], 'total': 2},
                     {'items': [row, row]}, {'items': [{key: value for key, value in row.items() if key != 'version'}]}):
            with self.subTest(body=body):
                with self.assertRaises(ValueError):
                    account_snapshot(body)

    def test_export_projects_resident_scopes_without_mutating_observed_state(self):
        base = dict(self.rows[0], preferred_language='EN', email_opt_out=False, contact_category='GENERAL',
                    version=1, created_at='2026-10-16T00:00:00Z', updated_at='2026-10-16T00:00:00Z')
        exported = {key: value for key, value in base.items() if key != 'version'}
        for scopes in (None, [], ['NORTH']):
            with self.subTest(scopes=scopes):
                row = dict(base, department_codes=scopes, district_codes=scopes)
                snapshot = account_snapshot([row])
                self.assertTrue(snapshot_matches_export(snapshot, [exported]))
                self.assertEqual(snapshot[row['account_id']]['department_codes'], scopes)
                self.assertEqual(snapshot[row['account_id']]['district_codes'], scopes)
                for field in ('department_codes', 'district_codes'):
                    self.assertFalse(snapshot_matches_export(snapshot, [dict(exported, **{field: ['NORTH']})]))
                self.assertFalse(snapshot_matches_export(snapshot, []))
                self.assertFalse(snapshot_matches_export(snapshot, [dict(exported, account_id='missing')]))
                self.assertFalse(snapshot_matches_export(snapshot, [dict(exported, display_name='changed')]))
                self.assertNotEqual(snapshot, account_snapshot([dict(row, version=2)]))
                changed = ['SOUTH'] if scopes == ['NORTH'] else ['NORTH']
                self.assertNotEqual(snapshot, account_snapshot([dict(row, department_codes=changed)]))
                self.assertNotEqual(snapshot, account_snapshot([dict(row, district_codes=changed)]))
        staff = dict(base, actor_type='staff', department_codes=['NORTH'], district_codes=['SOUTH'])
        staff_export = {key: value for key, value in staff.items() if key != 'version'}
        self.assertTrue(snapshot_matches_export(account_snapshot([staff]), [staff_export]))
        for field in ('department_codes', 'district_codes'):
            self.assertFalse(snapshot_matches_export(account_snapshot([staff]), [dict(staff_export, **{field: []})]))

if __name__ == '__main__': unittest.main()
