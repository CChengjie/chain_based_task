"""Exercise the runner's actual aggregation expression, without Docker."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

RUNNER = (Path(__file__).resolve().parents[1] / 'run.sh').read_text()
START = 'contract_json="$(jq -n --slurpfile projection'
expression = RUNNER.split(START, 1)[1].split("'\n", 1)[1].split("\n    ' 2>/dev/null)", 1)[0]


def aggregate(nodes, assertions):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root/'projection.json').write_text(json.dumps({'nodes':nodes, 'topological_order':[n['contract_id'] for n in nodes]}))
        (root/'assertions.json').write_text(json.dumps(assertions))
        result = subprocess.run(['jq','-n','--slurpfile','projection',str(root/'projection.json'),
                                 '--slurpfile','assertions',str(root/'assertions.json'),'--arg','prefix','',
                                 '--argjson','valid','true',expression],capture_output=True,text=True,check=True)
        return json.loads(result.stdout)


def node(cid, coverage='active', applicability='applicable', prerequisites=None):
    return {'contract_id':cid,'scope':'delta','applicability':applicability,'coverage':coverage,'weight':1,
            'prerequisites':prerequisites or [],'effective_prerequisites':prerequisites or [],
            'observables':[{'observable_id':cid+'.o','assertion_ids':[] if applicability=='superseded' else [cid+'.a']}]}


class ApplicabilityTests(unittest.TestCase):
    def test_superseded_is_unscored_not_passed_or_failed(self):
        result = aggregate([node('old',None,'superseded')],[])[0]
        self.assertEqual(result['status'],'SUPERSEDED')
        self.assertEqual(result['observed_status'],'SUPERSEDED')
        self.assertIsNone(result['score'])

    def test_effective_dependency_replaces_historical_one(self):
        dependent=node('dependent',prerequisites=['old'])
        dependent['effective_prerequisites']=['replacement']
        nodes=[node('old',None,'superseded'),node('replacement'),dependent]
        result=aggregate(nodes,[{'assertion_id':id+'.a','status':'PASS'} for id in ['replacement','dependent']])
        self.assertEqual(result[-1]['status'],'PASS')
        self.assertEqual(result[-1]['blocked_by'],[])

    def test_failed_replacement_blocks_dependant(self):
        dependent=node('dependent',prerequisites=['old']);dependent['effective_prerequisites']=['replacement']
        result=aggregate([node('old',None,'superseded'),node('replacement'),dependent],
                         [{'assertion_id':'replacement.a','status':'FAIL'},{'assertion_id':'dependent.a','status':'PASS'}])
        self.assertEqual(result[-1]['status'],'BLOCKED')
        self.assertEqual(result[-1]['blocked_by'],['replacement'])

    def test_partial_pass_never_certifies_contract(self):
        result=aggregate([node('unverified','partial')],[{'assertion_id':'unverified.a','status':'PASS'}])[0]
        self.assertEqual(result['observed_status'],'PASS')
        self.assertEqual(result['status'],'NOT_EVALUATED')
        self.assertIsNone(result['score'])

if __name__=='__main__':unittest.main()
