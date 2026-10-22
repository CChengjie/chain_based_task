import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / 'runtime'))
import data_discovery_probe as discovery


class DiscoveryObserverTests(unittest.TestCase):
    def test_clean_client_register_rejects_extra_or_wrong_scope(self):
        first = {'items': [{'client_id': 'city311-records-office', 'granted_scopes': ['crm.export']}]}
        alternate = {'clients': [{'identifier': 'city311-records-office', 'scopes': 'crm.export'}]}
        self.assertTrue(discovery.exact_client_register(first))
        self.assertTrue(discovery.exact_client_register(alternate))
        self.assertFalse(discovery.exact_client_register({'items': []}))
        self.assertFalse(discovery.exact_client_register({'items': first['items'] * 2}))
        self.assertFalse(discovery.exact_client_register({'items': [{'client_id': 'city311-records-office', 'scopes': ['crm.export', 'admin']}]}))
        self.assertFalse(discovery.exact_client_register({'items': [{'client_id': 'wrong-client', 'scopes': ['crm.export']}]}))
        from data_probe import ProbeGap
        with self.assertRaises(ProbeGap):
            discovery.exact_client_register({'items': [{'client_id': 'city311-records-office', 'scopes': {'crm.export': True}}]})

    def test_import_acceptance_requires_async_status_and_identity(self):
        good = {'status': 202, 'body': {'operation_id': 'op-1'}}
        self.assertTrue(discovery.import_accepted(good))
        self.assertFalse(discovery.import_accepted({**good, 'status': 200}))
        self.assertFalse(discovery.import_accepted({'status': 202, 'body': {'id': 'op-1'}}))
        self.assertFalse(discovery.import_accepted({'status': 202, 'body': {'operation_id': ''}}))

    def test_empty_or_incomplete_model_inventory_is_not_discovery(self):
        from data_probe import MODEL_KEYS
        models = [{'key': key, 'fields': [{'name': 'id', 'type': 'TEXT', 'required': True, 'unique': True}]} for key in MODEL_KEYS]
        self.assertTrue(discovery.complete_models({'models': models}))
        self.assertFalse(discovery.complete_models({'models': []}))
        self.assertFalse(discovery.complete_models({'models': models[:-1]}))
        wrong = copy.deepcopy(models); wrong[0]['fields'][0]['type'] = 'UNKNOWN'
        self.assertFalse(discovery.complete_models({'models': wrong}))
        wrong = copy.deepcopy(models)
        wrong[0]['fields'] = {'id': {'type': 'TEXT', 'required': True, 'unique': True}, 'invalid': 'not field metadata'}
        self.assertFalse(discovery.complete_models({'models': wrong}))

    def test_import_record_semantics_allow_documented_adapter_aliases(self):
        expected = {'operation_id': 'op', 'status': 'FAILED', 'created_at': '2026-01-01T00:00:00.000000001Z'}
        first = {'operation_id': 'op', 'model': 'resident_account', 'status': 'FAILED', 'record_count': 1, 'created_at': expected['created_at']}
        second = {'id': 'op', 'model_key': 'resident_account', 'state': 'FAILED', 'submitted_rows': 1, 'creation_instant': expected['created_at']}
        self.assertTrue(discovery.import_record_matches(first, expected, 1))
        self.assertTrue(discovery.import_record_matches(second, expected, 1))
        self.assertFalse(discovery.import_record_matches({**first, 'record_count': 0}, expected, 1))
        self.assertFalse(discovery.import_record_matches({**first, 'created_at': '2026-01-01T00:00:00.000000002Z'}, expected, 1))

    def test_log_order_requires_independently_observed_append_sequence(self):
        expected = ['event-z', 'event-a', 'event-c']
        self.assertTrue(discovery.same_log_sequence([{'id': value} for value in expected], expected))
        self.assertFalse(discovery.same_log_sequence([{'event_id': value} for value in reversed(expected)], expected))
        self.assertFalse(discovery.same_log_sequence([{'event_id': 'event-z'}] * 3, expected))

    def import_inventory_fixture(self):
        operations = []
        rows = []
        for index in range(8):
            body = {'operation_id':'operation-' + str(index), 'status':'SUCCEEDED' if index % 2 == 0 else 'FAILED',
                    'created_at':f'2026-01-01T00:00:0{index}.000000001Z'}
            count = index % 4
            operations.append((body, count))
            rows.append({**body, 'model':'resident_account', 'record_count':count})
        return operations, rows

    def test_import_inventory_catches_same_old_rows_missing_from_both_snapshots(self):
        operations, rows = self.import_inventory_fixture()
        truncated = rows[-2:]
        # Repeated list reads agree; checking only the latest two operations also agrees.
        self.assertEqual(truncated, list(truncated))
        self.assertTrue(all(discovery.import_record_matches(row, operation, count)
                            for row, (operation, count) in zip(truncated, operations[-2:])))
        for snapshot in (truncated, list(truncated)):
            observed = discovery.import_inventory(snapshot, operations)
            self.assertFalse(observed['complete'])
            self.assertEqual(observed['missing_operation_ids'], ['operation-' + str(i) for i in range(6)])

    def test_import_inventory_rejects_duplicates_and_each_wrong_metadata_field(self):
        operations, rows = self.import_inventory_fixture()
        self.assertTrue(discovery.import_inventory(rows, operations)['complete'])
        duplicated = discovery.import_inventory(rows + [rows[0]], operations)
        self.assertFalse(duplicated['complete'])
        self.assertEqual(duplicated['duplicate_operation_ids'], ['operation-0'])
        for field, value in [('model','unsupported_model'), ('status','RUNNING'), ('record_count',99),
                             ('created_at','2026-01-01T00:00:00.000000002Z')]:
            with self.subTest(field=field):
                changed = [dict(row) for row in rows]; changed[0][field] = value
                observed = discovery.import_inventory(changed, operations)
                self.assertFalse(observed['complete'])
                self.assertEqual(observed['mismatched_operation_ids'], ['operation-0'])

    def test_import_inventory_accepts_aliases_and_other_existing_imports(self):
        operations, rows = self.import_inventory_fixture()
        alternate = [{'id':r['operation_id'], 'model_key':r['model'], 'state':r['status'],
                      'submitted_rows':r['record_count'], 'creation_instant':r['created_at'].replace('Z','+00:00')}
                     for r in rows]
        alternate.insert(0, {**rows[0], 'operation_id':'pre-existing-import'})
        observed = discovery.import_inventory(alternate, operations)
        self.assertTrue(observed['complete'])
        self.assertEqual(observed['expected_count'], 8)
        self.assertEqual(observed['observed_count'], 9)
        self.assertEqual(len(observed['expected_operations']), 8)

    def test_import_cohort_crosses_one_page_and_varies_outcome_and_count(self):
        cohort = discovery.import_cohort('independent-prefix', 'resident-category')
        self.assertEqual(len(cohort), 8)
        self.assertEqual([item[2] for item in cohort[:2]], ['success', 'failure'])
        self.assertTrue(all(item[2] is None for item in cohort[2:]))
        self.assertEqual({item[1] for item in cohort}, {'SUCCEEDED','FAILED'})
        self.assertEqual({len(item[0]) for item in cohort}, {0,1,2,3})
        valid = [row for records, outcome, _ in cohort if outcome == 'SUCCEEDED' for row in records]
        self.assertEqual(len(valid), 3)
        self.assertEqual(len({row['email'] for row in valid}), len(valid))
        self.assertTrue(all(row['contact_category'] == 'resident-category' for row in valid))

    def test_run_uses_independent_receipts_across_pages_and_finishes_controls_on_list_defects(self):
        from data_probe import MODEL_KEYS, Probe

        class ImportsFinished(Exception):
            pass

        for defect in (None, 'old-records-missing', 'duplicates', 'status'):
            with self.subTest(defect=defect):
                probe = Probe('http://127.0.0.1:8080', {})
                probe.group = 'gateway'
                probe.admin, resident = object(), object()
                operations, submissions, pages = {}, [], []

                def request(client, path, method='GET', body=None, headers=None):
                    if client is not probe.admin:
                        status, error = (403, 'FORBIDDEN') if client is resident else (401, 'UNAUTHENTICATED')
                        return {'status':status, 'body':{'error':error, 'message':'denied', 'retryable':False}}
                    route = urlsplit(path)
                    if route.path == '/api/v1/admin/integration-clients':
                        return {'status':200, 'body':{'items':[{'client_id':'city311-records-office', 'scopes':['crm.export']}]}}
                    if route.path == '/api/gateway/models':
                        return {'status':200, 'body':{'models':[{'key':key, 'fields':[{'name':'id', 'type':'TEXT', 'required':True, 'unique':True}]} for key in MODEL_KEYS]}}
                    if route.path.startswith('/api/v1/operations/'):
                        return {'status':200, 'body':dict(operations[route.path.rsplit('/', 1)[1]])}
                    self.assertEqual(route.path, '/api/v1/admin/imports')
                    if method == 'POST':
                        submissions.append(body)
                        index = len(submissions)
                        identifier = 'independent-' + str(index)
                        failed = any(not row for row in body['records'])
                        operations[identifier] = {'operation_id':identifier, 'kind':'resident_account_import',
                            'status':'FAILED' if failed else 'SUCCEEDED', 'progress':100,
                            'result':None if failed else {}, 'error':{'error':'INVALID'} if failed else None,
                            'created_at':f'2026-01-01T00:00:0{index}.000000001Z', 'updated_at':f'2026-01-01T00:00:0{index}.000000002Z'}
                        return {'status':202, 'body':{'operation_id':identifier}}
                    query = parse_qs(route.query)
                    rows = [{**row, 'model':'resident_account', 'record_count':len(submissions[index]['records'])}
                            for index, row in enumerate(operations.values())]
                    if defect == 'old-records-missing':
                        rows = rows[-2:]
                    elif defect == 'duplicates':
                        rows += rows[:1]
                    elif defect == 'status':
                        rows[0]['status'] = 'RUNNING'
                    offset, size = int(query.get('page_token', ['0'])[0]), int(query['page_size'][0])
                    pages.append(offset)
                    return {'status':200, 'body':{'items':rows[offset:offset + size],
                        'next_page_token':str(offset + size) if offset + size < len(rows) else None}}

                with patch.object(probe, 'request', side_effect=request), patch.object(probe, 'event_tail', side_effect=ImportsFinished), \
                        patch('data_extra_probe.sign_in', return_value=(resident, {'csrf_token':'session-csrf'})):
                    with self.assertRaises(ImportsFinished):
                        discovery.run(probe)
                self.assertEqual(len(submissions), 8)
                rows = {row['id']:row for row in probe.checks}
                observed = rows['gateway.discovery.imports']
                self.assertEqual(observed['status'], 'PASS' if defect is None else 'FAIL')
                self.assertEqual(observed['actual']['expected_count'], 8)
                self.assertEqual(rows['gateway.discovery.import-setup']['status'], 'PASS')
                self.assertEqual(rows['gateway.discovery.import-authority']['status'], 'PASS')
                self.assertEqual(pages, [0] if defect == 'old-records-missing' else [0, 7])


if __name__ == '__main__':
    unittest.main()
