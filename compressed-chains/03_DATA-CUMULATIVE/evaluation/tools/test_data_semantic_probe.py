import copy
import json
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

EVALUATION = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EVALUATION / 'runtime'))
import data_semantic_probe as semantic
from data_probe import ProbeGap


class SemanticObserverTests(unittest.TestCase):
    def audit(self):
        return {'actor_id': 'admin-1', 'entity_id': 'resident_account',
                'occurred_at': '2026-10-16T01:00:01Z',
                'after_values': {'model': 'resident_account', 'row_count': '2', 'outcome': 'FAILED'}}

    def test_import_audit_checks_values_not_just_field_presence(self):
        row = self.audit()
        self.assertTrue(semantic.import_audit_matches(row, 'admin-1', 2, 'FAILED', 1792112400, 1792112402))
        for key, value in [('model', 'account'), ('row_count', '1'), ('row_count', True), ('outcome', 'SUCCEEDED')]:
            wrong = copy.deepcopy(row); wrong['after_values'][key] = value
            self.assertFalse(semantic.import_audit_matches(wrong, 'admin-1', 2, 'FAILED', 1792112400, 1792112402))
        for key, value in [('actor_id', 'other'), ('occurred_at', '2020-01-01T00:00:00Z')]:
            self.assertFalse(semantic.import_audit_matches({**row, key: value}, 'admin-1', 2, 'FAILED', 1792112400, 1792112402))

    def test_import_audit_allows_reviewed_semantic_aliases(self):
        row = self.audit()
        row['after_values'] = {'model_key': 'resident_account', 'submitted_rows': 2, 'terminal_status': 'FAILED'}
        self.assertTrue(semantic.import_audit_matches(row, 'admin-1', 2, 'FAILED', 1792112400, 1792112402))
        row['after_values'] = {'custom_encoding': ['resident_account', 2, 'FAILED']}
        with self.assertRaises(ProbeGap):
            semantic.import_audit_matches(row, 'admin-1', 2, 'FAILED', 1792112400, 1792112402)

    def test_envelope_failure_cohort_retains_submitted_count_and_detects_side_effects(self):
        from data_probe import Probe
        for modifies_account in (False, True):
            probe = Probe('http://127.0.0.1:8080', {})
            probe.group = probe.requested_group = 'import'
            state = [{'account_id': 'original', 'display_name': 'Original'}]
            submissions = []
            def submit(records, label, expected='SUCCEEDED', document=None):
                self.assertEqual(expected, 'FAILED')
                self.assertEqual(len(records), 2)
                self.assertEqual(document['records'], records)
                self.assertEqual(len({row['email'] for row in records}), 2)
                self.assertEqual(len({row['login_identifier'] for row in records}), 2)
                submissions.append(label)
                if modifies_account:
                    state[0]['display_name'] = 'Unexpected change'
                field = '/unexpected' if label.endswith('extra') else '/model'
                return {'status': 'FAILED', 'error': {'errors': [{'field': field, 'code': 'INVALID_VALUE'}]}}
            record = {'email': 'old@example.test', 'login_identifier': 'old', 'display_name': 'Resident', 'contact_category': 'RESIDENT'}
            semantic.run_import_envelopes(probe, submit, lambda: copy.deepcopy(state), record)
            self.assertEqual(submissions, list(semantic.ENVELOPE_LABELS))
            failed = [row['id'] for row in probe.checks if row['status'] == 'FAIL']
            self.assertEqual(failed, ['import.semantic.import.envelope.atomic-state'] if modifies_account else [])

    def test_envelope_failure_audits_reject_zero_count_without_fixing_model_encoding(self):
        from data_probe import Probe
        for invalid_count in (False, True):
            probe = Probe('http://127.0.0.1:8080', {})
            probe.group = probe.requested_group = 'import'
            probe.actor = 'admin-1'
            operations, audits = {}, []
            for label in semantic.IMPORT_LABELS:
                operations[label] = {'operation': {'status': 'FAILED'}, 'rows': 2, 'correlation_id': label,
                                     'started_at': 1792112400, 'finished_at': 1792112402}
                row = self.audit(); row['correlation_id'] = label
                if label == 'envelope.model':
                    operations[label]['audit_models'] = ('resident_account', 'unprovided_model')
                    row['after_values']['model'] = 'unprovided_model'
                if invalid_count and label in semantic.ENVELOPE_LABELS:
                    row['after_values']['row_count'] = '0'
                audits.append(row)
            with patch.object(semantic, 'audit_since', return_value=audits):
                semantic.run_import_audits(probe, operations)
            failed = [row['id'] for row in probe.checks if row['status'] == 'FAIL']
            expected = ['import.semantic.import.audit.' + label for label in semantic.ENVELOPE_LABELS]
            self.assertEqual(failed, expected if invalid_count else [])

    def test_client_audit_cannot_match_wrong_actor_client_or_instant(self):
        row = {**self.audit(), 'entity_id': 'office', 'after_values': {}}
        self.assertTrue(semantic.client_audit_matches(row, 'admin-1', 'office', 1792112400, 1792112402))
        self.assertFalse(semantic.client_audit_matches({**row, 'entity_id': 'other'}, 'admin-1', 'office', 1792112400, 1792112402))
        self.assertFalse(semantic.client_audit_matches(row, 'other', 'office', 1792112400, 1792112402))
        alternate = {**row, 'entity_id': 'internal-id', 'after_values': {'client_identifier': 'office'}}
        self.assertTrue(semantic.client_audit_matches(alternate, 'admin-1', 'office', 1792112400, 1792112402))

    def test_snapshot_exclusion_requires_positive_audit_evidence(self):
        observed = [{'event_id': 'e1', 'correlation_id': 'first'}, {'event_id': 'e2', 'correlation_id': 'later'}]
        frozen = [{'event_id': 'old'}]
        self.assertTrue(semantic.snapshot_excludes_audits(frozen, observed, ['first', 'later']))
        self.assertFalse(semantic.snapshot_excludes_audits(frozen, [], ['first', 'later']))
        self.assertFalse(semantic.snapshot_excludes_audits(frozen + [observed[0]], observed, ['first', 'later']))
        self.assertTrue(semantic.snapshot_excludes_audits(frozen, observed * 2, ['first', 'later']))

    def test_filter_binding_allows_rejection_or_original_snapshot_not_requery(self):
        normal = {'status': 200, 'body': {'items': [{'account_id': 'a'}]}}
        error = {'status': 400, 'body': {'error': 'INVALID_PAGE_TOKEN', 'message': 'invalid cursor', 'retryable': False}}
        self.assertTrue(semantic.filter_binding_holds(normal, error))
        self.assertTrue(semantic.filter_binding_holds(normal, copy.deepcopy(normal)))
        self.assertFalse(semantic.filter_binding_holds(normal, {'status': 200, 'body': {'items': []}}))
        self.assertFalse(semantic.filter_binding_holds(normal, {**error, 'status': 429}))
        self.assertFalse(semantic.filter_binding_holds({**normal, 'status': 503}, error))

    def test_same_account_cross_session_flow_detects_account_wide_csrf(self):
        from data_probe import Probe
        for insecure in (False, True):
            with self.subTest(insecure=insecure):
                probe = Probe('http://127.0.0.1:8080', {})
                probe.group = probe.requested_group = 'gateway'
                probe.groups['gateway'] = {'completed': True}
                probe.actor, probe.csrf = 'same-admin', 'csrf-first'
                probe.admin = SimpleNamespace(jar=[SimpleNamespace(name='city311_session', value='session-first')])
                other = SimpleNamespace(jar=[SimpleNamespace(name='city311_session', value='session-second')])
                state = {'display_name': 'Original', 'version': 1}
                probe.profile = lambda client=None: dict(state)
                def request(client, path, method='GET', body=None, headers=None, raw=None):
                    expected = 'csrf-first' if client is probe.admin else 'csrf-second'
                    if not insecure and headers['X-CSRF-Token'] != expected:
                        return {'status': 401, 'body': {'error': 'UNAUTHENTICATED', 'message': 'CSRF', 'retryable': False}}
                    state.update(display_name=body['display_name'], version=state['version'] + 1)
                    return {'status': 200, 'body': dict(state)}
                probe.request = request
                def sign_in(current, actor, label):
                    current.check(label, [], True, 'independent test session')
                    return other, {'actor_id': 'same-admin', 'csrf_token': 'csrf-second'}
                with patch('data_extra_probe.sign_in', side_effect=sign_in):
                    semantic.run_gateway(probe)
                selected = [row for row in probe.checks if '.semantic.csrf.' in row['id']]
                expected = [row for row in probe.receipt()['checks'] if '.semantic.csrf.' in row['id']]
                self.assertEqual(len(selected), len(expected))
                self.assertEqual(state['display_name'], 'Original')
                if insecure:
                    self.assertTrue(any('.denied.' in row['id'] and row['status'] == 'FAIL' for row in selected))
                    self.assertTrue(any('.unchanged' in row['id'] and row['status'] == 'FAIL' for row in selected))
                else:
                    self.assertTrue(all(row['status'] == 'PASS' for row in selected))

    def test_snapshot_flow_uses_original_filter_and_detects_own_audit_or_requery(self):
        from data_probe import Probe
        from urllib.parse import parse_qs, urlsplit
        for defect in (None, 'own-audit', 'requery'):
            with self.subTest(defect=defect):
                probe = Probe('http://127.0.0.1:8080', {})
                probe.group = probe.requested_group = 'integration'
                probe.groups['integration'] = {'completed': True}
                state = {'display_name': 'Original', 'version': 1}
                probe.profile = lambda client=None: dict(state)
                def update_profile(name):
                    before = dict(state)
                    state.update(display_name=name, version=state['version'] + 1)
                    return before, dict(state)
                probe.update_profile = update_profile
                probe.token = lambda: ('test-fixture-token', {})
                audits, snapshot, expected_since = [], [], []
                def export_request(client, path, bearer):
                    query = parse_qs(urlsplit(path).query)
                    if '/audit-events?' in path:
                        correlation = bearer['X-Request-ID']
                        audit = {'event_id': 'audit-' + str(len(audits)), 'correlation_id': correlation}
                        audits.append(audit)
                        if 'page_token' not in query:
                            expected_since[:] = query['updated_since']
                            snapshot[:] = [{'event_id': 'old-1'}, {'event_id': 'old-2'}]
                            if defect == 'own-audit':
                                snapshot.append(audit)
                            index = 0
                        else:
                            self.assertEqual(query['updated_since'], expected_since)
                            index = int(query['page_token'][0])
                        token = str(index + 1) if index + 1 < len(snapshot) else None
                        return {'status': 200, 'body': {'items': snapshot[index:index + 1], 'next_page_token': token}}
                    if 'page_token' not in query:
                        return {'status': 200, 'body': {'items': [{'account_id': 'a'}], 'next_page_token': 'account-next'}}
                    if query['updated_since'][0].startswith('9999'):
                        if defect == 'requery':
                            return {'status': 200, 'body': {'items': [], 'next_page_token': None}}
                        return {'status': 400, 'body': {'error': 'INVALID_PAGE_TOKEN', 'message': 'binding', 'retryable': False}}
                    return {'status': 200, 'body': {'items': [{'account_id': 'b'}], 'next_page_token': None}}
                probe.export_request = export_request
                with patch.object(semantic, 'audit_since', side_effect=lambda *args: audits):
                    semantic.run_export_snapshots(probe)
                selected = {row['id']: row['status'] for row in probe.checks}
                expected = [row for row in probe.receipt()['checks'] if '.semantic.export.' in row['id']]
                self.assertEqual(len(selected), len(expected))
                self.assertEqual(state['display_name'], 'Original')
                if defect is None:
                    self.assertTrue(all(status == 'PASS' for status in selected.values()))
                else:
                    key = 'snapshot-before-audit' if defect == 'own-audit' else 'filter-binding'
                    self.assertEqual(selected['integration.semantic.export.' + key], 'FAIL')

    def test_import_audit_flow_rejects_wrong_submitted_count_without_hiding_other_checks(self):
        from data_probe import Probe
        for incorrect in (False, True):
            probe = Probe('http://127.0.0.1:8080', {})
            probe.group = probe.requested_group = 'import'
            probe.groups['import'] = {'completed': True}
            probe.actor = 'admin-1'
            operations, audits = {}, []
            for label in semantic.IMPORT_LABELS:
                operations[label] = {'operation': {'status': 'FAILED'}, 'rows': 2, 'correlation_id': label,
                                     'started_at': 1792112400, 'finished_at': 1792112402}
                row = self.audit(); row['correlation_id'] = label
                if incorrect and label == 'invalid':
                    row['after_values']['row_count'] = '0'
                audits.append(row)
            with patch.object(semantic, 'audit_since', return_value=audits):
                semantic.run_import_audits(probe, operations)
            self.assertEqual(len(probe.checks), len(semantic.IMPORT_LABELS))
            failed = [row['id'] for row in probe.checks if row['status'] == 'FAIL']
            self.assertEqual(failed, ['import.semantic.import.audit.invalid'] if incorrect else [])

    def test_functional_pacing_waits_without_refreshing_original_expiry_token(self):
        import base64
        from data_probe import Probe
        def token(expiry):
            payload = base64.urlsafe_b64encode(json.dumps({'exp': expiry}).encode()).decode().rstrip('=')
            return 'header.' + payload + '.signature'
        probe = Probe('http://127.0.0.1:8080', {})
        probe.group = probe.requested_group = 'integration'
        probe.groups['integration'] = {'completed': True}
        clock = [1000]
        probe.export_times = [999] * 45
        original = {'Authorization': 'Bearer ' + token(1020)}
        functional = dict(original)
        original_value = dict(original)
        issued, waited = [], []
        probe.token = lambda: (issued.append(True) or token(1400), {})
        def wait(deadline, operation):
            waited.append(deadline); clock[0] = deadline
        probe.wait_until = wait
        client = SimpleNamespace(request=lambda *args: {'status': 200})
        with patch('data_probe.time.time', side_effect=lambda: clock[0]):
            response = probe.export_request(client, '/api/v1/export/accounts?page_size=1', functional)
        self.assertEqual(response['status'], 200)
        self.assertEqual(waited, [1060])
        self.assertEqual(len(probe.export_times), 1)
        self.assertEqual(original, original_value)
        self.assertNotEqual(functional, original)
        self.assertEqual(issued, [True])

    def test_every_fixed_check_has_existing_source_owner(self):
        index = json.loads((EVALUATION / 'review/data-source-contract-index.json').read_text())
        known = {o['id'] for n in index['nodes'] for o in n['observables']} | {'CONTROL'}
        for group in ('gateway', 'integration', 'import'):
            plan = semantic.checks(group)
            self.assertTrue(plan)
            self.assertTrue(all(oid in known for ids in plan.values() for oid in ids))


if __name__ == '__main__':
    unittest.main()
