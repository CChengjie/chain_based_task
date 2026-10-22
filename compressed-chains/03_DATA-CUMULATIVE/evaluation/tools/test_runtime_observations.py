import importlib.util
import json
import os
from pathlib import Path
import tempfile
import subprocess
import unittest

RUNTIME = Path(__file__).resolve().parents[1] / 'runtime'
spec = importlib.util.spec_from_file_location('sentinel_scan', RUNTIME / 'sentinel_scan.py')
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)

class SentinelTests(unittest.TestCase):
    def test_evaluator_inputs_do_not_count_as_product_leaks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'compose.json').write_text('secret-fixture-value')
            output = root / 'app.log'; output.write_text('started\n')
            result = scan.scan([{'path': str(output), 'source': 'application_log'}], {'password':'secret-fixture-value'}, root / 'public')
            self.assertEqual(result['raw_hit_count'], 0)

    def test_response_log_and_public_evidence_hits_have_safe_locations(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); evidence = root / 'public'; evidence.mkdir()
            raw = root / 'response'; raw.write_text('ok\nsecret-fixture-value\n')
            (evidence / 'report.md').write_text('secret-fixture-value\n')
            result = scan.scan([{'path':str(raw), 'source':'http_response', 'case_id':'case-a'}], {'password':'secret-fixture-value'}, evidence)
            self.assertEqual(result['raw_hit_count'], 2)
            self.assertEqual(result['hits'][0]['line'], 2)
            self.assertEqual(result['hits'][0]['case_id'], 'case-a')
            self.assertNotIn('secret-fixture-value', json.dumps(result))

    def test_no_blanket_token_response_exception(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); raw = root / 'response'; raw.write_text('{"token":"fixture-secret"}')
            result = scan.scan([{'path':str(raw), 'source':'http_response'}], {'password':'fixture-secret'}, root / 'public')
            self.assertEqual(result['raw_hit_count'], 1)

