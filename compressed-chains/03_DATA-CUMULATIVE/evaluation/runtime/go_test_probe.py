#!/usr/bin/env python3
"""Execute only the declared Go test command in resource-limited containers."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time

IMAGE = 'golang:1.23-alpine'


def container_command(source, modules, prepare):
    args = ['docker', 'run', '-d', '--network', 'bridge' if prepare else 'none', '--read-only',
            '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges', '--pids-limit', '128',
            '--cpus', '2', '--memory', '2g', '--mount', f'type=bind,src={source},dst=/src,readonly',
            '--mount', f'type=bind,src={modules},dst=/go/pkg/mod' + ('' if prepare else ',readonly'),
            '--tmpfs', '/tmp:rw,exec,nosuid,nodev,size=1g', '-e', 'GOCACHE=/tmp/go-build', '-e', 'GOTOOLCHAIN=local', '-w', '/src']
    if not prepare:
        args += ['-e', 'GOPROXY=off', '-e', 'GOSUMDB=off']
    return args + [IMAGE, 'go'] + (['mod', 'download'] if prepare else ['test', '-json', '-count=1', './...'])


def wait_progress(done, phase, started, timeout):
    while not done.wait(30):
        print(f'[evaluation] declared Go tests {phase} waiting; elapsed '
              f'{time.monotonic()-started:.0f}s; wait limit {timeout:.0f}s', file=sys.stderr, flush=True)


def run_container(args, log, timeout, phase='container'):
    container = None
    done = threading.Event()
    progress = threading.Thread(target=wait_progress, args=(done, phase, time.monotonic(), timeout), daemon=True)
    progress.start()
    try:
        launched = subprocess.run(args, capture_output=True, text=True, timeout=45)
        if launched.returncode:
            log.write_text(launched.stderr)
            return 'start_error', None
        container = launched.stdout.strip()
        try:
            result = subprocess.run(['docker', 'wait', container], capture_output=True, text=True, timeout=timeout)
            code = int(result.stdout.strip()) if result.returncode == 0 else None
            status = 'passed' if code == 0 else 'failed' if code is not None else 'probe_error'
        except subprocess.TimeoutExpired:
            status, code = 'timeout', None
        with log.open('w') as target:
            subprocess.run(['docker', 'logs', container], stdout=target, stderr=subprocess.STDOUT, timeout=30)
        return status, code
    finally:
        done.set()
        progress.join(timeout=1)
        if container:
            subprocess.run(['docker', 'rm', '-f', container], capture_output=True, timeout=30)


def inspect_test_events(path):
    counts = {'passed_tests':0, 'failed_tests':0, 'skipped_tests':0}
    for line in path.read_text(errors='replace').splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get('Test'):
            key = {'pass':'passed_tests', 'fail':'failed_tests', 'skip':'skipped_tests'}.get(event.get('Action'))
            if key:
                counts[key] += 1
    return counts


def probe(candidate, notes, evidence):
    result = {**notes, 'test_command_supported':False, 'run_ok':False, 'tests_executed':False}
    if not notes.get('parse_ok') or notes.get('document', {}).get('test_command') != 'go test ./...':
        return {**result, 'test_status':'unsupported command'}
    result['test_command_supported'] = True
    if not (candidate/'go.mod').is_file():
        return {**result, 'test_status':'missing go.mod'}
    evidence.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='sys-go-probe-') as directory:
        modules = Path(directory)/'mod'; modules.mkdir()
        deadline = time.monotonic()+180
        dependency_logs = []
        dependency_attempts = []
        for attempt in range(1, 4):
            log = evidence/f'dependencies-attempt-{attempt}.log'
            started = time.monotonic()
            timeout = max(1, deadline-started)
            phase = f'dependencies attempt {attempt}'
            print(f'[evaluation] declared Go tests {phase} started; wait limit {timeout:.0f}s', file=sys.stderr, flush=True)
            status, code = run_container(container_command(candidate, modules, True), log, timeout, phase=phase)
            elapsed = round(time.monotonic()-started, 3)
            dependency_attempts.append({'attempt':attempt, 'status':status, 'exit_code':code,
                                        'elapsed_seconds':elapsed, 'timeout_seconds':round(timeout, 3), 'log':log.name})
            print(f'[evaluation] declared Go tests {phase} {status}; elapsed {elapsed:.0f}s', file=sys.stderr, flush=True)
            dependency_logs.append(log.read_text(errors='replace') if log.exists() else 'missing dependency log')
            if status == 'passed' or time.monotonic() >= deadline:
                break
        (evidence/'dependencies.log').write_text('\n'.join(dependency_logs))
        result.update(dependency_status=status, dependency_attempts=dependency_attempts)
        if status != 'passed':
            return {**result, 'test_status':'dependency_error', 'dependency_status':status, 'exit_code':code}
        started = time.monotonic()
        print('[evaluation] declared Go tests execution started; wait limit 240s', file=sys.stderr, flush=True)
        status, code = run_container(container_command(candidate, modules, False), evidence/'tests.log', 240, phase='execution')
        elapsed = round(time.monotonic()-started, 3)
        print(f'[evaluation] declared Go tests execution {status}; elapsed {elapsed:.0f}s', file=sys.stderr, flush=True)
        counts = inspect_test_events(evidence/'tests.log')
        return {**result, 'test_status':status, 'exit_code':code, 'run_ok':status == 'passed',
                'test_elapsed_seconds':elapsed, 'test_timeout_seconds':240,
                'tests_executed':counts['passed_tests']+counts['failed_tests'] > 0, **counts,
                'observation_command':'go test -json -count=1 ./...',
                'boundary':'Go 1.23; isolated unit tests; skipped integration tests are not verified'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', required=True, type=Path)
    parser.add_argument('--notes', required=True, type=Path)
    parser.add_argument('--evidence', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        result = probe(args.candidate.resolve(), json.loads(args.notes.read_text()), args.evidence)
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        result = {'test_command_supported':True, 'run_ok':False, 'tests_executed':False,
                  'test_status':'probe_error', 'detail':type(error).__name__}
    args.output.write_text(json.dumps(result, indent=2)+'\n')

if __name__ == '__main__': main()
