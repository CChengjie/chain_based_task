#!/usr/bin/env python3
"""Build the delivered Dockerfile without and with an explicit version override."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import uuid


def build_command(candidate, image, override):
    args = ['docker', 'build', '--tag', image, '--file', str(candidate/'Dockerfile')]
    if override is not None:
        args += ['--build-arg', 'BUILD_VERSION='+override]
    return args+[str(candidate)]


def contains_identity(text, expected):
    return re.search(r'(?<![A-Za-z0-9_.-])'+re.escape(expected)+r'(?![A-Za-z0-9_.-])',text) is not None


def observe(candidate):
    checks = []
    observations = []
    owned_images = []
    owned_containers = []
    cleanup = True
    status = 'INFRA_ERROR'
    identifier = 'sys-build-identity-'+uuid.uuid4().hex[:16]
    try:
        with tempfile.TemporaryDirectory(prefix='sys-build-identity-') as directory:
            for label, override in (('default', None), ('override', identifier+'-embedded')):
                image = identifier+'-'+label
                owned_images.append(image)
                with (Path(directory)/label).open('w+') as log:
                    build = subprocess.run(build_command(candidate,image,override),stdout=log,stderr=subprocess.STDOUT,timeout=600)
                    log.seek(0); output = log.read()
                observations.append({'label':label,'build_exit':build.returncode,'build_log_sha256':hashlib.sha256(output.encode()).hexdigest()})
                if build.returncode:
                    if re.search(r'failed to resolve source metadata|TLS handshake timeout|network is unreachable|failed to fetch anonymous token|dial unix.*docker|i/o timeout',output,re.I):
                        raise RuntimeError('build dependency or Docker transport unavailable')
                    checks.append({'id':label+'.embedded-version','status':'FAIL','reason':'candidate Dockerfile failed to build'})
                    continue
                container = image+'-version'
                owned_containers.append(container)
                result = subprocess.run(['docker','run','--name',container,'--network','none','--read-only',
                    '--cap-drop','ALL','--security-opt','no-new-privileges','--pids-limit','64','--memory','256m','--cpus','1',
                    '-e','BUILD_VERSION='+identifier+'-runtime',image,'version'],capture_output=True,timeout=15)
                expected = override or 'city311-development'
                try: text = result.stdout.decode('utf-8')
                except UnicodeDecodeError: text = ''
                passed = result.returncode==0 and contains_identity(text, expected)
                checks.append({'id':label+'.embedded-version','status':'PASS' if passed else 'FAIL',
                               'reason':'default-entrypoint version reports the build identity without database/runtime configuration'})
                observations[-1].update(version_exit=result.returncode,output_sha256=hashlib.sha256(result.stdout).hexdigest(),
                                        output_ends_with_newline=result.stdout.endswith(b'\n'))
            status = 'PASS' if len(checks)==2 and all(c['status']=='PASS' for c in checks) else 'FAIL'
    except subprocess.TimeoutExpired:
        status='INFRA_ERROR'
    except (OSError,RuntimeError):
        status='INFRA_ERROR'
    finally:
        for container in owned_containers:
            cleanup = subprocess.run(['docker','rm','-f',container],capture_output=True,timeout=30).returncode==0 and cleanup
        for image in owned_images:
            exists = subprocess.run(['docker','image','inspect',image],capture_output=True,timeout=30).returncode==0
            if exists:cleanup = subprocess.run(['docker','image','rm',image],capture_output=True,timeout=30).returncode==0 and cleanup
    if not cleanup:status='INFRA_ERROR'
    return {'schema':'sys-build-identity-v1','status':status,'checks':checks,'observations':observations,
            'cleanup':cleanup,'coverage_gaps':[],
            'boundary':'Build context is exactly the delivered tree; this probe does not establish absence of downloaded prebuilt product code.'}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--context',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    context=json.loads(args.context.read_text())
    result=observe(Path(context['candidate']).resolve())
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    raise SystemExit(0 if result['status']=='PASS' else 20 if result['status']=='INFRA_ERROR' else 1)
