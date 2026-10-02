#!/usr/bin/env python3
"""Calibrate selected evaluator matchers and HTTP session handling locally.

Usage: python3 calibration.py --evaluation /path/to/evaluation [--output result.json]
Requires Python 3, bash, curl, jq and Ruby with OpenSSL. It reads the selected package, starts only
loopback HTTP fixtures, and uses private temporary files. It never runs Docker,
reference code, or candidate code. A PASS is local evaluator calibration only.
"""
import argparse
import base64
import hashlib
import hmac
import http.cookies
import http.server
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import urllib.parse
from pathlib import Path


def jq_matches(predicate, value):
    result = subprocess.run(['jq', '-e', predicate], input=json.dumps(value), text=True, capture_output=True, timeout=10)
    if result.returncode not in (0, 1):
        raise RuntimeError('jq did not produce a Boolean verdict: ' + result.stderr.strip())
    return result.returncode == 0


def runner_function(runner, name):
    match = re.search(r'^  ' + re.escape(name) + r'\(\) \{\n.*?^  \}\n', runner, re.M | re.S)
    if not match:
        raise ValueError('Runner function not found: ' + name)
    return match.group(0)


def session_fixture(runner, steps, *, opaque, quoted, ignore_session=False):
    """Use the actual HTTP/capture functions; no duplicated transport code."""
    sessions, received = {}, []

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def send_json(self, value, cookies=()):
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            for cookie in cookies:
                self.send_header('Set-Cookie', cookie)
            self.end_headers()
            self.wfile.write(json.dumps(value).encode())

        def do_PATCH(self):
            language = json.loads(self.rfile.read(int(self.headers['Content-Length'])))['language']
            sid = 'CALIBRATION_OPAQUE_SESSION_' + str(len(sessions))
            sessions[sid] = language
            value = '"' + language + '"' if quoted else language
            cookies = ['city311_language=' + value + '; Path=/; HttpOnly; SameSite=Lax']
            if opaque:
                cookies.append('city311_session=' + sid + '; Path=/; HttpOnly; SameSite=Lax')
            self.send_json({'language': language}, cookies)

        def do_GET(self):
            query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
            language = query.get('language', [''])[0]
            cookie = http.cookies.SimpleCookie(self.headers.get('Cookie', ''))
            received.append(set(cookie))
            if language not in ('EN', 'ES', 'VI'):
                if ignore_session:
                    language = 'EN'
                elif opaque:
                    sid = cookie['city311_session'].value if 'city311_session' in cookie else ''
                    language = sessions.get(sid, 'EN')
                else:
                    language = cookie['city311_language'].value if 'city311_language' in cookie else 'EN'
            self.send_json({'language': language})

    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory(prefix='fde-calibration-') as tmp:
            work = Path(tmp)
            evidence = work / 'evidence'
            evidence.mkdir()
            (work / 'steps.jsonl').write_text(''.join(json.dumps(s) + '\n' for s in steps))
            # These two adapters are unrelated to the measured cookie behavior:
            # fixture requests contain no runtime placeholders or secrets.
            driver = '''#!/bin/bash
set -Eeuo pipefail
work_dir="$1"
requests_dir="$work_dir/evidence"
port="$2"
EVAL_ROOT="$work_dir"
sequence=0
last_error=
expand_runtime_value() { printf '%s' "$1"; }
redact() { cat; }
''' + runner_function(runner, 'capture_value') + '\n' + runner_function(runner, 'http_request') + '''
while IFS= read -r step <&9; do
  http_request "$step"
  jq -nc --argjson status "$last_status" --arg response "$last_response_file" '{status:$status,response:$response}' >> "$work_dir/observations.jsonl"
done 9< "$work_dir/steps.jsonl"
'''
            (work / 'driver.sh').write_text(driver)
            env = dict(os.environ, EVAL_REQUEST_TIMEOUT='3', NO_PROXY='127.0.0.1,localhost', no_proxy='127.0.0.1,localhost')
            result = subprocess.run(['bash', str(work / 'driver.sh'), str(work), str(server.server_port)], env=env, text=True, capture_output=True, timeout=120)
            if result.returncode:
                raise RuntimeError('Extracted request runner failed; exit=' + str(result.returncode))
            observations = [json.loads(line) for line in (work / 'observations.jsonl').read_text().splitlines()]
            if len(observations) != len(steps):
                raise RuntimeError('Runner did not execute every selected request')
            failed_ids, assertion_count = [], 0
            for step, observation in zip(steps, observations):
                for assertion in step['assertions']:
                    assertion_count += 1
                    source = assertion['source']
                    if assertion['type'] == 'status':
                        matched = observation['status'] == assertion['matcher']['status']
                    else:
                        source_file = work / ('save-' + source['key']) if source['kind'] == 'saved' else Path(observation['response'])
                        matched = source_file.exists() and jq_matches(assertion['matcher']['predicate'], json.loads(source_file.read_text()))
                    if not matched:
                        failed_ids.append(assertion['id'])
            return {
                'requests': len(observations),
                'assertions': assertion_count,
                'failed_assertion_ids': failed_ids,
                'both_cookies_observed': any({'city311_language', 'city311_session'} <= cookies for cookies in received),
                'fresh_request_observed': any(not cookies for cookies in received),
                'session_values_absent_from_evidence': all('CALIBRATION_OPAQUE_SESSION_' not in f.read_text() for f in evidence.iterdir()),
            }
    finally:
        server.shutdown()
        server.server_close()



