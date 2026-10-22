"""Observe a CLI command from before its start in an isolated shared network namespace."""
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import tempfile
import time

from long_horizon import fixed_compose


MONITOR = r'''
import http.client,json,pathlib,socket,struct,time
root=pathlib.Path('/probe');observed={};samples=0;largest_gap=0
def listeners():
    result=[]
    for family,name in ((4,'tcp'),(6,'tcp6')):
        for line in pathlib.Path('/proc/net/'+name).read_text().splitlines()[1:]:
            fields=line.split()
            if fields[3]!='0A':continue
            address,port=fields[1].split(':');port=int(port,16)
            raw=bytes.fromhex(address)
            if family==4:raw=raw[::-1]
            else:raw=b''.join(raw[i:i+4][::-1] for i in range(0,16,4))
            host=socket.inet_ntop(socket.AF_INET if family==4 else socket.AF_INET6,raw)
            if host=='0.0.0.0':host='127.0.0.1'
            if host=='::':host='::1'
            result.append((family,host,port))
    return result
baseline=listeners();dns={row for row in baseline if row[1]=='127.0.0.11'}
initial=[row for row in baseline if row not in dns]
(root/'ready.json').write_text(json.dumps({'initial_listeners':len(initial)}))
started=previous=time.monotonic()
while time.monotonic()-started<120 and not (root/'stop').exists():
    now=time.monotonic();largest_gap=max(largest_gap,now-previous);previous=now;samples+=1
    for family,host,port in listeners():
        if (family,host,port) in dns:continue
        key=str(family)+':'+str(port)
        record=observed.setdefault(key,{'family':family,'port':port,'http_status':None})
        if record['http_status'] is not None:continue
        connection=http.client.HTTPConnection(host,port,timeout=.03)
        try:
            connection.request('GET','/version')
            response=connection.getresponse()
            if 100<=response.status<=599:record['http_status']=response.status
        except (OSError,http.client.HTTPException):pass
        finally:connection.close()
    time.sleep(.001)
(root/'result.json').write_text(json.dumps({'samples':samples,'max_sample_gap_seconds':largest_gap,
    'elapsed_seconds':time.monotonic()-started,'initial_listeners':len(initial),
    'listeners':list(observed.values()),'stopped_by_controller':(root/'stop').exists()}))
'''


def classify(receipt):
    if receipt.get('initial_listeners') != 0 or receipt.get('stopped_by_controller') is not True or receipt.get('samples', 0) < 2:
        return 'UNSUPPORTED'
    if any(row.get('http_status') is not None for row in receipt.get('listeners', [])):
        return 'FAIL'
    # A listening non-HTTP protocol is not an HTTP violation. Keep the
    # observation incomplete instead of inventing a prohibition on all TCP.
    if receipt.get('listeners') or receipt.get('max_sample_gap_seconds', 999) > .25:
        return 'UNSUPPORTED'
    return 'PASS'


def cleanup_container(name):
    try:
        removed = subprocess.run(['docker','rm','--force',name],capture_output=True,timeout=15)
        if removed.returncode==0:return True
        # Auto-removal may race the controller. Verify disappearance rather
        # than interpreting a concurrent removal as a leaked resource.
        for _ in range(5):
            inspected=subprocess.run(['docker','inspect','--type','container',name],capture_output=True,timeout=10)
            if inspected.returncode:
                return b'No such object' in inspected.stderr or b'No such container' in inspected.stderr
            time.sleep(.1)
    except (OSError,subprocess.SubprocessError):
        pass
    return False


