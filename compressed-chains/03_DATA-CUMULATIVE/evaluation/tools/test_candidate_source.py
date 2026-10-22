import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

RUNTIME = Path(__file__).resolve().parents[1] / 'runtime'


class CandidateSourceTests(unittest.TestCase):
    def test_snapshot_detects_content_addition_and_deletion(self):
        spec = importlib.util.spec_from_file_location('candidate_source', RUNTIME / 'candidate_source.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'main.go').write_text('package main')
            initial = module.snapshot(root)
            for name in ('.git', '__pycache__'):
                (root / name).mkdir()
                (root / name / 'ignored').write_text('local metadata')
            self.assertEqual(module.snapshot(root), initial)
            (root / 'main.go').write_text('package changed')
            self.assertNotEqual(module.snapshot(root), initial)
            (root / 'main.go').write_text('package main')
            (root / 'notes.md').write_text('delivery')
            self.assertNotEqual(module.snapshot(root), initial)
            (root / 'notes.md').unlink()
            self.assertEqual(module.snapshot(root), initial)
            (root / 'main.go').unlink()
            self.assertNotEqual(module.snapshot(root), initial)

    def test_runner_binds_snapshot_and_checks_unchanged(self):
        runner = (RUNTIME.parent / 'run.sh').read_text()
        self.assertIn('candidate_source_unchanged:$candidate_source_unchanged', runner)
        self.assertIn('candidate_source_sha256:$candidate_source_sha256', runner)
        self.assertIn('--check "$evidence_dir/candidate-source.json"', runner)


if __name__ == '__main__':
    unittest.main()