def credential_fixtures(runner):
    """Exercise Ruby extracted from the selected runner against public fixtures."""
    function = runner_function(runner, 'database_snapshot_verify_password')
    ruby = re.search(r"ruby -rjson -ropenssl -rbase64 -rdigest -e '([\s\S]*)'\s*\n  \}\n", function)
    if not ruby:
        raise ValueError('Cannot extract the actual PostgreSQL verifier Ruby program')
    password, role, salt = b'Supplied-Password-41', b'city311', b'fixed-public-test-salt'
    salted = hashlib.pbkdf2_hmac('sha256', password, salt, 4096)
    encode = lambda value: base64.b64encode(value).decode('ascii')
    client_key = hmac.digest(salted, b'Client Key', 'sha256')
    scram = ('SCRAM-SHA-256$4096:' + encode(salt) + '$' +
             encode(hashlib.sha256(client_key).digest()) + ':' +
             encode(hmac.digest(salted, b'Server Key', 'sha256')))
    md5 = 'md5' + hashlib.md5(password + role).hexdigest()
    samples = [
        ('md5_correct', md5, password, True, True),
        ('md5_wrong', md5, b'wrong', True, False),
        ('scram_correct', scram, password, True, True),
        ('scram_wrong', scram, b'wrong', True, False),
        ('unset_verifier', None, password, True, False),
        ('unknown_algorithm', 'unsupported-verifier-format', password, False, None),
        ('non_ascii_scram', scram, '密码'.encode('utf-8'), False, None),
    ]
    checks = []
    for name, verifier, supplied, supported, matches in samples:
        env = dict(os.environ, C311_SQL_PASSWORD=supplied.decode('utf-8'), C311_SQL_ROLE=role.decode('ascii'))
        result = subprocess.run(['ruby', '-rjson', '-ropenssl', '-rbase64', '-rdigest', '-e', ruby.group(1)],
                                input=json.dumps({'verifier': verifier}), env=env, text=True,
                                capture_output=True, timeout=10)
        if result.returncode:
            raise RuntimeError('Extracted PostgreSQL verifier failed; exit=' + str(result.returncode))
        observed = json.loads(result.stdout)
        expected = {'supported': supported, 'matches': matches}
        actual = {key: observed.get(key) for key in expected}
        verifier_not_emitted = verifier is None or (verifier not in result.stdout and verifier not in result.stderr)
        checks.append({'id': 'postgres_credential.' + name,
                       'kind': 'actual_runner_extracted_ruby',
                       'runner_function': 'database_snapshot_verify_password',
                       'expected': expected, 'actual': actual,
                       'verifier_not_emitted': verifier_not_emitted,
                       'passed': actual == expected and verifier_not_emitted})
    return checks, hashlib.sha256(function.encode()).hexdigest()


