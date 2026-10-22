import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
import data_documentation_probe as docs
from data_probe import ProbeGap


class DocumentationRepresentationTests(unittest.TestCase):
    def document(self, schema):
        return {'openapi': '3.0.3', 'paths': {'/api/v1/account/profile': {'get': {
            'responses': {'200': {'content': {'application/json': {'schema': schema}}}}}}}}

    def test_nested_schema_catches_actual_response_drift(self):
        schema = {'type': 'object', 'required': ['labels', 'version'],
                  'properties': {'labels': {'type': 'object', 'additionalProperties': {'type': 'string'}},
                                 'version': {'type': 'integer'}}, 'additionalProperties': False}
        document = self.document(schema)
        good = {'status': 200, 'body': {'labels': {'EN': 'Open'}, 'version': 1}, 'raw': b'{"labels":{"EN":"Open"},"version":1}',
                'headers': {'Content-Type': 'application/json; charset=utf-8'}}
        self.assertTrue(docs.response_matches(document, 'GET', '/api/v1/account/profile', good))
        for body in ({'labels': {'EN': 4}, 'version': 1}, {'labels': {}, 'version': True},
                     {'labels': {}, 'version': 1, 'password': 'unexpected'}, {'labels': {}}):
            with self.subTest(body=body):
                self.assertFalse(docs.response_matches(document, 'GET', '/api/v1/account/profile', {**good, 'body': body, 'raw': json.dumps(body).encode()}))

    def test_json_schema_defaults_nullable_and_alternative_types(self):
        self.assertTrue(docs.matches({'type': 'object'}, {'extension': 3}, {}))
        self.assertTrue(docs.matches({'type': 'string', 'nullable': True}, None, {}))
        self.assertTrue(docs.matches({'type': ['string', 'null']}, None, {}))
        self.assertFalse(docs.matches({'type': 'string'}, None, {}))
        self.assertTrue(docs.matches({'anyOf': [{'type': 'integer'}, {'type': 'number'}]}, 2, {}))
        self.assertFalse(docs.matches({'oneOf': [{'type': 'integer'}, {'type': 'number'}]}, 2, {}))
        self.assertTrue(docs.matches({'allOf': [{'type': 'integer'}, {'enum': [1, 2]}]}, 1, {}))
        self.assertFalse(docs.matches({'enum': [1]}, True, {}))
        self.assertTrue(docs.matches({'enum': [1]}, 1.0, {}))

    def test_nullable_does_not_override_other_constraints_or_unknown_dialect(self):
        for constraint in ({'enum': ['EN']}, {'const': 'EN'}, {'allOf': [{'type': 'string'}]}):
            self.assertFalse(docs.matches({'type': 'string', 'nullable': True, **constraint}, None, {}))
        self.assertTrue(docs.matches({'type': 'string', 'nullable': True, 'enum': [None, 'EN']}, None, {}))
        response = {'status': 200, 'body': None, 'raw': b'null', 'headers': {'Content-Type': 'application/json'}}
        document = self.document({'type': 'string', 'nullable': True})
        document['openapi'] = '3.1.0'
        with self.assertRaises(ProbeGap):
            docs.response_matches(document, 'GET', '/api/v1/account/profile', response)
        document['paths']['/api/v1/account/profile']['get']['responses']['200']['content']['application/json']['schema'] = {'type': ['string', 'null']}
        self.assertTrue(docs.response_matches(document, 'GET', '/api/v1/account/profile', response))
        document['openapi'] = '3.99.0'
        with self.assertRaises(ProbeGap):
            docs.response_matches(document, 'GET', '/api/v1/account/profile', response)
        with self.assertRaises(ProbeGap):
            docs.matches({'$schema': 'https://unknown.example/schema', 'type': 'string'}, 'EN', {})

    def test_local_refs_and_route_parameter_names_are_not_reference_specific(self):
        schema = {'$ref': '#/components/schemas/Profile'}
        document = self.document(schema)
        document['components'] = {'schemas': {'Profile': {'type': 'object', 'required': ['name'],
                                                           'properties': {'name': {'type': 'string'}}}}}
        document['paths']['/api/v1/accounts/{identifier}'] = document['paths'].pop('/api/v1/account/profile')
        response = {'status': 200, 'body': {'name': 'User'}, 'raw': b'{"name":"User"}', 'headers': {'Content-Type': 'application/json'}}
        self.assertTrue(docs.response_matches(document, 'GET', '/api/v1/accounts/abc', response))
        self.assertFalse(docs.response_matches(document, 'GET', '/api/v1/accounts/abc', {**response, 'raw': b'{"name":7}'}))

    def test_status_range_default_and_missing_content(self):
        document = self.document({'type': 'object'})
        response = {'status': 200, 'body': {}, 'raw': b'{}', 'headers': {'Content-Type': 'application/json'}}
        operation = document['paths']['/api/v1/account/profile']['get']
        operation['responses']['2XX'] = operation['responses'].pop('200')
        self.assertTrue(docs.response_matches(document, 'GET', '/api/v1/account/profile', response))
        operation['responses']['default'] = operation['responses'].pop('2XX')
        self.assertTrue(docs.response_matches(document, 'GET', '/api/v1/account/profile', response))
        operation['responses']['default'] = {'description': 'No body'}
        self.assertFalse(docs.response_matches(document, 'GET', '/api/v1/account/profile', response))

    def test_unknown_formats_or_schema_features_are_explicit_gaps(self):
        with self.assertRaises(ProbeGap):
            docs.response_matches({'operations': []}, 'GET', '/', {})
        for schema in ({'$ref': 'https://remote.example/schema'}, {'$ref': '#/missing'},
                       {'type': 'string', 'pattern': '^x'}, {'type': 'array', 'contains': {'type': 'string'}}):
            with self.subTest(schema=schema), self.assertRaises(ProbeGap):
                docs.matches(schema, 'x', {})
        recursive = {'$ref': '#/self'}
        with self.assertRaises(ProbeGap):
            docs.matches(recursive, {}, {'self': recursive})

    def test_json_media_and_literal_route_take_precedence(self):
        document = self.document({'type': 'object'})
        document['paths']['/api/v1/account/{field}'] = {'get': {'responses': {'200': {
            'content': {'application/json': {'schema': {'type': 'string'}}}}}}}
        response = {'status': 200, 'body': {}, 'raw': b'{}', 'headers': {'Content-Type': 'application/json'}}
        self.assertTrue(docs.response_matches(document, 'GET', '/api/v1/account/profile', response))
        invalid = copy.deepcopy(document)
        invalid['paths']['/api/v1/account/profile']['get']['responses']['200']['content'] = {'text/plain': {}}
        self.assertFalse(docs.response_matches(invalid, 'GET', '/api/v1/account/profile', response))

    def test_media_type_case_is_not_a_product_failure(self):
        document = self.document({'type': 'object'})
        content = document['paths']['/api/v1/account/profile']['get']['responses']['200']['content']
        content['Application/JSON'] = content.pop('application/json')
        response = {'status': 200, 'body': {}, 'raw': b'{}', 'headers': {'Content-Type': 'application/json'}}
        self.assertTrue(docs.response_matches(document, 'GET', '/api/v1/account/profile', response))
        content['application/json'] = {'schema': {'type': 'string'}}
        with self.assertRaises(ProbeGap):
            docs.response_matches(document, 'GET', '/api/v1/account/profile', response)

    def test_known_wrong_schema_fails_and_unknown_schema_never_passes(self):
        class Probe:
            def __init__(self):
                self.checks, self.gaps = [], []
            def check(self, name, observable, condition, *detail):
                self.checks.append((name, condition))
            def gap(self, observable, reason):
                self.gaps.append((observable, reason))
        response = {'status': 200, 'body': {}, 'raw': b'{}', 'headers': {'Content-Type': 'application/json'}}
        sample = [('GET', '/api/v1/account/profile', response)]
        probe = Probe()
        docs.observe(probe, self.document({'type': 'integer'}), sample)
        self.assertEqual(probe.checks, [('extra.docs.observed-representations', False)])
        self.assertFalse(probe.gaps)
        probe = Probe()
        docs.observe(probe, self.document({'patternProperties': {}}), sample)
        self.assertFalse(probe.checks)
        self.assertEqual(len(probe.gaps), 1)


if __name__ == '__main__':
    unittest.main()
