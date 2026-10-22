"""Exercise the runner's real projection jq, including rejected ownership maps."""
import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

E=Path(__file__).resolve().parents[1]
START='jq -e --arg task "$TASK_ID" --arg profile "$PROFILE" --slurpfile cases "$CASES_FILE" --slurpfile manifest "$MANIFEST_FILE" '\
      "'\n    . as $root |\n    def case_assertions:"
END="\n  ' \"$CONTRACT_EVALUATORS_FILE\" >/dev/null || return 1"


class ProjectionValidationTests(unittest.TestCase):
    def setUp(self):
        source=(E/'run.sh').read_text();start=source.index(START)
        self.program=source[start:].split("'\n",1)[1].split(END,1)[0]
        roles=['candidate','B','ref']
        self.cases={'cases':[
            {'id':'product','applies_to':roles,'steps':[{'op':'request','assertions':[{'id':'product.a'}]}]},
            {'id':'control','applies_to':roles,'steps':[{'op':'sequence','requests':[{'assertions':[{'id':'control.a'}]}]}]}]}
        self.manifest={'inherited_cases':[],'current_cases':['product'],'control_cases':['control']}
        self.projection={'schema':'c311-contract-evaluators-v4','task_id':'test','profile':'test',
            'nodes':[{'contract_id':'C','scope':'delta','weight':1,'coverage':'active','applicability':'applicable',
                'aggregation':'all_observables','prerequisites':[],'requirement_source_refs':[],
                'validation_expectations':{'ref':'PASS','B':None},'unverified_observable_ids':[],
                'observables':[{'observable_id':'C.o','statement':'Required behavior','evaluator_kind':'e2e','assertion_ids':['product.a']}]}],
            'topological_order':['C'],'reference_gaps':[],
            'controls':{'aggregation':'all','assertion_ids':['control.a','lifecycle.build'],
                'assertions':[{'assertion_id':name,'purpose':'probe','applies_to':roles} for name in ('control.a','lifecycle.build')]}}

    def validate(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for name,value in [('cases',self.cases),('manifest',self.manifest),('projection',self.projection)]:
                (root/(name+'.json')).write_text(json.dumps(value))
            result=subprocess.run(['jq','-e','--arg','task','test','--arg','profile','test',
                '--slurpfile','cases',str(root/'cases.json'),'--slurpfile','manifest',str(root/'manifest.json'),
                self.program,str(root/'projection.json')],capture_output=True,text=True,timeout=15)
            self.assertIn(result.returncode,(0,1),result.stderr)
            return result.returncode==0

    def test_valid_request_sequence_and_lifecycle_owners(self):
        self.assertTrue(self.validate())

    def test_duplicate_case_assertion_is_rejected(self):
        self.cases['cases'][0]['steps'][0]['assertions'].append({'id':'product.a'})
        self.assertFalse(self.validate())

    def test_missing_case_assertion_is_rejected(self):
        self.cases['cases'][0]['steps'][0]['assertions']=[]
        self.assertFalse(self.validate())

    def test_duplicate_projection_owner_is_rejected(self):
        node=copy.deepcopy(self.projection['nodes'][0]);node['contract_id']='D';node['observables'][0]['observable_id']='D.o'
        self.projection['nodes'].append(node);self.projection['topological_order'].append('D')
        self.assertFalse(self.validate())

    def test_product_assertion_missing_role_is_rejected(self):
        self.cases['cases'][0]['applies_to']=['candidate','ref']
        self.assertFalse(self.validate())

    def test_control_scope_and_roles_are_enforced(self):
        self.manifest['current_cases'].append('control');self.manifest['control_cases']=[]
        self.assertFalse(self.validate())
        self.manifest['current_cases']=['product'];self.manifest['control_cases']=['control']
        self.projection['controls']['assertions'][0]['applies_to']=['candidate']
        self.assertFalse(self.validate())

    def test_unknown_lifecycle_control_is_rejected(self):
        self.projection['controls']['assertion_ids'][1]='lifecycle.unknown'
        self.projection['controls']['assertions'][1]['assertion_id']='lifecycle.unknown'
        self.assertFalse(self.validate())


if __name__=='__main__':unittest.main()
