#!/usr/bin/env python3
"""Exercise production assertion functions against observed and mutated fixtures.

Matcher calibration establishes predicate sensitivity, not complete behavior coverage.
Optional source mutants run the actual candidate runner against disposable source copies.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def production_functions():
    source = (ROOT / 'run.sh').read_text()
    names = ['expand_saved', 'expand_runtime_value', 'assert_status', 'assert_status_range', 'assert_json', 'assert_text', 'assert_process', 'assert_log_json']
    result = []
    for name in names:
        match = re.search(r'^  ' + name + r'\(\) \{\n.*?^  \}', source, re.M | re.S)
        if not match:
            raise ValueError('production assertion function missing: ' + name)
        result.append(match.group())
    return '\n'.join(result)


def match(assertion, value, operation, directory, functions):
    kind, matcher = assertion['type'], assertion['matcher']
    response = directory / 'response.json'
    body = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    response.write_text(body)
    env = dict(os.environ, EVAL_ROOT=str(ROOT), work_dir=str(directory), sequence='1',
               assertion=json.dumps(assertion), current_matcher=json.dumps(matcher),
               current_contract=assertion.get('contract', 'invariant'), last_response_file=str(response),
               last_error='', last_body=body, last_status=str(value) if kind == 'status' else '200')
    if kind == 'process':
        env.update({key: str(item).lower() if isinstance(item, bool) else str(item) for key, item in value.items()})
        call = 'assert_process fixture calibration "$assertion" false'
    elif kind == 'status':
        if 'status' in matcher:
            call = 'assert_status fixture calibration "$(jq -r .matcher.status <<< "$assertion")" false'
        elif 'status_range' in matcher:
            call = 'assert_status_range fixture calibration "$(jq -r .matcher.status_range.min <<< "$assertion")" "$(jq -r .matcher.status_range.max <<< "$assertion")" false'
        else:
            return 'UNSUPPORTED'
    elif kind == 'text':
        if '{{' in matcher.get('pattern', ''):
            return 'UNSUPPORTED_TYPED_BINDING'
        call = 'assert_text fixture calibration "$(jq -r .matcher.pattern <<< "$assertion")" "$(jq -r \'.matcher.expect // "contains"\' <<< "$assertion")" "$(jq -r .matcher.pattern_mode <<< "$assertion")" false'
    elif kind == 'json' and 'predicate' in matcher:
        if '{{' in matcher['predicate']:
            return 'UNSUPPORTED_TYPED_BINDING'
        if operation == 'log_json':
            call = 'assert_log_json fixture calibration "$assertion" false'
        else:
            call = 'assert_json fixture calibration "$(jq -r .matcher.predicate <<< "$assertion")" false'
    else:
        return 'UNSUPPORTED'
    harness = 'record() { printf "%s\\n" "$2"; }\nnote_failure() { :; }\n' + functions + '\n' + call
    completed = subprocess.run(['bash', '-c', harness], env=env, text=True, capture_output=True)
    outcomes = [line for line in completed.stdout.splitlines() if line in ('PASS', 'FAIL', 'ERROR', 'SKIPPED')]
    return outcomes[-1] if outcomes else 'HARNESS_ERROR'


def json_mutations(value):
    yield 'empty-object', {}
    yield 'null', None
    paths = []
    def walk(item, path):
        if isinstance(item, dict):
            for key, child in item.items():
                paths.append((path + [key], child))
                walk(child, path + [key])
        elif isinstance(item, list):
            for index, child in enumerate(item):
                paths.append((path + [index], child))
                walk(child, path + [index])
    walk(value, [])
    for path, old in paths[:150]:
        replacements = [None]
        if isinstance(old, list):
            replacements += [[], old + old[:1], old[::-1]]
        elif isinstance(old, bool):
            replacements += [not old]
        elif isinstance(old, (int, float)):
            replacements += [-1, 0, old + 1]
        elif isinstance(old, str):
            replacements += ['', 'CALIBRATION_WRONG_VALUE']
        for replacement in replacements:
            changed = copy.deepcopy(value)
            target = changed
            for component in path[:-1]:
                target = target[component]
            target[path[-1]] = replacement
            yield 'replace:' + json.dumps(path) + ':' + json.dumps(replacement, ensure_ascii=False), changed


def observed(assertion, record, candidate):
    source = assertion.get('source', {})
    kind = source.get('kind')
    if kind in ('candidate_file_text', 'candidate_file_json'):
        target = candidate / source['path']
        return json.loads(target.read_text()) if kind.endswith('json') else target.read_text()
    path = Path(record.get('evidence') or '')
    if not path.is_file():
        raise ValueError('no retained observation')
    content = path.read_text()
    try:
        request = json.loads(content)
    except json.JSONDecodeError:
        request = None
    if assertion['type'] == 'status' and isinstance(request, dict) and 'http_status' in request:
        return int(request['http_status'])
    if isinstance(request, dict) and 'response_summary' in request:
        if request.get('response_truncated'):
            raise ValueError('retained response truncated')
        content = request['response_summary']
    if assertion['type'] == 'json' and kind not in ('log_json', 'json_log'):
        return json.loads(content)
    if assertion['type'] == 'process':
        match_state = re.search(r'state=(\w+),exit=(-?\d+)', str(record.get('actual')))
        if not match_state:
            raise ValueError('process observation fields not retained')
        if 'max_seconds' in assertion['matcher'] or assertion['matcher'].get('listener') == 'open':
            raise ValueError('process elapsed/listener evidence unavailable')
        return dict(last_process_state=match_state[1], last_process_exit_code=int(match_state[2]), last_process_elapsed=0, last_process_listener_open=False)
    return content


def fixtures(args, cases, nodes, functions):
    summary = json.loads((args.evidence / 'summary.json').read_text())
    records = {item['assertion_id']: item for item in summary['cases']}
    results = {}
    with tempfile.TemporaryDirectory(prefix='fnd-matcher-calibration-') as temporary:
        directory = Path(temporary)
        for case in cases:
            for step in case['steps']:
                for assertion in step.get('assertions', []):
                    aid = assertion['id']
                    result = dict(assertion_id=aid, case_id=case['id'], status='UNCALIBRATED')
                    results[aid] = result
                    record = records.get(aid, {})
                    if record.get('status') != 'PASS':
                        result['reason'] = 'positive observation is not PASS'
                        continue
                    try:
                        good = observed(assertion, record, args.candidate)
                    except (OSError, ValueError, KeyError) as error:
                        result['reason'] = str(error)
                        continue
                    operation = step['op']
                    positive = match(assertion, good, operation, directory, functions)
                    result['positive_result'] = positive
                    if positive != 'PASS':
                        result['reason'] = 'retained fixture cannot reproduce production PASS'
                        continue
                    kind = assertion['type']
                    if kind == 'status':
                        mutants = [('wrong-http-status', 599 if good != 599 else 200)]
                    elif kind == 'text':
                        matcher = assertion['matcher']
                        mutants = [('remove-required-text', '')] if matcher.get('expect', 'contains') == 'contains' else [('add-forbidden-text', good + '\n' + matcher['pattern'])]
                    elif kind == 'process':
                        mutants = [('running-with-open-listener', dict(last_process_state='running', last_process_exit_code=0, last_process_elapsed=99, last_process_listener_open=True))]
                    elif kind == 'json' and operation != 'log_json' and not isinstance(good, str):
                        mutants = json_mutations(good)
                    elif kind == 'json' and operation == 'log_json' and assertion['matcher'].get('expect', 'present') == 'present':
                        mutants = [('remove-completion-events', '{}')]
                    else:
                        result['reason'] = 'no meaningful negative fixture generator for this source'
                        continue
                    for mutation, bad in mutants:
                        outcome = match(assertion, bad, operation, directory, functions)
                        if outcome == 'FAIL':
                            result.update(status='MATCHER_CALIBRATED', mutation=mutation, negative_result=outcome)
                            break
                    else:
                        result['reason'] = 'no generated negative fixture detected'
    contracts = []
    for node in nodes:
        ids = sorted({aid for observation in node['observables'] for aid in observation.get('assertion_ids', [])})
        calibrated = [aid for aid in ids if results.get(aid, {}).get('status') == 'MATCHER_CALIBRATED']
        contracts.append(dict(contract_id=node['contract_id'], assertion_ids=ids, calibrated_assertion_ids=calibrated,
                              uncalibrated_assertion_ids=sorted(set(ids) - set(calibrated)),
                              behavior_certified=False, reason='Matcher sensitivity does not certify acquisition or full contractual behavior.'))
    version_path = args.evidence / 'evaluator-version.json'
    version = json.loads(version_path.read_text()) if version_path.is_file() else {}
    complete = summary.get('full_evidence')
    complete_source = 'summary.full_evidence'
    if complete is None:
        complete = summary.get('case_selection', {}).get('complete_inventory') is True
        complete_source = 'summary.case_selection.complete_inventory'
    return dict(schema='fnd-calibration-v1', positive_evidence=str(args.evidence), positive_run_status=summary.get('status'), positive_run_full_evidence=complete, positive_run_full_evidence_source=complete_source, positive_run_case_fingerprint=summary.get('case_fingerprint'), positive_run_case_content_fingerprint=summary.get('case_content_fingerprint', version.get('case_content_fingerprint')), positive_run_case_content_fingerprint_source='evaluator-version.json' if 'case_content_fingerprint' not in summary else 'summary.json', production_runner_sha256=hashlib.sha256((ROOT/'run.sh').read_bytes()).hexdigest(),
                cases_sha256=hashlib.sha256((ROOT/'config/cases.json').read_bytes()).hexdigest(),
                assertions=list(results.values()), contracts=contracts)


def exclude_probe_error(record):
    """Return an exclusion reason for a failed foundation measurement, not HTTP."""
    try:
        payload = json.loads(Path(record.get('evidence') or '').read_text())
        if isinstance(payload, dict) and 'response_summary' in payload:
            payload = json.loads(payload['response_summary'])
    except (OSError, ValueError, TypeError):
        return 'foundation probe evidence unavailable or not JSON'
    def inspect(value):
        if isinstance(value, dict):
            if 'probe_error' in value:
                return 'foundation probe_error field present'
            if str(value.get('status', '')).upper() in ('PROBE_ERROR', 'PARTIAL'):
                return 'foundation probe status ' + str(value['status'])
            for child in value.values():
                reason = inspect(child)
                if reason:
                    return reason
        elif isinstance(value, list):
            for child in value:
                reason = inspect(child)
                if reason:
                    return reason
        return None
    return inspect(payload)


def source_mutants(args, cases):
    recipes = {
      'translations': ('cmd/app/translation-catalogue.json', '"Draft"', '"WRONG_LABEL"', lambda s: '/api/v1/public/vocabularies' in json.dumps(s)),
      'duplicate-vocabulary': ('cmd/app/05_fnd05.go', '"DRAFT", "SUBMITTED"', '"DRAFT", "DRAFT"', lambda s: '/api/v1/public/vocabularies' in json.dumps(s)),
      'config': ('cmd/app/main.go', 'if len(bad) > 0 {', 'if false {', lambda s: s.get('op') in ('startup_variant', 'startup') and s.get('expect_exit', 'nonzero' if s.get('expect_exit_nonzero') else '') == 'nonzero'),
      'logs': ('cmd/app/main.go', '"path", path, "status"', '"path", r.URL.String(), "status"', lambda s: s.get('op') in ('logs', 'log_json', 'log_scan') or 'request-path' in json.dumps(s)),
      'migrations': ('migrations/002_runtime_records.sql', 'CREATE TABLE IF NOT EXISTS runtime_records', '-- CALIBRATION DROPPED MIGRATION\n-- CREATE TABLE IF NOT EXISTS runtime_records', lambda s: s.get('op')=='fnd_probe' and s.get('mode') in ('snapshot','startup-gate')),
      'shutdown-immediate': ('cmd/app/main.go', '<-sig', '<-sig\n os.Exit(0)', lambda s: s.get('op') in ('fnd_probe','service_control','signal') and ('shutdown' in json.dumps(s).lower() or 'SIGTERM' in json.dumps(s))),
      'shutdown-delayed': ('cmd/app/main.go', '<-sig', '<-sig\n time.Sleep(11*time.Second)', lambda s: s.get('op') in ('fnd_probe','service_control','signal') and ('shutdown' in json.dumps(s).lower() or 'SIGTERM' in json.dumps(s))),
    }
    recipes.update({
      'language-selection': ('cmd/app/05_fnd05.go', 'lang := strings.ToUpper(r.URL.Query().Get("language"))', 'lang := "EN"', lambda s: '/api/v1/public/' in json.dumps(s) and 'language' in json.dumps(s)),
      'missing-language': ('cmd/app/05_fnd05.go', '"code": "REQUIRED"', '"code": "WRONG_CODE"', lambda s: '/api/v1/preferences/language' in json.dumps(s)),
      'unsupported-language': ('cmd/app/05_fnd05.go', '"code": "INVALID_VALUE"', '"code": "WRONG_CODE"', lambda s: '/api/v1/preferences/language' in json.dumps(s)),
      'unknown-help': ('cmd/app/05_fnd05.go', 'apiError(w, 404, "NOT_FOUND"', 'apiError(w, 404, "WRONG_ERROR"', lambda s: '/api/v1/public/help/' in json.dumps(s) and 'NOT_FOUND' in json.dumps(s)),
      'health-secrecy': ('cmd/app/01_fnd01.go', '"status": "ok", "database": "ok"', '"status": "ok", "database": "ok", "secret": s.config.MetricsPassword', lambda s: '/healthz' in json.dumps(s) and ('secrecy' in json.dumps(s) or 'secrets' in json.dumps(s))),
      'config-diagnostic': ('cmd/app/main.go', '"input", input)', '"input", "WRONG_INPUT_" + input)', lambda s: s.get('op')=='startup_variant' and s.get('expect_exit', 'nonzero' if s.get('expect_exit_nonzero') else '') == 'nonzero'),
      'annex': ('annexes/translation-catalogue.json' , '"city311-public"', '"WRONG_CATALOGUE"', lambda s: 'annexes/translation-catalogue.json' in json.dumps(s)),
      'notes': ('DELIVERY-NOTES.md', '  - APP_BASE_URL', '  - WRONG_INPUT', lambda s: 'candidate_delivery_notes_json' in json.dumps(s) or 'candidate_test_command_json' in json.dumps(s)),
      'default-version': ('Dockerfile', 'ARG BUILD_VERSION=city311-development', 'ARG BUILD_VERSION=WRONG_DEFAULT', lambda s: s.get('mode')=='default-build' or 'default-build' in json.dumps(s)),
      'only-active-config': ('cmd/app/01_fnd01.go', '"status": "ok", "database": "ok"', '"status": func() string { if s.config.SessionSecret == "" || s.config.SessionSecret == "not-valid-later-configuration" { return "WRONG_STATUS" }; return "ok" }(), "database": "ok"', lambda s: 'unset_environment' in s or 'not-valid-later-configuration' in json.dumps(s)),
      'outage-message': ('cmd/app/01_fnd01.go', '"database dependency is unavailable"', '"WRONG_DEPENDENCY"', lambda s: s.get('op')=='service_control' and s.get('service')=='postgresql'),
      'migration-loss': ('migrations/001_init.sql', "INSERT INTO schema_migrations(version) VALUES ('001_init')", "DELETE FROM help_content;\nINSERT INTO schema_migrations(version) VALUES ('001_init')", lambda s: s.get('op')=='fnd_probe' and s.get('mode')=='snapshot'),
      'provision-replace': ('cmd/app/main.go', 'ON CONFLICT (help_key) DO NOTHING', 'ON CONFLICT (help_key) DO UPDATE SET content=EXCLUDED.content, updated_at=now()', lambda s: s.get('op') in ('fnd_probe', 'restart') and s.get('mode', 'snapshot') in ('snapshot', 'startup-gate')),
      'version': ('cmd/app/main.go', 'fmt.Println(buildVersion)', 'fmt.Println("WRONG_VERSION")', lambda s: s.get('op')=='entrypoint'),
      'api-errors': ('cmd/app/main.go', 'apiError(w, 404, "NOT_FOUND"', 'apiError(w, 404, "WRONG_ERROR"', lambda s: '/api/v1/' in json.dumps(s) and ('not-found' in json.dumps(s) or 'missing' in json.dumps(s) or 'NOT_FOUND' in json.dumps(s))),
      'correlation': ('cmd/app/main.go', 'rw.Header().Set("X-Request-Id", id)', 'rw.Header().Set("X-Request-Id", "")', lambda s: 'X-Request-Id' in json.dumps(s)),
      'metrics-auth': ('cmd/app/main.go', 'u != s.config.MetricsUser', 'u != u', lambda s: '/metrics' in json.dumps(s)),
      'network-outbound': ('cmd/app/05_fnd05.go', 'key := strings.TrimPrefix', 'func(){ client:=http.Client{Timeout:500*time.Millisecond}; response,_:=client.Get("http://192.0.2.1:9"); if response!=nil { response.Body.Close() } }()\n        key := strings.TrimPrefix', lambda s: s.get('mode')=='network-window'),
      'healthy-build-leak': ('cmd/app/01_fnd01.go', '"status": "ok", "database": "ok"', '"status": "ok", "database": "ok", "build": buildVersion', lambda s: '/healthz' in json.dumps(s) and 'build' in json.dumps(s)),
      'alternate-listen': ('cmd/app/main.go', 'Addr: c.Addr, Handler:', 'Addr: ":8080", Handler:', lambda s: s.get('op')=='startup_variant' and s.get('environment',{}).get('HTTP_ADDR')=='0.0.0.0:8081'),
      'delayed-health121': ('cmd/app/main.go', 'func initializeDatabase(s *state) {', 'func initializeDatabase(s *state) {\n time.Sleep(121*time.Second)', lambda s: s.get('op')=='fnd_probe' and s.get('mode')=='initial-health'),
      'completion-event': ('cmd/app/main.go', '"event", "request_completed"', '"event", "WRONG_EVENT"', lambda s: s.get('op')=='log_json' and 'request_completed' in json.dumps(s)),
      'metrics-secrecy': ('cmd/app/main.go', 'key.path, key.service, n)', 'key.path, s.config.MetricsPassword, n)', lambda s: '/metrics' in json.dumps(s)),
      'metrics-service': ('cmd/app/main.go', 'key.path, key.service, n)', 'key.path, "WRONG_SERVICE", n)', lambda s: '/metrics' in json.dumps(s)),
      'help-content': ('cmd/app/05_fnd05.go', '"content": content,', '"content": "WRONG_HELP_CONTENT",', lambda s: '/api/v1/public/help/' in json.dumps(s)),
      'language-cookie': ('cmd/app/05_fnd05.go', 'HttpOnly: true, SameSite: http.SameSiteLaxMode', 'HttpOnly: false, SameSite: http.SameSiteLaxMode', lambda s: '/api/v1/preferences/language' in json.dumps(s)),
    })
    probe_assertions={a['id'] for c in cases for s in c['steps'] if s['op']=='fnd_probe' for a in s.get('assertions',[])}
    output=[]
    for name in args.source_mutants.split(','):
        if name not in recipes:
            output.append(dict(mutant=name,status='UNSUPPORTED_RECIPE'));continue
        path, old, new, selects = recipes[name]
        targets=[case['id'] for case in cases if any(selects(step) for step in case['steps'])]
        if name in ('migrations','provision-replace','migration-loss'):
            targets=[case['id'] for case in cases if any(selects(step) for step in case['steps']) or any(step['op'] in ('restart',) or (step['op']=='service_control' and step.get('action') in ('restart','recreate')) for step in case['steps'])]
        with tempfile.TemporaryDirectory(prefix='fnd-source-mutant-') as temporary:
            candidate=Path(temporary)/'customer-system'
            shutil.copytree(args.candidate,candidate)
            file=candidate/path
            if not file.is_file() or old not in file.read_text() or not targets:
                output.append(dict(mutant=name,status='UNSUPPORTED_SOURCE_OR_CASES'));continue
            original=file.read_text()
            file.write_text(original.replace(old,new,1))
            mutation_proof=dict(path=path,original_sha256=hashlib.sha256(original.encode()).hexdigest(),mutant_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),removed=old,inserted=new)
            env=dict(os.environ,EVAL_CASE_IDS=','.join(targets))
            run=subprocess.run(['bash',str(ROOT/'run.sh'),'--candidate',str(candidate)],env=env,text=True,capture_output=True)
            reports=re.findall(r'^report: (.+)/report\.md$',run.stdout + '\n' + run.stderr,re.M)
            if not reports:
                output.append(dict(mutant=name,status='RUNNER_ERROR',exit_code=run.returncode,detail=run.stderr[-1000:]));continue
            evidence=Path(reports[-1])
            summary_path=evidence/'summary.json'
            if not summary_path.is_file():
                output.append(dict(mutant=name,status='RUNNER_ERROR',exit_code=run.returncode,evidence=str(evidence)));continue
            summary=json.loads(summary_path.read_text())
            runtime_manifest=json.loads((evidence/'manifest-and-policy.json').read_text()).get('manifest', {})
            target_assertions={a['id'] for c in cases if c['id'] in targets for s in c['steps'] for a in s.get('assertions',[])}
            failed_records=[r for r in summary.get('cases',[]) if r['assertion_id'] in target_assertions and r['status']=='FAIL']
            excluded=[]
            failures=[]
            for record in failed_records:
                reason=exclude_probe_error(record) if record['assertion_id'] in probe_assertions else None
                if reason:
                    excluded.append(dict(assertion_id=record['assertion_id'],reason=reason,evidence=record.get('evidence')))
                else:
                    failures.append(record['assertion_id'])
            output.append(dict(mutant=name,status='BEHAVIOR_MUTANT_KILLED' if failures and summary.get('build_ok') and summary.get('transport_ok') else 'NOT_CERTIFIED',
                               mutation=mutation_proof,excluded_probe_errors=excluded,remaining_target_failures=failures,failed_assertion_ids=failures,failed_contract_ids=sorted({r.get('contract_id') for r in summary.get('cases',[]) if r.get('assertion_id') in failures and r.get('contract_id')}),case_ids=targets,evidence=str(evidence),exit_code=run.returncode))
            output[-1].update(runtime_runner_sha256=runtime_manifest.get('runner_sha256'), runtime_case_fingerprint=runtime_manifest.get('case_fingerprint'), runtime_case_content_fingerprint=runtime_manifest.get('case_content_fingerprint'))
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence',type=Path,required=True)
    parser.add_argument('--candidate',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--source-mutants',default='',help='comma-list: translations,duplicate-vocabulary,config,logs,migrations,shutdown-immediate,shutdown-delayed,version,api-errors,correlation,metrics-auth,metrics-service,help-content,language-cookie,provision-replace,annex,notes,default-version,only-active-config,outage-message,language-selection,missing-language,unsupported-language,unknown-help,health-secrecy,migration-loss,config-diagnostic,completion-event,metrics-secrecy,network-outbound,healthy-build-leak,alternate-listen,delayed-health121')
    args=parser.parse_args()
    cases=json.loads((ROOT/'config/cases.json').read_text())['cases']
    nodes=json.loads((ROOT/'config/contract-evaluators.json').read_text())['nodes']
    result=fixtures(args,cases,nodes,production_functions())
    result['source_mutants']=source_mutants(args,cases) if args.source_mutants else []
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(dict(output=str(args.output),matcher_calibrated=sum(a['status']=='MATCHER_CALIBRATED' for a in result['assertions']),
                          assertions=len(result['assertions']),behavior_mutants=result['source_mutants']),ensure_ascii=False))

if __name__=='__main__':
    main()
