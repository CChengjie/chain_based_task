#!/usr/bin/env python3
"""Strict, owned startup rejection probe. Raw trace and command logs stay private."""
import argparse
import hashlib
import http.client
import ipaddress
import json
import os
from pathlib import Path
import re
import shlex
import signal
import subprocess
import time
from urllib.parse import urlsplit


class ProbeError(RuntimeError):
    pass


def effective_argv(app, config):
    def argv(value):
        result = shlex.split(value) if isinstance(value, str) else value or []
        if not isinstance(result, list) or any(not isinstance(v, str) or '\0' in v for v in result):
            raise ProbeError('unsupported effective application argv')
        return result
    entry = argv(app.get('entrypoint') if app.get('entrypoint') is not None else config.get('Entrypoint'))
    cmd = argv(app.get('command') if app.get('command') is not None else None if app.get('entrypoint') is not None else config.get('Cmd'))
    return entry + cmd


def launch_command(project, compose, service, name, gate, args, environment, unset):
    result = ['docker', 'compose', '--project-name', project, '--file', str(compose),
              'run', '-d', '--name', name, '--service-ports', '--no-deps',
              '--volume', str(gate)+':/evaluation-gate:ro', '--entrypoint', '/evaluation-gate/gate']
    for key in unset:
        result += ['-e', key]
    for key, value in environment.items():
        result += ['-e', key+'='+str(value)]
    return result + [service] + args


def configured_endpoint(value):
    if not isinstance(value, str):
        return None
    match = re.fullmatch(r'(?:\[([^]]+)\]|([^:]*)):(\d+)', value)
    if not match:
        return None
    host = match[1] if match[1] is not None else match[2]
    port = int(match[3])
    if not 1 <= port <= 65535:
        return None
    if host == '':
        addresses = {'0.0.0.0', '::'}
    elif host == 'localhost':
        addresses = {'127.0.0.1', '::1'}
    else:
        try:
            addresses = {str(ipaddress.ip_address(host))}
        except ValueError:
            return None
    return addresses, port


def socket_identity(call):
    match = re.search(r'\(\d+<(TCPv6|TCP|UNIX[^:>]*)[:](.*?)>', call)
    return (match[1], match[2]) if match else None


def decoded_bind(call):
    port = re.search(r'\bsin6?_port=htons\((\d+)\)', call)
    address = re.search(r'inet_addr\("([^"]+)"\)', call) or re.search(r'inet_pton\(AF_INET6, "([^"]+)"', call)
    if not port or not address:
        return None
    try:
        return str(ipaddress.ip_address(address[1])), int(port[1])
    except ValueError:
        return None


def decoded_socket_endpoint(identity):
    if identity is None:
        return None
    value = identity[1].strip('[]')
    if '->' in value:
        return None
    match = re.fullmatch(r'(.+):(\d+)', value)
    if not match:
        return None
    try:
        return str(ipaddress.ip_address(match[1].strip('[]'))), int(match[2])
    except ValueError:
        return None


