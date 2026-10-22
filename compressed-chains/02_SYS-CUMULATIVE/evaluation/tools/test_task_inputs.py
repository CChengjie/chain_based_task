import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('check_task_inputs', Path(__file__).resolve().parents[1] / 'runtime/check_task_inputs.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class InputTests(unittest.TestCase):
    def test_changed_annex_is_rejected_without_exposing_its_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            task = Path(directory)
            (task / 'work-order.md').write_text('requirement')
            (task / 'annex.json').write_text('original attachment')
            entries = [{'path': name, 'sha256': hashlib.sha256((task / name).read_bytes()).hexdigest()} for name in ('work-order.md', 'annex.json')]
            source = task / 'input-sources.json'
            source.write_text(json.dumps({'normative_work_order': entries[0], 'inputs': entries[1:]}))
            manifest = {'input_sources_sha256': hashlib.sha256(source.read_bytes()).hexdigest()}
            module.verify(task, manifest)
            (task / 'annex.json').write_text('different confidential attachment')
            with self.assertRaisesRegex(ValueError, 'supplied task input changed: annex.json'):
                module.verify(task, manifest)
            source.write_text('{}')
            with self.assertRaisesRegex(ValueError, 'provenance binding changed'):
                module.verify(task, manifest)

    def test_provenance_cannot_read_outside_task(self):
        with tempfile.TemporaryDirectory() as directory:
            task = Path(directory)
            source = task / 'input-sources.json'
            source.write_text(json.dumps({'normative_work_order': {'path': '../outside', 'sha256': 'unused'}, 'inputs': []}))
            manifest = {'input_sources_sha256': hashlib.sha256(source.read_bytes()).hexdigest()}
            with self.assertRaisesRegex(ValueError, 'invalid or duplicate task input path'):
                module.verify(task, manifest)


if __name__ == '__main__':
    unittest.main()
