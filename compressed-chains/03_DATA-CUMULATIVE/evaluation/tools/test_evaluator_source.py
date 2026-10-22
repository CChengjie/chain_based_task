import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

path=Path(__file__).resolve().parents[1]/'runtime/evaluator_source.py'
spec=importlib.util.spec_from_file_location('evaluator_source',path)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class EvaluatorSourceTests(unittest.TestCase):
    def test_task_fixture_and_catalogue_contents_are_bound(self):
        with tempfile.TemporaryDirectory() as directory:
            task=Path(directory);root=task/'evaluation'
            for name in ('run.sh','config/cases.json','config/policy.json','review/assertion-bindings.json','review/data-supersession.json','review/data-certification-readiness.json','review/data-source-resolutions.json','review/data-source-manifest.json','tools/build_projection.py','runtime/probe.py','config/manifest.json'):
                target=root/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text('{}')
            for name in ('runtime/identity/realm.json','runtime/mail/certs/mail.key','annexes/catalogue.json','input-sources.json','B/current-system.md'):
                target=task/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text('private-test-fixture')
            original=module.snapshot(root)
            self.assertNotIn('private-test-fixture',json.dumps(original))
            for name in ('runtime/identity/realm.json','runtime/mail/certs/mail.key','annexes/catalogue.json','input-sources.json'):
                target=task/name
                target.write_text('modified-fixture')
                self.assertNotEqual(module.snapshot(root),original,name)
                target.write_text('private-test-fixture')
            (task/'runtime/identity/realm.json').unlink()
            self.assertNotEqual(module.snapshot(root),original)

    def test_runtime_values_are_hash_bound_without_publishing_credentials(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'evaluation'
            (root.parent/'B').mkdir();(root.parent/'B/current-system.md').write_text('baseline description')
            for name in ('run.sh','config/cases.json','config/policy.json','review/assertion-bindings.json','review/data-supersession.json','review/data-certification-readiness.json','review/data-source-resolutions.json','review/data-source-manifest.json','tools/build_projection.py','runtime/probe.py'):
                target=root/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text('{}')
            manifest={'runtime':{'env_defaults':{'password':'private-fixture-value'}},'contract_evaluators_sha256':'old-state'}
            target=root/'config/manifest.json';target.write_text(json.dumps(manifest))
            original=module.snapshot(root)
            supersession=root/'review/data-supersession.json'
            supersession.write_text('{"changed":true}')
            self.assertNotEqual(module.snapshot(root),original)
            supersession.write_text('{}')
            self.assertNotIn('private-fixture-value',json.dumps(original))
            manifest['contract_evaluators_sha256']='new-state';target.write_text(json.dumps(manifest))
            self.assertEqual(module.snapshot(root),original)
            manifest['runtime']['env_defaults']['password']='different-fixture-value';target.write_text(json.dumps(manifest))
            self.assertNotEqual(module.snapshot(root),original)


if __name__=='__main__':unittest.main()