def analyse_trace(trace, target_pid, exit_code, http_addr, http_response_observed=False, event_sink=None):
    """Join mature strace socket identities; do not infer FD/dup ownership."""
    events = event_sink if event_sink is not None else []
    def trace_event(kind, pid, line_number, timestamp, identity=None, **fields):
        row = {'type':kind, 'pid':pid, 'trace_line':line_number, 'time':timestamp, **fields}
        if identity is not None:
            row['socket_identity_sha256'] = hashlib.sha256((identity[0]+':'+identity[1]).encode()).hexdigest()
        events.append(row)
    pending = {}
    pending_origins = {}
    initial_gate_threads = set()
    gate_continue = None
    thread_exits = {}
    target_exec = None
    cancelled_sibling_execs = []
    superseded = {}
    bindings = {}
    dual_stack = set()
    listens = []
    terminal = None
    exec_observed = False
    endpoint = configured_endpoint(http_addr)
    for line_number, line in enumerate(trace.splitlines(), 1):
        match = re.fullmatch(r'(\d+)\s+(\d+\.\d+)\s+(.*)', line)
        if not match:
            if line.strip():
                raise ProbeError('unsupported or incomplete strace line')
            continue
        pid, timestamp, call = int(match[1]), float(match[2]), match[3]
        if gate_continue is None:
            if call == '--- stopped by SIGSTOP ---':
                initial_gate_threads.add(pid)
            elif pid == target_pid and re.fullmatch(r'--- SIGCONT \{si_signo=SIGCONT, si_code=SI_USER, si_pid=\d+, si_uid=\d+\} ---', call):
                gate_continue = (line_number, timestamp)
        replacement = re.fullmatch(r'\+\+\+ superseded by execve in pid (\d+) \+\+\+', call)
        if replacement:
            superseded[pid] = int(replacement[1])
            continue
        ended = re.fullmatch(r'\+\+\+ exited with (\d+) \+\+\+', call)
        killed = re.fullmatch(r'\+\+\+ killed by (SIG[A-Z0-9]+)(?: \(core dumped\))? \+\+\+', call)
        if ended:
            trace_event('exit', pid, line_number, timestamp, exit_code=int(ended[1]))
            thread_exits.setdefault(pid, []).append((line_number, timestamp, int(ended[1])))
        elif killed:
            trace_event('exit', pid, line_number, timestamp, signal=killed[1])
            thread_exits.setdefault(pid, []).append((line_number, timestamp, None))
        if pid == target_pid:
            if ended:
                terminal = int(ended[1])
            elif killed:
                number = getattr(signal, killed[1], None)
                if number is None:
                    raise ProbeError('unsupported target termination signal')
                terminal = 128 + int(number)
        start = re.match(r'(execve|execveat|bind|listen|setsockopt)\(', call)
        resumed = re.match(r'<\.\.\. (execve|execveat|bind|listen|setsockopt) resumed>', call)
        resumed_exec = None
        if start and '<unfinished ...>' in call:
            key = (pid, start[1])
            if key in pending:
                raise ProbeError('ambiguous unfinished traced syscall')
            pending[key] = call.split('<unfinished ...>', 1)[0]
            pending_origins[key] = (line_number, timestamp)
            continue
        if resumed:
            key = (pid, resumed[1])
            if key not in pending and resumed[1] in ('execve', 'execveat'):
                key = (superseded.get(pid, pid), resumed[1])
            if key not in pending:
                raise ProbeError('unmatched resumed traced syscall')
            prefix = pending.pop(key)
            origin = pending_origins.pop(key)
            if pid == target_pid and key == (target_pid, resumed[1]):
                resumed_exec = (prefix, *origin)
            call = prefix + call[resumed.end():]
            start = re.match(r'(execve|execveat|bind|listen|setsockopt)\(', call)
        if not start:
            continue
        if not re.search(r'\)\s+=\s+(?:-?\d+|\?)', call):
            raise ProbeError('incomplete traced syscall result')
        successful = bool(re.search(r'\)\s+= 0(?:\s|$)', call))
        if not successful:
            continue
        if start[1] in ('execve', 'execveat'):
            exec_observed = True
            trace_event('exec', pid, line_number, timestamp, succeeded=True)
            if pid == target_pid and target_exec is None:
                target_exec = (resumed_exec, line_number, timestamp)
        elif start[1] == 'setsockopt':
            identity = socket_identity(call)
            option = re.search(r'IPV6_V6ONLY, \[(0|1)\]', call)
            if identity and identity[0] == 'TCPv6' and option:
                trace_event('socket-option', pid, line_number, timestamp, identity, family='TCPv6', ipv6_v6only=int(option[1]))
                if option[1] == '0':
                    dual_stack.add(identity)
                else:
                    dual_stack.discard(identity)
        elif start[1] == 'bind':
            identity = socket_identity(call)
            if identity and identity[0] in ('TCP', 'TCPv6'):
                address = decoded_bind(call)
                if address:
                    bindings[identity] = address
                matches = bool(endpoint and address and address[0] in endpoint[0] and address[1] == endpoint[1])
                trace_event('bind', pid, line_number, timestamp, identity, family=identity[0], configured_http_endpoint=matches, address_decoded=address is not None)
        else:
            identity = socket_identity(call)
            if identity and identity[0].startswith('UNIX'):
                trace_event('listen', pid, line_number, timestamp, family='AF_UNIX', configured_http_endpoint=False)
                continue
            if identity is None or identity[0] not in ('TCP', 'TCPv6'):
                raise ProbeError('successful listen has no supported socket annotation')
            actual = bindings.get(identity) or decoded_socket_endpoint(identity)
            matches_address = bool(endpoint and actual and actual[0] in endpoint[0])
            # An explicitly observed IPv6 wildcard with V6ONLY=0 also binds the
            # IPv4 wildcard. A port match alone never establishes this alias.
            if endpoint and actual and actual[0] == '::' and '0.0.0.0' in endpoint[0] and identity in dual_stack:
                matches_address = True
            matched = bool(endpoint and actual and matches_address and actual[1] == endpoint[1])
            trace_event('listen', pid, line_number, timestamp, identity, family=identity[0], configured_http_endpoint=matched)
            listens.append({'pid': pid, 'trace_line': line_number, 'family': identity[0], 'configured_http_endpoint': matched})
    for (pid, syscall), prefix in pending.items():
        origin_line, origin_time = pending_origins[(pid, syscall)]
        exits = thread_exits.get(pid, [])
        # strace can emit duplicate unfinished execs while a Go gate's sibling
        # thread is terminated by the leader's exec. Accept only this witnessed
        # transition; an unfinished network syscall is never cancelled here.
        witnessed = (syscall in ('execve', 'execveat') and pid != target_pid and
                     gate_continue is not None and target_pid in initial_gate_threads and
                     pid in initial_gate_threads and target_exec is not None and
                     target_exec[0] is not None and prefix == target_exec[0][0] and
                     len(exits) == 1 and exits[0][2] == 0)
        if not witnessed:
            raise ProbeError('trace ended with unresolved exec bind or listen')
        target_origin, target_line, target_time = target_exec
        exit_line, exit_time, _ = exits[0]
        if not (gate_continue[0] < target_origin[1] < exit_line < target_line and
                gate_continue[0] < origin_line < exit_line and
                gate_continue[1] < target_origin[2] < exit_time < target_time and
                gate_continue[1] < origin_time < exit_time):
            raise ProbeError('trace ended with unresolved exec bind or listen')
        cancelled_sibling_execs.append({'pid':pid, 'syscall':syscall,
            'trace_line':origin_line, 'time':origin_time, 'exit_trace_line':exit_line,
            'exit_time':exit_time, 'exit_code':0, 'target_pid':target_pid,
            'target_exec_trace_line':target_origin[1], 'target_exec_resume_trace_line':target_line,
            'target_exec_time':target_time, 'exec_prefix_sha256':hashlib.sha256(prefix.encode()).hexdigest()})
    if not exec_observed:
        raise ProbeError('candidate exec was not observed after the gate')
    if terminal != exit_code:
        raise ProbeError('trace target exit does not match Docker exit')
    if http_response_observed and not listens:
        raise ProbeError('HTTP response conflicts with a trace containing no TCP listener')
    matched = any(row['configured_http_endpoint'] for row in listens)
    unknown = any(not row['configured_http_endpoint'] for row in listens)
    if unknown and not (matched or http_response_observed):
        raise ProbeError('TCP listen could not be attributed to the configured HTTP listener')
    return {'complete': True, 'exec_observed': True, 'listener_open': bool(matched or http_response_observed),
            'tcp_listens': listens, 'trace_events': events, 'cancelled_sibling_execs': cancelled_sibling_execs,
            'unattributed_tcp_observed': unknown, 'http_response_observed': http_response_observed}



