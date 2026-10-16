import copy
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import extend_inherited_configuration as author
import calibrate_inherited_configuration as calibrator
import certify_inherited_configuration as certification


class AuthorTests(unittest.TestCase):
    def setUp(self):
        self.cases={'cases':[]};self.bindings={'bindings':[]}
        self.projection={'nodes':[{'contract_id':author.identity(key),'scope':'inherited','observables':[
            {'observable_id':author.observable(key,suffix),'statement':suffix} for suffix in author.SUFFIXES]} for key in author.KEYS]}

    def generate(self):return author.generate(self.cases,self.projection,self.bindings)

    def test_valid_inputs_and_restore_have_single_exact_inherited_owner(self):
        result=self.generate();owned={b['assertion_id']:b for b in result['bindings']}
        for case in result['cases']:
            if not case['id'].startswith('inherited-config-valid-'):continue
            self.assertEqual(len(case['steps'][0]['environment']),1)
            self.assertEqual(case['steps'][-1]['environment'],{})
            for step in case['steps']:
                self.assertEqual(step['assertions'][0]['matcher'],{'exit':'zero','listener':'open'})
                self.assertEqual(owned[step['assertions'][0]['id']]['scope'],'inherited')
                self.assertTrue(owned[step['assertions'][0]['id']]['observable_id'].endswith('.result-1'))

    def test_all_supported_forms_have_boundary_cases(self):
        self.assertEqual({value for _,value in author.VALID['LOG_LEVEL']},{'debug','info','warn','error'})
        self.assertTrue({':1',':65535','[::]:8080','127.0.0.1:8080','[::1]:8080'}<={value for _,value in author.VALID['HTTP_ADDR']})
        self.assertTrue({'scheme','query','fragment','userinfo','encoded-path'}<=set(dict(author.INVALID['APP_BASE_URL'])))
        self.assertEqual(author.VALID['HTTP_METRICS'],[('true','true')])

    def test_scalar_secrecy_detects_escaped_passwords_and_invalid_input(self):
        predicate=author.secrecy('invalid"\\address')
        for value,expected in [('safe',False),('invalid"\\address',True)]:
            result=subprocess.run(['jq','-c',predicate],input=json.dumps({'nested':{'value':value}}),capture_output=True,text=True,check=True)
            self.assertEqual(json.loads(result.stdout),expected)
        self.assertIn('env.POSTGRES_PASSWORD',predicate)

    def test_decoded_object_keys_are_included_in_secrecy(self):
        invalid='invalid"input\\key'
        predicate=author.secrecy(invalid)
        result=subprocess.run(['jq','-c',predicate],input=json.dumps({'nested':{invalid:'ordinary'}}),capture_output=True,text=True,check=True)
        self.assertTrue(json.loads(result.stdout))

    def test_wrong_legacy_binding_is_corrected_and_diagnostics_counted(self):
        key='APP_BASE_URL';aid='core.invalid.app-base-url.exit';diag='core.invalid.app-base-url.diagnostic'
        self.cases={'cases':[{'id':'old','steps':[{'op':'startup_variant','environment':{key:'bad'},'assertions':[
            {'id':aid,'type':'process','matcher':{}}]},{'op':'log_json','assertions':[{'id':diag,'type':'json','matcher':{'predicate':'true'}}]}]}]}
        self.bindings={'bindings':[{'assertion_id':aid,'contract_id':author.identity(key),'observable_id':author.observable(key,'secrecy')},
                                   {'assertion_id':diag,'contract_id':author.identity(key),'observable_id':author.observable(key,'diagnostic')}]}
        result=self.generate();self.assertEqual(result['binding_updates'][0]['observable_id'],author.observable(key,'rejection'))
        self.assertEqual(result['assertion_updates'][0]['matcher']['json_document_count'],1)

    def test_idempotent_and_no_coverage_mutation(self):
        original=copy.deepcopy((self.cases,self.projection,self.bindings));result=self.generate()
        self.assertEqual(original,(self.cases,self.projection,self.bindings))
        self.assertTrue(result['draft_only']);self.assertTrue(all(row['certification_state']=='unverified' for row in result['audit']))
        self.cases['cases']=result['cases'];self.assertEqual(self.generate()['cases'],[])

    def test_true_only_boolean_uses_invalid_acceptance_negative(self):
        self.assertIn('base-invalid-http_metrics',calibrator.selected_cases('accepts-invalid-inherited-input'))
        self.assertNotIn(author.valid_case('HTTP_METRICS','true'),calibrator.selected_cases('rejects-valid-inherited-boundary'))


