import copy
import importlib.util
import json
from pathlib import Path
import unittest
import yaml

E=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('data_projection',E/'tools/build_projection.py')
projection=importlib.util.module_from_spec(spec);spec.loader.exec_module(projection)

class DataApplicabilityTests(unittest.TestCase):
    def setUp(self):
        self.dag=yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())
        self.review=json.loads((E/'review/data-supersession.json').read_text())

    def test_recursive_replacement_and_explicit_retirement_match_review(self):
        result=projection.resolve_applicability(self.dag,self.review)
        self.assertEqual({k:v for k,v in result['effective_prerequisites'].items() if v},self.review['effective_prerequisites'])
        self.assertEqual(result['terminal_replacement_contracts'],self.review['terminal_replacement_contracts'])
        self.assertEqual(result['terminal_replacement_contracts']['SYS-DELIVERY-ACCOUNTS'],[])
        self.assertNotIn('SYS-DELIVERY-DECLARATION',result['terminal_replacement_contracts']['CURRENT-PROD-DELIVERY-NOTES'])
        self.assertIn('DATA-DELIVERY-DECLARATION',result['terminal_replacement_contracts']['CURRENT-PROD-DELIVERY-NOTES'])

    def test_unexplained_empty_observable_replacement_is_invalid(self):
        rule=next(r for r in self.review['rules'] if r['contract_id']=='SYS-DELIVERY-ACCOUNTS')
        del rule['observable_replacements'][0]['disposition']
        with self.assertRaises(ValueError):projection.resolve_applicability(self.dag,self.review)

    def test_retirement_cannot_remove_product_obligation(self):
        rule=next(r for r in self.review['rules'] if r['contract_id']=='SYS-DELIVERY-ACCOUNTS')
        rule['retirement']['member']='accounts'
        with self.assertRaises(ValueError):projection.resolve_applicability(self.dag,self.review)

    def test_missing_source_clause_is_invalid(self):
        self.review['rules'][-1]['source_refs'][0]['provisions']=['999.999']
        with self.assertRaises(ValueError):projection.resolve_applicability(self.dag,self.review)

    def test_cycle_in_replacement_chain_is_invalid(self):
        rule=next(r for r in self.review['rules'] if r['contract_id']=='SYS-DELIVERY-DECLARATION')
        rule['replacement_contract_ids']=['CURRENT-PROD-DELIVERY-NOTES']
        for entry in rule['observable_replacements']:entry['replacement_observable_ids']=['current-prod-delivery-notes.result-1']
        with self.assertRaisesRegex(ValueError,'cycle'):projection.resolve_applicability(self.dag,self.review)

    def test_effective_dependency_inventory_cannot_omit_live_replacement(self):
        key=next(k for k,v in self.review['effective_prerequisites'].items() if v)
        self.review['effective_prerequisites'][key]=[]
        with self.assertRaises(ValueError):projection.resolve_applicability(self.dag,self.review)

    def test_duplicate_rule_is_invalid(self):
        self.review['rules'].append(copy.deepcopy(self.review['rules'][0]))
        with self.assertRaises(ValueError):projection.resolve_applicability(self.dag,self.review)

if __name__=='__main__':unittest.main()
