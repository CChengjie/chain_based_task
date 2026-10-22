#!/usr/bin/env python3
"""Exercise the catalog observer against two independent real PostgreSQL layouts."""
import argparse
import json
from pathlib import Path
import secrets
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
from sys_foundation_probe import Probe


def validate(output):
    container='c311-data-layout-'+secrets.token_hex(6)
    receipt={'schema':'record-layout-calibration-v1','results':[],'cleanup':False,
             'scope':'Real catalog/JSON observation compatibility, not whole-product Contract certification.'}
    selectors={'account':['public-account','changed display'],'help':['HOME','published help']}
    def command(args,timeout=30):
        result=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
        if result.returncode:
            detail=result.stderr.strip() if 'psql' in args else 'Docker operation '+args[1]+' exited '+str(result.returncode)
            raise RuntimeError(detail)
        return result.stdout.strip()
    def sql(statement):
        return command(['docker','exec',container,'psql','-X','-qAt','-v','ON_ERROR_STOP=1','-U','postgres','-d','layouts','-c',statement])
    def ready():
        deadline=time.monotonic()+40
        while time.monotonic()<deadline:
            result=subprocess.run(['docker','exec',container,'pg_isready','-h','127.0.0.1','-U','postgres','-d','layouts'],capture_output=True,timeout=5)
            if result.returncode==0:return
            time.sleep(.2)
        raise RuntimeError('layout PostgreSQL readiness timeout')
    try:
        command(['docker','run','--detach','--rm','--name',container,'--network','none',
                 '--memory','512m','--cpus','1','--env','POSTGRES_PASSWORD='+secrets.token_hex(24),
                 '--env','POSTGRES_DB=layouts','postgres:16-alpine'])
        ready()
        probe=object.__new__(Probe);probe.sql=sql
        for layout in ('relational','aggregate'):
            sql('CREATE SCHEMA trial')
            if layout=='relational':
                sql("CREATE TABLE trial.people(identity_key text, caption text, version integer, updated_at timestamptz); INSERT INTO trial.people VALUES ('public-account','changed display',7,'2026-10-16T05:00:00Z'); CREATE TABLE trial.words(identity_key text, body text, version integer); INSERT INTO trial.words VALUES ('HOME','published help',3)")
                corrupt="UPDATE trial.people SET version=1,updated_at='2026-10-16T06:00:00Z'"
                remove='DELETE FROM trial.people'
            else:
                value={'accounts':{'physical-id':{'id':'public-account','display':'changed display','version':7,'updated_at':'2026-10-16T05:00:00Z'}},
                       'content':[{'key':'HOME','body':'published help','version':3}]}
                sql("CREATE TABLE trial.bucket(bucket_key text,payload jsonb); INSERT INTO trial.bucket VALUES ('one',$fixture$"+json.dumps(value)+"$fixture$::jsonb)")
                corrupt="UPDATE trial.bucket SET payload=jsonb_set(payload,'{accounts,physical-id,version}','1')"
                remove="UPDATE trial.bucket SET payload=payload-'accounts'"
            baseline=probe.class_snapshot(selectors)
            command(['docker','restart',container]);ready()
            stable=probe.class_snapshot(selectors)
            sql(corrupt);changed=probe.class_snapshot(selectors)
            sql(remove);missing=probe.class_snapshot(selectors,allow_missing=True)
            checks={'observed_all_records':all(baseline['classes'].values()),'restart_preserved':stable==baseline,
                    'metadata_loss_detected':changed['classes']['account']!=baseline['classes']['account'],
                    'unrelated_content_stable':changed['classes']['help']==baseline['classes']['help'],
                    'record_loss_detected':not missing['classes']['account']}
            receipt['results'].append({'layout':layout,'checks':checks,'baseline':baseline})
            sql('DROP SCHEMA trial CASCADE')
        receipt['status']='PASS' if all(all(row['checks'].values()) for row in receipt['results']) else 'FAIL'
    except (OSError,RuntimeError,ValueError,subprocess.SubprocessError) as error:
        receipt.update(status='INFRA_ERROR',error=type(error).__name__,detail=str(error))
    finally:
        result=subprocess.run(['docker','rm','--force','--volumes',container],capture_output=True,timeout=20)
        receipt['cleanup']=result.returncode==0 or b'No such container' in result.stderr
        if not receipt['cleanup']:receipt['status']='INFRA_ERROR'
        output.parent.mkdir(parents=True,exist_ok=True)
        output.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'status':receipt['status'],'layouts':len(receipt['results']),'cleanup':receipt['cleanup']}))
    return 0 if receipt['status']=='PASS' else 1


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    raise SystemExit(validate(parser.parse_args().output))
