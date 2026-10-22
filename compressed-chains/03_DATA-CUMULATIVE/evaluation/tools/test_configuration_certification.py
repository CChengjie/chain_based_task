import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import certify_configuration as certification


class Tests(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        self.root=Path(temporary.name).resolve()/'evaluation'
        for directory in ('config','review','positive','negative','tools'):(self.root/directory).mkdir(parents=True)
        (self.root.parent/'R').mkdir();source=self.root.parent/'ref-answer/customer-system/cmd/app';source.mkdir(parents=True)
        (source/'main.go').write_text('original source')
        (self.root/'run.sh').write_text('runner')
        (self.root/'tools/calibrate_configuration_complete.py').write_text('calibrator')
        (self.root/'tools/build_projection.py').write_text('projection')
        (self.root/'config/policy.json').write_text('{}')
        (self.root/'config/manifest.json').write_text('{}')
        (self.root/'review/data-supersession.json').write_text('{}')
        for name in ('data-certification-readiness.json','data-source-resolutions.json','data-source-manifest.json'):
            (self.root/'review'/name).write_text('{}')
        (self.root.parent/'B').mkdir();(self.root.parent/'B/current-system.md').write_text('baseline description')
        for module,key,value in ((certification,'E',self.root),(certification.gate,'EVALUATION',self.root),
                                 (certification.author,'VALID',{'SESSION_SECRET':[('32-ascii','X'*32)]})):
            mocked=patch.object(module,key,value);mocked.start();self.addCleanup(mocked.stop)
        self.cid='SYS-CONFIG-SESSION-SECRET';self.node={'contract_id':self.cid,'observables':[]}
        self.aids={};cases=[];bindings=[];reviews={}
        for suffix in ('syntax','rejection','diagnostic','secrecy'):
            oid='sys-config-session-secret.'+suffix;statement='Complete '+suffix
            aid='config-valid-session-secret-32-ascii.accepted' if suffix=='syntax' else 'configuration.'+suffix
            self.aids[suffix]=aid;self.node['observables'].append({'id':oid,'statement':statement})
            cases.append({'id':'case-'+suffix,'steps':[{'op':'startup_variant','assertions':[{'id':aid,'matcher':{'expected':suffix}}]}]})
            bindings.append({'assertion_id':aid,'contract_id':self.cid,'observable_id':oid})
            reviews[oid]={'statement_sha256':hashlib.sha256(statement.encode()).hexdigest(),'complete':True,
                          'assertion_ids':[aid],'rationale':'Reviewed scenarios','scenarios':['valid and faulty implementation'], 'limitations':[]}
        (self.root.parent/'R/contract-dag.yaml').write_text(json.dumps({'nodes':[self.node]}))
        self.write('config/cases.json',{'cases':cases});self.write('review/assertion-bindings.json',{'bindings':bindings})
        self.review={'contracts':{self.cid:reviews}}
        self.positive=self.make_run(self.root/'positive',None)
        for suffix,variant in certification.FAULTS.items():self.mutant(variant,suffix)
        self.mutant('bootstrap-leaks-invalid-input','secrecy')
        self.mutant('bootstrap-leaks-database-password','secrecy')

    def write(self,relative,value):
        (self.root/relative).write_text(json.dumps(value))

    def make_run(self,folder,failed,source=None):
        folder.mkdir(parents=True,exist_ok=True)
        if source is None and (folder.parent/'variant-source.json').exists():source=json.loads((folder.parent/'variant-source.json').read_text())
        source=source or certification.snapshot(self.root.parent/'ref-answer/customer-system')
        (folder/'candidate-source.json').write_text(json.dumps(source))
        (folder/'evaluator-source.json').write_text(json.dumps(certification.evaluator_snapshot(self.root)))
        (folder/'summary.json').write_text(json.dumps({'status':'DIAGNOSTIC_NOT_FULL_EVIDENCE','diagnostic_original_status':'FAIL' if failed else 'PASS',
             'build_ok':True,'transport_ok':True,'cleanup_status':0,'error':None,
             'candidate_source_unchanged':True,'candidate_source_sha256':certification.gate.sha256(folder/'candidate-source.json'),
             'evaluator_source_unchanged':True,'evaluator_source_sha256':certification.gate.sha256(folder/'evaluator-source.json')}))
        rows=[]
        for suffix,aid in self.aids.items():
            raw=folder/(suffix+'.log');raw.write_text('observed '+suffix)
            rows.append({'assertion_id':aid,'case_id':'case-'+suffix,'contract_id':self.cid,
                         'observable_id':'sys-config-session-secret.'+suffix,'matcher':{'expected':suffix},
                         'applicable':True,'status':'FAIL' if failed==suffix else 'PASS','evidence':str(raw)})
        path=folder/'assertions.jsonl';path.write_text(''.join(json.dumps(row)+'\n' for row in rows))
        summary=json.loads((folder/'summary.json').read_text());summary['assertions_sha256']=certification.assertion_digest(rows)
        (folder/'summary.json').write_text(json.dumps(summary));return path

    def mutant(self,variant,suffix):
        folder=self.root/'negative'/variant;folder.mkdir()
        reference=certification.snapshot(self.root.parent/'ref-answer/customer-system')
        changed=json.loads(json.dumps(reference));changed['files']['cmd/app/main.go']=hashlib.sha256(b'changed source').hexdigest()
        changed['tree_sha256']=hashlib.sha256(json.dumps(changed['files'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
        (folder/'reference-source.json').write_text(json.dumps(reference));(folder/'variant-source.json').write_text(json.dumps(changed))
        (folder/'mutation.json').write_text(json.dumps({'file':'main.go','before':'original','after':'changed',
            'original_sha256':hashlib.sha256(b'original source').hexdigest(),'mutant_sha256':changed['files']['cmd/app/main.go'],
            'reference_tree_sha256':reference['tree_sha256'],'variant_tree_sha256':changed['tree_sha256'],
            'calibrator_sha256':certification.gate.sha256(self.root/'tools/calibrate_configuration_complete.py')}))
        return self.make_run(folder/'candidate-candidate',suffix)

    def assemble(self):
        return certification.assemble([self.positive],[self.root/'negative'],self.review,[self.cid])

    def test_complete_current_receipts_and_core_faults_are_required(self):
        result=self.assemble();self.assertEqual(result['pending'],{})
        self.assertIn(self.cid,result['contracts'])
        self.assertEqual(len(result['contracts'][self.cid]['negative_evidence']),6)

    def test_missing_valid_positive_cannot_certify(self):
        rows=[json.loads(line)for line in self.positive.read_text().splitlines()]
        rows[0]['status']='NOT_EVALUATED';self.positive.write_text(''.join(json.dumps(row)+'\n'for row in rows))
        result=self.assemble();self.assertNotIn(self.cid,result['contracts'])
        self.assertTrue(any('current PASS' in reason for reason in result['pending'][self.cid]))

    def test_overall_config_error_does_not_count_as_detected_product_defect(self):
        path=self.root/'negative/bootstrap-leaks-credentials/candidate-candidate/summary.json'
        summary=json.loads(path.read_text());summary['diagnostic_original_status']='CONFIG_ERROR';path.write_text(json.dumps(summary))
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(result['rejected_runs'])

    def test_wrong_observable_failure_is_not_a_leak_detection(self):
        self.make_run(self.root/'negative/bootstrap-leaks-credentials/candidate-candidate','diagnostic')
        self.assertEqual(self.assemble()['contracts'],{})

    def test_stale_reference_mutation_is_rejected(self):
        (self.root.parent/'ref-answer/customer-system/cmd/app/main.go').write_text('changed reference')
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(any('different current reference' in message for message in result['rejected_runs']))

    def test_stale_additional_mutant_source_is_rejected(self):
        source=self.root.parent/'ref-answer/customer-system/cmd/app/helper.go';source.write_text('current helper')
        path=self.root/'negative/bootstrap-leaks-database-password/mutation.json'
        mutation=json.loads(path.read_text());mutation['additional_files']=[{'file':'helper.go','original_sha256':hashlib.sha256(b'old helper').hexdigest()}]
        path.write_text(json.dumps(mutation))
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(any('different current reference' in message for message in result['rejected_runs']))

    def test_incomplete_semantic_review_keeps_partial(self):
        self.review['contracts'][self.cid]['sys-config-session-secret.syntax']['limitations']=['unknown valid boundary']
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(any('semantic review' in reason for reason in result['pending'][self.cid]))

    def test_unrelated_candidate_file_change_invalidates_old_receipts(self):
        (self.root.parent/'ref-answer/customer-system/DELIVERY-NOTES.md').write_text('changed delivery')
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(any('different current reference source' in message for message in result['rejected_runs']))

    def test_current_probe_change_invalidates_old_receipts(self):
        (self.root/'runtime').mkdir();(self.root/'runtime/new_probe.py').write_text('different observer')
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(any('different current evaluator or probe' in message for message in result['rejected_runs']))

    def test_source_changed_during_run_is_rejected(self):
        path=self.positive.with_name('summary.json');summary=json.loads(path.read_text())
        summary['candidate_source_unchanged']=False;path.write_text(json.dumps(summary))
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(any('unchanged hash-bound whole candidate' in message for message in result['rejected_runs']))

    def test_undeclared_mutant_change_is_rejected(self):
        path=self.root/'negative/bootstrap-leaks-credentials/variant-source.json';source=json.loads(path.read_text())
        source['files']['other.go']='unexpected';path.write_text(json.dumps(source))
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(any('declared exact patch' in message for message in result['rejected_runs']))

    def test_recorded_patch_must_produce_the_recorded_mutant(self):
        path=self.root/'negative/bootstrap-leaks-credentials/mutation.json'
        mutation=json.loads(path.read_text());mutation['after']='different undisclosed change'
        path.write_text(json.dumps(mutation))
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(any('declared source edit' in message for message in result['rejected_runs']))

    def test_final_file_binding_rejects_unbound_whitespace_and_old_writer_hash(self):
        import certify_publication as publication
        with patch.object(publication,'E',self.root):
            for load in (lambda:certification.load_run(self.positive),lambda:publication.runner_source_binding(self.positive)):
                load()
                for key in ('candidate','evaluator'):
                    path=self.positive.with_name(key+'-source.json');original=path.read_bytes();summary_path=self.positive.with_name('summary.json');summary=json.loads(summary_path.read_text())
                    path.write_text(json.dumps(json.loads(original),sort_keys=True,indent=7)+'\n\n')
                    with self.assertRaises(ValueError):load()
                    summary[key+'_source_sha256']=hashlib.sha256((json.dumps(json.loads(original),sort_keys=True,indent=2)+'\n').encode()).hexdigest()
                    summary_path.write_text(json.dumps(summary))
                    with self.assertRaises(ValueError):load()
                    summary[key+'_source_sha256']=certification.gate.sha256(path);summary_path.write_text(json.dumps(summary));load()
                    path.write_bytes(original);summary[key+'_source_sha256']=certification.gate.sha256(path);summary_path.write_text(json.dumps(summary))

    def test_data_configuration_receipts_use_final_files_and_preserve_source_checks(self):
        import certify_data_configuration as data
        folder=self.root/'data';path=self.make_run(folder/'runner-candidate',None)
        source=certification.snapshot(self.root.parent/'ref-answer/customer-system')
        for name in ('reference-source.json','variant-source.json'):(folder/name).write_text(json.dumps(source))
        (folder/'mutation.json').write_text(json.dumps({'variant':'positive','calibrator_sha256':certification.gate.sha256(Path(data.calibration.__file__)),'edits':[],'variant_tree_sha256':source['tree_sha256']}))
        with patch.object(data,'E',self.root):
            data.load(folder,'positive')
            for key in ('candidate','evaluator'):
                receipt=path.with_name(key+'-source.json');before=receipt.read_bytes();summary_path=path.with_name('summary.json');summary=json.loads(summary_path.read_text())
                summary[key+'_source_sha256']=hashlib.sha256((json.dumps(json.loads(before),sort_keys=True,indent=2)+'\n').encode()).hexdigest();summary_path.write_text(json.dumps(summary))
                with self.assertRaises(ValueError):data.load(folder,'positive')
                summary[key+'_source_sha256']=certification.gate.sha256(receipt);summary_path.write_text(json.dumps(summary));data.load(folder,'positive')
                changed=json.loads(before);changed['files']['unexpected.txt']='0'*64;receipt.write_text(json.dumps(changed))
                summary[key+'_source_sha256']=certification.gate.sha256(receipt);summary_path.write_text(json.dumps(summary))
                with self.assertRaises(ValueError):data.load(folder,'positive')
                receipt.write_bytes(before);summary[key+'_source_sha256']=certification.gate.sha256(receipt);summary_path.write_text(json.dumps(summary))

    def test_source_payload_tamper_cannot_reuse_writer_digest(self):
        path=self.positive.with_name('candidate-source.json');value=json.loads(path.read_text())
        value['files']['cmd/app/main.go']='0'*64;path.write_text(json.dumps(value))
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(any('unchanged hash-bound whole candidate' in error for error in result['rejected_runs']))

    def test_rehashed_source_tamper_still_must_match_current_reference(self):
        path=self.positive.with_name('candidate-source.json');value=json.loads(path.read_text())
        value['files']['cmd/app/main.go']='0'*64;path.write_text(json.dumps(value))
        summary_path=self.positive.with_name('summary.json');summary=json.loads(summary_path.read_text())
        summary['candidate_source_sha256']=certification.gate.sha256(path);summary_path.write_text(json.dumps(summary))
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(any('different current reference source' in error for error in result['rejected_runs']))

    def test_rehashed_evaluator_tamper_still_must_match_current_probe(self):
        path=self.positive.with_name('evaluator-source.json');value=json.loads(path.read_text())
        value['files']['run.sh']='0'*64;path.write_text(json.dumps(value))
        summary_path=self.positive.with_name('summary.json');summary=json.loads(summary_path.read_text())
        summary['evaluator_source_sha256']=certification.gate.sha256(path);summary_path.write_text(json.dumps(summary))
        result=self.assemble();self.assertEqual(result['contracts'],{})
        self.assertTrue(any('different current evaluator or probe' in error for error in result['rejected_runs']))


if __name__=='__main__':unittest.main()
