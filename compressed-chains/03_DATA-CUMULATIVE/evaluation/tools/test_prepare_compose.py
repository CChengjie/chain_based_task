#!/usr/bin/env python3
"""Regression checks for evaluator-owned and shared City networks."""
import copy
import importlib.util
import os
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    'prepare_compose', Path(__file__).resolve().parents[1] / 'runtime/prepare_compose.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PrepareComposeTests(unittest.TestCase):
    def prepare(self, networks, city_network):
        environment = {} if city_network is None else {'CITY_NETWORK': city_network}
        with patch.dict(os.environ, environment, clear=True):
            return module.prepare({'networks': copy.deepcopy(networks)}, 'test-run')['networks']

    def test_city_hosts_are_pinned_without_changing_supplied_identity(self):
        bindings={'services':{'mail':{'hostname':'mail.city.example','ipv4':'172.30.0.3'},
                              'identity':{'hostname':'identity.city.example','ipv4':'172.30.0.2'}}}
        for extra in ({'existing.example':'192.0.2.1'},['existing.example=192.0.2.1']):
            config={'services':{'application':{'extra_hosts':extra,'environment':{'MAIL_SMTP_ADDR':'mail.city.example:1025'}}}}
            with patch.object(module,'verified_city_bindings',return_value=bindings):
                result=module.prepare(config,'c311-eval-test',city_fixture='/owned/city.json')
            app=result['services']['application']
            self.assertEqual(app['environment']['MAIL_SMTP_ADDR'],'mail.city.example:1025')
            self.assertEqual(app['extra_hosts'],{'existing.example':'192.0.2.1','mail.city.example':'172.30.0.3','identity.city.example':'172.30.0.2'})

    def test_precreated_city_network_remains_external(self):
        networks = {'city': {'external': True, 'name': 'test-run-city'}}
        self.assertEqual(self.prepare(networks, 'test-run-city'), networks)

    def test_shared_city_network_survives_repeated_preparation(self):
        networks = {'municipal': {'external': True, 'name': 'shared-city'}}
        prepared = self.prepare(networks, 'shared-city')
        self.assertEqual(prepared, networks)
        self.assertEqual(self.prepare(prepared, 'shared-city'), networks)

    def test_unrelated_external_network_is_still_isolated(self):
        networks = {'other': {'external': True, 'name': 'user-shared-network'}}
        self.assertEqual(self.prepare(networks, 'test-run-city'),
                         {'other': {'name': 'test-run-other'}})

    def test_internal_network_is_not_promoted_to_external(self):
        networks = {'city': {'name': 'test-run-city', 'driver': 'bridge'}}
        self.assertEqual(self.prepare(networks, 'test-run-city'), networks)

    def test_missing_or_empty_city_binding_preserves_isolation(self):
        for city_network in (None, ''):
            with self.subTest(city_network=city_network):
                networks = {'city': {'external': True, 'name': 'shared-city'}}
                self.assertEqual(self.prepare(networks, city_network),
                                 {'city': {'name': 'test-run-city'}})


if __name__ == '__main__':
    unittest.main()
