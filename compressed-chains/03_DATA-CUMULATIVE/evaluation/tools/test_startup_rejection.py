"""Regression: a process can briefly listen and still exit nonzero."""
import importlib.util
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

E = Path(__file__).resolve().parents[1]


def load_probe():
    spec = importlib.util.spec_from_file_location('startup_rejection', E/'runtime/startup_rejection.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RunnerTests(unittest.TestCase):
    def run_process_assertion(self, opened, complete, state='exited'):
        source = (E/'run.sh').read_text()
        function = source[source.index('  assert_process() {'):source.index('\n  assert_status_range() {')]
        script = function + '''
last_process_state="$1"; last_process_exit_code=7; last_process_elapsed=1
last_process_listener_open="$2"; last_process_listener_complete="$3"
current_matcher=closed
record() { printf '%s\\n' "$2"; }
note_failure() { :; }
assert_process check current '{"matcher":{"exit":"nonzero","listener":"closed"}}' false
'''
        return subprocess.run(['/bin/bash', '-c', script, 'probe', state, str(opened).lower(), str(complete).lower()], capture_output=True, text=True, check=True).stdout.strip()

    def test_transient_tcp_listener_then_exit_is_not_closed(self):
        self.assertEqual(self.run_process_assertion(True, True), 'FAIL')

    def test_missing_observer_receipt_cannot_prove_closed(self):
        self.assertEqual(self.run_process_assertion(False, False), 'ERROR')

    def test_complete_no_listener_rejection_passes(self):
        self.assertEqual(self.run_process_assertion(False, True), 'PASS')

    def test_positive_http_violation_remains_product_failure_after_deadline_kill(self):
        source=(E/'run.sh').read_text()
        start=source.index('      if [[ "$rc" -ne 0 ]] || ! jq -e \'.status=="COMPLETE"')
        end=source.index('      if [[ ! "$container_id"',start)
        fragment=source[start:end]
        with tempfile.TemporaryDirectory() as folder:
            receipt=Path(folder)/'receipt.json'
            receipt.write_text(json.dumps({'status':'COMPLETE','complete':True,'helper_cleanup':'PASS'}))
            for opened, expected in (('true','1|1'),('false','3|124')):
                script='variant_probe_file="$1"; last_process_listener_open="$2"; rc=0; container_state=timeout; process_exit_code=137; current_case=case; variant_timeout=15; failure_priority=0\n'
                script+='note_failure() { failure_priority="$1"; }\n'+fragment+'\nprintf "%s|%s" "$failure_priority" "$rc"\n'
                actual=subprocess.run(['/bin/bash','-c',script,'test',str(receipt),opened],capture_output=True,text=True,check=True)
                self.assertEqual(actual.stdout,expected)

    def test_new_helper_error_blocks_all_assertions_and_cannot_reuse_old_logs(self):
        source=(E/'run.sh').read_text()
        def function(name, next_name):
            return source[source.index('  '+name+'() {'):source.index('\n  '+next_name+'() {',source.index('  '+name+'() {'))]
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'bin').mkdir()
            (root/'compose.json').write_text('{"services":{"application":{"environment":{}}}}')
            (root/'manifest.json').write_text('{"health_path":"/healthz","runtime":{"allowed_environment_keys":[]}}')
            stub=root/'bin/python3'
            stub.write_text("""#!/bin/bash
while (($#)); do
  if [[ "$1" == --receipt ]]; then output="$2"; break; fi
  shift
done
printf '%s\n' '{"schema":"startup-rejection-v1","status":"ERROR","complete":false,"product_observed":false,"process_state":"observation_failed","process_exit_code":-1,"error":"controlled helper failure"}' > "$output"
printf '%s\n' 'private helper unit-secret-credential' >&2
exit 20
""")
            stub.chmod(0o755)
            script=r"""
work_dir="$1"; requests_dir="$1"; EVAL_ROOT="$2"; MANIFEST_FILE="$1/manifest.json"
PATH="$1/bin:$PATH"; export PATH
project=c311-eval-unit; compose_file="$1/compose.json"; sequence=7; app_service=application; current_case=current-startup; current_operation=startup_variant; port=19999
runtime_mode=compose; generated_compose=false; last_process_state=exited; last_process_exit_code=2; last_status=2; last_process_elapsed=19
last_response_file="$1/prior.log"; last_request_file="$1/prior.log"; last_variant_log_file="$1/prior.log"; last_body="prior product secret"
last_startup_rejected=true; last_process_listener_open=true; last_process_listener_complete=true; last_error=; failure_priority=0
expand_runtime_value() { printf '%s' "$1"; }
redact() { sed 's/unit-secret-credential/<REDACTED>/g'; }
docker() { printf forbidden-docker >> "$work_dir/invalid-docker-call"; return 99; }
compose_run() { [[ "$1" == stop ]]; }
record() { jq -nc --arg status "$2" --arg evidence "$last_request_file" '{status:$status,evidence:$evidence}' >> "$work_dir/rows.jsonl"; }
note_failure() { if (( $1 > failure_priority )); then failure_priority=$1; fi; }
"""
            script+='\n'+function('run_startup_variant','run_log_scan')+'\n'+function('assert_process','assert_status_range')+'\n'+function('assert_one','restart_service')+'\n'+r"""
run_startup_variant '{"environment":{},"expect_exit":"nonzero"}' || :
assert_one '{"id":"current.process","type":"process","contract":"exact","matcher":{"exit":"nonzero","listener":"closed"}}' current
assert_one '{"id":"current.stdout","type":"text","contract":"exact","source":{"kind":"process_stdout"},"matcher":{"pattern":"expected"}}' current
jq -n --arg state "$last_process_state" --arg exit "$last_process_exit_code" --arg body "$last_body" --arg variant_log "$last_variant_log_file" --arg evidence "$last_request_file" --argjson priority "$failure_priority" '{state:$state,exit:$exit,body:$body,variant_log:$variant_log,evidence:$evidence,priority:$priority}' > "$work_dir/result.json"
"""
            result=subprocess.run(['/bin/bash','-c',script,'test',str(root),str(E)],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            observed=json.loads((root/'result.json').read_text())
            rows=[json.loads(line) for line in (root/'rows.jsonl').read_text().splitlines()]
            self.assertEqual([row['status'] for row in rows],['ERROR','ERROR'])
            self.assertEqual(observed['state'],'observation_failed')
            self.assertEqual(observed['exit'],'-1')
            self.assertEqual(observed['variant_log'],'')
            self.assertEqual(observed['priority'],3)
            self.assertNotIn('prior product',observed['body'])
            self.assertNotIn('unit-secret-credential',Path(observed['evidence']).read_text())
            self.assertFalse((root/'invalid-docker-call').exists())


class LogObservationTests(unittest.TestCase):
    # Receipt fields from the actual observer launch failure, ambiguous TCP
    # control, and sustained HTTP listener control. Log assertions must depend
    # on product observation, independently of syscall attribution success.
    receipts = {'observer-failure': {'schema': 'startup-rejection-v1', 'status': 'ERROR', 'complete': False, 'listener_open': False, 'process_state': 'not_observed', 'process_exit_code': -1, 'elapsed_seconds': 0, 'product_observed': False, 'helper_cleanup': 'PASS', 'target': {'id': '26eff5cf69780d1cea71cbb4b8c165d3027fe0e0746cdbfa392ae9171e7c354f'}}, 'other-tcp': {'schema': 'startup-rejection-v1', 'status': 'ERROR', 'complete': False, 'listener_open': False, 'process_state': 'exited', 'process_exit_code': 2, 'elapsed_seconds': 0, 'product_observed': True, 'helper_cleanup': 'PASS', 'target': {'id': '4b58e00661a245b91551b54fcb2198bb1755303207fbd218bf02ab102a251e05', 'pid': 9253, 'started_at': '2026-10-19T02:41:20.706358924Z'}}, 'persistent': {'schema': 'startup-rejection-v1', 'status': 'COMPLETE', 'complete': True, 'listener_open': True, 'process_state': 'timeout', 'process_exit_code': 137, 'elapsed_seconds': 15, 'product_observed': True, 'helper_cleanup': 'PASS', 'target': {'id': '2f0c6d1289f339b98f6c637894ffb0e49c86fc2a7f1fe8d96ba68b010a356fe0', 'pid': 7375, 'started_at': '2026-10-19T02:39:39.462727836Z'}}}

    def run_receipt_logs(self, name, product):
        source=(E/'run.sh').read_text()
        def function(name, next_name):
            start=source.index('  '+name+'() {')
            return source[start:source.index('\n  '+next_name+'() {',start)]
        case=next(c for c in json.loads((E/'config/cases.json').read_text())['cases']
                  if c['id']=='data-config-gateway-sink-secret-invalid-missing')
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'bin').mkdir()
            (root/'compose.json').write_text('{"services":{"application":{"environment":{}}}}')
            (root/'manifest.json').write_text('{"health_path":"/healthz","runtime":{"allowed_environment_keys":[]}}')
            (root/'policy.json').write_text('{"hard_failure_categories":[]}')
            (root/'case.json').write_text(json.dumps(case))
            (root/'receipt.json').write_text(json.dumps(self.receipts[name]))
            (root/'product.log').write_text(product)
            stub=root/'bin/python3'
            stub.write_text("""#!/bin/bash
while (($#)); do
  if [[ "$1" == --receipt ]]; then output="$2"; break; fi
  shift
done
cp "$work_dir/receipt.json" "$output"
[[ "$(jq -r .status "$output")" == COMPLETE ]] && exit 0
exit 20
""")
            stub.chmod(0o755)
            script=r"""
work_dir="$1"; export work_dir; requests_dir="$1"; EVAL_ROOT="$2"; MANIFEST_FILE="$1/manifest.json"; POLICY_FILE="$1/policy.json"
PATH="$1/bin:$PATH"; export PATH
project=c311-eval-unit; compose_file="$1/compose.json"; sequence=7; app_service=application; current_case=data-config-gateway-sink-secret-invalid-missing; current_operation=startup_variant; port=19999
runtime_mode=compose; generated_compose=false; last_error=; failure_priority=0; cleanup_status=0
expand_runtime_value() { printf '%s' "$1"; }
redact() { cat; }
register_product_output() { :; }
docker() { case "$1" in logs) cat "$work_dir/product.log";; rm) return 0;; *) return 99;; esac; }
compose_run() { if [[ "$1" == stop ]]; then return 0; fi; printf unexpected-old-main-logs >> "$work_dir/unexpected-log-collection"; return 99; }
record() { jq -nc --arg id "$1" --arg status "$2" --arg evidence "$last_request_file" --arg reason "$6" '{id:$id,status:$status,evidence:$evidence,reason:$reason}' >> "$work_dir/rows.jsonl"; }
note_failure() { if (( $1 > failure_priority )); then failure_priority=$1; fi; }
"""
            for names in [('run_startup_variant','run_log_scan'),('run_log_scan','run_log_json'),('assert_process','assert_status_range'),('assert_log_json','resolve_log_ref'),('assert_text','assert_saved_json'),('assert_one','restart_service')]:
                script+='\n'+function(*names)+'\n'
            script+=r"""
run_startup_variant "$(jq -c '.steps[0]' "$work_dir/case.json")" || :
while IFS= read -r assertion; do assert_one "$assertion" current; done < <(jq -c '.steps[0].assertions[]' "$work_dir/case.json")
current_operation=log_json; sequence=8
run_log_scan "$(jq -c '.steps[1]' "$work_dir/case.json")" || :
while IFS= read -r assertion; do assert_one "$assertion" current; done < <(jq -c '.steps[1].assertions[]' "$work_dir/case.json")
current_operation=log_scan; sequence=9
run_log_scan '{}' || :
assert_one '{"id":"plain.secrecy","type":"text","contract":"exact","matcher":{"pattern":"secret","expect":"absent","pattern_mode":"literal"}}' current
"""
            actual=subprocess.run(['/bin/bash','-c',script,'test',str(root),str(E)],capture_output=True,text=True)
            self.assertEqual(actual.returncode,0,actual.stderr)
            rows=[json.loads(line) for line in (root/'rows.jsonl').read_text().splitlines()]
            self.assertFalse((root/'unexpected-log-collection').exists())
            return rows

    def test_new_evidence_context_clears_unobserved_startup_failure(self):
        source=(E/'run.sh').read_text()
        contexts=[('http_request','    last_variant_log_file=','    method='),
                  ('run_case','    last_variant_log_file=','    printf '),
                  ('run_startup_variant','    last_startup_observer_error=','    service=')]
        for name,start_marker,end_marker in contexts:
            with self.subTest(context=name):
                start=source.index(start_marker,source.index('  '+name+'() {'))
                fragment=source[start:source.index(end_marker,start)]
                script='last_startup_observer_error=stale; last_startup_product_observed=true; last_startup_observer_receipt=old\n'+fragment
                script+='\nprintf "%s|%s|%s" "$last_startup_observer_error" "$last_startup_product_observed" "$last_startup_observer_receipt"\n'
                result=subprocess.run(['/bin/bash','-c',script],capture_output=True,text=True,check=True)
                self.assertEqual(result.stdout,'|false|')

    def test_unexecuted_product_cannot_fail_diagnostic_or_pass_secrecy(self):
        rows=self.run_receipt_logs('observer-failure','')
        self.assertEqual([r['status'] for r in rows],['ERROR']*5)
        self.assertTrue(all(r['evidence'].endswith('startup-listener-7.json') for r in rows[2:]))
        self.assertTrue(all('observation' in r['reason'] for r in rows))

    def test_observed_product_with_unattributed_tcp_keeps_real_log_results(self):
        rows=self.run_receipt_logs('other-tcp','{"level":"error","component":"bootstrap","event":"config_invalid","input":"GATEWAY_SINK_SECRET"}\n')
        self.assertEqual([r['status'] for r in rows],['ERROR','ERROR','PASS','PASS','PASS'])

    def test_observed_sustained_listener_still_fails_missing_diagnostic(self):
        rows=self.run_receipt_logs('persistent','')
        self.assertEqual([r['status'] for r in rows],['FAIL','FAIL','FAIL','PASS','PASS'])


