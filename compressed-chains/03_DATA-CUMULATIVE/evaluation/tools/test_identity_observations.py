"""Regressions for City identity observations, independently of product internals."""
import http.client
import json
import shutil
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime/foundation/sys-body'))
import external_cases
import runtime_fixture


class IdentityObservationTests(unittest.TestCase):
    def test_callback_redirect_uses_canonical_session_and_pending_stays_exact(self):
        class Client:
            def __init__(self, actor): self.actor, self.url = actor, 'http://application.test'

        callback = (303, None, {'Location': '/healthz'})
        client = Client('federated-account')
        with patch.object(external_cases, 'browser_request', side_effect=lambda c, req: (200, json.dumps({'actor_id': c.actor}).encode(), {})) as observed:
            self.assertEqual(external_cases.sign_in_result(client, callback)[1]['actor_id'], 'federated-account')
            self.assertEqual(observed.call_args.args[1].full_url, 'http://application.test/api/v1/session')
            pending = (200, {'link_pending': True, 'link_token': 'example'}, {})
            self.assertIs(external_cases.sign_in_result(Client(''), pending), pending)

    def test_city_redirect_and_form_origins_are_exact(self):
        context = {'identity_origin': 'http://identity.city.example:18081'}
        self.assertEqual(external_cases.city_location(context, '/login'), 'http://identity.city.example:18081/login')
        for url in ('http://identity.city.example:18081.evil.test/login', 'http://identity.city.example:18082/login',
                    'http://attacker.test/login', 'http://user@identity.city.example:18081/login'):
            with self.assertRaises((AssertionError, ValueError)):
                external_cases.city_location(context, url)
        class Client: url = 'http://application.test:18080'
        with patch.object(external_cases, 'browser_request') as outgoing:
            with self.assertRaises(AssertionError):
                external_cases.callback_result(Client(), 'http://application.test:18080.evil.test/api/v1/auth/oidc/callback')
            outgoing.assert_not_called()

    def test_unverified_rejection_does_not_invent_status_code(self):
        class Client:
            def request(self, method, path): return 401, {}, {}
        with patch.object(external_cases, 'oidc_login', return_value=(Client(), (403, {'error': 'DECLINED'}, {}))):
            external_cases.oidc_unverified({})

    def test_constituent_scope_attributes_do_not_grant_staff_authority(self):
        class Client:
            def __init__(self):
                self.checked = []

            def request(self, method, path):
                self.checked.append(path)
                if path == '/api/v1/account/profile':
                    return 200, {'actor_type': 'constituent'}, {}
                return 403, {'error': 'FORBIDDEN'}, {}

        client = Client()
        projection = {'application_roles': ['constituent'],
                      'department_codes': ['SANITATION'], 'district_codes': ['SOUTH']}
        with patch.object(external_cases, 'oidc_login', return_value=(client, (200, projection, {}))):
            external_cases.oidc_constituent({})
        self.assertIn('/api/v1/admin/identity', client.checked)
        self.assertIn('/api/v1/staff/audit-events', client.checked)

    def test_unverified_principal_has_every_other_required_claim(self):
        episode = Path(__file__).resolve().parents[2]
        source = episode / 'runtime/identity/city311-realm.json'
        original = source.read_bytes()
        env = {'OIDC_CLIENT_ID': 'test-client', 'OIDC_CLIENT_SECRET': 'test-secret',
               'SAML_ENTITY_ID': 'test-sp', 'APP_BASE_URL': 'http://localhost:30001'}
        ports = iter([30002, 30003])
        with patch.object(runtime_fixture.subprocess, 'run'), patch.object(runtime_fixture, 'inspect_dependency_bindings', return_value={}), patch.object(runtime_fixture.urllib.request, 'urlopen') as urlopen:
            urlopen.return_value.__enter__.return_value.status = 200
            fixture = runtime_fixture.start_services(episode, 'test-network', env, 'test-project', lambda: next(ports))
        try:
            realm = json.loads((fixture['fixture_root'] / 'realm/city311-realm.json').read_text())
            principal = next(user for user in realm['users'] if user['username'] == 'federated.unverified')
            self.assertFalse(principal['emailVerified'])
            for name in ('actor_type', 'department_codes', 'district_codes', 'city_roles', 'display_name'):
                self.assertTrue(principal['attributes'][name], name)
            self.assertEqual(source.read_bytes(), original)
        finally:
            shutil.rmtree(fixture['fixture_root'])

    def test_city_restart_wait_retries_temporary_disconnect(self):
        class Client:
            def __init__(self, url):
                self.url = url

            def request(self, method, path):
                if path.startswith('/api/v1/auth/'):
                    return 503, {'error': 'TEMPORARILY_UNAVAILABLE', 'message': 'Unavailable', 'retryable': True}, {}
                return (200 if path == '/healthz' else 401), {}, {}

        context = {'client': Client('http://localhost'), 'services_compose': ['fixture'],
                   'env': {}, 'identity_origin': 'http://identity.city.example:18081'}
        with patch.object(external_cases, 'control_service'), \
                patch.object(external_cases.time, 'sleep'), \
                patch.object(external_cases, 'json_url', side_effect=[http.client.RemoteDisconnected(), {}]) as probe:
            external_cases.identity_outage(context)
        self.assertEqual(probe.call_count, 2)


if __name__ == '__main__':
    unittest.main()
