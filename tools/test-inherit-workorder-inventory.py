import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import yaml

spec = importlib.util.spec_from_file_location('inherit', Path(__file__).with_name('inherit-workorder-inventory.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class InventoryMigrationTest(unittest.TestCase):
    def fixture(self, root, task, source, node, own=None):
        p = root / task
        (p/'R').mkdir(parents=True)
        (p/'evaluation').mkdir()
        refs = [{'task_id': source, 'provisions': ['1.1']}]
        if own: refs.append({'task_id': own, 'provisions': ['2.1']})
        dag = {'task_id': task, 'behavior_sources': [{'task_id': source, 'sha256': 'version'}],
               'source_obligations': [{'obligation_id': source+'#1.1', 'source': {'task_id':source,'locator':'1.1'}, 'target_ids':[node]}],
               'nodes': [{'contract_id':node,'title':node,'weight':1,'behavior_refs':refs,'observables':[{'id':'o','statement':'required'}]}],
               'edges':[], 'snapshot':{},'generation':{}}
        (p/'R/contract-dag.yaml').write_text(yaml.safe_dump(dag))
        (p/'evaluation/contract-evaluators.json').write_text(json.dumps({'nodes':[], 'topological_order':[], 'sources':{'dag':{}}}))
        return p

    def test_new_parent_contract_has_no_transferred_proof(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); parent=self.fixture(root,'P','P','new'); child=self.fixture(root,'C','C','own')
            before=(child/'R/contract-dag.yaml').read_bytes()
            dag, projection, report=module.migrate(parent,child)
            node=next(n for n in projection['nodes'] if n['contract_id']=='new')
            self.assertEqual('deferred',node['coverage'])
            self.assertEqual([],node['observables'][0]['assertion_ids'])
            self.assertFalse(report['runtime_results_transferred'])
            self.assertEqual(before,(child/'R/contract-dag.yaml').read_bytes())
            self.assertEqual({'P','C'},{o['source']['task_id'] for o in dag['source_obligations']})

    def test_shared_node_preserves_child_delta_refs(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); parent=self.fixture(root,'P','P','shared'); child=self.fixture(root,'C','OLD','shared',own='C')
            dag,_,_=module.migrate(parent,child)
            self.assertEqual(['P','OLD','C'],[r['task_id'] for r in dag['nodes'][0]['behavior_refs']])

    def test_cyclic_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); parent=self.fixture(root,'P','C','parent'); child=self.fixture(root,'C','C','child')
            with self.assertRaises(ValueError): module.migrate(parent,child)


if __name__=='__main__': unittest.main()
