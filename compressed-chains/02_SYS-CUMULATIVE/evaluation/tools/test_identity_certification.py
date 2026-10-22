"""Identity calibration must belong to the current product and City observer."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import certify_identity as identity
import certify_publication as publication


class IdentityAttestationTests(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root=Path(temporary.name).resolve()/'evaluation'
        self.folder=self.root/'calibration/positive-matrix'
        self.folder.mkdir(parents=True)
        for module,attribute in ((identity,'E'),(publication,'E'),(identity.gate,'EVALUATION')):
            location=patch.object(module,attribute,self.root)
            location.start();self.addCleanup(location.stop)
        producers=patch.object(identity.calibration,'PRODUCERS',('runtime/identity_matrix.py',))
        producers.start();self.addCleanup(producers.stop)
        self.evaluator_snapshot={'schema':'evaluator-source-v1','tree_sha256':'frozen'}
        snapshot=patch.object(identity.gate.evaluator_source,'snapshot',return_value=self.evaluator_snapshot)
        snapshot.start();self.addCleanup(snapshot.stop)
        self.file(self.folder.parent/'evaluator-source.json',json.dumps(self.evaluator_snapshot))
        self.file(self.root/'runtime/identity_matrix.py','observer')
        self.file(self.folder.parent/'executed-producers/runtime/identity_matrix.py','observer')
        self.file(self.folder.parent/'executed-calibrator.py','runner')
        self.file(self.root.parent/'runtime/compose.env','SETTING=fixture')
        self.file(self.root.parent/'ref-answer/customer-system/cmd/app/sys_federation.go','original')
        baseline=identity.tree(self.root.parent/'ref-answer/customer-system')
        runtime=identity.tree(self.root.parent/'runtime')
        self.write('reference-tree.json',baseline)
        self.write('variant-tree.json',baseline)
        self.write('runtime-tree.json',runtime)
        self.write('mutation.json',{'edits':[{'before':'','after':''}]})
        self.write('identity-matrix.json',{'schema':'sys-identity-matrix-v1','status':'PASS','checks':[]})
        for name in ('build-launch.log','cleanup.log','city-cleanup.log','network-cleanup.log'):
            self.file(self.folder/name,'completed')
        self.result={'schema':'sys-identity-calibration-v2','variant':'positive-matrix','status':'PASS','cleanup':True,
            'evaluator_source_unchanged':True,'evaluator_source_sha256':identity.gate.sha256(self.folder.parent/'evaluator-source.json'),
            'producer_files':{'runtime/identity_matrix.py':identity.gate.sha256(self.root/'runtime/identity_matrix.py')},
            'calibrator_sha256':identity.gate.sha256(self.folder.parent/'executed-calibrator.py'),
            'reference_tree_sha256':identity.tree_hash(baseline),'variant_tree_sha256':identity.tree_hash(baseline),
            'runtime_tree_sha256':identity.tree_hash(runtime),'module_path':'cmd/app/sys_federation.go',
            'original_module_sha256':hashlib.sha256(b'original').hexdigest(),'variant_module_sha256':hashlib.sha256(b'original').hexdigest(),
            'mutation_sha256':identity.gate.sha256(self.folder/'mutation.json'),
            'receipt_sha256':identity.gate.sha256(self.folder/'identity-matrix.json')}
        self.write('results.json',self.result)

    def file(self,path,value):
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(value)

    def write(self,name,value):
        self.file(self.folder/name,json.dumps(value))

    def validate(self):
        return identity.validate_calibration(self.folder/'identity-matrix.json','positive')

    def test_current_bound_execution_is_accepted(self):
        self.assertEqual(self.validate()['reference_source']['tree_sha256'],self.result['reference_tree_sha256'])

    def test_old_observer_and_city_input_are_rejected(self):
        self.file(self.root/'runtime/identity_matrix.py','changed')
        with self.assertRaisesRegex(ValueError,'producer dependencies differ'):self.validate()
        self.file(self.root/'runtime/identity_matrix.py','observer')
        self.file(self.root.parent/'runtime/compose.env','SETTING=changed')
        with self.assertRaisesRegex(ValueError,'City input tree changed'):self.validate()

    def test_receipt_tampering_and_cleanup_failure_are_rejected(self):
        self.result['cleanup']=False;self.write('results.json',self.result)
        with self.assertRaisesRegex(ValueError,'cleanup did not succeed'):self.validate()
        self.result['cleanup']=True;self.write('results.json',self.result)
        self.write('identity-matrix.json',{'status':'PASS'})
        with self.assertRaisesRegex(ValueError,'differs from executed receipt'):self.validate()

    def test_named_fault_cannot_hide_another_mutation(self):
        self.write('mutation.json',{'edits':[{'before':'original','after':'different'}]})
        self.result['mutation_sha256']=identity.gate.sha256(self.folder/'mutation.json')
        self.write('results.json',self.result)
        with self.assertRaisesRegex(ValueError,'controlled named fault'):self.validate()


if __name__=='__main__':unittest.main()