class RunnerBindingTests(unittest.TestCase):
    def test_valid_bind_addresses_include_ipv6_and_reject_invalid_ports(self):
        runner=(RUNTIME.parent/'run.sh').read_text()
        fragment='direct_image_container_port() {'+runner.split('  direct_image_container_port() {',1)[1].split('\n  # direct_image',1)[0]
        for address,expected in ((':1','1'),(':65535','65535'),('0.0.0.0:8081','8081'),
                                 ('[::]:8080','8080'),('[::1]:8080','8080'),('127.0.0.1:8080','8080')):
            with self.subTest(address=address):
                result=subprocess.run(['/bin/bash','-c',fragment+'\ndirect_image_container_port "$1"','probe',address],capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertEqual(result.stdout,expected)
        for address in (':0',':65536','[::]:0','[::1]:65536','[::]:x','[::1','remote.example:8080'):
            with self.subTest(address=address):
                result=subprocess.run(['/bin/bash','-c',fragment+'\ndirect_image_container_port "$1"','probe',address],capture_output=True,text=True)
                self.assertNotEqual(result.returncode,0)

    def test_manifest_credentials_are_redacted_before_environment_is_initialized(self):
        runner=(RUNTIME.parent/'run.sh').read_text()
        functions=runner[runner.index('redact() {'):runner.index('write_config_error() {')]
        keys=('DATABASE_URL','POSTGRES_PASSWORD','HTTP_METRICS_USERNAME','HTTP_METRICS_PASSWORD',
              'METRICS_USERNAME','METRICS_PASSWORD','SEED_STAFF_PASSWORD','SESSION_SECRET',
              'MAIL_SMTP_USERNAME','MAIL_SMTP_PASSWORD','OIDC_CLIENT_SECRET')
        values={key:'synthetic-private-'+key.lower() for key in keys}
        body={'manifest':{'runtime':{'env_defaults':{**values,'MAIL_SMTP_HOST':'smtp.city.example'}}}}
        environment={key:value for key,value in os.environ.items() if key not in keys and key!='C311_SECRET_REGISTRY_DIR'}
        result=subprocess.run(['/bin/bash','-c','EVAL_ROOT="$1"\n'+functions+'\nredact_json','probe',str(RUNTIME.parent)],
                              input=json.dumps(body),env=environment,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        parsed=json.loads(result.stdout)['manifest']['runtime']['env_defaults']
        self.assertEqual(parsed['MAIL_SMTP_HOST'],'smtp.city.example')
        for key,value in values.items():
            self.assertNotIn(value,result.stdout,key)
            self.assertEqual(parsed[key],'<REDACTED>',key)

    def test_aggregation_error_keeps_observations_cleanup_and_source_binding(self):
        runner=(RUNTIME.parent/'run.sh').read_text()
        start=runner.index('    if [[ "$aggregation_ok" != true ]]; then')
        end=runner.index('    if [[ "$DIAGNOSTIC_CASE_SELECTION"',start)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/'assertions.json').write_text('[{"assertion_id":"observed","status":"PASS","applicable":true}]')
            (root/'contracts.json').write_text('[{"contract_id":"observed-contract","status":"PASS","score":100}]')
            variables={
                'work_dir':directory,'summary_tmp':str(root/'summary.tmp'),'summary_file':str(root/'summary.json'),
                'assertion_array_file':str(root/'assertions.json'),'contract_array_file':str(root/'contracts.json'),
                'aggregation_ok':'false','aggregation_error':'synthetic evidence redaction failure',
                'first_failure':'evaluator.aggregation','first_failure_reason':'synthetic evidence redaction failure',
                'RUNNER_VERSION':'test','TASK_ID':'test','PROFILE':'candidate','role':'candidate','run_id':'test',
                'started_at':'start','completed_at':'end','candidate':'test','status_name':'CONFIG_ERROR','evidence_dir':directory,
                'pass_count':'1','failed_count':'0','applicable_count':'1','build_ok':'true','transport_ok':'true',
                'cleanup_status':'0','duration_seconds':'123','candidate_source_sha256':'candidate-hash',
                'candidate_source_unchanged':'true','evaluator_source_sha256':'evaluator-hash','evaluator_source_unchanged':'true',
                'assertion_score':'100','assertion_digest':'assertion-hash','hard_failure':'',
                'contract_coverage':'{"supported_contracts":1,"active_contracts":1,"executed_contracts":1,"passed_contracts":1}',
                'requirement_coverage':'{"supported_contracts":1,"total_requirements":1}',
                'score_breakdown':'{"inherited":{"score":100,"passed_assertions":1},"current":{"score":null}}',
                'gaps_json':'[]','metrics':'{"functional_rate":1}',
            }
            result=subprocess.run(['/bin/bash','-c',runner[start:end]],env={**os.environ,**variables},capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            summary=json.loads((root/'summary.json').read_text())
            self.assertEqual(summary['status'],'CONFIG_ERROR')
            self.assertIsNone(summary['score'])
            self.assertEqual(summary['cleanup_status'],0)
            self.assertEqual(summary['candidate_source_sha256'],'candidate-hash')
            self.assertTrue(summary['candidate_source_unchanged'])
            self.assertEqual(summary['evaluator_source_sha256'],'evaluator-hash')
            self.assertTrue(summary['evaluator_source_unchanged'])
            self.assertEqual(summary['diagnostic_assertion_score'],100)
            self.assertEqual(summary['contract_coverage']['active_contracts'],1)
            self.assertEqual(summary['contracts'][0]['contract_id'],'observed-contract')
            self.assertIsNone(summary['contracts'][0]['score'])
            self.assertEqual(summary['score_breakdown']['inherited']['passed_assertions'],1)

    def test_excluded_assertion_credentials_are_redacted(self):
        runner=(RUNTIME.parent/'run.sh').read_text()
        functions=runner[runner.index('redact() {'):runner.index('write_config_error() {')]
        start=runner.index('    jq -c --argjson selected "$DIAGNOSTIC_CASE_IDS_JSON"')
        end=runner.index('\n  fi',start)
        with tempfile.TemporaryDirectory() as directory:
            cases=Path(directory)/'cases.json'; output=Path(directory)/'assertions.jsonl'
            secret='fixture-seed-credential'
            cases.write_text(json.dumps({'cases':[{'id':'omitted','scope':'current','steps':[{'assertions':[{'id':'assertion','matcher':{'predicate':f'contains("{secret}")|not'}}]}]}]}))
            script='EVAL_ROOT="$1"; CASES_FILE="$2"; assertions_file="$3"; DIAGNOSTIC_CASE_IDS_JSON="[]"; export SEED_STAFF_PASSWORD="$4"\n'+functions+runner[start:end]
            result=subprocess.run(['/bin/bash','-c',script,'probe',str(RUNTIME.parent),str(cases),str(output),secret],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertNotIn(secret,output.read_text())
            self.assertEqual(json.loads(output.read_text())['status'],'NOT_EVALUATED')

    def test_excluded_nested_predicates_remain_valid_json_after_redaction(self):
        runner=(RUNTIME.parent/'run.sh').read_text()
        functions=runner[runner.index('redact() {'):runner.index('write_config_error() {')]
        start=runner.index('    jq -c --argjson selected "$DIAGNOSTIC_CASE_IDS_JSON"')
        end=runner.index('\n  fi',start)
        secret='fixture-seed-credential'
        predicates=['contains("postgres://synthetic-invalid-database-url")|not',
                    'contains("city311_session=") and test("HttpOnly";"i")',
                    f'contains("{secret}")|not']
        with tempfile.TemporaryDirectory() as directory:
            cases=Path(directory)/'cases.json'; output=Path(directory)/'assertions.jsonl'
            cases.write_text(json.dumps({'cases':[{'id':'omitted','scope':'current','steps':[{'assertions':[
                {'id':'assertion-'+str(index),'matcher':{'predicate':predicate}}
                for index,predicate in enumerate(predicates)]}]}]}))
            script='EVAL_ROOT="$1"; CASES_FILE="$2"; assertions_file="$3"; DIAGNOSTIC_CASE_IDS_JSON="[]"; export SEED_STAFF_PASSWORD="$4"\n'+functions+runner[start:end]
            result=subprocess.run(['/bin/bash','-c',script,'probe',str(RUNTIME.parent),str(cases),str(output),secret],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            rows=[json.loads(line) for line in output.read_text().splitlines()]
            self.assertEqual(len(rows),3)
            self.assertTrue(all(row['status']=='NOT_EVALUATED' for row in rows))
            self.assertEqual([row['matcher']['predicate'] for row in rows[:2]],predicates[:2])
            self.assertNotIn(secret,output.read_text())

    def test_response_preview_redacts_json_before_truncation(self):
        runner=(RUNTIME.parent/'run.sh').read_text()
        functions=runner[runner.index('redact() {'):runner.index('write_config_error() {')]
        request=runner.split('  http_request() {',1)[1].split('\n  run_entrypoint()',1)[0]
        start=request.index('    response_preview=')
        end=request.index('\n    jq -n --arg method',start)
        fragment=request[start:end]
        with tempfile.TemporaryDirectory() as directory:
            response=Path(directory)/'response.json'
            response.write_text(json.dumps({'padding':'a'*1000,'attachment_token':'issued-private-value','nested':{'credential':'rotated-private-value'}}))
            script='EVAL_ROOT="$1"; response_file="$2"\n'+functions+fragment+'\nprintf "%s" "$response_preview"'
            result=subprocess.run(['/bin/bash','-c',script,'probe',str(RUNTIME.parent),str(response)],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertNotIn('issued-private-value',result.stdout)
            self.assertNotIn('rotated-private-value',result.stdout)
            # Padding puts the token after the old preview boundary: also test a short payload.
            response.write_text('{"attachment_token":"issued-private-value","credential":"rotated-private-value"}')
            result=subprocess.run(['/bin/bash','-c',script,'probe',str(RUNTIME.parent),str(response)],capture_output=True,text=True)
            self.assertNotIn('issued-private-value',result.stdout)
            self.assertNotIn('rotated-private-value',result.stdout)

    def test_request_body_preserves_multipart_terminal_crlf(self):
        runner=(RUNTIME.parent/'run.sh').read_text()
        request=runner.split('  http_request() {',1)[1].split('\n  run_entrypoint()',1)[0]
        start=request.index('    body="$(jq ');end=request.index('    last_request_body_json=',start)
        body='--boundary\r\nContent-Disposition: form-data; name="file"; filename="a.txt"\r\n\r\nbytes\r\n--boundary--\r\n'
        # Exercise the actual extraction and expansion lines, with no fixtures.
        fragment=request[start:end]
        with tempfile.TemporaryDirectory() as directory:
            script='step="$1"; work_dir="$2"; body_file=\nexpand_runtime_value() { printf "%s" "$1"; }\n'+fragment+'\nprintf "%s" "$body"'
            result=subprocess.run(['/bin/bash','-c',script,'probe',json.dumps({'request':{'body':body}}),directory],capture_output=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(result.stdout,body.encode())
    def test_relation_preserves_null_but_rejects_missing_field(self):
        runner=(RUNTIME.parent/'run.sh').read_text()
        function='resolve_ref() {'+runner.split('  resolve_ref() {',1)[1].split('\n  assert_relational()',1)[0]
        if '  resolve_json_operand() {' in runner:
            function='resolve_json_operand() {'+runner.split('  resolve_json_operand() {',1)[1].split('\n  resolve_ref()',1)[0]+function
        with tempfile.TemporaryDirectory() as directory:
            response=Path(directory)/'response.json';response.write_text('{"published":null}')
            script=function+'\nlast_response_file="$1"\nresolve_ref "$2"'
            present=subprocess.run(['/bin/bash','-c',script,'probe',str(response),json.dumps({'kind':'response','path':'.published'})],capture_output=True,text=True)
            missing=subprocess.run(['/bin/bash','-c',script,'probe',str(response),json.dumps({'kind':'response','path':'.missing'})],capture_output=True,text=True)
            self.assertEqual(present.stdout.strip(),'null',present.stderr)
            self.assertEqual(missing.stdout.strip(),'')
    def test_startup_variant_empty_arrays_work_on_system_bash(self):
        runner = (RUNTIME.parent/'run.sh').read_text()
        marker = 'python3 "$EVAL_ROOT/runtime/startup_rejection.py"'
        line_start = runner.rfind('\n',0,runner.index(marker))+1
        command = runner[line_start:runner.index('        > "$output_file"',line_start)].strip().removesuffix('\\').strip()
        script = """set -eu
env_unset_args=(); env_args=()
project=probe; variant_compose_file=unused; variant_container_name=probe-startup; service=application
EVAL_ROOT=/evaluation; work_dir=/private; sequence=7; variant_probe_file=/private/receipt.json
variant_timeout=15; port=19999; MANIFEST_FILE="$1"; step='{"environment":{}}'
""" + command
        with tempfile.TemporaryDirectory() as directory:
            fake=Path(directory)/'python3';fake.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n');fake.chmod(0o700)
            manifest=Path(directory)/'manifest.json';manifest.write_text('{"health_path":"/healthz"}')
            result = subprocess.run(['/bin/bash','-c','PATH='+directory+':"$PATH"\n'+script,'probe',str(manifest)],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(result.stdout.splitlines(),[
            '/evaluation/runtime/startup_rejection.py','--compose','unused','--project','probe',
            '--service','application','--name','probe-startup','--private-dir','/private/startup-observer-7',
            '--receipt','/private/receipt.json','--environment-json','/private/startup-variant-7-overrides.json',
            '--unset-json','[]','--timeout','15','--http-url','http://127.0.0.1:19999/healthz'])

    def test_variant_logs_are_stable_across_assertions(self):
        runner = (RUNTIME.parent/'run.sh').read_text()
        log_function = runner.split('  run_log_scan() {',1)[1].split('  run_log_json()',1)[0]
        self.assertNotIn('last_variant_log_file=\n', log_function)

    def test_bound_foundation_source_exists(self):
        source = RUNTIME/'foundation/source-snapshots/C311-REF-FND/R/work-order.md'
        self.assertTrue(source.is_file())
        body = (RUNTIME/'foundation/sys-body/service_cases.py').read_text()
        self.assertNotIn('EPISODE.parent / "C311-REF-FND/R/work-order.md"', body)

    def test_city_runtime_inspection_uses_supplied_task_bundle(self):
        import sys
        sys.path.insert(0,str(RUNTIME/'foundation/sys-body'))
        try:
            import ops_cases
            self.assertTrue(ops_cases.CITY_RUNTIME.is_file())
            self.assertEqual(ops_cases.CITY_RUNTIME,RUNTIME.parents[1]/'runtime/city-services.yml')
        finally:
            sys.path.pop(0)

if __name__ == '__main__': unittest.main()
