#!/usr/bin/env python3
"""Exercise the actual strict YAML parser under the runner's C locale."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


PARSER = Path(__file__).resolve().parents[1] / 'runtime/parse_delivery_notes.rb'


class DeliveryParserTests(unittest.TestCase):
    def parse(self, body):
        with tempfile.TemporaryDirectory() as root:
            source = Path(root) / 'notes.md'
            source.write_bytes(body if isinstance(body, bytes) else body.encode('utf-8'))
            result = subprocess.run(['ruby', str(PARSER), str(source)],
                                    env={**os.environ, 'LC_ALL': 'C', 'LANG': 'C'},
                                    capture_output=True, text=True)
            return result.returncode, json.loads(result.stdout)

    def test_unicode_in_c_locale(self):
        status, value = self.parse('说明\n```yaml\nlabel: "café / tiếng Việt"\n```\n')
        self.assertEqual(status, 0)
        self.assertEqual(value, {'label': 'café / tiếng Việt'})

    def test_invalid_utf8_rejected(self):
        self.assertEqual(self.parse(b'```yaml\nlabel: "\xff"\n```\n'), (1, None))

    def test_duplicate_keys_rejected(self):
        self.assertEqual(self.parse('```yaml\na: 1\na: 2\n```\n'), (1, None))

    def test_alias_rejected(self):
        self.assertEqual(self.parse('```yaml\na: &x 1\nb: *x\n```\n'), (1, None))

    def test_two_blocks_rejected(self):
        self.assertEqual(self.parse('```yaml\na: 1\n```\n```yaml\nb: 2\n```\n'), (1, None))

    def test_nonmapping_rejected(self):
        self.assertEqual(self.parse('```yaml\n- x\n```\n'), (1, None))

    def test_object_tag_rejected(self):
        self.assertEqual(self.parse('```yaml\na: !ruby/object:Object {}\n```\n'), (1, None))


if __name__ == '__main__':
    unittest.main()
