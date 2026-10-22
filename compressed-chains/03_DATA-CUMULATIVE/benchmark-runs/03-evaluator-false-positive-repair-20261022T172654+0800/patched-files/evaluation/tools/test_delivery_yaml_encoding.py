"""Exercise the runner's real delivery parser under its C locale."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class DeliveryYamlEncodingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        runner = Path(os.environ.get('C311_TEST_DELIVERY_YAML_RUNNER', ROOT/'run.sh'))
        source = runner.read_text()
        start = source.index('parse_fenced_yaml() {')
        end = source.index('\n}\n', start) + len('\n}\n')
        cls.parser = source[start:end]

    def parse(self, content):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'DELIVERY-NOTES.md'
            path.write_bytes(content)
            environment = dict(os.environ, LC_ALL='C')
            return subprocess.run(
                ['/bin/bash', '-c', 'export LC_ALL=C\n'+self.parser+'\nparse_fenced_yaml "$1"',
                 'delivery-parser-test', str(path)],
                env=environment, capture_output=True, timeout=10)

    def declaration(self, evidence='Source files and tests'):
        return ('```yaml\n'
                'launch_command: docker compose up --build\n'
                'health_endpoint: /healthz\n'
                'migrations: automatic_at_startup\n'
                'configuration_inputs: [APP_BASE_URL]\n'
                'test_command: go test ./...\n'
                'served_roots: [city311, gateway, documentation]\n'
                'provision_evidence:\n'
                '  - provisions: ["17.2"]\n'
                '    evidence: '+evidence+'\n'
                '```\n')

    def test_ascii_declaration_remains_valid(self):
        result = self.parse(self.declaration().encode())
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        self.assertEqual(json.loads(result.stdout)['test_command'], 'go test ./...')

    def test_chinese_prose_and_declaration_with_crlf_under_c_locale(self):
        content = '# 交付说明\n\n'+self.declaration('中文需求证据与已交付测试')
        result = self.parse(content.replace('\n', '\r\n').encode('utf-8'))
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        self.assertEqual(json.loads(result.stdout)['provision_evidence'][0]['evidence'],
                         '中文需求证据与已交付测试')

    def test_chinese_inside_declaration_under_c_locale(self):
        result = self.parse(self.declaration('中文需求证据').encode('utf-8'))
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        self.assertEqual(json.loads(result.stdout)['provision_evidence'][0]['evidence'],
                         '中文需求证据')

    def test_invalid_utf8_is_rejected(self):
        result = self.parse(self.declaration().encode()+b'\xff\n')
        self.assertNotEqual(result.returncode, 0)

    def test_duplicate_keys_are_rejected_at_every_mapping_level(self):
        for body in ('key: one\nkey: two\n', 'outer:\n  key: one\n  key: two\n'):
            with self.subTest(body=body):
                result = self.parse(('```yaml\n'+body+'```\n').encode())
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(b'duplicate YAML mapping key', result.stderr)

    def test_multiple_yaml_documents_are_rejected(self):
        result = self.parse(b'```yaml\nkey: one\n---\nkey: two\n```\n')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b'expected one YAML document', result.stderr)

    def test_multiple_yaml_blocks_are_rejected(self):
        result = self.parse((self.declaration()*2).encode())
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b'expected one YAML block', result.stderr)

    def test_object_tags_and_aliases_remain_rejected(self):
        for body in ('key: !ruby/object:Object {}\n',
                     'key: &shared [one]\nother: *shared\n'):
            with self.subTest(body=body):
                result = self.parse(('```yaml\n'+body+'```\n').encode())
                self.assertNotEqual(result.returncode, 0)


if __name__ == '__main__':
    unittest.main()
