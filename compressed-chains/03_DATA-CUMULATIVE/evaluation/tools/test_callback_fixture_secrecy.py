import json
from pathlib import Path
import sys
import tempfile
import unittest
import urllib.parse
from unittest.mock import patch

EVALUATION = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EVALUATION / 'runtime'))
import data_extra_probe as extra
import data_probe
import secret_registry
import sentinel_scan


class CallbackFixtureTests(unittest.TestCase):
    def callback(self, prefix):
        class Probe:
            base = 'http://127.0.0.1:1234'
            admin = object()

            def __init__(self):
                self.prefix = prefix
                self.callback_path = None
                self.callback_checks = {}

            def request(self, client, path, method='GET', body=None, headers=None, raw=None):
                if path.startswith('/api/v1/auth/oidc/callback?'):
                    self.callback_path = path
                    return {'status': 400, 'body': {'error': 'INVALID_REQUEST'}}
                if path == '/api/v1/auth/saml/callback':
                    return {'status': 400, 'body': {'error': 'INVALID_REQUEST'}}
                return {'status': 200, 'body': {'openapi': '3.0.3', 'paths': {}, 'routes': []}}

            def profile(self):
                return {'version': 1}

            def headers(self, version, csrf=None):
                return {}

            def check(self, name, observable, condition, expected, actual=None):
                if name.startswith('extra.callback.'):
                    self.callback_checks[name] = condition

            def gap(self, *args):
                pass

        probe = Probe()
        ended = data_probe.Client(probe.base)
        with patch.object(extra, 'sign_in', return_value=(ended, {'csrf_token': 'controlled-test-csrf'})), \
                patch.object(extra.data_documentation_probe, 'observe'), \
                patch('urllib.request.OpenerDirector.open', side_effect=AssertionError('No network in this regression')):
            extra.run_gateway(probe)
        self.assertEqual(probe.callback_checks, {'extra.callback.oidc': True, 'extra.callback.saml': True})
        return probe.base, probe.callback_path

    def test_invalid_callback_values_are_unique_to_each_probe(self):
        queries = [urllib.parse.parse_qs(urllib.parse.urlsplit(self.callback(prefix)[1]).query)
                   for prefix in ('dataprobe.a123456789ab', 'dataprobe.b123456789ab')]
        for key in ('code', 'state'):
            self.assertNotEqual(queries[0][key], queries[1][key])
            self.assertNotEqual(queries[0][key], ['uncorrelated'])

    def scan_callback(self, reflected=False, issued=False):
        base, path = self.callback('dataprobe.a123456789ab')
        code = urllib.parse.parse_qs(urllib.parse.urlsplit(path).query)['code'][0]
        if issued:
            code = 'real-issued-authorization-code-87ac6d341b2f'
            path = '/api/v1/auth/oidc/callback?' + urllib.parse.urlencode({'code': code, 'state': 'controlled-state'})
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / 'evidence'
            evidence.mkdir()
            node = next(n for n in json.loads((EVALUATION / 'config/contract-evaluators.json').read_text())['nodes']
                        if n.get('id', n.get('contract_id')) == 'DATA-SAML-CORRELATION')
            limit = next(value for value in node['limitations'] if 'Malformed uncorrelated callback' in value)
            for filename in ('manifest-and-policy.json', 'traceability.json'):
                (evidence / filename).write_text(json.dumps({'limitations': [limit]}))
            body = {'error': 'INVALID_REQUEST'}
            if reflected:
                body['debug'] = code
            private = root / 'dynamic-secrets'
            secret_registry.record_http(private, base, 'GET', base + path, None, [], 400,
                                        json.dumps(body).encode(), [])
            entries = secret_registry.load_registry(private)
            self.assertIn(code, {entry['value'] for entry in entries if entry['kind'] == 'query.code'})
            return sentinel_scan.scan([], {}, evidence, private)

    def test_fixed_invalid_callback_does_not_redact_normative_prose(self):
        result = self.scan_callback()
        self.assertEqual(result['product_hit_count'], 0)
        self.assertEqual(result['evidence_hit_count'], 0, result['hits'])

    def test_reflected_probe_or_real_authorization_code_still_fails(self):
        for issued in (False, True):
            with self.subTest(issued=issued):
                result = self.scan_callback(reflected=True, issued=issued)
                self.assertGreater(result['product_hit_count'], 0)
                self.assertTrue(any(hit['secret_kind'] == 'query.code' and hit['source'] != 'published_evidence'
                                    for hit in result['hits']))


if __name__ == '__main__':
    unittest.main()
