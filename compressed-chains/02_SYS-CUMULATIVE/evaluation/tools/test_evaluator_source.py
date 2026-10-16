import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

path=Path(__file__).resolve().parents[1]/'runtime/evaluator_source.py'
spec=importlib.util.spec_from_file_location('evaluator_source',path)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class EvaluatorSourceTests(unittest.TestCase):
    def test_runtime_values_are_hash_bound_without_publishing_credentials(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ('run.sh','config/cases.json','config/policy.json','review/assertion-bindings.json','tools/build_projection.py','runtime/probe.py'):
                target=root/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text('{}')
            manifest={'runtime':{'env_defaults':{'password':'private-fixture-value'}},'contract_evaluators_sha256':'old-state'}
            target=root/'config/manifest.json';target.write_text(json.dumps(manifest))
            original=module.snapshot(root)
            self.assertNotIn('private-fixture-value',json.dumps(original))
            manifest['contract_evaluators_sha256']='new-state';target.write_text(json.dumps(manifest))
            self.assertEqual(module.snapshot(root),original)
            manifest['runtime']['env_defaults']['password']='different-fixture-value';target.write_text(json.dumps(manifest))
            self.assertNotEqual(module.snapshot(root),original)


if __name__=='__main__':unittest.main()