class CertificationTests(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup);self.root=Path(temporary.name).resolve()/'evaluation'
        for directory in ('config','review','positive','negative','tools'):(self.root/directory).mkdir(parents=True)
        (self.root.parent/'R').mkdir();self.source=self.root.parent/'ref-answer/customer-system';(self.source/'cmd/app').mkdir(parents=True)
        (self.source/'cmd/app/main.go').write_text('\tif invalid := validateSYSConfig(); invalid != "" {\n'+calibrator.initial.DIAGNOSTIC+'\n')
        (self.source/'cmd/app/12_sys_config.go').write_text('if !input.valid(os.Getenv(input.name)) {\n')
        (self.root/'run.sh').write_text('runner');(self.root/'tools/build_projection.py').write_text('projection')
        (self.root/'config/policy.json').write_text('{}');(self.root/'config/manifest.json').write_text('{}')
        for module,key,value in ((certification,'E',self.root),(certification.common,'E',self.root),
                                 (certification.common.gate,'EVALUATION',self.root),(author,'VALID',{'HTTP_METRICS_NAME':[('one-character','x')]})):
            mocked=patch.object(module,key,value);mocked.start();self.addCleanup(mocked.stop)
        self.key='HTTP_METRICS_NAME';self.cid=author.identity(self.key);self.aids={};cases=[];bindings=[];observables=[];reviews={}
        for suffix in author.SUFFIXES:
            oid=author.observable(self.key,suffix);statement='Complete '+suffix
            aid=author.valid_case(self.key,'one-character')+'.accepted' if suffix=='syntax' else 'inherited-test.'+suffix
            self.aids[suffix]=aid;observables.append({'id':oid,'statement':statement})
            cases.append({'id':'case-'+suffix,'steps':[{'op':'startup_variant','assertions':[{'id':aid,'matcher':{'expected':suffix}}]}]})
            bindings.append({'assertion_id':aid,'contract_id':self.cid,'observable_id':oid})
            reviews[oid]={'statement_sha256':hashlib.sha256(statement.encode()).hexdigest(),'complete':True,'assertion_ids':[aid],
                          'rationale':'Reviewed required observation','scenarios':['valid and core faulty input'],'limitations':[]}
        (self.root.parent/'R/contract-dag.yaml').write_text(json.dumps({'nodes':[{'contract_id':self.cid,'observables':observables}]}))
        (self.root/'config/cases.json').write_text(json.dumps({'cases':cases}));(self.root/'review/assertion-bindings.json').write_text(json.dumps({'bindings':bindings}))
        self.review={'contracts':{self.cid:reviews}};self.positive=self.make_run(self.root/'positive',None)
        for variant,suffix in [('rejects-valid-inherited-boundary','syntax'),('accepts-invalid-inherited-input','rejection'),
                               ('wrong-bootstrap-diagnostic','diagnostic'),('bootstrap-leaks-credentials','secrecy'),('bootstrap-leaks-database-password','secrecy')]:
            self.make_mutant(variant,suffix)

    def make_run(self,folder,failed,source=None):
        common=certification.common;folder.mkdir(parents=True,exist_ok=True)
        source=source or common.snapshot(self.source);evaluator=common.evaluator_snapshot(self.root)
        for name,value in [('candidate-source.json',source),('evaluator-source.json',evaluator)]:
            (folder/name).write_text(json.dumps(value))
        rows=[]
        for suffix,aid in self.aids.items():
            raw=folder/(suffix+'.log');raw.write_text('observed '+suffix)
            rows.append({'assertion_id':aid,'case_id':'case-'+suffix,'contract_id':self.cid,'observable_id':author.observable(self.key,suffix),
                         'matcher':{'expected':suffix},'applicable':True,'status':'FAIL' if suffix==failed else 'PASS','evidence':str(raw)})
        path=folder/'assertions.jsonl';path.write_text(''.join(json.dumps(row)+'\n' for row in rows))
        (folder/'summary.json').write_text(json.dumps({'status':'FAIL' if failed else 'PASS','build_ok':True,'transport_ok':True,'cleanup_status':0,'error':None,
            'candidate_source_unchanged':True,'candidate_source_sha256':common.source_writer_digest(source),
            'evaluator_source_unchanged':True,'evaluator_source_sha256':common.source_writer_digest(evaluator),'assertions_sha256':common.assertion_digest(rows)}))
        return path

    def make_mutant(self,variant,suffix):
        common=certification.common;folder=self.root/'negative'/variant;folder.mkdir();reference=common.snapshot(self.source)
        changed=copy.deepcopy(reference);records=[]
        for filename,before,after,helper in calibrator.edits(variant):
            original=(self.source/'cmd/app'/filename).read_text();modified=calibrator.changed_text(original,before,after,helper)
            record={'file':filename,'before':before,'after':after,'appended_helper':helper,'original_sha256':hashlib.sha256(original.encode()).hexdigest(),'mutant_sha256':hashlib.sha256(modified.encode()).hexdigest()}
            records.append(record);changed['files']['cmd/app/'+filename]=record['mutant_sha256']
        changed['tree_sha256']=hashlib.sha256(json.dumps(changed['files'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
        for name,value in [('reference-source.json',reference),('variant-source.json',changed)]: (folder/name).write_text(json.dumps(value))
        (folder/'mutation.json').write_text(json.dumps({'variant':variant,'edits':records,'selected_case_ids':calibrator.selected_cases(variant),
            'reference_tree_sha256':reference['tree_sha256'],'variant_tree_sha256':changed['tree_sha256'],
            'calibrator_sha256':common.gate.sha256(Path(calibrator.__file__)),'author_sha256':common.gate.sha256(Path(author.__file__))}))
        self.make_run(folder/'run-candidate',suffix,changed)

    def assemble(self):return certification.assemble([self.positive],[self.root/'negative'],self.review,[self.cid])

    def test_complete_current_receipts_are_required(self):
        result=self.assemble();self.assertEqual(result['pending'],{});self.assertEqual(len(result['contracts'][self.cid]['negative_evidence']),5)

    def test_changed_reference_rejects_all_old_evidence(self):
        (self.source/'delivery.txt').write_text('new file');self.assertEqual(self.assemble()['contracts'],{})

    def test_infra_error_never_certifies_negative(self):
        path=self.root/'negative/bootstrap-leaks-credentials/run-candidate/summary.json';value=json.loads(path.read_text());value['status']='INFRA_ERROR';path.write_text(json.dumps(value))
        result=self.assemble();self.assertEqual(result['contracts'],{});self.assertTrue(result['rejected_runs'])

    def test_wrong_observable_fail_cannot_certify_secrecy(self):
        folder=self.root/'negative/bootstrap-leaks-credentials';self.make_run(folder/'run-candidate','diagnostic',json.loads((folder/'variant-source.json').read_text()))
        self.assertEqual(self.assemble()['contracts'],{})

    def test_undeclared_source_mutation_rejected(self):
        path=self.root/'negative/bootstrap-leaks-credentials/variant-source.json';value=json.loads(path.read_text());value['files']['unexpected.go']='extra';path.write_text(json.dumps(value))
        self.assertEqual(self.assemble()['contracts'],{})

    def test_incomplete_semantic_review_cannot_certify(self):
        self.review['contracts'][self.cid][author.observable(self.key,'syntax')]['limitations']=['unobserved boundary'];self.assertEqual(self.assemble()['contracts'],{})

    def test_core_fault_requires_current_calibrator_and_exact_patch(self):
        path=self.root/'negative/bootstrap-leaks-credentials/mutation.json';value=json.loads(path.read_text());value['edits'][0]['after']='not the registered mutation';path.write_text(json.dumps(value))
        self.assertEqual(self.assemble()['contracts'],{})


if __name__=='__main__':unittest.main()
