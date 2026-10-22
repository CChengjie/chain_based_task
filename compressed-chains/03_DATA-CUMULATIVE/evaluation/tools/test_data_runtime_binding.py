import copy
import importlib.util
import json
from pathlib import Path
import sys
import unittest

RUNTIME = Path(__file__).resolve().parents[1] / 'runtime'
TASK = RUNTIME.parents[1]

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


class DataCityBindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = module('data_runtime_fixture', RUNTIME / 'foundation/sys-body/runtime_fixture.py')
        cls.realm = json.loads((TASK / 'runtime/identity/city311-realm.json').read_text())
        cls.environment = {'OIDC_CLIENT_ID':'isolated-app', 'OIDC_CLIENT_SECRET':'isolated-app-secret',
                           'SAML_ENTITY_ID':'isolated-app-sp', 'APP_BASE_URL':'http://127.0.0.1:43210'}

    def test_app_rebinding_preserves_records_office_client_exactly(self):
        before = copy.deepcopy(next(c for c in self.realm['clients'] if c['clientId'] == 'city311-records-office'))
        result = self.fixture.bind_realm(self.realm, self.environment)
        self.assertEqual(next(c for c in result['clients'] if c['clientId'] == 'city311-records-office'), before)
        application = next(c for c in result['clients'] if c['clientId'] == 'isolated-app')
        self.assertEqual(application['secret'], 'isolated-app-secret')
        self.assertEqual(len([c for c in result['clients'] if c.get('protocol') == 'openid-connect']), 2)
        self.assertIn('http://127.0.0.1:43210/api/v1/auth/oidc/callback', application['redirectUris'])
        self.assertEqual(self.realm['clients'][0]['clientId'], 'city311-crm')

    def test_city_admin_and_federated_credentials_come_from_supplied_data_runtime(self):
        import yaml
        configuration = yaml.safe_load((TASK / 'runtime/city-services.yml').read_text())
        context = self.fixture.fixture_context(self.realm, configuration, 'http://identity.city.example:43211')
        records = next(c for c in self.realm['clients'] if c['clientId'] == 'city311-records-office')
        self.assertEqual(context['integration_client_id'], records['clientId'])
        self.assertEqual(context['integration_client_secret'], records['secret'])
        self.assertEqual(context['token_endpoint'], 'http://identity.city.example:43211/realms/city311/protocol/openid-connect/token')
        self.assertEqual(context['federated_password'], next(u for u in self.realm['users'] if u['username']=='federated.agent')['credentials'][0]['value'])
        self.assertEqual(context['identity_admin']['password'], configuration['services']['identity']['environment']['KC_BOOTSTRAP_ADMIN_PASSWORD'])
        self.assertNotIn('sys-local', context['identity_admin']['password'])

    def test_ambiguous_application_client_fails_configuration(self):
        realm=copy.deepcopy(self.realm)
        realm['clients'].append(copy.deepcopy(next(c for c in realm['clients'] if c['clientId']=='city311-crm')))
        with self.assertRaises(ValueError):self.fixture.bind_realm(realm,self.environment)


if __name__ == '__main__': unittest.main()