class TraceTests(unittest.TestCase):
    def setUp(self):
        self.probe = load_probe()

    def trace(self, extra='', code=7):
        return '100 1000.001 execve("/app", ["/app"], 0x01 /* 4 vars */) = 0 <0.001>\n'+extra+f'100 1000.050 +++ exited with {code} +++\n'

    def analyse(self, trace, **kwargs):
        return self.probe.analyse_trace(trace, target_pid=100, exit_code=7, http_addr=kwargs.pop('http_addr', '127.0.0.1:8080'), **kwargs)

    def test_public_trace_events_are_auditable_without_raw_arguments_or_endpoints(self):
        trace=self.trace('100 1000.010 bind(3<TCP:[123456]>, {sa_family=AF_INET, sin_port=htons(8080), sin_addr=inet_addr("127.0.0.1")}, 16) = 0 <0.001>\n101 1000.012 listen(15<TCP:[123456]>, 128) = 0 <0.001>\n')
        result=self.analyse(trace.replace('["/app"]','["/app", "test-secret-argv"]'))
        events=result['trace_events']
        self.assertEqual([event['type'] for event in events],['exec','bind','listen','exit'])
        self.assertEqual(events[1]['socket_identity_sha256'],events[2]['socket_identity_sha256'])
        self.assertEqual(events[2]['time'],1000.012)
        self.assertTrue(events[2]['configured_http_endpoint'])
        for secret in ('test-secret-argv','/app','127.0.0.1','8080','123456'):
            self.assertNotIn(secret,json.dumps(events))

    def test_ambiguous_probe_retains_only_safe_partial_trace_events(self):
        sink=[]
        with self.assertRaises(self.probe.ProbeError):
            self.analyse(self.trace('100 1000.012 listen(3<TCP:[127.0.0.1:9000]>, 128) = 0 <0.001>\n'),event_sink=sink)
        self.assertEqual([event['type'] for event in sink],['exec','listen','exit'])
        self.assertFalse(sink[1]['configured_http_endpoint'])
        self.assertNotIn('127.0.0.1',json.dumps(sink))

    def test_no_listen_and_short_ipv4_ipv6_child_listen(self):
        self.assertEqual(self.analyse(self.trace())['tcp_listens'], [])
        for pid, family in ((100, 'TCP'), (101, 'TCP'), (101, 'TCPv6')):
            with self.subTest(pid=pid, family=family):
                bind = '{sa_family=AF_INET, sin_port=htons(8080), sin_addr=inet_addr("127.0.0.1")}' if family == 'TCP' else '{sa_family=AF_INET6, sin6_port=htons(8080), inet_pton(AF_INET6, "::1", &sin6_addr)}'
                value = self.analyse(self.trace(f'{pid} 1000.010 bind(3<{family}:[123]>, {bind}, 16) = 0 <0.001>\n{pid} 1000.012 listen(3<{family}:[123]>, 128) = 0 <0.00001>\n'), http_addr='localhost:8080')
                self.assertTrue(value['listener_open'])
                self.assertEqual(value['tcp_listens'][0]['family'], family)

    def test_unix_listen_and_failed_tcp_listen_are_not_open(self):
        trace = self.trace('100 1000.012 listen(3<UNIX-STREAM:[123]>, 128) = 0 <0.00001>\n100 1000.014 listen(4<TCP:[124]>, 128) = -1 EBADF (Bad file descriptor) <0.001>\n')
        self.assertFalse(self.analyse(trace)['listener_open'])

    def test_missing_socket_annotation_is_probe_error(self):
        with self.assertRaises(self.probe.ProbeError):
            self.analyse(self.trace('100 1000.012 listen(3, 128) = 0 <0.001>\n'))

    def test_unfinished_listen_is_reassembled_without_fd_inference(self):
        trace = self.trace('101 1000.010 bind(3<TCP:[123]>, {sa_family=AF_INET, sin_port=htons(8080), sin_addr=inet_addr("127.0.0.1")}, 16) = 0 <0.001>\n101 1000.012 listen(3<TCP:[123]>, 128 <unfinished ...>\n100 1000.013 getpeername(3<TCP:[123]>, 0x00, [1]) = -1 ENOTCONN (Transport endpoint is not connected) <0.001>\n101 1000.014 <... listen resumed>) = 0 <0.002>\n')
        self.assertTrue(self.analyse(trace)['listener_open'])

    def test_unclosed_listen_and_truncated_target_exit_are_errors(self):
        for trace in (self.trace('100 1000.012 listen(3<TCP:[123]>, 128 <unfinished ...>\n'), self.trace().split('+++ exited')[0], self.trace(code=0)):
            with self.subTest(trace=trace), self.assertRaises(self.probe.ProbeError):
                self.analyse(trace)

    def test_other_tcp_port_and_invalid_http_addr_are_probe_gaps(self):
        trace = self.trace('100 1000.012 listen(3<TCP:[127.0.0.1:9000]>, 128) = 0 <0.001>\n')
        for http_addr in ('127.0.0.1:8080', 'invalid', ''):
            with self.subTest(http_addr=http_addr), self.assertRaises(self.probe.ProbeError):
                self.analyse(trace, http_addr=http_addr)

    def test_http_response_is_affirmative_but_cannot_contradict_empty_trace(self):
        unknown = self.trace('100 1000.012 listen(3<TCP:[127.0.0.1:9000]>, 128) = 0 <0.001>\n')
        self.assertTrue(self.analyse(unknown, http_addr='invalid', http_response_observed=True)['listener_open'])
        with self.assertRaises(self.probe.ProbeError):
            self.analyse(self.trace(), http_response_observed=True)

    def test_shared_inode_across_child_and_parent_is_resolved_without_fd_tracking(self):
        trace = self.trace('100 1000.010 bind(3<TCP:[123]>, {sa_family=AF_INET, sin_port=htons(8080), sin_addr=inet_addr("127.0.0.1")}, 16) = 0 <0.001>\n101 1000.012 listen(15<TCP:[123]>, 128) = 0 <0.001>\n')
        self.assertTrue(self.analyse(trace)['listener_open'])

    def test_execve_thread_supersession_is_supported(self):
        trace = '101 1000.001 execve("/app", ["/app"], 0x01 /* 4 vars */ <unfinished ...>\n100 1000.002 +++ superseded by execve in pid 101 +++\n100 1000.003 <... execve resumed>) = 0 <0.002>\n100 1000.050 +++ exited with 7 +++\n'
        self.assertTrue(self.analyse(trace)['exec_observed'])

    def test_ipv4_wildcard_requires_observed_dual_stack_before_ipv6_match(self):
        for option in (None, 0, 1):
            trace = '' if option is None else f'100 1000.009 setsockopt(3<TCPv6:[123]>, IPPROTO_IPV6, IPV6_V6ONLY, [{option}], 4) = 0 <0.001>\n'
            trace += '100 1000.010 bind(3<TCPv6:[123]>, {sa_family=AF_INET6, sin6_port=htons(8080), inet_pton(AF_INET6, "::", &sin6_addr)}, 28) = 0 <0.001>\n100 1000.011 listen(3<TCPv6:[123]>, 128) = 0 <0.001>\n'
            with self.subTest(option=option):
                if option == 0:
                    self.assertTrue(self.analyse(self.trace(trace), http_addr='0.0.0.0:8080')['listener_open'])
                else:
                    with self.assertRaises(self.probe.ProbeError):
                        self.analyse(self.trace(trace), http_addr='0.0.0.0:8080')

    def test_gate_failure_without_exec_is_observation_error(self):
        with self.assertRaises(self.probe.ProbeError):
            self.analyse('100 1000.001 +++ exited with 7 +++\n')

    def test_public_trace_summary_never_contains_argv_or_endpoint(self):
        result = self.analyse(self.trace('100 1000.012 listen(3<TCP:[127.0.0.1:8080]>, 128) = 0 <0.001>\n').replace('["/app"]','["/app", "secret-password"]'))
        public = json.dumps(result)
        for secret in ('secret-password', '/app', '127.0.0.1', '8080'):
            self.assertNotIn(secret, public)


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.probe = load_probe()

    def test_actual_helper_preserves_trailing_empty_argv(self):
        import ast
        source = (E/'runtime/startup-probe/observer.py').read_text()
        module = ast.parse(source)
        function = next(node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == 'decode_cmdline')
        namespace = {}
        exec(compile(ast.Module(body=[function],type_ignores=[]), '<helper-function>', 'exec'), namespace)
        decode = namespace['decode_cmdline']
        self.assertEqual(decode(b'/gate\0/app\0arg space\0\0'), ['/gate','/app','arg space',''])
        self.assertEqual(decode(b'/gate\0/app\0\0\0'), ['/gate','/app','',''])
        with self.assertRaises(ValueError):
            decode(b'/gate\0/app')

    def test_effective_argv_preserves_compose_defaults(self):
        config = {'Entrypoint': ['/app'], 'Cmd': ['serve']}
        tests = [({}, ['/app', 'serve']), ({'entrypoint': None}, ['/app', 'serve']), ({'entrypoint': []}, []), ({'command': []}, ['/app']), ({'entrypoint': ['/new']}, ['/new']), ({'entrypoint': None, 'command': ['arg space', '', '$LITERAL']}, ['/app', 'arg space', '', '$LITERAL'])]
        for app, expected in tests:
            self.assertEqual(self.probe.effective_argv(app, config), expected)

    def test_actual_product_exit_requires_matching_inspect_and_wait(self):
        self.assertEqual(self.probe.observed_exit({'Status':'exited', 'ExitCode':7}, b'7\n'), 7)
        for state, wait in (({'Status':'exited', 'ExitCode':0}, b'7'), ({'Status':'running', 'ExitCode':7}, b'7'), ({'Status':'exited', 'ExitCode':7}, b'CLI diagnostic')):
            with self.subTest(state=state, wait=wait), self.assertRaises(self.probe.ProbeError):
                self.probe.observed_exit(state, wait)

    def test_failed_helper_detach_and_missing_handshake_are_errors(self):
        events = [{'phase':'before_attach','identity':{'pid':100}}, {'phase':'attached_before_continue','identity':{'pid':100},'thread_count':4}, {'phase':'trace_closed','returncode':0}]
        self.probe.validate_trace_receipt(events, 0, 'strace: Process 100 attached with 4 threads')
        for changed, code, stderr in ((events,137,''), (events[:-1],0,''), (events,0,'strace: Process 100 detached'), ([events[0],events[-1]],0,''), (events,0,'ptrace: Operation not permitted')):
            with self.subTest(code=code, stderr=stderr), self.assertRaises(self.probe.ProbeError):
                self.probe.validate_trace_receipt(changed, code, stderr)

    def test_launch_keeps_candidate_values_as_argv_not_shell_or_compose(self):
        args = ['/app', 'arg space', '', '$VALUE', '中文', '$(bad)']
        actual = self.probe.launch_command('c311-eval-unit', Path('/private/compose.json'), 'application', 'c311-eval-unit-startup-7', '/private/gate', args, {'KEY': '$value'}, ['ABSENT'])
        self.assertEqual(actual[-len(args):], args)
        self.assertIn('KEY=$value', actual)
        self.assertIn('ABSENT', actual)
        self.assertIn('--volume', actual)
        self.assertNotIn('--rm', actual)
        self.assertNotIn('sh', actual)


