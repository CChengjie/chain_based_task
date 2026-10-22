"""Reject calibration definitions which no longer identify their intended code."""
import importlib
import ast
import os
from pathlib import Path
import sys
import tempfile
import unittest

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'tools'))
sys.path.insert(0,str(E/'runtime'))


class DataCalibrationAnchorsTests(unittest.TestCase):
    def test_data_mutations_have_unique_current_anchors_and_declared_targets(self):
        module = importlib.import_module('calibrate_data_discovery')
        from data_probe import planned_checks
        for identifier, group, path, before, after, targets in module.MUTANTS:
            with self.subTest(mutation=identifier):
                source = (E.parent / 'ref-answer/customer-system' / path).read_text()
                self.assertEqual(source.count(before), 1)
                self.assertNotEqual(before, after)
                known = {row['id'] for row in planned_checks(group)}
                self.assertTrue(targets and set(targets) <= known)

    def test_harness_context_passes_fixed_application_and_city_guards(self):
        from long_horizon import fixed_compose
        from sys_mail_probe import city_prefix
        for name in ('calibrate_public_api','calibrate_publication'):
            with self.subTest(module=name),tempfile.TemporaryDirectory() as directory:
                product=Path(directory);compose=product/'docker-compose.yml';compose.write_text('services: {}\n')
                source=ast.parse((E/'tools'/(name+'.py')).read_text())
                run=next(node for node in source.body if isinstance(node,ast.FunctionDef) and node.name=='run')
                assignments={node.targets[0].id:node.value for node in ast.walk(run)
                             if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)}
                scope={'os':os,'name':'positive','TASK':E.parent,'product':product}
                project=eval(compile(ast.Expression(assignments['project']),'<owned calibration>','eval'),scope)
                scope['project']=project
                prefix=eval(compile(ast.Expression(assignments['compose']),'<owned calibration>','eval'),scope)
                self.assertEqual(fixed_compose({'compose':prefix}),prefix)
                city=['docker','compose','--project-name',project+'-city','--env-file',str(E.parent/'runtime/compose.env'),'-f',str(compose)]
                self.assertEqual(city_prefix({'services_compose':city}),city)

    def test_every_controlled_mutation_has_current_source_anchors(self):
        for name in ('calibrate_public_api','calibrate_public_foundation','calibrate_shutdown','calibrate_publication'):
            module=importlib.import_module(name)
            for variant,mutation in module.VARIANTS.items():
                with self.subTest(module=name,variant=variant):
                    if name=='calibrate_publication':
                        module.mutated_modules(E.parent/'ref-answer/customer-system',variant)
                        continue
                    else:filename,before,after=mutation
                    source=(E.parent/'ref-answer/customer-system/cmd/app'/filename).read_text()
                    if before:
                        if variant=='positive-second-precision':self.assertGreater(source.count(before),0)
                        else:self.assertEqual(source.count(before),2 if variant=='unsupported-language-error-code' else 1)


if __name__=='__main__':unittest.main()
