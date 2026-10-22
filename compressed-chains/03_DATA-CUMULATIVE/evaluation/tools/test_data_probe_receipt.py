import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'tools'))
spec=importlib.util.spec_from_file_location('data_projection_receipts',E/'tools/build_projection.py')
projection=importlib.util.module_from_spec(spec);spec.loader.exec_module(projection)
import data_probe
import extend_data_cases


class DataProbeReceiptTests(unittest.TestCase):
    def setUp(self):
        self.step={'op':'data_probe','group':'gateway'}
        self.plan=data_probe.planned_checks('gateway')
        self.definition=next(row for row in self.plan if row['id']=='gateway.session.platform.admin')
        self.oid=self.definition['observable_id']
        source={'task_id':'03_DATA-CUMULATIVE','work_order_sha256':projection.sha256(E.parent/'R/work-order.md'),
                'behavior_sha256':projection.sha256(E.parent/'R/acceptance-behavior.md'),
                'integration_boundary_sha256':projection.sha256(E.parent/'annexes/integration-boundary.md')}
        self.assertion={'matcher':{'predicate':extend_data_cases.predicate('gateway',self.definition,self.plan,source)}}
        self.receipt={'schema':'data-behavior-probe-v1','group':'gateway','status':'PASS',
            'checks':[{**row,'status':'PASS'} for row in self.plan], 'coverage_gaps':[],
            'groups':{'gateway':{'completed':True}}, 'source_binding':source}

    def validate(self,receipt=None,kind='positive'):
        projection.check_probe_receipt(receipt or self.receipt,self.step,self.assertion,kind,self.oid)

    def gap(self,ids):
        self.receipt['status']='PARTIAL'
        self.receipt['coverage_gaps']=[{'group':'gateway','observable_ids':ids,'reason':'Bounded observation remains absent.'}]

    def test_current_data_receipt_satisfies_exact_named_checks(self):self.validate()

    def test_actual_probe_producer_preserves_certification_identity(self):
        producer=data_probe.Probe('http://127.0.0.1:8080',{})
        producer.group=producer.requested_group='gateway'
        producer.groups['gateway']={'completed':True}
        for name,observables in data_probe.CHECKS.items():
            if name.startswith('gateway.'):
                producer.check(name.removeprefix('gateway.'),observables,True,'controlled observer unit fixture')
        self.validate(producer.receipt())

    def test_old_source_or_different_group_or_missing_check_cannot_certify(self):
        mutations=[lambda r:r['source_binding'].update(task_id='02_SYS-CUMULATIVE'),lambda r:r.update(group='sink'),lambda r:r.update(checks=[]),
            lambda r:r['checks'].append(r['checks'][0]), lambda r:r['groups']['gateway'].update(completed=False),
            lambda r:r['checks'][0].update(status='FAIL'), lambda r:r['checks'][0].update(observable_id=self.oid)]
        for mutate in mutations:
            receipt=copy.deepcopy(self.receipt);mutate(receipt)
            with self.assertRaises(ValueError):self.validate(receipt)

    def test_probe_error_and_missing_negative_are_not_detected_defects(self):
        for status in ('INFRA_ERROR','UNSUPPORTED','PASS'):
            receipt=copy.deepcopy(self.receipt);receipt['status']=status
            with self.assertRaises(ValueError):self.validate(receipt,'negative')
        self.receipt['status']='FAIL'
        next(row for row in self.receipt['checks'] if row['id']==self.definition['id'])['status']='FAIL'
        self.validate(kind='negative')

    def matches(self, receipt=None):
        result=subprocess.run(['jq','-e',self.assertion['matcher']['predicate']],
                              input=json.dumps(receipt or self.receipt),text=True,capture_output=True)
        self.assertIn(result.returncode,(0,1),result.stderr)
        return result.returncode==0

    def test_independent_business_failure_does_not_fail_other_assertions(self):
        other=next(row for row in self.receipt['checks']
                   if row['id']!=self.definition['id'] and row['observable_id']!='CONTROL')
        other['status']='FAIL';self.receipt['status']='FAIL'
        self.assertTrue(self.matches())
        self.validate()
        with self.assertRaises(ValueError):self.validate(kind='negative')
        next(row for row in self.receipt['checks'] if row['id']==self.definition['id'])['status']='FAIL'
        self.assertFalse(self.matches())
        with self.assertRaises(ValueError):self.validate()
        self.validate(kind='negative')

    def test_runtime_predicate_rejects_incomplete_controls_and_infrastructure(self):
        control=next(row['id'] for row in self.plan if row['observable_id']=='CONTROL')
        mutations=[lambda r:r['groups']['gateway'].update(completed=False),
                   lambda r:r['checks'].pop(),
                   lambda r:next(row for row in r['checks'] if row['id']==control).update(status='FAIL'),
                   lambda r:next(row for row in r['checks'] if row['id']==control).update(status='FAIL',observable_id=self.oid)]
        mutations.extend(lambda r,status=status:r.update(status=status)
                         for status in ('INFRA_ERROR','UNSUPPORTED','RUNNING','pass'))
        for mutate in mutations:
            receipt=copy.deepcopy(self.receipt);mutate(receipt)
            self.assertFalse(self.matches(receipt))
            with self.assertRaises(ValueError):self.validate(receipt)

    def test_unrelated_known_gap_allows_only_fully_observed_target(self):
        self.gap(['data-served-roots.8-4'])
        self.validate()
        next(row for row in self.receipt['checks'] if row['id']==self.definition['id'])['status']='BLOCKED'
        with self.assertRaises(ValueError):self.validate()

    def test_related_control_unknown_and_malformed_gaps_block(self):
        for ids in ([self.oid],['CONTROL'],['unknown.observable'],[],[self.oid,self.oid]):
            self.gap(ids)
            with self.assertRaises(ValueError):self.validate()
        for gap in ({'reason':'unscoped'},{'group':'unknown','observable_ids':['data-served-roots.8-4'],'reason':'unknown group'},
                    {'group':'gateway','observable_ids':['data-served-roots.8-4'],'reason':''}):
            self.receipt['coverage_gaps']=[gap]
            with self.assertRaises(ValueError):self.validate()
        self.receipt['coverage_gaps']=[]
        with self.assertRaises(ValueError):self.validate()

    def test_modified_predicate_or_check_ownership_cannot_certify(self):
        self.assertion['matcher']['predicate']+=' or true'
        with self.assertRaises(ValueError):self.validate()

    def test_sequence_inventory_is_flattened(self):
        cases=[{'id':'one','steps':[{'op':'sequence','requests':[{'request':{'path':'/'},'assertions':[{'id':'a'}]}]}]}]
        self.assertEqual([a['id'] for _,_,a in projection.case_assertions(cases)],['a'])

if __name__=='__main__':unittest.main()
