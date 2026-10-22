"""City outages retain exact owned endpoint identity, without public DNS trust."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / 'runtime/foundation/sys-body/runtime_fixture.py'
spec = importlib.util.spec_from_file_location('city_binding_fixture', SOURCE)
fixture_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture_module)


class CityBindingsTests(unittest.TestCase):
    def setUp(self):
        self.network = 'c311-eval-example-city-network'
        self.project = 'c311-eval-example-city'
        self.network_id = 'a' * 64
        self.prefix = ['docker', 'compose', '--project-name', self.project,
                       '--env-file', '/controlled/env', '-f', '/controlled/compose']
        self.context = {'network': self.network, 'city_project': self.project,
                        'identity_origin': 'http://identity.city.example:55180', 'services_compose': self.prefix}
        self.ids = {'mail': 'b' * 64, 'identity': 'c' * 64}
        self.containers = {}
        for service, address in (('mail', '172.30.0.3'), ('identity', '172.30.0.2')):
            self.containers[service] = {'Id': self.ids[service], 'Config': {'Labels': {
                'com.docker.compose.project': self.project, 'com.docker.compose.service': service}},
                'State': {'Running': True}, 'NetworkSettings': {'Networks': {self.network: {
                    'NetworkID': self.network_id, 'Aliases': [service + '.city.example'], 'IPAddress': address}}}}
        self.calls = []
        self.after_operation = None
        self.run = patch.object(fixture_module.subprocess, 'run', side_effect=self.docker).start()
        self.addCleanup(patch.stopall)

    def docker(self, command, **kwargs):
        self.calls.append(command)
        if command == ['docker', 'network', 'inspect', self.network]:
            value = [{'Name': self.network, 'Id': self.network_id}]
        elif command[:8] == self.prefix and command[8:10] == ['ps', '-aq']:
            return subprocess.CompletedProcess(command, 0, self.ids[command[10]] + '\n', '')
        elif command[:2] == ['docker', 'inspect']:
            value = [self.containers[next(service for service, identity in self.ids.items() if identity == command[2])]]
        elif command[:8] == self.prefix and command[8] in ('start', 'stop'):
            service = command[9]
            self.containers[service]['State']['Running'] = command[8] == 'start'
            if self.after_operation:
                self.after_operation(service)
            return subprocess.CompletedProcess(command, 0, '', '')
        else:
            raise AssertionError('uncontrolled Docker operation')
        return subprocess.CompletedProcess(command, 0, json.dumps(value), '')

    def bind(self):
        self.context['dependency_bindings'] = fixture_module.inspect_dependency_bindings(self.context, {})
        return copy.deepcopy(self.context['dependency_bindings'])

    def endpoint(self, service='mail'):
        return self.containers[service]['NetworkSettings']['Networks'][self.network]

    def assert_invalid(self):
        with self.assertRaises(RuntimeError):
            fixture_module.verify_dependency_bindings(self.context, {})

    def test_exact_legacy_pilot_owner_remains_supported(self):
        self.project = 'sys-pilot-1a2b3c4d-city'
        self.context['city_project'] = self.project
        self.prefix[3] = self.project
        for container in self.containers.values():
            container['Config']['Labels']['com.docker.compose.project'] = self.project
        self.assertEqual(self.bind()['project'], self.project)

    def test_legacy_owner_prefix_suffix_and_wrong_length_are_rejected(self):
        for project in ('other-sys-pilot-1a2b3c4d-city', 'sys-pilot-1a2b3c4d-city-other',
                        'sys-pilot-1a2b3c4-city', 'sys-pilot-1a2b3c4d5-city', 'sys-pilot-not-owned-city'):
            with self.subTest(project=project), self.assertRaises(RuntimeError):
                self.context['city_project'] = project
                self.prefix[3] = project
                fixture_module.inspect_dependency_bindings(self.context, {})
        self.assertEqual(self.calls, [])

    def test_owned_services_produce_exact_bindings(self):
        result = self.bind()
        self.assertEqual(result['schema'], 'city-dependency-bindings-v1')
        self.assertEqual(result['services']['mail'], {'hostname': 'mail.city.example', 'port': 1025,
                         'container_id': self.ids['mail'], 'ipv4': '172.30.0.3'})
        self.assertEqual(result['services']['identity']['port'], 55180)
        self.assertEqual(result['network'], {'name': self.network, 'id': self.network_id})

    def test_stopped_service_retains_pin_without_resolving_public_dns(self):
        expected = self.bind()
        self.containers['mail']['State']['Running'] = False
        self.endpoint()['IPAddress'] = ''
        self.assertEqual(fixture_module.verify_dependency_bindings(self.context, {}, {'mail': False}), expected)
        self.assertTrue(all('getent' not in command and 'nslookup' not in command for command in self.calls))

    def test_first_binding_requires_running_service(self):
        self.containers['mail']['State']['Running'] = False
        with self.assertRaises(RuntimeError):
            self.bind()

    def test_endpoint_drift_is_rejected_instead_of_whitelisted(self):
        self.bind()
        for address in ('172.30.0.9', '198.18.0.82', '127.0.0.1', '0.0.0.0', '224.0.0.1', '::1', ''):
            with self.subTest(address=address):
                self.endpoint()['IPAddress'] = address
                self.assert_invalid()

    def test_initial_unusable_ip_is_rejected(self):
        for address in ('127.0.0.1', '0.0.0.0', '224.0.0.1', '::1', 'not-an-ip'):
            with self.subTest(address=address), self.assertRaises(RuntimeError):
                self.endpoint()['IPAddress'] = address
                self.bind()

    def test_container_recreation_is_rejected_even_with_same_ip(self):
        self.bind()
        self.ids['mail'] = 'd' * 64
        self.containers['mail']['Id'] = self.ids['mail']
        self.assert_invalid()

    def test_network_recreation_is_rejected(self):
        self.bind()
        self.network_id = 'd' * 64
        self.endpoint()['NetworkID'] = self.network_id
        self.assert_invalid()

    def test_wrong_owner_service_alias_or_network_is_rejected(self):
        self.bind()
        original = copy.deepcopy(self.containers['mail'])
        changes = [lambda: self.containers['mail']['Config']['Labels'].update({'com.docker.compose.project': 'foreign'}),
                   lambda: self.containers['mail']['Config']['Labels'].update({'com.docker.compose.service': 'other'}),
                   lambda: self.endpoint().update(Aliases=['unrelated.city.example']),
                   lambda: self.endpoint().update(NetworkID='d' * 64)]
        for change in changes:
            self.containers['mail'] = copy.deepcopy(original)
            change()
            self.assert_invalid()

    def test_missing_binding_fails_before_docker(self):
        self.assert_invalid()
        self.assertEqual(self.calls, [])

    def test_stopped_forged_pin_or_extra_service_is_rejected(self):
        expected = self.bind()
        self.containers['mail']['State']['Running'] = False
        self.endpoint()['IPAddress'] = ''
        for mutation in (lambda value: value['services']['mail'].update(ipv4='127.0.0.1'),
                         lambda value: value['services'].update(arbitrary={}),
                         lambda value: value['services']['mail'].update(hostname='arbitrary.example')):
            self.context['dependency_bindings'] = copy.deepcopy(expected)
            mutation(self.context['dependency_bindings'])
            self.assert_invalid()

    def test_malformed_binding_is_a_controlled_probe_error(self):
        expected = self.bind()
        for services in (None, [], {'mail': None, 'identity': expected['services']['identity']}):
            self.context['dependency_bindings'] = {**expected, 'services': services}
            self.assert_invalid()

    def test_malformed_docker_metadata_is_a_controlled_probe_error(self):
        for payload in ('invalid json', '[null]', '[{}]'):
            with self.subTest(payload=payload), patch.object(fixture_module.subprocess, 'run',
                    return_value=subprocess.CompletedProcess([], 0, payload, '')), self.assertRaises(RuntimeError):
                fixture_module.inspect_dependency_bindings(self.context, {})

    def test_invalid_service_or_operation_never_mutates_docker(self):
        for service, operation in (('application', 'stop'), ('mail', 'rm'), ('identity', 'exec')):
            with self.assertRaises(RuntimeError):
                fixture_module.control_service(self.context, {}, service, operation)
        self.assertEqual(self.calls, [])

    def test_control_validates_before_mutation(self):
        self.bind()
        self.endpoint()['IPAddress'] = '198.18.0.82'
        self.calls.clear()
        with self.assertRaises(RuntimeError):
            fixture_module.control_service(self.context, {}, 'mail', 'stop')
        self.assertNotIn(self.prefix + ['stop', 'mail'], self.calls)

    def test_control_checks_post_state_and_retains_pin_and_time(self):
        expected = self.bind()
        receipt = fixture_module.control_service(self.context, {}, 'mail', 'stop')
        self.assertEqual(receipt['dependency_bindings'], expected)
        self.assertGreaterEqual(receipt['completed_at'], receipt['started_at'])
        receipt = fixture_module.control_service(self.context, {}, 'mail', 'start')
        self.assertEqual(receipt['dependency_bindings'], expected)
        self.assertEqual(receipt['status'], 'PASS')
        self.assertEqual(self.calls.count(['docker', 'network', 'inspect', self.network]), 5)

    def test_changed_ip_after_restart_fails_probe(self):
        self.bind()
        self.containers['mail']['State']['Running'] = False
        self.after_operation = lambda service: self.endpoint(service).update(IPAddress='172.30.0.9')
        with self.assertRaises(RuntimeError):
            fixture_module.control_service(self.context, {}, 'mail', 'start')
        self.assertIn(self.prefix + ['start', 'mail'], self.calls)

    def test_unconfirmed_stop_is_probe_error(self):
        self.bind()
        self.after_operation = lambda service: self.containers[service]['State'].update(Running=True)
        with self.assertRaises(RuntimeError):
            fixture_module.control_service(self.context, {}, 'mail', 'stop')

    def test_docker_inspection_failure_is_not_a_product_assertion_failure(self):
        for error in (subprocess.CalledProcessError(1, ['docker'], stderr='private runtime output'),
                      subprocess.TimeoutExpired(['docker'], 30), OSError('Docker unavailable')):
            with self.subTest(error=type(error).__name__), patch.object(fixture_module.subprocess, 'run', side_effect=error), self.assertRaises(RuntimeError) as failure:
                fixture_module.inspect_dependency_bindings(self.context, {})
            self.assertNotIn('private runtime output', str(failure.exception))

    def test_docker_control_failure_is_not_a_product_assertion_failure(self):
        self.bind()
        for error in (subprocess.CalledProcessError(1, ['docker'], stderr='private runtime output'),
                      subprocess.TimeoutExpired(['docker'], 60), OSError('Docker unavailable')):
            def failing(command, **kwargs):
                if command == self.prefix + ['stop', 'mail']:
                    raise error
                return self.docker(command, **kwargs)
            with self.subTest(error=type(error).__name__), patch.object(fixture_module.subprocess, 'run', side_effect=failing), self.assertRaises(RuntimeError) as failure:
                fixture_module.control_service(self.context, {}, 'mail', 'stop')
            self.assertNotIn('private runtime output', str(failure.exception))

    def test_non_owned_project_or_foreign_origin_fails(self):
        for field, value in (('city_project', 'production'), ('identity_origin', 'http://identity.city.example.attacker:55180')):
            with self.subTest(field=field), self.assertRaises(RuntimeError):
                context = {**self.context, field: value}
                fixture_module.inspect_dependency_bindings(context, {})


if __name__ == '__main__':
    unittest.main()
