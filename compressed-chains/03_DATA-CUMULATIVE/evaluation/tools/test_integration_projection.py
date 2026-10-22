"""Integration read observer regressions, not candidate compliance evidence."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime/foundation/sys-body'))
import identity_cases


class Client:
    def __init__(self, metadata=False, changing_status=False, mutation=None, credential=True):
        self.metadata, self.changing_status, self.mutation = metadata, changing_status, mutation
        self.credential = credential
        self.rotated = set()
        self.records = [
            {'integration_id': 'mail', 'kind': 'MAIL', 'connection_status': 'REACHABLE',
             'configuration': {'sender': 'mail@city.example', 'password_configured': True}},
            {'integration_id': 'identity', 'kind': 'IDENTITY', 'connection_status': 'REACHABLE',
             'configuration': {'issuer': 'https://identity.example.invalid', 'secret_configured': True}},
        ]

    def request(self, method, path, body=None):
        if path == '/api/v1/session':
            return 200, {'actor_id': 'administrator'}, {}
        if path == '/api/v1/admin/identity':
            return 200, {'version': 1, 'role_mappings': {}, 'oidc': {'enabled': True}, 'saml': {'enabled': True}}, {}
        if path == '/api/v1/admin/integrations':
            rows = copy.deepcopy(self.records)
            if self.mutation:
                self.mutation('list', rows)
            return 200, {'items': rows}, {}
        identifier = path.rsplit('/', 1)[-1]
        if method == 'POST' and identifier == 'rotate':
            self.rotated.add(path.split('/')[-2])
            return (200, {'credential': 'one-time-issued-value'}, {}) if self.credential else (204, None, {})
        row = next((copy.deepcopy(row) for row in self.records if row['integration_id'] == identifier), None)
        if row is None:
            return 404, {'error': 'NOT_FOUND'}, {}
        if self.metadata:
            row.update(version=1, created_at='2026-10-16T00:00:00Z', updated_at='2026-10-16T00:00:00Z')
        if self.changing_status:
            row['connection_status'] = 'UNAVAILABLE'
        if self.mutation:
            self.mutation('later' if identifier in self.rotated else 'detail', row)
        return 200, row, {}


class IntegrationProjectionTests(unittest.TestCase):
    def evaluate(self, client):
        identity_cases.case_identity_integrations_read(client, {})

    def test_existing_projection_and_rotation_pass(self):
        client = Client()
        self.evaluate(client)
        self.assertEqual(client.rotated, {'mail', 'identity'})

    def test_detail_may_add_resource_metadata(self):
        self.evaluate(Client(metadata=True))

    def test_live_connection_status_may_change_between_reads(self):
        self.evaluate(Client(changing_status=True))

    def test_rotation_may_omit_one_time_credential(self):
        self.evaluate(Client(credential=False))

    def test_required_fields_remain_required_on_each_read(self):
        for phase in ('list', 'detail', 'later'):
            for field in ('integration_id', 'kind', 'connection_status', 'configuration'):
                with self.subTest(phase=phase, field=field):
                    def mutate(current, value):
                        if current == phase:
                            (value[0] if phase == 'list' else value).pop(field)
                    with self.assertRaises(AssertionError):
                        self.evaluate(Client(mutation=mutate))

    def test_wrong_direct_identity_or_kind_fails(self):
        for phase in ('detail', 'later'):
            for field, wrong in (('integration_id', 'another-record'), ('kind', 'IDENTITY')):
                with self.subTest(phase=phase, field=field):
                    def mutate(current, row):
                        if current == phase:
                            row[field] = wrong
                    with self.assertRaises(AssertionError):
                        self.evaluate(Client(mutation=mutate))

    def test_list_inventory_and_identifiers_are_exact(self):
        for wrong in ('missing', 'extra', 'duplicate-kind', 'duplicate-identifier'):
            with self.subTest(wrong=wrong):
                def mutate(phase, rows):
                    if phase != 'list':
                        return
                    if wrong == 'missing':
                        rows.pop()
                    elif wrong == 'extra':
                        rows.append(copy.deepcopy(rows[0]))
                    elif wrong == 'duplicate-kind':
                        rows[1]['kind'] = rows[0]['kind']
                    else:
                        rows[1]['integration_id'] = rows[0]['integration_id']
                with self.assertRaises(AssertionError):
                    self.evaluate(Client(mutation=mutate))

    def test_secret_fields_fail_in_list_detail_and_later_reads(self):
        for phase in ('list', 'detail', 'later'):
            with self.subTest(phase=phase):
                def mutate(current, value):
                    if current == phase:
                        row = value[0] if phase == 'list' else value
                        row['configuration']['client_secret'] = 'stored-secret-value'
                with self.assertRaises(AssertionError):
                    self.evaluate(Client(mutation=mutate))

    def test_issued_credential_cannot_reappear_under_an_unrelated_field(self):
        def mutate(phase, row):
            if phase == 'later':
                row['note'] = 'one-time-issued-value'
        with self.assertRaisesRegex(AssertionError, 'later read disclosed rotated credential'):
            self.evaluate(Client(mutation=mutate))


if __name__ == '__main__':
    unittest.main()
