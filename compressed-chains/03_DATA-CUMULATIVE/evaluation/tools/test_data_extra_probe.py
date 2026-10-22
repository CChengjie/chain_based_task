import copy
import json
from pathlib import Path
import sys
import unittest

EVALUATION = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EVALUATION / 'runtime'))
import data_extra_probe as extra
from data_probe import ProbeGap


class ExtraObserverTests(unittest.TestCase):
    def observe_field_error_order(self, fields):
        class Observed(Exception):
            pass

        class Probe:
            base = 'http://127.0.0.1:1'
            admin = object()
            result = None

            def request(self, client, path, method='GET', body=None, headers=None):
                if method == 'PATCH':
                    errors = [{'field': field, 'code': 'INVALID_VALUE'} for field in fields]
                    return {'status': 422, 'body': {'error': 'VALIDATION_ERROR', 'errors': errors}}
                return {'status': 200, 'body': {'openapi': '3.0.3', 'paths': {}, 'routes': []}}

            def profile(self):
                return {'version': 1}

            def headers(self, version):
                return {}

            def check(self, name, observable, condition, expected, actual=None):
                if name == 'extra.validation.order':
                    self.result = condition
                    raise Observed()

        probe = Probe()
        with self.assertRaises(Observed):
            extra.run_gateway(probe)
        return probe.result

    def test_field_error_order_accepts_either_valid_fail_fast_response(self):
        for fields in (['/display_name'], ['/preferred_language'],
                       ['/display_name', '/preferred_language']):
            with self.subTest(fields=fields):
                self.assertTrue(self.observe_field_error_order(fields))

    def test_field_error_order_rejects_reversal_unknown_and_empty_entries(self):
        for fields in (['/preferred_language', '/display_name'], ['/other'], [],
                       [None], [['/display_name']], [{}]):
            with self.subTest(fields=fields):
                self.assertFalse(self.observe_field_error_order(fields))

    def test_all_new_checks_bind_real_observables(self):
        index = json.loads((EVALUATION / 'review/data-source-contract-index.json').read_text())
        known = {o['id'] for n in index['nodes'] for o in n['observables']} | {'CONTROL'}
        for group in ('gateway', 'lists', 'integration'):
            self.assertTrue(extra.checks(group))
            self.assertTrue(all(oid in known for ids in extra.checks(group).values() for oid in ids))

    def test_register_secret_observer_allows_presence_metadata(self):
        safe = [{'client_id': 'office', 'secret_present': False, 'client_secret': None}]
        self.assertTrue(extra.register_excludes_secret(safe, 'fixture-client-secret'))
        self.assertFalse(extra.register_excludes_secret([{'client_secret': 'unexpected-real-secret'}], 'fixture-client-secret'))
        self.assertFalse(extra.register_excludes_secret([{'metadata': {'credential': 'fixture-client-secret'}}], 'fixture-client-secret'))

    def test_export_audit_accepts_nested_or_flat_semantic_filters(self):
        nested = {'after_values': {'entity': 'accounts', 'row_count': 1, 'applied_filters': {}}}
        flat = {'after_values': {'entity': 'accounts', 'row_count': '1', 'updated_since': '', 'page_size': '1'}}
        self.assertTrue(extra.audit_payload(nested, 'accounts', 1))
        self.assertTrue(extra.audit_payload(flat, 'accounts', 1))
        self.assertFalse(extra.audit_payload({'after_values': {**flat['after_values'], 'row_count': '2'}}, 'accounts', 1))

    def test_route_adapter_allows_different_json_member_names(self):
        first = {'routes': [{'method': 'GET', 'path': '/api/v1/session', 'authentication': 'none', 'rate_limited': False}]}
        second = {'items': [{'http_method': 'get', 'route': '/api/v1/session', 'authentication_mode': 'none', 'is_rate_limited': False}]}
        self.assertEqual(extra.routes(first), extra.routes(second))
        with self.assertRaises(ValueError):
            extra.routes({'routes': first['routes'] * 2})

    def test_missing_route_flag_does_not_become_false(self):
        with self.assertRaises(ProbeGap):
            extra.routes({'routes': [{'method': 'GET', 'path': '/api/v1/session', 'authentication': 'none'}]})

    def test_openapi_and_route_document_variants(self):
        document = {'openapi': '3.0.3', 'paths': {'/api/v1/session': {'get': {'security': [], 'responses': {'200': {'description': 'OK'}}}}}}
        other = {'operations': [{'http_method': 'GET', 'route': '/api/v1/session', 'auth': 'none', 'request': None, 'responses': {'200': {}}, 'statuses': [200]}]}
        a, b = extra.documentation(document), extra.documentation(other)
        self.assertEqual(set(a), set(b))
        self.assertEqual(a[('GET', '/api/v1/session')]['statuses'], b[('GET', '/api/v1/session')]['statuses'])

    def test_incomplete_known_document_is_rejected_unknown_format_is_gap(self):
        document = {'openapi': '3.0.3', 'paths': {'/api/v1/session': {'get': {'security': []}}}}
        with self.assertRaises(ValueError):
            extra.documentation(document)
        with self.assertRaises(ProbeGap):
            extra.documentation('<html>Candidate is allowed to document in HTML</html>')

    def test_openapi_status_ranges_and_default_are_valid_declarations(self):
        for key in ('200', '2XX', 'default'):
            document = {'openapi': '3.0.3', 'paths': {'/api/docs': {'get': {'responses': {key: {'description': 'OK'}}}}}}
            definition = extra.documentation(document)[('GET', '/api/docs')]
            self.assertTrue(extra.documented_status(definition, 200))
        self.assertFalse(extra.documented_status({'statuses': {'201', '4XX'}}, 200))
        self.assertFalse(extra.documented_status({}, 200))


if __name__ == '__main__':
    unittest.main()
