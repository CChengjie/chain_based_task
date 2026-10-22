"""Attach only the owned stopped PID specified by the controller."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

out = Path('/evidence')
spec = json.loads(Path(sys.argv[1]).read_text())
target = int(spec['pid'])


def event(**value):
    with (out/'helper-events.jsonl').open('a') as stream:
        stream.write(json.dumps({'time': time.time(), **value})+'\n')


def status(pid):
    return {key: value.strip() for key, value in (line.split(':', 1) for line in Path('/proc', str(pid), 'status').read_text().splitlines() if ':' in line)}


def identity():
    return {'pid_namespace_inode': os.stat('/proc/'+str(target)+'/ns/pid').st_ino,
            'start_ticks': Path('/proc', str(target), 'stat').read_text().rsplit(')', 1)[1].split()[19]}


def decode_cmdline(raw):
    if not raw.endswith(b'\0'):
        raise ValueError('process argv is not NUL terminated')
    return raw.decode().split('\0')[:-1]


tracer = None
try:
    before = status(target)
    initial = identity()
    cmdline = decode_cmdline(Path('/proc', str(target), 'cmdline').read_bytes())
    event(phase='before_attach', identity=initial, pid=target, state=before['State'], nspid=before['NSpid'])
    if cmdline != spec['expected_cmdline'] or before['NSpid'].split()[-1] != '1':
        raise RuntimeError('owned stopped target identity mismatch')
    if not before['State'].startswith('T') or int(before['TracerPid']) != 0:
        raise RuntimeError('owned target is not stopped and untraced')
    version = subprocess.run(['strace', '--version'], capture_output=True, text=True, timeout=5, check=True).stdout.splitlines()[0]
    with (out/'strace.stderr').open('w') as error:
        tracer = subprocess.Popen(['strace', '-f', '-yy', '-ttt', '-T', '-s', '128',
                                   '-e', 'trace=process,network', '-o', '/evidence/trace.log', '-p', str(target)],
                                  stdout=subprocess.DEVNULL, stderr=error)
        deadline = time.monotonic()+10
        while time.monotonic() < deadline:
            threads = [status(path.name) for path in Path('/proc', str(target), 'task').iterdir()]
            if threads and all(int(row['TracerPid']) == tracer.pid for row in threads):
                break
            if tracer.poll() is not None:
                raise RuntimeError('strace exited before all-thread attach')
            time.sleep(.005)
        else:
            raise RuntimeError('all-thread attach timed out')
        after = identity()
        if after != initial:
            raise RuntimeError('owned target identity changed during attach')
        event(phase='attached_before_continue', identity=after, pid=target, strace_version=version,
              tracer_pid=tracer.pid, thread_count=len(threads))
        code = tracer.wait(timeout=spec['timeout_seconds'])
        event(phase='trace_closed', returncode=code)
        sys.exit(code)
except Exception as error:
    event(phase='error', kind=type(error).__name__)
    if tracer is not None and tracer.poll() is None:
        tracer.kill()
        tracer.wait(timeout=5)
    sys.exit(20)
