import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import certify_attachment_receipts as cert

class Tests(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        self.root=Path(temporary.name)/'evaluation';self.folder=self.root/'review/positive'
        for directory in ('review/positive','tools','runtime','config'):(self.root/directory).mkdir(parents=True,exist_ok=True)
        self.product=self.root.parent/'ref-answer/customer-system';(self.product/'cmd/app').mkdir(parents=True)
        (self.product/'cmd/app/10_sys05.go').write_text('product')
        for name in ('run.sh','runtime/attachment_receipts.py','tools/calibrate_attachment_receipts.py','tools/build_projection.py'):(self.root/name).write_text(name)
        for name in ('config/cases.json','config/policy.json','config/manifest.json','review/assertion-bindings.json'):(self.root/name).write_text('{}')
        mocked=patch.object(cert,'E',self.root);mocked.start();self.addCleanup(mocked.stop)
        source=cert.runner.snapshot(self.product);evaluator=cert.runner.evaluator_snapshot(self.root)
        self.write('reference-source.json',source);self.write('variant-source.json',source)
        self.write('evaluator-source.json',evaluator);self.write('mutation.json',{'mutation':None})
        self.write('receipt.json',{'status':'PASS','checks':[{'id':'anonymous.bearer','status':'PASS'}]})
        self.result={'schema':'sys-attachment-receipts-calibration-v1','variant':'positive','status':'PASS','cleanup':True,
          'candidate_source_unchanged':True,'evaluator_source_unchanged':True,
          'probe_sha256':cert.gate.sha256(self.root/'runtime/attachment_receipts.py'),
          'calibrator_sha256':cert.gate.sha256(self.root/'tools/calibrate_attachment_receipts.py'),
          'reference_tree_sha256':source['tree_sha256'],'variant_tree_sha256':source['tree_sha256'],
          'evaluator_source_sha256':cert.gate.sha256(self.folder/'evaluator-source.json'),
          'receipt_sha256':cert.gate.sha256(self.folder/'receipt.json')}
        self.write('results.json',self.result)

    def write(self,name,value):(self.folder/name).write_text(json.dumps(value))

    def test_current_clean_source_bound_receipt_is_accepted(self):
        self.assertEqual(cert.checked_calibration(self.folder,'positive')['status'],'PASS')

    def test_metadata_alias_variant_is_bound_to_exact_source_and_declaration(self):
        variant='positive-alternate-metadata';before,after=cert.calibrator.MUTATIONS[variant]
        (self.product/'cmd/app/10_sys05.go').write_text(before)
        capability={'schema':'city311-api-capabilities-v1','attachment_receipt_resolution':{
            'method':'POST','path':'/api/v1/portal/attachments/resolve','request_field':'attachment_token',
            'response_fields':{'id':'attachment_id','filename':'filename','media_type':'media_type','size':'size','expires_at':'expires_at'},
            'errors':{'unknown':404,'expired':404,'session_required':401,'forbidden':403}}}
        (self.product/'API-CAPABILITIES.json').write_text(json.dumps(capability))
        reference=cert.runner.snapshot(self.product);self.write('reference-source.json',reference)
        capability['attachment_receipt_resolution']['response_fields']=cert.calibrator.METADATA_ALIASES
        files={**reference['files'],'cmd/app/10_sys05.go':hashlib.sha256(after.encode()).hexdigest(),
               'API-CAPABILITIES.json':hashlib.sha256((json.dumps(capability,indent=2)+'\n').encode()).hexdigest()}
        digest=hashlib.sha256(json.dumps(files,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        self.write('variant-source.json',{'schema':'candidate-source-v1','files':files,'tree_sha256':digest})
        self.write('mutation.json',{'mutation':[before,after]})
        self.write('results.json',{**self.result,'variant':variant,'reference_tree_sha256':reference['tree_sha256'],'variant_tree_sha256':digest})
        self.assertEqual(cert.checked_calibration(self.folder,variant)['status'],'PASS')
        files['API-CAPABILITIES.json']=hashlib.sha256(b'undeclared mapping').hexdigest()
        self.write('variant-source.json',{'schema':'candidate-source-v1','files':files,'tree_sha256':digest})
        with self.assertRaisesRegex(ValueError,'undeclared change'):cert.checked_calibration(self.folder,variant)

    def test_unchanged_or_cleanup_false_cannot_certify(self):
        for key in ('cleanup','candidate_source_unchanged','evaluator_source_unchanged'):
            self.write('results.json',{**self.result,key:False})
            with self.assertRaisesRegex(ValueError,'incomplete'):cert.checked_calibration(self.folder,'positive')

    def test_unrelated_product_file_change_is_stale(self):
        (self.product/'DELIVERY-NOTES.md').write_text('new')
        with self.assertRaisesRegex(ValueError,'reference tree'):cert.checked_calibration(self.folder,'positive')

    def test_probe_or_evaluator_change_is_stale(self):
        (self.root/'run.sh').write_text('different runner')
        with self.assertRaisesRegex(ValueError,'evaluator snapshot'):cert.checked_calibration(self.folder,'positive')
        (self.root/'runtime/attachment_receipts.py').write_text('different probe')
        with self.assertRaisesRegex(ValueError,'producer or probe'):cert.checked_calibration(self.folder,'positive')

    def test_changed_observation_cannot_reuse_old_result(self):
        self.write('receipt.json',{'status':'PASS','checks':[]})
        with self.assertRaisesRegex(ValueError,'not bound'):cert.checked_calibration(self.folder,'positive')

    def test_undeclared_mutation_cannot_certify(self):
        self.write('mutation.json',{'mutation':['x','y']})
        with self.assertRaisesRegex(ValueError,'controlled defect'):cert.checked_calibration(self.folder,'positive')

    def test_observation_gap_cannot_certify_even_with_refreshed_receipt_hash(self):
        self.write('receipt.json',{'status':'PASS','checks':[{'id':'anonymous.bearer','status':'NOT_RUN'}]})
        self.result['receipt_sha256']=cert.gate.sha256(self.folder/'receipt.json');self.write('results.json',self.result)
        with self.assertRaisesRegex(ValueError,'unexplained skip'):cert.checked_calibration(self.folder,'positive')

if __name__=='__main__':unittest.main()