class SiblingExecTests(unittest.TestCase):
    def setUp(self):
        self.probe = load_probe()

    def trace(self, syscall='execve'):
        prefix = ('execve("/app", ["/app", "private-test-argument"], 0x01 /* 4 vars */ '
                  if syscall == 'execve' else
                  'execveat(AT_FDCWD, "/app", ["/app", "private-test-argument"], 0x01 /* 4 vars */, 0 ')
        return ('101 1000.001 --- stopped by SIGSTOP ---\n'
                '100 1000.002 --- stopped by SIGSTOP ---\n'
                '100 1000.010 --- SIGCONT {si_signo=SIGCONT, si_code=SI_USER, si_pid=0, si_uid=0} ---\n'
                '100 1000.011 '+prefix+'<unfinished ...>\n'
                '101 1000.012 '+prefix+'<unfinished ...>\n'
                '101 1000.013 +++ exited with 0 +++\n'
                '100 1000.014 <... '+syscall+' resumed>) = 0 <0.003>\n'
                '100 1000.050 +++ exited with 7 +++\n')

    def analyse(self, trace, **kwargs):
        return self.probe.analyse_trace(trace, target_pid=100, exit_code=7,
                                       http_addr='127.0.0.1:8080', **kwargs)

    def assert_gap(self, trace):
        with self.assertRaises(self.probe.ProbeError):
            self.analyse(trace)


    def test_initial_gate_thread_duplicate_exec_has_safe_audit_metadata(self):
        for syscall in ('execve','execveat'):
            with self.subTest(syscall=syscall):
                observed = self.analyse(self.trace(syscall))
                self.assertTrue(observed['complete'])
                self.assertFalse(observed['listener_open'])
                event = observed['cancelled_sibling_execs'][0]
                self.assertEqual(event['pid'],101)
                self.assertEqual(event['syscall'],syscall)
                self.assertEqual(event['exit_code'],0)
                self.assertEqual(len(event['exec_prefix_sha256']),64)
                prefix = self.trace(syscall).splitlines()[4].split(' ',2)[2].split('<unfinished ...>',1)[0]
                self.assertEqual(event['exec_prefix_sha256'],hashlib.sha256(prefix.encode()).hexdigest())
                for secret in ('/app','private-test-argument','0x01','127.0.0.1','8080'):
                    self.assertNotIn(secret,json.dumps(observed))

    def test_no_initial_stop_membership_is_an_error(self):
        self.assert_gap(self.trace().replace('101 1000.001 --- stopped by SIGSTOP ---\n',''))

    def test_stop_after_gate_continue_does_not_grant_membership(self):
        trace = self.trace().replace('101 1000.001 --- stopped by SIGSTOP ---\n','')
        trace = trace.replace('100 1000.011 execve(',
                              '101 1000.0105 --- stopped by SIGSTOP ---\n100 1000.011 execve(')
        self.assert_gap(trace)

    def test_no_target_stop_or_continue_is_an_error(self):
        for trace in (self.trace().replace('100 1000.002 --- stopped by SIGSTOP ---\n',''),
                      self.trace().replace('100 1000.010 --- SIGCONT {si_signo=SIGCONT, si_code=SI_USER, si_pid=0, si_uid=0} ---\n',''),
                      self.trace().replace('100 1000.010 --- SIGCONT','101 1000.010 --- SIGCONT')):
            with self.subTest(trace=trace):
                self.assert_gap(trace)

    def test_different_argv_environment_pointer_or_syscall_is_an_error(self):
        line = self.trace().splitlines()[4]
        for modified in (line.replace('private-test-argument','different-argument'),
                         line.replace('0x01','0x02'),line.replace('execve(', 'execveat(')):
            with self.subTest(modified=modified):
                self.assert_gap(self.trace().replace(line,modified))

    def test_missing_nonzero_signalled_or_ambiguous_sibling_exit_is_an_error(self):
        old = '101 1000.013 +++ exited with 0 +++\n'
        for changed in ('',old.replace('with 0','with 2'),
                        '101 1000.013 +++ killed by SIGKILL +++\n',old+old):
            with self.subTest(changed=changed):
                self.assert_gap(self.trace().replace(old,changed))

    def test_sibling_exit_at_or_after_root_exec_success_is_an_error(self):
        for stamp in ('1000.014','1000.015'):
            with self.subTest(stamp=stamp):
                self.assert_gap(self.trace().replace('101 1000.013 +++ exited','101 '+stamp+' +++ exited'))

    def test_sibling_exit_before_start_is_an_error(self):
        self.assert_gap(self.trace().replace('101 1000.013 +++ exited','101 1000.0115 +++ exited'))

    def test_exec_before_continue_is_an_error(self):
        self.assert_gap(self.trace().replace('101 1000.012 execve','101 1000.009 execve'))
        self.assert_gap(self.trace().replace('100 1000.011 execve','100 1000.009 execve'))

    def test_incomplete_or_non_controller_continue_is_an_error(self):
        for trace in (self.trace().replace('si_code=SI_USER','si_code=SI_TKILL'),
                      self.trace().replace('si_uid=0} ---','si_uid=0}')):
            with self.subTest(trace=trace):
                self.assert_gap(trace)

    def test_root_exec_must_already_be_pending_before_sibling_exit(self):
        self.assert_gap(self.trace().replace('100 1000.011 execve','100 1000.0135 execve'))

    def test_target_pending_cannot_be_discarded(self):
        self.assert_gap(self.trace().replace('100 1000.014 <... execve resumed>) = 0 <0.003>\n',''))

    def test_no_root_exec_or_direct_non_resumed_root_exec_is_an_error(self):
        trace = self.trace()
        for changed in (trace.replace('100 1000.014 <... execve resumed>) = 0 <0.003>\n','')
                             .replace(trace.splitlines()[3]+'\n',''),
                        trace.replace(trace.splitlines()[3]+'\n','')
                             .replace('100 1000.014 <... execve resumed>) = 0 <0.003>',
                                      '100 1000.014 execve("/app", ["/app", "private-test-argument"], 0x01 /* 4 vars */) = 0 <0.003>')):
            with self.subTest(trace=changed):
                self.assert_gap(changed)

    def test_failed_root_exec_is_an_error(self):
        self.assert_gap(self.trace().replace('resumed>) = 0','resumed>) = -1 ENOENT'))

    def test_non_target_exec_cannot_authorize_cancellation(self):
        trace = self.trace().replace('100 1000.011 execve','102 1000.011 execve')
        trace = trace.replace('100 1000.014 <... execve resumed>','102 1000.014 <... execve resumed>')
        self.assert_gap(trace)

    def test_every_unfinished_network_operation_remains_an_error(self):
        for syscall in ('bind','listen','setsockopt'):
            for pid in (100,101,102):
                extra = f'{pid} 1000.0125 {syscall}(3<TCP:[123]>, 1 <unfinished ...>\n'
                with self.subTest(syscall=syscall,pid=pid):
                    self.assert_gap(self.trace().replace('101 1000.013 +++ exited',extra+'101 1000.013 +++ exited'))

    def test_transient_successful_listener_remains_affirmative(self):
        extra = ('100 1000.020 bind(3<TCP:[123]>, {sa_family=AF_INET, sin_port=htons(8080), sin_addr=inet_addr("127.0.0.1")}, 16) = 0 <0.001>\n'
                 '100 1000.022 listen(3<TCP:[123]>, 128) = 0 <0.001>\n')
        observed = self.analyse(self.trace().replace('100 1000.050 +++ exited',extra+'100 1000.050 +++ exited'))
        self.assertTrue(observed['listener_open'])
        self.assertEqual(len(observed['tcp_listens']),1)
        self.assertEqual(len(observed['cancelled_sibling_execs']),1)

    def test_target_exit_mismatch_unmatched_resume_and_truncation_are_errors(self):
        for trace in (self.trace().replace('100 1000.050 +++ exited with 7','100 1000.050 +++ exited with 0'),
                      self.trace().replace('100 1000.050 +++ exited with 7 +++\n',''),
                      self.trace()+'102 1000.060 <... execve resumed>) = 0 <0.003>\n'):
            with self.subTest(trace=trace):
                self.assert_gap(trace)


if __name__ == '__main__':
    unittest.main()
