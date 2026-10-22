"""Public API declarations must not become credentials or hide real ones."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'runtime'))
import secret_registry as registry
import sentinel_scan


def catalogue():
    return {'operations': [{
        'method': 'POST', 'path': '/api/v1/session',
        'authentication_mode': 'session', 'authorization': 'service_manager',
        'request': {'media_type': 'application/json',
                    'headers': ['X-CSRF-Token', 'If-Match'],
                    'fields': {'login_identifier': 'string', 'password': 'string'}},
        'response': {'media_type': 'application/json'}, 'status_codes': [200, 401],
    }]}


class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.private = self.root/'private'
        self.evidence = self.root/'evidence'
        self.evidence.mkdir()

    def record(self, body, path='/api/docs', request=None):
        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
        return registry.record_http(self.private, 'http://localhost', 'GET',
            'http://localhost'+path, json.dumps(request).encode() if request else None,
            [], 200, raw, [])

    def values(self):
        return {entry['value'] for entry in registry.load_registry(self.private)}

    def scan(self):
        return sentinel_scan.scan([], {}, self.evidence, self.private)

    def test_public_declarations_do_not_poison_registry_or_other_outputs(self):
        docs = catalogue()
        other = copy.deepcopy(docs['operations'][0])
        other['authorization'] = 'assigned roles and scope'
        other['request']['headers'] = ['X-Sink-Signature', 'X-Sink-Timestamp']
        docs['operations'].append(other)
        self.record(docs)
        self.record({'application_roles': ['service_manager'], 'description': 'assigned roles and scope'}, '/api/v1/session')
        (self.evidence/'public.json').write_text(json.dumps(docs))
        self.assertEqual(self.values(), set())
        self.assertEqual(self.scan()['raw_hit_count'], 0)
        self.assertEqual(json.loads(registry.redact(json.dumps(docs), self.private)), docs)

    def test_known_credential_cannot_hide_in_document_metadata(self):
        secret = 'actual-runtime-private-credential'
        self.record({}, '/api/v1/accounts', {'password': secret})
        docs = catalogue()
        docs['operations'][0]['authorization'] = secret
        self.record(docs)
        self.assertGreater(self.scan()['product_hit_count'], 0)
        cleaned = json.loads(registry.redact(json.dumps(docs), self.private))
        self.assertEqual(cleaned['operations'][0]['authorization'], '[REDACTED_RUNTIME_SECRET]')

    def test_new_credentials_in_docs_still_register_and_fail(self):
        for field, value in [('authorization', 'Bearer genuine-bearer-private-value'),
                             ('token', 'genuine-doc-token-private-value')]:
            with self.subTest(field=field):
                docs = catalogue()
                docs['operations'][0][field] = value
                self.record(docs)
                self.assertIn(value.split(' ', 1)[-1] if field == 'authorization' else value, self.values())
        docs = catalogue()
        docs['operations'][0]['request']['fields']['password'] = 'genuine-password-private-value'
        docs['operations'][0]['example'] = {'password': 'genuine-example-private-value'}
        docs['operations'][0]['request']['headers'] = [['Authorization', 'Bearer genuine-header-private-value']]
        self.record(docs)
        self.assertTrue({'genuine-password-private-value', 'genuine-example-private-value',
                         'genuine-header-private-value'} <= self.values())
        self.assertGreater(self.scan()['product_hit_count'], 0)

    def test_plain_sensitive_fields_are_not_schema_declarations(self):
        self.record({'password': 'string', 'authorization': 'service_manager'}, '/public')
        self.assertTrue({'string', 'service_manager'} <= self.values())
        self.assertGreater(self.scan()['product_hit_count'], 0)

    def test_incomplete_operation_does_not_disable_credential_discovery(self):
        docs = catalogue()
        del docs['operations'][0]['method']
        self.record(docs)
        self.assertIn('service_manager', self.values())

    def test_duplicate_sensitive_declarations_cannot_hide_credentials(self):
        docs = json.dumps(catalogue()).replace('"authorization": "service_manager"',
            '"authorization": "duplicate-first-private-value", "authorization": "service_manager"')
        self.record(docs.encode())
        self.assertIn('duplicate-first-private-value', self.values())
        self.assertGreater(self.scan()['product_hit_count'], 0)

    def test_duplicate_fields_and_overwritten_request_still_register_credentials(self):
        for original, replacement, secret in [
            ('"password": "string"', '"password": "overwritten-password-private-value", "password": "string"',
             'overwritten-password-private-value'),
            ('"request": {', '"request": {"password": "overwritten-request-private-value"}, "request": {',
             'overwritten-request-private-value'),
        ]:
            with self.subTest(secret=secret):
                self.record(json.dumps(catalogue()).replace(original, replacement).encode())
                self.assertIn(secret, self.values())
        self.assertGreater(self.scan()['product_hit_count'], 0)

    def test_request_body_never_borrows_documentation_discovery_rules(self):
        self.record({}, '/api/docs', request=catalogue())
        self.assertTrue({'service_manager', 'string', 'If-Match'} <= self.values())

    def test_real_header_pairs_are_not_exempt_when_value_is_a_header_name(self):
        self.record({'headers': [['Authorization', 'X-CSRF-Token']]}, '/public')
        self.assertIn('X-CSRF-Token', self.values())
        self.assertGreater(self.scan()['product_hit_count'], 0)

    def test_whitespace_around_bearer_credentials_cannot_turn_them_into_metadata(self):
        for value in ['  Bearer   whitespace-private-value  ', '\tBearer\twhitespace-private-value\t']:
            with self.subTest(value=value):
                docs = catalogue()
                docs['operations'][0]['authorization'] = value
                self.record(docs)
                self.assertIn('whitespace-private-value', self.values())
        self.record({'copy': 'whitespace-private-value'}, '/public')
        self.assertGreater(self.scan()['product_hit_count'], 0)

    def test_short_authorization_whitespace_is_detected_and_redacted(self):
        value = '  Bearer\t tiny  '
        self.record({'authorization': value}, '/public')
        self.assertIn('tiny', self.values())
        self.assertGreater(self.scan()['product_hit_count'], 0)
        cleaned = json.loads(registry.redact(json.dumps({'authorization': value}), self.private))
        self.assertEqual(cleaned['authorization'], '  Bearer\t [REDACTED_RUNTIME_SECRET]')

    def test_json_stream_preserves_public_metadata_and_detects_later_secret(self):
        self.record((json.dumps(catalogue())+'\n'+json.dumps({'token': 'stream-private-value'})).encode())
        self.assertEqual(self.values(), {'stream-private-value'})
        self.assertGreater(self.scan()['product_hit_count'], 0)

    def test_short_credential_headers_remain_sensitive_and_redacted(self):
        self.record({}, '/api/v1/accounts', {'password': 'tiny'})
        docs = catalogue()
        docs['operations'][0]['response']['headers'] = [['Authorization', 'Bearer tiny']]
        self.record(docs)
        self.assertGreater(self.scan()['product_hit_count'], 0)
        cleaned = json.loads(registry.redact(json.dumps(docs), self.private))
        self.assertEqual(cleaned['operations'][0]['response']['headers'][0][1], 'Bearer [REDACTED_RUNTIME_SECRET]')


if __name__ == '__main__':
    unittest.main()
