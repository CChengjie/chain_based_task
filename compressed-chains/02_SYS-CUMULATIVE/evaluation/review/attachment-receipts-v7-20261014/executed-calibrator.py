#!/usr/bin/env python3
"""Real isolated short receipt calibration; never certifies the one-hour lifetime."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
E=Path(__file__).resolve().parents[1];TASK=E.parent
sys.path.insert(0,str(E/'runtime'))
import attachment_receipts as receipts
from long_horizon import restart_application
from candidate_source import snapshot
from evaluator_source import snapshot as evaluator_snapshot

METADATA_ALIASES={'id':'content','filename':'body','media_type':'type','size':'length','expires_at':'message'}
MUTATIONS={
 'positive':None,
 'positive-alternate-route':('"/api/v1/portal/attachments/resolve"','"/api/v1/staging/receipt"'),
 'positive-alternate-metadata':(
  'map[string]any{"attachment_id": item.ID, "filename": item.Name, "media_type": item.MediaType, "size": len(body), "expires_at": item.ExpiresAt.Format(time.RFC3339)}',
  'map[string]any{"content": item.ID, "body": item.Name, "type": item.MediaType, "length": len(body), "message": item.ExpiresAt.Format(time.RFC3339)}'),
 'wrong-owner':('if item.Owner != "" {','if false && item.Owner != "" {'),
 'anonymous-requires-session':('if item.Owner != "" {','if item.Owner != "" || actor == "" {'),
 'wrong-ttl-early':('expires := time.Now().UTC().Add(time.Hour)','expires := time.Now().UTC().Add(-time.Second)'),
}


def run(variant,output):
    folder=output/variant;folder.mkdir();started=time.monotonic()
    project='c311-eval-receipts-'+str(os.getpid())+'-'+variant;network=project+'-net'
    env=os.environ.copy()
    for line in (TASK/'runtime/compose.env').read_text().splitlines():
        if line and not line.startswith('#') and '=' in line:
            key,value=line.split('=',1);env[key]=value
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    env.update(APP_PORT=str(port),APP_BASE_URL=f'http://127.0.0.1:{port}',CITY_NETWORK=network)
    result={'schema':'sys-attachment-receipts-calibration-v1','variant':variant,'status':'INFRA_ERROR','cleanup':False,
            'probe_sha256':hashlib.sha256((E/'runtime/attachment_receipts.py').read_bytes()).hexdigest(),
            'calibrator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'coverage_boundary':'Only live receipt, authority and restart behavior; real one-hour expiry requires the long suite.'}
    evaluator=evaluator_snapshot(E)
    evaluator_path=folder/'evaluator-source.json';evaluator_path.write_text(json.dumps(evaluator,sort_keys=True,indent=2)+'\n')
    result['evaluator_source_sha256']=hashlib.sha256(evaluator_path.read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory(prefix='sys-receipt-calibration-') as tmp:
        candidate=Path(tmp)/'customer-system';shutil.copytree(TASK/'ref-answer/customer-system',candidate)
        reference=snapshot(candidate);(folder/'reference-source.json').write_text(json.dumps(reference,sort_keys=True,indent=2)+'\n')
        result['reference_tree_sha256']=reference['tree_sha256']
        mutation=MUTATIONS[variant]
        if mutation:
            source=candidate/'cmd/app/10_sys05.go';before=source.read_text();old,new=mutation
            if before.count(old)!=1:raise ValueError('mutation location is ambiguous')
            source.write_text(before.replace(old,new))
            if variant in ('positive-alternate-route','positive-alternate-metadata'):
                capability=candidate/'API-CAPABILITIES.json';value=json.loads(capability.read_text())
                if variant=='positive-alternate-route':value['attachment_receipt_resolution']['path']='/api/v1/staging/receipt'
                else:value['attachment_receipt_resolution']['response_fields']=METADATA_ALIASES
                capability.write_text(json.dumps(value,indent=2)+'\n')
        (folder/'mutation.json').write_text(json.dumps({'mutation':mutation},indent=2)+'\n')
        changed=snapshot(candidate);(folder/'variant-source.json').write_text(json.dumps(changed,sort_keys=True,indent=2)+'\n')
        result['variant_tree_sha256']=changed['tree_sha256']
        compose=['docker','compose','--project-name',project,'--file',str(candidate/'docker-compose.yml')]
        def command(args,log,timeout):
            with (folder/log).open('w') as stream:subprocess.run(args,env=env,stdout=stream,stderr=subprocess.STDOUT,check=True,timeout=timeout)
        try:
            command(['docker','network','create',network],'network.log',30)
            command(compose+['up','--build','-d'],'build.log',600)
            deadline=time.monotonic()+120;client=receipts.Client(env['APP_BASE_URL'])
            while time.monotonic()<deadline:
                try:
                    if client.request('GET','/healthz')[0]==200:break
                except OSError:pass
                time.sleep(1)
            else:raise RuntimeError('readiness timeout')
            receipt=receipts.quick(env['APP_BASE_URL'],{'candidate':str(candidate),'compose':compose,'env':env},restart_application)
            path=folder/'receipt.json';path.write_text(json.dumps(receipt,indent=2)+'\n')
            result.update(receipt_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                          failed_checks=[c['id'] for c in receipt['checks'] if c['status']=='FAIL'])
            result['status']=receipt['status'] if variant.startswith('positive') else 'DETECTED' if receipt['status']=='FAIL' else 'NOT_DETECTED' if receipt['status']=='PASS' else receipt['status']
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as error:
            result['error']=type(error).__name__+'; build/launch/probe incomplete'
        finally:
            try:
                command(compose+['down','--volumes','--remove-orphans'],'cleanup.log',60)
                command(['docker','network','rm',network],'network-cleanup.log',30)
                result['cleanup']=True
            except (OSError,subprocess.SubprocessError):result['status']='INFRA_ERROR';result['cleanup']=False
            result['candidate_source_unchanged']=snapshot(candidate)==changed
            result['evaluator_source_unchanged']=evaluator_snapshot(E)==evaluator
            if not result['candidate_source_unchanged'] or not result['evaluator_source_unchanged']:
                result['status']='INFRA_ERROR';result['error']='candidate or evaluator source changed during calibration'
            result['seconds']=round(time.monotonic()-started,3)
            (folder/'results.json').write_text(json.dumps(result,indent=2)+'\n')
            print(json.dumps(result),flush=True)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--variants',nargs='+',choices=MUTATIONS,default=list(MUTATIONS));args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(E/'runtime/attachment_receipts.py',args.output/'executed-probe.py')
    shutil.copyfile(Path(__file__),args.output/'executed-calibrator.py')
    results=[run(variant,args.output) for variant in args.variants]
    (args.output/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    return 0 if all(result['status'] in ('PASS','DETECTED') and result['cleanup'] for result in results) else 1

if __name__=='__main__':raise SystemExit(main())
