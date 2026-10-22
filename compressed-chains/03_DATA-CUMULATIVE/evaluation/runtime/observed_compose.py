#!/usr/bin/env python3
"""Run owned Compose operations while preserving the main service network window."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import network_probe as network


def validate_prefix(command):
    helper = Path(__file__).resolve()
    if (not isinstance(command, list) or len(command) != 9 or command[0] != 'python3'
            or Path(command[1]).resolve() != helper or command[2] != '--project-name'
            or command[4] != '--file' or command[6] != '--state' or command[8] != '--'):
        raise network.ProbeError('network lifecycle adapter is not evaluator-owned')
    state = json.loads(Path(command[7]).read_text())
    if command[3] != state['project'] or Path(command[5]).resolve() != Path(state['compose']).resolve():
        raise network.ProbeError('network lifecycle adapter ownership mismatch')
    return command


def ungated_compose(compose):
    """One-off containers do not share the main service's startup barrier."""
    data = json.loads(Path(compose).read_text())
    app = data['services']['application']
    entrypoint = app.get('entrypoint')
    if isinstance(entrypoint, list) and entrypoint[:1] == ['/evaluation-gate/gate']:
        app['entrypoint'] = entrypoint[1:]
    app['volumes'] = [mount for mount in app.get('volumes', [])
                      if not isinstance(mount, dict) or mount.get('target') != '/evaluation-gate']
    return data


def exclude(statepath, kind):
    state = json.loads(statepath.read_text())
    state.setdefault('exclusions', []).append({'kind': kind, 'at': time.time()})
    network.save(statepath, state)


def current_application(state):
    identity = network.command(network.prefix(state) + ['ps', '-aq', 'application'])
    if not identity:
        return None
    if '\n' in identity:
        raise network.ProbeError('main application service has multiple containers')
    return json.loads(network.command(['docker', 'inspect', identity]))[0]


def prepare_signal(statepath):
    state = json.loads(statepath.read_text())
    if state.get('finished'):
        return
    if state.get('monitor'):
        network.verify_current(state)
    (Path(state['gate']) / 'open').unlink(missing_ok=True)


def run(statepath, arguments):
    state = json.loads(statepath.read_text())
    base = network.prefix(state)
    if not arguments:
        raise network.ProbeError('missing controlled Compose operation')
    operation = arguments[0]
    if operation == 'run':
        exclude(statepath, 'one_off_application_or_cli')
        with tempfile.TemporaryDirectory(prefix='compose-one-off-', dir=state['scratch']) as directory:
            temporary = Path(directory) / 'compose.json'
            network.save(temporary, ungated_compose(state['compose']))
            return subprocess.run(base[:5] + [str(temporary)] + arguments).returncode
    lifecycle = operation in ('restart', 'start', 'stop', 'up', 'rm', 'kill', 'down')
    main = 'application' in arguments or operation == 'down'
    if state.get('finished') or state.get('cleanup') or not lifecycle or not main:
        return subprocess.run(base + arguments).returncode
    if state.get('pending_transition'):
        raise network.ProbeError('a previous controlled lifecycle transition did not complete')
    if state.get('monitor'):
        network.verify_current(state)
    (Path(state['gate']) / 'open').unlink(missing_ok=True)
    transition = {'operation': operation, 'started_at': time.time(),
                  'container': state.get('container'), 'container_started_at': state.get('container_started_at')}
    state['pending_transition'] = transition
    network.save(statepath, state)
    result = subprocess.run(base + arguments)
    if result.returncode:
        # Retain pending state: an ambiguous lifecycle outcome cannot be PASS.
        return result.returncode
    if operation == 'kill':
        # Signals remain asynchronous. The old observer stays live through
        # draining; do not wait for process exit before returning to its test.
        transition.update(completed_at=time.time(), signal_sent=True)
        state.setdefault('transitions', []).append(transition)
        state.pop('pending_transition', None)
        network.save(statepath, state)
        return result.returncode
    current = current_application(state)
    same = (current is not None and current['Id'] == state.get('container')
            and current['State']['StartedAt'] == state.get('container_started_at'))
    running = current is not None and current['State']['Running']
    if state.get('monitor') and (not same or not running):
        network.close_segment(statepath, controlled=True)
        state = json.loads(statepath.read_text())
    if running and not state.get('monitor'):
        if operation not in ('start', 'restart', 'up'):
            raise network.ProbeError('application unexpectedly restarted during a stop operation')
        if current['Config'].get('Entrypoint', [])[:1] != ['/evaluation-gate/gate']:
            raise network.ProbeError('replacement application does not contain the evaluator startup gate')
        network.attach(statepath)
        state = json.loads(statepath.read_text())
    elif running and operation not in ('kill', 'stop'):
        # Compose up can be a no-op. The original observer never stopped.
        (Path(state['gate']) / 'open').touch()
    transition.update(completed_at=time.time(), application_running=running,
                      replacement_observed=running and not same)
    state.setdefault('transitions', []).append(transition)
    state.pop('pending_transition', None)
    network.save(statepath, state)
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-name', required=True)
    parser.add_argument('--file', required=True)
    parser.add_argument('--state', type=Path, required=True)
    parser.add_argument('--prepare-signal', action='store_true')
    parser.add_argument('--exclude', choices=['isolated_startup_variant'])
    parser.add_argument('--ungated-output', type=Path)
    parser.add_argument('--ungated-source', type=Path)
    parser.add_argument('arguments', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    try:
        validate_prefix(['python3', str(Path(__file__).resolve()), '--project-name', args.project_name,
                         '--file', args.file, '--state', str(args.state), '--'])
        if args.prepare_signal:
            prepare_signal(args.state)
            return 0
        if args.exclude:
            exclude(args.state, args.exclude)
            if args.ungated_output:
                source = args.ungated_source or Path(args.file)
                if not source.resolve().is_relative_to(args.state.resolve().parent):
                    raise network.ProbeError('startup variant configuration is outside owned scratch')
                network.save(args.ungated_output, ungated_compose(source))
            return 0
        return run(args.state, args.arguments[1:] if args.arguments[:1] == ['--'] else args.arguments)
    except (network.ProbeError, OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print('controlled network lifecycle unavailable: ' + type(error).__name__ + ': ' + str(error), file=sys.stderr)
        return 20


if __name__ == '__main__':
    sys.exit(main())