def observe(context):
    prefix = fixed_compose(context)
    environment = {**os.environ, **context.get('env', {})}
    suffix = secrets.token_hex(8)
    monitor, candidate = 'data-cli-monitor-' + suffix, 'data-cli-listener-' + suffix
    resources = [candidate, monitor]
    receipt = {'status': 'INFRA_ERROR', 'cleanup': False, 'command': ['export', 'accounts']}

    def command(args, timeout=20):
        completed = subprocess.run(args, capture_output=True, env=environment, timeout=timeout)
        if completed.returncode:
            raise RuntimeError('controlled CLI observer command failed')
        return completed.stdout

    try:
        identity = command(prefix + ['ps', '-q', 'application']).decode().strip()
        if not re.fullmatch(r'[a-f0-9]{12,64}', identity):
            raise RuntimeError('owned application identity is unavailable')
        application = json.loads(command(['docker', 'inspect', identity]))[0]
        config = application['Config']
        if config.get('Labels', {}).get('com.docker.compose.project') != prefix[3]:
            raise RuntimeError('CLI source application is not evaluator owned')
        entrypoint = config.get('Entrypoint') or []
        if entrypoint[:1] == ['/evaluation-gate/gate']:
            entrypoint = entrypoint[1:]
        networks = sorted(application['NetworkSettings']['Networks'])
        if not entrypoint or not all(isinstance(v, str) and v for v in entrypoint) or not networks:
            raise RuntimeError('CLI entrypoint or owned network requires an adapter')
        with tempfile.TemporaryDirectory(prefix='data-cli-listener-') as temporary:
            root = Path(temporary);public = root/'observation';public.mkdir();public.chmod(0o777)
            values = config.get('Env') or []
            if any(not isinstance(v, str) or '\n' in v or '\r' in v for v in values):
                raise RuntimeError('CLI environment representation requires an adapter')
            secret_input = root/'environment';secret_input.write_text('\n'.join(values)+'\n');secret_input.chmod(0o600)
            command(['docker', 'run', '--detach', '--rm', '--name', monitor,
                     '--network', networks[0], '--read-only', '--user', '65534:65534',
                     '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges', '--pids-limit', '32',
                     '--memory', '128m', '--cpus', '0.5', '--volume', str(public)+':/probe',
                     '--entrypoint', 'python3', 'python:3.12-alpine', '-c', MONITOR])
            for network in networks[1:]:
                command(['docker', 'network', 'connect', network, monitor])
            deadline = time.monotonic()+15
            while not (public/'ready.json').exists() and time.monotonic()<deadline:
                time.sleep(.02)
            if not (public/'ready.json').exists():
                raise RuntimeError('CLI monitor did not become ready before product start')
            args = ['docker', 'create', '--name', candidate, '--network', 'container:'+monitor,
                    '--env-file', str(secret_input), '--pids-limit', '128', '--memory', '512m', '--cpus', '1',
                    '--entrypoint', entrypoint[0]]
            if config.get('User'):args += ['--user', config['User']]
            if config.get('WorkingDir'):args += ['--workdir', config['WorkingDir']]
            command(args + [application['Image']] + entrypoint[1:] + ['export', 'accounts'])
            command(['docker', 'start', candidate])
            code = command(['docker', 'wait', candidate], timeout=60).decode().strip()
            if not re.fullmatch(r'\d+', code):raise RuntimeError('CLI exit status unavailable')
            (public/'stop').write_text('stop')
            deadline = time.monotonic()+5
            while not (public/'result.json').exists() and time.monotonic()<deadline:
                time.sleep(.02)
            observed = json.loads((public/'result.json').read_text())
            receipt.update(observed, exit_code=int(code), status=classify(observed))
            if int(code)!=0:
                receipt.update(status='UNSUPPORTED', detail='CLI control export did not succeed')
    except (OSError, ValueError, KeyError, IndexError, RuntimeError, subprocess.SubprocessError) as error:
        receipt.update(status='INFRA_ERROR', detail='controlled CLI listener observation unavailable: '+type(error).__name__)
    finally:
        clean = True
        for name in resources:
            removed = cleanup_container(name)
            clean = clean and removed
        receipt['cleanup']=clean
        if not clean:receipt.update(status='INFRA_ERROR', detail='CLI listener observer cleanup failed')
    return receipt