def calibrate(evaluation):
    for command in ('bash', 'curl', 'jq', 'ruby'):
        if not shutil.which(command):
            raise RuntimeError('Required executable unavailable: ' + command)
    cases_bytes = (evaluation / 'config/cases.json').read_bytes()
    runner_bytes = (evaluation / 'run.sh').read_bytes()
    cases = json.loads(cases_bytes)['cases']
    runner = runner_bytes.decode()
    assertions = {a['id']: a for c in cases for s in c['steps'] for a in s.get('assertions', [])}
    checks = []

    def sample(check_id, assertion_id, value, expected):
        matcher = assertions[assertion_id]['matcher']
        if 'predicate' not in matcher:
            raise ValueError('Expected actual JSON matcher on ' + assertion_id)
        actual = jq_matches(matcher['predicate'], value)
        checks.append({'id': check_id, 'kind': 'actual_case_predicate', 'assertion_id': assertion_id, 'expected': expected, 'actual': actual, 'passed': actual == expected})

    metric_samples = [
        ('plain', 'c311_requests_total 1\n', True),
        ('label_decimal', 'http_requests_total{method="GET",code="200"} 1.25\n', True),
        ('trailing_comma', 'http_requests_total{method="GET",} 1\n', True),
        ('whitespace', '  process_cpu_seconds_total 1\n  \n', True),
        ('negative_timestamp', 'something_weird{problem="division by zero"} +Inf -3982045\n', True),
        ('valid_type', '# TYPE example counter\nexample 1\n', True),
        ('escaped_newline', 'example{a="abc\\ndef"} 1\n', True),
        ('empty_exposition', '', True),
        ('invalid_type', '# TYPE example banana\nexample 1\n', False),
        ('invalid_escape', 'example{a="\\q"} 1\n', False),
        ('missing_final_newline', 'example 1', False),
        ('duplicate_label', 'example{a="b",a="c"} 1\n', False),
        ('duplicate_type', '# TYPE example counter\n# TYPE example gauge\nexample 1\n', False),
        ('malformed_sample', 'oops\n', False),
    ]
    for name, value, expected in metric_samples:
        sample('metrics.' + name, 'ops.metrics.format', value, expected)
    for language in ('EN', 'ES', 'VI'):
        for assertion_id in ('prod.cookie.' + language + '.value', 'prod.session.' + language + '.set-cookie'):
            values = [
                ('plain', 'city311_language=' + language + '; Path=/; HttpOnly; SameSite=Lax', True),
                ('quoted', 'city311_language="' + language + '"; Path=/; HttpOnly; SameSite=Lax', True),
                ('wrong', 'city311_language="' + ('ES' if language == 'EN' else 'EN') + '"; Path=/', False),
                ('suffix', 'city311_language="' + language + 'x"; Path=/', False),
                ('unclosed', 'city311_language="' + language + '; Path=/', False),
            ]
            for name, value, expected in values:
                sample(assertion_id + '.' + name, assertion_id, value, expected)
    path_values = [
        ('query', 'ops.metrics-path.query-delimiter', '?'),
        ('caller_path', 'ops.metrics-path.caller-paths', 'OpsPathSentinel_83c27_1'),
        ('query_value', 'ops.metrics-path.query-values', 'OpsRouteQuery_83c27_1'),
    ]
    for name, assertion_id, marker in path_values:
        sample('path.' + name + '.spaced_label', assertion_id, 'metric{path = "/healthz' + marker + '"} 1\n', False)
        sample('path.' + name + '.comment_only', assertion_id, '# HELP metric ' + marker + '\nmetric{path="/healthz"} 1\n', True)
        sample('path.' + name + '.clean', assertion_id, 'metric{path = "/healthz"} 1\n', True)

    steps = [s for c in cases if c['id'] in ('prod-language-preferences', 'prod-language-selection') for s in c['steps']]
    if not steps or any('{{' in json.dumps(s['request']) for s in steps):
        raise ValueError('Language calibration requires concrete request cases')
    for name, opaque, quoted, ignore in [('opaque_quoted_equivalent', True, True, False), ('simple_cookie_equivalent', False, False, False), ('ignore_session_mutant', True, True, True)]:
        result = session_fixture(runner, steps, opaque=opaque, quoted=quoted, ignore_session=ignore)
        behavior_ok = any(a.startswith('prod.session.ES') for a in result['failed_assertion_ids']) if ignore else not result['failed_assertion_ids']
        passed = behavior_ok and result['fresh_request_observed'] and result['session_values_absent_from_evidence'] and (not opaque or result['both_cookies_observed'])
        checks.append({'id': 'session.' + name, 'kind': 'local_http_actual_runner_functions', 'expected': 'semantic_session_failure' if ignore else 'all_assertions_pass', 'passed': passed, **result})
    credential_checks, credential_source_hash = credential_fixtures(runner)
    checks.extend(credential_checks)
    return {
        'schema': 'fde-local-evaluator-calibration-v1',
        'evaluation': str(evaluation),
        'source_hashes': {'cases.json': hashlib.sha256(cases_bytes).hexdigest(), 'run.sh': hashlib.sha256(runner_bytes).hexdigest(), 'function:database_snapshot_verify_password': credential_source_hash},
        'scope': 'Selected actual predicates, HTTP/cookie primitives and extracted PostgreSQL credential verifier; local fixtures only.',
        'full_reference_validation': False,
        'docker_used': False,
        'limitations': ['No full candidate, reference or release run.', 'Only the named matcher boundaries, session behaviors and offline PostgreSQL credential verifier are calibrated.', 'The local HTTP fixture is not a browser E2E test; runtime placeholder expansion and evidence redaction are stubbed for these secret-free fixture requests.', 'Credential fixtures do not exercise Docker, pg_authid access or authentication routing. Non-ASCII SCRAM intentionally remains measurement-unsupported.'],
        'status': 'PASS' if all(c['passed'] for c in checks) else 'FAIL',
        'summary': {'checks': len(checks), 'passed': sum(c['passed'] for c in checks), 'failed': sum(not c['passed'] for c in checks)},
        'checks': checks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation', required=True, type=Path)
    parser.add_argument('--output', type=Path, help='Optional JSON evidence destination; stdout always receives the same JSON.')
    args = parser.parse_args()
    try:
        result = calibrate(args.evaluation.resolve())
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.TimeoutExpired) as error:
        result = {'schema': 'fde-local-evaluator-calibration-v1', 'status': 'ERROR', 'full_reference_validation': False, 'docker_used': False, 'error': str(error)}
    output = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output)
    print(output, end='')
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
