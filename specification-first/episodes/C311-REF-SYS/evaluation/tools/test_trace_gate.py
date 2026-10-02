"""Mutation tests: a parseable evaluator package must reject broken traceability.

All mutations happen in TemporaryDirectory copies; no delivered work order,
registry, DAG, implementation, or Docker process is changed.
"""
import copy
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "runtime"))
import evaluate


class TraceGateTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='sys-trace-gate-')
        self.addCleanup(self.temporary.cleanup)
        self.repo = Path(self.temporary.name)
        self.episode = self.repo / 'specification-first/episodes/C311-REF-SYS'
        self.here = self.episode / 'evaluation'
        self.here.mkdir(parents=True)
        for name in ('config', 'runtime', 'review'):
            shutil.copytree(evaluate.HERE / name, self.here / name)
        shutil.copytree(evaluate.EPISODE.parents[2] / 'docs/evaluation-supplements',
                        self.repo / 'docs/evaluation-supplements')
        (self.episode / 'R').mkdir()
        shutil.copy2(evaluate.WORK_ORDER, self.episode / 'R/work-order.md')
        for source in evaluate.HERE.iterdir():
            if source.is_file() and source.suffix in ('.py', '.json'):
                shutil.copy2(source, self.here / source.name)
        self.paths = patch.multiple(evaluate, HERE=self.here, EPISODE=self.episode,
            WORK_ORDER=self.episode / 'R/work-order.md', CASES=self.here / 'config/cases.json',
            EXTENSION_REGISTRIES=tuple(self.here / "config" / p.name for p in evaluate.EXTENSION_REGISTRIES))
        self.paths.start()
        self.addCleanup(self.paths.stop)
        # Every mutant begins with a passing fixture: unrelated preexisting failures
        # cannot make the negative tests appear successful.
        evaluate.validate()

    def read(self, name):
        return json.loads((self.here / json.loads((self.here / "config/layout.json").read_text())["paths"].get(name, name)).read_text())

    def write(self, name, value):
        (self.here / json.loads((self.here / "config/layout.json").read_text())["paths"].get(name, name)).write_text(json.dumps(value, indent=2) + '\n')

    def change_dag(self, change):
        dag = self.read('contract-dag.json')
        change(dag)
        self.write('contract-dag.json', dag)

    def assert_rejected(self, pattern=None):
        if pattern:
            with self.assertRaisesRegex(ValueError, pattern):
                evaluate.validate()
        else:
            with self.assertRaises(ValueError):
                evaluate.validate()

    def test_current_package_is_accepted(self):
        manifest, found, digest = evaluate.validate()
        self.assertGreater(len(found), 0)
        self.assertGreater(len(manifest['cases']), 0)
        self.assertEqual(digest, hashlib.sha256(evaluate.WORK_ORDER.read_bytes()).hexdigest())

    def test_execution_receipt_detects_evaluator_change(self):
        self.write('workflow.json', {'execution_artifacts': ['runtime/identity_cases.py']})
        before = evaluate.execution_bindings()
        with (self.here / 'runtime/identity_cases.py').open('a') as stream:
            stream.write('\n# changed after snapshot\n')
        after = evaluate.execution_bindings()
        self.assertNotEqual(before['artifacts'], after['artifacts'])
        self.assertEqual(before['registry_sha256'], after['registry_sha256'])

    def test_execution_receipt_requires_available_fixture(self):
        self.write('workflow.json', {'execution_artifacts': ['missing-fixture.json']})
        with self.assertRaises(FileNotFoundError):
            evaluate.execution_bindings()

    def test_work_order_edit_without_rebinding_is_rejected(self):
        with evaluate.WORK_ORDER.open('a') as target:
            target.write('\n**99.1** A newly introduced requirement MUST be represented.\n')
        self.assert_rejected('work order changed')

    def test_stale_dag_work_order_hash_is_rejected(self):
        self.change_dag(lambda dag: dag.update(work_order_sha256='0' * 64))
        self.assert_rejected('DAG work-order hash is stale')

    def test_missing_current_locator_is_rejected(self):
        self.change_dag(lambda dag: dag['nodes'].pop())
        self.assert_rejected('every current locator exactly once')

    def test_dag_requirement_source_path_is_rejected(self):
        self.change_dag(lambda dag: dag['nodes'][0].update(source='R/obsolete-work-order.md'))
        self.assert_rejected('DAG source binding differs')

    def test_dag_requirement_text_does_not_match_source_is_rejected(self):
        self.change_dag(lambda dag: dag['nodes'][0].update(text='A different requirement.'))
        self.assert_rejected('DAG source binding differs')

    def test_duplicate_locator_is_rejected(self):
        self.change_dag(lambda dag: dag['nodes'].append(copy.deepcopy(dag['nodes'][0])))
        self.assert_rejected('every current locator exactly once')

    def test_duplicate_dag_node_id_is_rejected(self):
        def mutate(dag):
            dag['nodes'][1]['node_id'] = dag['nodes'][0]['node_id']
        self.change_dag(mutate)
        self.assert_rejected('duplicate node IDs')

    def test_phantom_registry_case_without_executable_is_rejected(self):
        registry = self.read('ops-cases.json')
        phantom = copy.deepcopy(registry['cases'][0])
        phantom['id'] = 'SYS-PHANTOM-NOT-IMPLEMENTED'
        registry['cases'].append(phantom)
        self.write('ops-cases.json', registry)
        self.assert_rejected('registry/executable mismatch')

    def test_implemented_case_missing_from_registry_is_rejected(self):
        registry = self.read('ops-cases.json')
        registry['cases'].pop()
        self.write('ops-cases.json', registry)
        self.assert_rejected('registry/executable mismatch')

    def test_stale_extension_work_order_binding_is_rejected(self):
        registry = self.read('ops-cases.json')
        registry['work_order_sha256'] = '0' * 64
        self.write('ops-cases.json', registry)
        self.assert_rejected('extension work-order hash is stale')

    def test_changed_registry_with_stale_dag_digest_is_rejected(self):
        registry = self.read('ops-cases.json')
        registry['cases'][0]['expect'] += ' changed contract wording'
        self.write('ops-cases.json', registry)
        self.assert_rejected('DAG is stale for ops-cases.json')

    def test_executable_contract_dangling_requirement_link_is_rejected(self):
        def mutate(dag):
            dag['executable_nodes'][0]['requirement_node_ids'].append('SYS-WO-NONEXISTENT')
        self.change_dag(mutate)
        self.assert_rejected('DAG contract links differ')

    def test_required_reverse_case_link_missing_is_rejected(self):
        def mutate(dag):
            case = dag['executable_nodes'][0]
            locator = next(iter(case['provisions']))
            requirement = next(node for node in dag['nodes'] if node['locator'] == locator)
            requirement['case_ids'].remove(case['case_id'])
        self.change_dag(mutate)
        self.assert_rejected()

    def test_reverse_link_to_phantom_case_is_rejected(self):
        def mutate(dag):
            dag['nodes'][0]['case_ids'].append('SYS-PHANTOM-NOT-IMPLEMENTED')
        self.change_dag(mutate)
        self.assert_rejected()

    def test_reverse_link_to_existing_unrelated_case_is_rejected(self):
        def mutate(dag):
            for requirement in dag['nodes']:
                unrelated = next((case for case in dag['executable_nodes']
                                  if requirement['locator'] not in case['provisions']), None)
                if unrelated:
                    requirement['case_ids'].append(unrelated['case_id'])
                    return
            self.fail('fixture needs an unrelated case and requirement')
        self.change_dag(mutate)
        self.assert_rejected()

    def test_reverse_claim_strength_disagrees_with_case_is_rejected(self):
        def mutate(dag):
            requirement = next(node for node in dag['nodes'] if node['case_claims'])
            claim = requirement['case_claims'][0]
            claim['claim'] = 'deferred' if claim['claim'] != 'deferred' else 'tested'
        self.change_dag(mutate)
        self.assert_rejected()


if __name__ == '__main__':
    unittest.main()
