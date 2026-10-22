#!/usr/bin/env python3
"""Regression checks for the DATA observer, not candidate compliance evidence."""
import copy
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import subprocess
import sys
import threading
import unittest
from unittest.mock import patch

RUNTIME = Path(__file__).resolve().parents[1] / 'runtime'
sys.path.insert(0, str(RUNTIME))
import data_probe as probe
sys.path.insert(0, str(Path(__file__).resolve().parent))
import extend_data_cases


class DataProbeTests(unittest.TestCase):
    def new_probe(self, group):
        value = probe.Probe('http://127.0.0.1:8080', {})
        value.group = value.requested_group = group
        value.groups[group] = {'completed': True}
        return value

    def test_inventory_is_fixed_unique_and_bound(self):
        inventory = probe.planned_checks()
        self.assertEqual(len(inventory), len({c['id'] for c in inventory}))
        index = json.loads((RUNTIME.parent / 'review/data-source-contract-index.json').read_text())
        known = {o['id'] for node in index['nodes'] for o in node['observables']} | {'CONTROL'}
        self.assertTrue(all(row['observable_id'] in known for row in inventory))
        for group in probe.GROUPS:
            self.assertTrue(probe.planned_checks(group))

    def test_missing_checks_cannot_yield_pass(self):
        value = self.new_probe('gateway')
        value.check('completed', 'CONTROL', True, 'complete')
        receipt = value.receipt()
        self.assertNotEqual(receipt['status'], 'PASS')
        self.assertEqual({c['id'] for c in receipt['checks']}, {c['id'] for c in probe.planned_checks('gateway')})
        self.assertIn('BLOCKED', {c['status'] for c in receipt['checks']})

    def test_executed_check_preserves_its_declared_group(self):
        value = self.new_probe('gateway')
        value.check('completed', 'CONTROL', True, 'complete')
        observed = next(row for row in value.receipt()['checks'] if row['id'] == 'gateway.completed')
        self.assertEqual(observed.get('group'), 'gateway')

    def test_script_helpers_share_the_caught_probe_gap_type(self):
        script = ("import runpy,sys; sys.argv=['data_probe.py','--help']; "
                  "\ntry: runpy.run_path(sys.argv[0],run_name='__main__')"
                  "\nexcept SystemExit: pass"
                  "\nassert 'data_probe' in sys.modules"
                  "\nassert sys.modules['data_probe'].__name__ == '__main__'\n")
        result = subprocess.run([sys.executable, '-c', script], cwd=RUNTIME, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_failed_operation_cannot_pass_success_terminal_check(self):
        value = self.new_probe('import')
        value.admin = object()
        body = {'operation_id': 'op-1', 'kind': 'import', 'status': 'FAILED', 'progress': 100,
                'result': None, 'error': {'message': 'bad'}, 'created_at': '2026-01-01T00:00:00Z',
                'updated_at': '2026-01-01T00:00:01Z'}
        with patch.object(value, 'request', return_value={'status': 200, 'body': body}):
            value.operation({'status': 202, 'body': {'operation_id': 'op-1'}}, 'first')
        self.assertEqual(next(c for c in value.checks if c['id'] == 'import.first.terminal')['status'], 'FAIL')

    def test_terminal_result_required_and_progress_is_not_boolean(self):
        value = self.new_probe('import')
        value.admin = object()
        body = {'operation_id': 'op-1', 'kind': 'import', 'status': 'SUCCEEDED', 'progress': True,
                'result': {}, 'error': None, 'created_at': '2026-01-01T00:00:00Z', 'updated_at': '2026-01-01T00:00:01Z'}
        with patch.object(value, 'request', return_value={'status': 200, 'body': body}):
            with self.assertRaises(probe.ProductBlocked):
                value.operation({'status': 202, 'body': {'operation_id': 'op-1'}}, 'first')

    def test_exact_schema_and_nullable_resident_fields(self):
        row = {'account_id': 'a-1', 'actor_type': 'constituent', 'login_identifier': None,
               'email': 'a@example.com', 'display_name': 'A', 'preferred_language': 'EN', 'active': True,
               'roles': [], 'department_codes': [], 'district_codes': [], 'contact_category': 'RESIDENT',
               'email_opt_out': False, 'created_at': '2026-01-01T00:00:00Z', 'updated_at': '2026-01-01T00:00:00Z'}
        self.assertTrue(probe.account_item(row))
        for field, value in [('active', 1), ('created_at', 'invalid'), ('email_opt_out', 0), ('department_codes', ['NORTH'])]:
            self.assertFalse(probe.account_item({**row, field: value}))
        self.assertFalse(probe.account_item({**row, 'password_hash': 'secret'}))
        invalid = copy.copy(row); invalid.pop('account_id')
        self.assertFalse(probe.account_item(invalid))

    def test_typed_errors_do_not_assign_stable_transport_meanings(self):
        body = {'error': 'FORBIDDEN', 'message': 'denied', 'retryable': False}
        self.assertTrue(probe.typed_error(403, body, 'FORBIDDEN'))
        self.assertFalse(probe.typed_error(403, {**body, 'retryable': 0}))
        for status in (500, 502, 504):
            self.assertFalse(probe.typed_error(status, body))
            self.assertTrue(probe.typed_error(status, {'message': 'transport failure'}))

    def test_account_display_name_is_required_string_without_minimum_length(self):
        row = {'account_id': 'a-1', 'actor_type': 'constituent', 'login_identifier': None,
               'email': 'a@example.com', 'display_name': '', 'preferred_language': 'EN', 'active': True,
               'roles': [], 'department_codes': [], 'district_codes': [], 'contact_category': 'RESIDENT',
               'email_opt_out': False, 'created_at': '2026-01-01T00:00:00Z', 'updated_at': '2026-01-01T00:00:00Z'}
        self.assertTrue(probe.account_item(row))
        for value in (None, 7):
            with self.subTest(display_name=value):
                self.assertFalse(probe.account_item({**row, 'display_name': value}))
        missing = copy.copy(row)
        missing.pop('display_name')
        self.assertFalse(probe.account_item(missing))
        for field in ('account_id', 'email'):
            with self.subTest(empty_identifier=field):
                self.assertFalse(probe.account_item({**row, field: ''}))
        for field in ('department_codes', 'district_codes'):
            with self.subTest(resident_scope=field):
                self.assertFalse(probe.account_item({**row, field: ['NORTH']}))

    def test_hmac_signs_raw_bytes(self):
        self.assertNotEqual(probe.sink_signature('secret', 123, b'{"a":1}'),
                            probe.sink_signature('secret', 123, b'{ "a": 1 }'))

    def test_full_export_can_observe_maximum_import_plus_existing_accounts(self):
        value = self.new_probe('import')
        records = [{'account_id': str(i)} for i in range(10008)]
        pages = [{'status': 200, 'body': {'items': records[start:start + 100],
                  'next_page_token': str(start + 100) if start + 100 < len(records) else None}}
                 for start in range(0, len(records), 100)]
        with patch.object(value, 'export_request', side_effect=pages):
            actual, count = value.export_pages(object(), 'accounts', {})
        self.assertEqual(actual, records)
        self.assertEqual(count, 101)

    def test_all_export_attempts_contribute_to_functional_pacing(self):
        value = self.new_probe('integration')
        class FakeClient:
            def request(self, *args):
                return {'status': 200}
        value.request(FakeClient(), '/api/v1/export/accounts')
        value.request(FakeClient(), '/api/v1/account/profile')
        self.assertEqual(len(value.export_times), 1)

    def test_ambiguous_alias_is_gap(self):
        self.assertEqual(probe.object_field({'key': 'one'}, 'key', 'name'), 'one')
        with self.assertRaises(probe.ProbeGap):
            probe.object_field({'key': 'one', 'name': 'two'}, 'key', 'name')

    def test_alternative_field_metadata_preserves_meanings(self):
        self.assertTrue(probe.model_fields({'fields': [{'field_name': 'ID', 'field_type': 'TEXT', 'is_required': True, 'is_unique': True}]}))
        self.assertTrue(probe.model_fields({'attributes': {'ID': {'type': 'TEXT', 'required': True, 'unique': True}}}))
        self.assertFalse(probe.model_fields({'fields': [{'name': 'ID', 'type': 'UNKNOWN', 'required': True, 'unique': True}]}))
        with self.assertRaises(probe.ProbeGap):
            probe.model_fields({'fields': [{'name': 'ID', 'type': 'TEXT'}]})

    def test_negative_http_headers_are_not_silently_repaired(self):
        requests = []
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                requests.append(dict(self.headers))
                self.rfile.read(int(self.headers.get('Content-Length', '0')))
                self.send_response(401); self.send_header('Content-Length', '2'); self.end_headers(); self.wfile.write(b'{}')
            def log_message(self, *args):
                pass
        server = HTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        try:
            client = probe.Client('http://127.0.0.1:' + str(server.server_port))
            client.request('/api/v1/account/profile', 'POST', {})
            client.request('/api/v1/account/profile', 'POST', {}, {'X-CSRF-Token': 'invalid'})
        finally:
            server.shutdown(); server.server_close(); thread.join()
        self.assertNotIn('Origin', requests[0])
        self.assertFalse(any(key.lower() == 'x-csrf-token' for key in requests[0]))
        self.assertEqual({key.lower(): value for key, value in requests[1].items()}['x-csrf-token'], 'invalid')

    def test_cli_compose_diagnostic_is_not_product_stderr(self):
        value = self.new_probe('cli')
        results = [subprocess.CompletedProcess([], 0, b'container-id', b'Compose progress'),
                   subprocess.CompletedProcess([], 0, b'1\n', b''),
                   subprocess.CompletedProcess([], 0, b'{}', b''),
                   subprocess.CompletedProcess([], 0, b'', b'')]
        with patch.object(probe, 'fixed_compose', return_value=['docker', 'compose']), patch.object(probe.subprocess, 'run', side_effect=results) as run:
            result = value.cli_command(['import', '/data-probe-input.json'])
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, b'')
        self.assertEqual(run.call_args_list[2].args[0][:2], ['docker', 'logs'])

    def test_fixed_predicate_rejects_missing_duplicate_or_foreign_receipt(self):
        value = self.new_probe('gateway')
        receipt = value.receipt()
        receipt['status'] = 'PARTIAL'
        for row in receipt['checks']:
            row['status'] = 'PASS'
        selected = next(row for row in probe.planned_checks('gateway') if row['observable_id'] != 'CONTROL')
        predicate = extend_data_cases.predicate('gateway', selected, probe.planned_checks('gateway'), receipt['source_binding'])
        def accepts(body):
            return subprocess.run(['jq', '-e', predicate], input=json.dumps(body), text=True, capture_output=True).returncode == 0
        self.assertTrue(accepts(receipt))
        for mutate in (lambda r: r['checks'].pop(), lambda r: r['checks'].append(r['checks'][0]),
                       lambda r: r.update(group='integration'), lambda r: r['source_binding'].update(task_id='02_SYS-CUMULATIVE'),
                       lambda r: r['groups']['gateway'].update(completed=False)):
            invalid = copy.deepcopy(receipt); mutate(invalid)
            self.assertFalse(accepts(invalid))

    def test_client_rejects_foreign_paths(self):
        client = probe.Client('http://127.0.0.1:8080')
        for path in ('https://example.com/', '//example.com/'):
            with self.assertRaises(probe.ProbeGap):
                client.request(path)

    def test_undeclared_pass_is_not_silently_added(self):
        value = self.new_probe('gateway')
        with self.assertRaises(RuntimeError):
            value.check('invented', 'CONTROL', True, 'invented')


if __name__ == '__main__':
    unittest.main()