def observed_exit(state, wait_output):
    try:
        actual_exit = int(wait_output)
    except ValueError:
        raise ProbeError('startup target wait result is invalid')
    if state.get('Status') not in ('exited', 'dead') or actual_exit != state.get('ExitCode'):
        raise ProbeError('startup target final process state is inconsistent')
    return actual_exit


def validate_trace_receipt(events, helper_exit, stderr):
    if helper_exit != 0 or not events or events[0].get('phase') != 'before_attach' or events[-1].get('phase') != 'trace_closed' or events[-1].get('returncode') != 0:
        raise ProbeError('startup trace did not close successfully')
    attached = [event for event in events if event.get('phase') == 'attached_before_continue']
    if len(attached) != 1 or attached[0].get('identity') != events[0].get('identity') or not attached[0].get('thread_count'):
        raise ProbeError('startup trace lacks a stable all-thread attach receipt')
    if any(event.get('phase') == 'error' for event in events) or re.search(r'detached|Operation not permitted|Permission denied|strace:.*(?:error|failed)', stderr, re.I):
        raise ProbeError('startup trace reported incomplete observation')


def save(path, data):
    path.write_text(json.dumps(data, indent=2)+'\n')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Controller:
    def __init__(self, args):
        self.args = args
        self.root = args.private_dir
        self.root.mkdir(mode=0o700)
        self.root.chmod(0o700)
        self.command_sequence = 0
        self.owned = {}
        self.target_requested = False
        self.receipt = {'schema': 'startup-rejection-v1', 'status': 'ERROR', 'complete': False,
                        'listener_open': False, 'process_state': 'not_observed', 'process_exit_code': -1,
                        'elapsed_seconds': 0, 'product_observed': False, 'helper_cleanup': 'NOT_STARTED'}
        self.runtime = Path(__file__).resolve().parent

    def command(self, args, timeout=30, check=True):
        self.command_sequence += 1
        log = self.root/('command-'+str(self.command_sequence))
        save(log.with_suffix('.json'), {'argv': args, 'timeout_seconds': timeout})
        try:
            result = subprocess.run(args, capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired as error:
            log.with_suffix('.stdout').write_bytes(error.stdout or b'')
            log.with_suffix('.stderr').write_bytes(error.stderr or b'')
            raise ProbeError('controlled Docker operation timed out')
        log.with_suffix('.stdout').write_bytes(result.stdout)
        log.with_suffix('.stderr').write_bytes(result.stderr)
        if check and result.returncode:
            raise ProbeError('controlled Docker operation failed')
        return result

    def inspect(self, name):
        return json.loads(self.command(['docker', 'inspect', name]).stdout)[0]

    def identity(self, name):
        info = self.inspect(name)
        labels = info.get('Config', {}).get('Labels') or {}
        if labels.get('com.docker.compose.project') != self.args.project or labels.get('com.docker.compose.service') != self.args.service:
            raise ProbeError('startup target is not owned by the requested project and service')
        if not info['State']['Running'] or info['State']['Pid'] <= 1:
            raise ProbeError('gated startup target is not running')
        return {'id': info['Id'], 'pid': info['State']['Pid'], 'started_at': info['State']['StartedAt']}

    def prepare_image(self):
        sources = [self.runtime/'startup-probe/Dockerfile', self.runtime/'startup-probe/observer.py', self.runtime/'network-probe/gate.go']
        source_hash = hashlib.sha256(''.join(digest(path) for path in sources).encode()).hexdigest()
        image = 'city311-startup-observer:'+source_hash[:20]
        inspect = self.command(['docker', 'image', 'inspect', image], check=False)
        if inspect.returncode:
            self.command(['docker', 'build', '--pull=false', '--label', 'city311.startup-probe.source='+source_hash,
                          '-f', str(sources[0]), '-t', image, str(self.runtime)], timeout=240)
        info = json.loads(self.command(['docker', 'image', 'inspect', image]).stdout)[0]
        if (info['Config'].get('Labels') or {}).get('city311.startup-probe.source') != source_hash:
            raise ProbeError('startup observer image source binding mismatch')
        self.receipt['observer_image'] = {'id': info['Id'], 'architecture': info['Architecture'], 'source_sha256': source_hash}
        return image, info['Architecture']

    def wait_for_attach(self, evidence, helper, timeout=12):
        deadline = time.monotonic()+timeout
        while time.monotonic() < deadline:
            event_path = evidence/'helper-events.jsonl'
            if event_path.exists():
                try:
                    events = [json.loads(row) for row in event_path.read_text().splitlines()]
                except json.JSONDecodeError:
                    events = []
                for event in events:
                    if event['phase'] == 'attached_before_continue':
                        return event
                    if event['phase'] == 'error':
                        raise ProbeError('startup observer failed before the exec barrier')
            if not self.inspect(helper)['State']['Running']:
                raise ProbeError('startup observer exited before the exec barrier')
            time.sleep(.03)
        raise ProbeError('startup observer attach handshake timed out')

    def sample_http(self):
        if not self.args.http_url:
            return False
        value = urlsplit(self.args.http_url)
        if value.scheme != 'http' or value.hostname != '127.0.0.1' or not value.port or value.username or value.password or value.fragment:
            raise ProbeError('unsupported owned HTTP observation URL')
        connection = http.client.HTTPConnection('127.0.0.1', value.port, timeout=.15)
        try:
            connection.request('GET', value.path or '/')
            response = connection.getresponse()
            return 100 <= response.status <= 599
        except (OSError, http.client.HTTPException):
            return False
        finally:
            connection.close()

    def run(self):
        args = self.args
        if not re.fullmatch(r'c311-eval-[A-Za-z0-9_-]+', args.project) or not re.fullmatch(re.escape(args.project)+r'-startup-\d+', args.name):
            raise ProbeError('not an owned startup evaluation target')
        data = json.loads(args.compose.read_text())
        app = data['services'][args.service]
        for volume in app.get('volumes', []):
            if not isinstance(volume, dict) or volume.get('target') == '/evaluation-gate':
                raise ProbeError('unsupported or conflicting startup gate mount')
        image = app.get('image') or args.project+'-'+args.service
        images = self.command(['docker', 'compose', '--project-name', args.project, '--file', str(args.compose), 'config', '--images', args.service]).stdout.decode().splitlines()
        if image not in images:
            raise ProbeError('effective candidate image could not be identified')
        info = json.loads(self.command(['docker', 'image', 'inspect', image]).stdout)[0]
        original = effective_argv(app, info['Config'])
        if not original:
            raise ProbeError('effective candidate command is empty')
        tool_image, architecture = self.prepare_image()
        if architecture != info['Architecture'] or info.get('Os') != 'linux':
            raise ProbeError('candidate and startup observer architectures are unsupported')
        gate = self.root/'gate'
        gate.mkdir(mode=0o755)
        copy_name = args.name+'-gate-copy'
        # Register ownership before creating a resource; all later cleanup is exact-name only.
        self.owned[copy_name] = None
        copy = self.command(['docker', 'create', '--name', copy_name, '--label', 'city311.startup.owner='+args.project, tool_image]).stdout.decode().strip()
        self.owned[copy_name] = copy
        self.command(['docker', 'cp', copy+':/gate', str(gate/'gate')])
        (gate/'gate').chmod(0o755)
        self.command(['docker', 'rm', copy])
        del self.owned[copy_name]
        environment = json.loads(args.environment_json.read_text())
        unset = json.loads(args.unset_json)
        if not isinstance(environment, dict) or not isinstance(unset, list) or any(not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key) for key in list(environment)+unset):
            raise ProbeError('unsupported startup environment overrides')
        # The shell supplies the same effective environment as the old Compose run.
        # Candidate argv and values go directly to subprocess, never through a shell.
        self.target_requested = True
        launch = self.command(launch_command(args.project, args.compose, args.service, args.name, gate, original, environment, unset), timeout=45)
        target_id = launch.stdout.decode().strip()
        if not re.fullmatch(r'[0-9a-f]{64}', target_id):
            raise ProbeError('startup target create receipt has no exact container ID')
        self.receipt['target'] = {'id': target_id}
        self.command(['docker', 'kill', '--signal', 'STOP', target_id])
        identity = self.identity(args.name)
        if identity['id'] != target_id:
            raise ProbeError('startup target identity changed after launch')
        target = self.inspect(target_id)
        if target['Path'] != '/evaluation-gate/gate' or target['Args'] != original:
            raise ProbeError('Docker startup argv differs from the gated original command')
        actual_env = dict(value.split('=', 1) for value in target['Config'].get('Env', []) if '=' in value)
        http_addr = actual_env.get('HTTP_ADDR')
        evidence = self.root/'observer'
        evidence.mkdir(mode=0o755)
        spec = {'pid': identity['pid'], 'expected_cmdline': ['/evaluation-gate/gate']+original,
                'timeout_seconds': args.timeout+25}
        save(self.root/'observer-spec.json', spec)
        helper = args.name+'-observer'
        self.owned[helper] = None
        helper_id = self.command(['docker', 'run', '-d', '--name', helper, '--label', 'city311.startup.owner='+args.project,
            '--pid', 'host', '--network', 'none', '--read-only', '--cap-drop', 'ALL', '--cap-add', 'SYS_PTRACE',
            '--cap-add', 'DAC_READ_SEARCH', '--security-opt', 'seccomp=unconfined', '--memory', '128m',
            '--cpus', '1', '--pids-limit', '64', '--mount', 'type=bind,src='+str(evidence)+',dst=/evidence',
            '--mount', 'type=bind,src='+str(self.root/'observer-spec.json')+',dst=/spec.json,readonly',
            tool_image, 'python3', '/observer.py', '/spec.json']).stdout.decode().strip()
        self.owned[helper] = helper_id
        attached = self.wait_for_attach(evidence, helper)
        if self.identity(args.name) != identity:
            raise ProbeError('startup target identity changed before the exec barrier')
        self.receipt['target'] = identity
        self.receipt['observer_version'] = attached['strace_version']
        self.receipt['all_threads_attached_before_exec'] = True
        (gate/'open').touch()
        started = time.monotonic()
        self.command(['docker', 'kill', '--signal', 'CONT', target_id])
        self.receipt['product_observed'] = True
        timed_out = False
        http_response = False
        while True:
            state = self.inspect(target_id)['State']
            if state['Status'] in ('exited', 'dead'):
                break
            if time.monotonic()-started >= args.timeout:
                timed_out = True
                self.command(['docker', 'kill', '--signal', 'KILL', target_id])
                break
            http_response = self.sample_http() or http_response
            time.sleep(.05)
        self.receipt['elapsed_seconds'] = int(time.monotonic()-started)
        # Docker wait and the matching final trace record both attest the actual product exit.
        wait_output = self.command(['docker', 'wait', target_id], timeout=10).stdout
        state = self.inspect(target_id)['State']
        actual_exit = observed_exit(state, wait_output)
        self.receipt.update(process_state='timeout' if timed_out else state['Status'], process_exit_code=actual_exit)
        helper_exit = int(self.command(['docker', 'wait', helper_id], timeout=15).stdout)
        self.receipt['observer_exit_code'] = helper_exit
        events = [json.loads(row) for row in (evidence/'helper-events.jsonl').read_text().splitlines()]
        validate_trace_receipt(events, helper_exit, (evidence/'strace.stderr').read_text())
        self.receipt.update(raw_trace_sha256=digest(evidence/'trace.log'), trace_events=[], helper_events=events)
        observed = analyse_trace((evidence/'trace.log').read_text(), identity['pid'], actual_exit, http_addr, http_response, self.receipt['trace_events'])
        self.receipt.update(observed, status='COMPLETE', timed_out=timed_out)
        # Product container remains owned by run.sh until its raw logs are collected.

    def cleanup(self):
        # If Compose timed out after creation, recover only this exact owned name
        # so run.sh can still collect product logs and remove the one-shot target.
        if self.target_requested and 'target' not in self.receipt:
            result = self.command(['docker', 'inspect', self.args.name], check=False)
            if result.returncode == 0:
                info = json.loads(result.stdout)[0]
                labels = info.get('Config', {}).get('Labels') or {}
                if labels.get('com.docker.compose.project') == self.args.project and labels.get('com.docker.compose.service') == self.args.service:
                    self.receipt['target'] = {'id': info['Id']}
        helper_events = self.root/'observer/helper-events.jsonl'
        if helper_events.exists():
            self.receipt['helper_events'] = [json.loads(line) for line in helper_events.read_text().splitlines()]
        failures = []
        for name, expected_id in self.owned.items():
            result = self.command(['docker', 'inspect', name], check=False)
            if result.returncode:
                # A failed create may never have produced a container.
                listed = self.command(['docker', 'ps', '-aq', '--filter', 'name=^/'+name+'$'], check=False)
                if listed.returncode or listed.stdout.strip():
                    failures.append(name)
                continue
            info = json.loads(result.stdout)[0]
            if (expected_id and info['Id'] != expected_id) or (info['Config'].get('Labels') or {}).get('city311.startup.owner') != self.args.project:
                failures.append(name)
                continue
            if self.command(['docker', 'rm', '-f', info['Id']], check=False).returncode:
                failures.append(name)
        self.receipt['helper_cleanup'] = 'ERROR' if failures else 'PASS'
        if failures:
            self.receipt.update(status='ERROR', complete=False, error='owned startup observer cleanup failed')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--compose', type=Path, required=True)
    parser.add_argument('--project', required=True)
    parser.add_argument('--service', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--private-dir', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--environment-json', type=Path, required=True)
    parser.add_argument('--unset-json', required=True)
    parser.add_argument('--timeout', type=int, required=True)
    parser.add_argument('--http-url')
    args = parser.parse_args()
    if not 1 <= args.timeout <= 600:
        parser.error('timeout must be 1..600')
    controller = Controller(args)
    try:
        controller.run()
    except ProbeError as error:
        controller.receipt.update(status='ERROR', complete=False, error=str(error))
    except Exception as error:
        controller.receipt.update(status='ERROR', complete=False, error='startup observer internal error: '+type(error).__name__)
    finally:
        try:
            controller.cleanup()
        except Exception:
            controller.receipt.update(status='ERROR', complete=False, helper_cleanup='ERROR', error='startup observer cleanup could not be completed')
        save(args.receipt, controller.receipt)
    return 0 if controller.receipt['status'] == 'COMPLETE' else 20


if __name__ == '__main__':
    raise SystemExit(main())
