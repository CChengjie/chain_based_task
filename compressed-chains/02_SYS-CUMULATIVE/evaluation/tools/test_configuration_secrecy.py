import copy
import json
import os
from pathlib import Path
import tempfile
import subprocess
import unittest

import extend_configuration_secrecy as author


class Tests(unittest.TestCase):
    def setUp(self):
        self.old='. as $line | [env.DATABASE_URL] | all(.[]; . as $secret | $line|tostring|contains($secret)|not)'
        self.assertion={'id':'config.secret','type':'json','matcher':{'predicate':self.old}}
        self.cases={'cases':[{'id':'config','steps':[{'assertions':[self.assertion]}]}]}
        self.bindings={'bindings':[{'assertion_id':'config.secret','contract_id':'SYS-CONFIG-SESSION-SECRET','observable_id':'sys-config-session-secret.secrecy'}]}
        self.env={**os.environ,'DATABASE_URL':'postgres://role:synthetic-only-password@postgresql/db','POSTGRES_PASSWORD':'synthetic-only-password'}

    def evaluate(self,predicate,output,absent=False):
        matched=subprocess.run(['jq','-e',predicate],input=json.dumps(output),text=True,capture_output=True,env=self.env).returncode==0
        return not matched if absent else matched

    def test_component_password_leak_fails_even_without_complete_url(self):
        output={'event':'config_invalid','unsafe':'synthetic-only-password'}
        self.assertTrue(self.evaluate(self.old,output))
        updated=author.generate(self.cases,self.bindings)['assertion_updates'][0]
        self.assertFalse(self.evaluate(updated['matcher']['predicate'],output,absent=True))

    def test_safe_diagnostic_passes_and_secrecy_is_checked_independently(self):
        updated=author.generate(self.cases,self.bindings)['assertion_updates'][0]
        predicate=updated['matcher']['predicate']
        self.assertTrue(self.evaluate(predicate,{'event':'config_invalid','input':'SESSION_SECRET'},absent=True))
        self.assertTrue(predicate.startswith('([.. | scalars | tostring] + [.. | objects | keys[]])'))

    def test_decoded_credential_and_invalid_input_with_quotes_and_backslashes(self):
        credential='component"password\\with-escape'
        invalid='invalid"input\\value'
        self.env['POSTGRES_PASSWORD']=credential
        self.cases['cases'][0]['steps'].insert(0,{'op':'startup_variant','environment':{'SESSION_SECRET':invalid}})
        predicate=author.generate(self.cases,self.bindings)['assertion_updates'][0]['matcher']['predicate']
        for value in (credential,invalid):
            self.assertFalse(self.evaluate(predicate,{'nested':{'unsafe':value}},absent=True))
        self.assertTrue(self.evaluate(predicate,{'event':'config_invalid','input':'SESSION_SECRET'},absent=True))

    def test_decoded_object_keys_cannot_hide_credentials(self):
        for credential in ('synthetic-only-password','quoted"password\\key'):
            self.env['POSTGRES_PASSWORD']=credential
            predicate=author.generate(self.cases,self.bindings)['assertion_updates'][0]['matcher']['predicate']
            self.assertFalse(self.evaluate(predicate,{'nested':{credential:'ordinary value'}},absent=True))
            self.assertTrue(self.evaluate(predicate,{'nested':{'ordinary key':'ordinary value'}},absent=True))

    def test_runner_absence_scans_every_line_and_rejects_nonjson(self):
        predicate=author.generate(self.cases,self.bindings)['assertion_updates'][0]['matcher']['predicate']
        runner=(Path(author.__file__).resolve().parents[1]/'run.sh').read_text()
        start=runner.index('  assert_log_json() {');end=runner.index('\n  }\n',start)+5
        function=runner[start:end]
        safe=json.dumps({'event':'config_invalid','input':'SESSION_SECRET'})+'\n'
        leak=json.dumps({'unsafe':'synthetic-only-password'})
        for text,expected in ((safe,'PASS'),(safe+leak+'\n','FAIL'),(safe+'unsafe=synthetic-only-password\n','FAIL'),
                              (safe+leak,'FAIL'),(safe+'unsafe=synthetic-only-password','FAIL')):
            with self.subTest(log=text), tempfile.NamedTemporaryFile(mode='w') as log:
                log.write(text);log.flush()
                script=function+\
                    '\nrecord() { printf "%s\\n" "$2"; }\nnote_failure() { :; }\n'+\
                    'current_contract=invariant; last_error=; last_response_file="$1"; assertion="$2"; assert_log_json owner inherited "$assertion" false\n'
                result=subprocess.run(['bash','-c',script,'--',log.name,json.dumps({'matcher':{'predicate':predicate,'expect':'absent'}})],
                                      capture_output=True,text=True,env=self.env,check=True)
                self.assertEqual(result.stdout.strip(),expected)

    def test_runner_accepts_complete_pretty_objects_without_hiding_other_documents(self):
        predicate=author.generate(self.cases,self.bindings)['assertion_updates'][0]['matcher']['predicate']
        runner=(Path(author.__file__).resolve().parents[1]/'run.sh').read_text()
        start=runner.index('  assert_log_json() {');end=runner.index('\n  }\n',start)+5
        function=runner[start:end]
        safe=json.dumps({'event':'config_invalid','input':'SESSION_SECRET'},indent=2)
        leak=json.dumps({'event':'config_invalid','unsafe':'synthetic-only-password'},indent=2)
        count={'predicate':'.event=="config_invalid"','json_document_count':1}
        absent={'predicate':predicate,'expect':'absent'}
        cases=(('pretty diagnostic',safe,count,'PASS'),('pretty safe',safe,absent,'PASS'),
               ('pretty leak',leak,absent,'FAIL'),('two objects',safe+'\n'+safe,count,'FAIL'),
               ('trailing garbage',safe+'\nnot-json',count,'FAIL'),
               ('trailing raw leak',safe+'\nunsafe=synthetic-only-password',absent,'FAIL'),
               ('trailing JSON leak',safe+'\n'+leak,absent,'FAIL'),
               ('array is not diagnostic object','['+safe+']',count,'FAIL'))
        for label,text,matcher,expected in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as directory:
                log=Path(directory)/'input.log';log.write_text(text)
                script=function+\
                    '\nrecord() { printf "%s\\n" "$2"; }\nnote_failure() { :; }\n'+\
                    'current_contract=invariant; last_error=; last_response_file="$1"; work_dir="$3"; assertion="$2"; assert_log_json owner inherited "$assertion" false\n'
                result=subprocess.run(['bash','-c',script,'--',str(log),json.dumps({'matcher':matcher}),directory],
                                      capture_output=True,text=True,env=self.env,check=True)
                self.assertEqual(result.stdout.strip(),expected)
                self.assertEqual(sorted(path.name for path in Path(directory).iterdir()),['input.log'])

    def test_draft_is_nonmutating_idempotent_and_scoped_to_configuration(self):
        original=copy.deepcopy((self.cases,self.bindings))
        bundle=author.generate(self.cases,self.bindings)
        self.assertEqual((self.cases,self.bindings),original)
        self.assertTrue(bundle['draft_only'])
        self.cases['cases'][0]['steps'][0]['assertions']=bundle['assertion_updates']
        self.assertEqual(author.generate(self.cases,self.bindings)['assertion_updates'],[])
        self.bindings['bindings'][0]['contract_id']='SYS-OTHER'
        self.assertEqual(author.generate(original[0],self.bindings)['assertion_updates'],[])


if __name__=='__main__':unittest.main()
