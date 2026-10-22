import json
import os
import subprocess
import unittest

import extend_configuration_acceptance as sys_inputs
import extend_inherited_configuration as inherited_inputs


class ConfigurationSecrecyTests(unittest.TestCase):
    def detected(self, predicate, output, environment=None):
        result = subprocess.run(
            ['jq', '-e', predicate], input=json.dumps(output), text=True,
            capture_output=True, env={'PATH': os.environ['PATH'], **(environment or {})})
        self.assertIn(result.returncode, (0, 1), result.stderr)
        return result.returncode == 0

    def test_inherited_diagnostics_include_the_new_sink_credential(self):
        secret = 'independent-sink-secret-for-configuration-probe'
        for predicate in (sys_inputs.secrecy_predicate(''), inherited_inputs.secrecy('')):
            self.assertTrue(self.detected(predicate, {'unsafe': secret}, {'GATEWAY_SINK_SECRET': secret}))
            self.assertFalse(self.detected(predicate, {'event': 'config_invalid'}, {'GATEWAY_SINK_SECRET': secret}))

    def test_unicode_and_password_components_cannot_hide_in_json_escaping(self):
        value = 'postgres://calibration:%E5%AF%86%E7%A0%81@postgresql'
        for predicate in (sys_inputs.secrecy_predicate(value), inherited_inputs.secrecy(value)):
            self.assertTrue(self.detected(predicate, {'unsafe': '密码'}))
        for predicate in (sys_inputs.secrecy_predicate('密' * 16), inherited_inputs.secrecy('密' * 16)):
            self.assertTrue(self.detected(predicate, {'unsafe': '密' * 16}))


if __name__ == '__main__':
    unittest.main()
