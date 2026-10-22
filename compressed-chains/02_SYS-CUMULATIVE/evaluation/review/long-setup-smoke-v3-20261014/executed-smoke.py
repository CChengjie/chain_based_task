#!/usr/bin/env python3
"""Run real isolated setup for fixed SYS lifetimes; never certifies expiry."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

E=Path(__file__).resolve().parents[1];TASK=E.parent
sys.path.insert(0,str(E/'runtime'))
import candidate_source
import evaluator_source
import long_horizon
import secret_registry
# long_horizon installs the supplied product client and City fixture imports.
import evaluate
import runtime_fixture

SETUP_IDS={'setup.'+name+'.'+boundary for name in ('reset','link','idle') for boundary in ('before','after')}
SETUP_IDS|={'setup.absolute'}
SETUP_IDS|={'setup.attachment.'+kind+'.'+boundary for kind in ('anonymous','owner') for boundary in ('before','after')}


def write(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_smoke(receipt):
    checks=receipt.get('checks',[]);setup=[item for item in checks if item.get('id','').startswith('setup.')]
    if receipt.get('status')!='SETUP_ONLY' or len(setup)!=len(SETUP_IDS) or {item['id'] for item in setup}!=SETUP_IDS or any(item.get('status')!='PASS' for item in setup):
        raise ValueError('setup smoke did not observe every required independent prerequisite')
    pending=[item for item in checks if not item.get('id','').startswith('setup.')]
    if not pending or any(item.get('status')!='NOT_RUN' for item in pending):
        raise ValueError('setup smoke contains a lifetime result instead of pending observations')
    if receipt.get('lifetimes_seconds')!={'reset':900,'link':900,'idle_session':1800,'absolute_session':28800,'attachment_receipt':3600}:
        raise ValueError('setup smoke does not retain the normative lifetimes')
    return setup,len(pending)


def run(output):
    output.mkdir(parents=True,exist_ok=False)
    frozen=evaluator_source.snapshot(E);reference=candidate_source.snapshot(TASK/'ref-answer/customer-system')
    city_inputs=candidate_source.snapshot(TASK/'runtime')
    for name,value in (('evaluator-source.json',frozen),('candidate-source.json',reference),('city-input-source.json',city_inputs)):
        write(output/name,value)
    shutil.copyfile(Path(__file__),output/'executed-smoke.py')
    result={'schema':'sys-long-setup-smoke-v1','status':'INFRA_ERROR','setup_results':[],'cleanup':False,
            'producer_sha256':digest(Path(__file__)),'evaluator_source_sha256':digest(output/'evaluator-source.json'),
            'candidate_source_sha256':digest(output/'candidate-source.json'),'city_input_source_sha256':digest(output/'city-input-source.json'),
            'certifies_lifetimes':False,'boundary':'Real prerequisite setup only. Every scheduled lifetime observation remains NOT_RUN. Formal acceptance still requires two complete real eight-hour rounds.'}
    started=time.monotonic();project='c311-eval-long-setup-'+str(os.getpid());network=project+'-net'
    env=dict(os.environ)
    for line in (TASK/'runtime/compose.env').read_text().splitlines():
        if line and not line.startswith('#') and '=' in line:
            key,value=line.split('=',1);env[key]=value
    port=evaluate.free_port();env.update(APP_PORT=str(port),APP_BASE_URL=f'http://127.0.0.1:{port}',CITY_NETWORK=network)
    with tempfile.TemporaryDirectory(prefix='sys-long-setup-smoke-') as directory:
        private=Path(directory);product=private/'customer-system';shutil.copytree(TASK/'ref-answer/customer-system',product)
        compose=['docker','compose','--project-name',project,'--file',str(product/'docker-compose.yml')]
        episode=private/'episode';shutil.copytree(TASK/'runtime',episode/'runtime')
        fixture=None;network_created=False
        overrides={'C311_SECRET_REGISTRY_DIR':str(private/'http-observations'),'C311_PRODUCT_BASE_URL':env['APP_BASE_URL'],'C311_CASE_ID':'long-setup-smoke'}
        saved={key:os.environ.get(key) for key in overrides};os.environ.update(overrides)
        def public_text(value):
            entries=[{'value':env[key],'match':secret_registry.match_mode(env[key])}
                     for key in secret_registry.RUNTIME_SECRETS if env.get(key)]
            return secret_registry.redact_entries(value,entries+secret_registry.load_registry(private/'http-observations'))
        def command(arguments,name,timeout=600):
            # Command output is private until deterministic credential redaction.
            log=private/name
            with log.open('w') as stream:
                process=subprocess.run(arguments,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=timeout)
            (output/name).write_text(public_text(log.read_text(errors='replace')))
            if process.returncode:raise subprocess.CalledProcessError(process.returncode,arguments)
        try:
            if candidate_source.snapshot(product)!=reference:raise ValueError('candidate copy differs from frozen source')
            command(['docker','network','create',network],'network-create.log',30);network_created=True
            fixture=runtime_fixture.start_services(episode,network,env,project,evaluate.free_port,private)
            command(compose+['up','--build','-d'],'build-launch.log')
            client=evaluate.Client(env['APP_BASE_URL']);deadline=time.monotonic()+120
            while time.monotonic()<deadline:
                try:
                    if client.request('GET','/healthz')[0]==200:break
                except (OSError,TimeoutError):pass
                time.sleep(1)
            else:raise RuntimeError('candidate readiness timeout')
            context={'env':env,'candidate':str(product),'compose':compose,**fixture}
            receipt_path=private/'long-setup.json';runner=long_horizon.LongHorizon(env['APP_BASE_URL'],context,receipt_path)
            code=runner.run(setup_only=True)
            receipt=json.loads(receipt_path.read_text())
            public=public_text(json.dumps(receipt,indent=2))
            (output/'long-setup.json').write_text(public+'\n')
            result['receipt_sha256']=digest(output/'long-setup.json')
            result['setup_results']=[item for item in json.loads(public)['checks'] if item['id'].startswith('setup.')]
            if code!=0:
                result['status']=receipt['status'];result['error']='real long-horizon prerequisite setup failed'
            else:
                _,pending=checked_smoke(receipt);result.update(status='SETUP_ONLY',scheduled_observations_not_run=pending)
        except (OSError,RuntimeError,ValueError,KeyError,subprocess.SubprocessError) as error:
            result['error']=type(error).__name__+'; setup smoke incomplete'
        finally:
            cleanup_errors=[]
            operations=[(compose+['down','--volumes','--remove-orphans','--rmi','local'],'candidate-cleanup.log')]
            if fixture:operations.append((fixture['services_compose']+['down','--volumes','--remove-orphans'],'city-cleanup.log'))
            else:
                # start_services cleans on failure; repeat against only its
                # private generated configuration to verify owned cleanup.
                for path in private.glob('sys-city-runtime-*/services.json'):
                    operations.append((['docker','compose','--project-name',project+'-city','--file',str(path),'down','--volumes','--remove-orphans'],'city-failed-setup-cleanup.log'))
            if network_created:operations.append((['docker','network','rm',network],'network-cleanup.log'))
            for arguments,name in operations:
                try:command(arguments,name,60)
                except (OSError,subprocess.SubprocessError):cleanup_errors.append(name)
            result['candidate_source_unchanged']=candidate_source.snapshot(product)==reference
            result['evaluator_source_unchanged']=evaluator_source.snapshot(E)==frozen
            result['city_input_source_unchanged']=candidate_source.snapshot(TASK/'runtime')==city_inputs
            result['cleanup']=not cleanup_errors
            if cleanup_errors:result.update(status='INFRA_ERROR',cleanup_errors=cleanup_errors)
            if not all(result[key] for key in ('candidate_source_unchanged','evaluator_source_unchanged','city_input_source_unchanged')):
                result.update(status='INFRA_ERROR',error='candidate, evaluator or supplied City inputs changed during setup smoke')
            for key,value in saved.items():
                if value is None:os.environ.pop(key,None)
                else:os.environ[key]=value
    result['seconds']=round(time.monotonic()-started,3)
    write(output/'results.json',result);print(json.dumps(result),flush=True)
    return 0 if result['status']=='SETUP_ONLY' and result['cleanup'] else 1


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();return run(args.output.resolve())

if __name__=='__main__':raise SystemExit(main())
