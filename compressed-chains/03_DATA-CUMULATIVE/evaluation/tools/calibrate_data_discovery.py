#!/usr/bin/env python3
"""Run fixed source mutations against frozen, real DATA evaluator probe groups.
All candidates are copies. Only uniquely owned Compose resources are removed.
A compile/setup failure or a missing check never counts as mutant detection.
"""
import argparse
import hashlib
import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
from datetime import datetime, timezone
import urllib.error
import urllib.request
from pathlib import Path

MUTANTS = [('discovery.empty-models', 'gateway', 'cmd/app/data_dal.go', 'jsonResponse(w, 200, map[string]any{"models": declaredDATAModels()})', 'jsonResponse(w, 200, map[string]any{"models": []dataModel{}})', ['gateway.discovery.models']), ('discovery.import-count', 'gateway', 'cmd/app/data_imports.go', 'rows = append(rows, dataOperationProjection(operation))', 'row := dataOperationProjection(operation); row["record_count"] = operation.RecordCount + 1; rows = append(rows, row)', ['gateway.discovery.imports']), ('discovery.event-order', 'gateway', 'cmd/app/data_lists.go', 'serveDATAListLocked(w, r, s, "events", actor, rows)', 'for left, right := 0, len(rows)-1; left < right; left, right = left+1, right-1 { rows[left], rows[right] = rows[right], rows[left] }; serveDATAListLocked(w, r, s, "events", actor, rows)', ['gateway.discovery.events']), ('discovery.client-scope', 'gateway', 'cmd/app/data_types.go', 'Scopes: []string{"crm.export"}, Active: true, RegisteredAt:', 'Scopes: []string{"crm.export", "ungranted.admin"}, Active: true, RegisteredAt:', ['gateway.discovery.client-register.1', 'gateway.discovery.client-register.2', 'gateway.discovery.client-register.3']), ('discovery.import-synchronous', 'gateway', 'cmd/app/data_imports.go', 'jsonResponse(w, 202, dataOperationProjection(operation))', 'jsonResponse(w, 200, dataOperationProjection(operation))', ['gateway.discovery.import-acceptance.success.1', 'gateway.discovery.import-acceptance.success.2', 'gateway.discovery.import-acceptance.failure.1', 'gateway.discovery.import-acceptance.failure.2'])]

# Core defect cohorts use the same source-bound calibration executor.
MUTANTS += [('gateway.csrf', 'gateway', 'cmd/app/data_gateway.go', 'if mutation && actor != "" && !callback && !bearerOperation && !hmac.Equal', 'if false && mutation && actor != "" && !callback && !bearerOperation && !hmac.Equal', ['gateway.csrf.missing', 'gateway.csrf.invalid', 'gateway.csrf.cross-session']), ('gateway.version', 'gateway', 'cmd/app/data_types.go', 'return identityExpectedVersion(w, r, max(1, version))', 'return true', ['gateway.version.stale', 'gateway.version.current-value', 'gateway.version.stale-unchanged']), ('models.metadata', 'gateway', 'cmd/app/data_dal.go', 'jsonResponse(w, 200, map[string]any{"models": declaredDATAModels()})', 'models := declaredDATAModels(); models[0].Fields[0].Type = "INVALID_TYPE"; jsonResponse(w, 200, map[string]any{"models": models})', ['gateway.models.fields.account.1', 'gateway.models.fields.account.2']), ('lists.operators', 'lists', 'cmd/app/data_lists.go', 'case "ne":\n\t\t\tok = !present || cmp != 0', 'case "ne":\n\t\t\tok = present && cmp == 0', ['lists.matrix.audit.truth.1', 'lists.matrix.receipts.truth.1']), ('events.persistence', 'events', 'cmd/app/sys_storage.go', 's.committedDATARecords = nil\n\treturn s.finishDATAChangeLocked(ctx)', 's.committedDATARecords = nil\n s.data.Events = nil\n\treturn s.finishDATAChangeLocked(ctx)', ['events.restart-retains-log']), ('sink.authentication', 'sink', 'cmd/app/data_sink.go', 'if secret == "" || timeErr != nil || sigErr != nil || len(supplied) != sha256.Size || !hmac.Equal(supplied, mac.Sum(nil)) || age > 300*time.Second || age < -300*time.Second {', 'if false && (secret == "" || timeErr != nil || sigErr != nil || len(supplied) != sha256.Size || !hmac.Equal(supplied, mac.Sum(nil)) || age > 300*time.Second || age < -300*time.Second) {', ['sink.wrong-signature', 'sink.body-tamper', 'sink.auth-failure-no-receipt']), ('sink.replay', 'sink', 'cmd/app/data_sink.go', 'if receipt.SinkKey == parts[0] && receipt.MessageID != nil && *receipt.MessageID == messageID {', 'if false && receipt.SinkKey == parts[0] && receipt.MessageID != nil && *receipt.MessageID == messageID {', ['sink.replay-original', 'sink.replay-no-duplicate', 'sink.replay-after-restart'])]

MUTANTS += [('docs.profile-field-type', 'gateway', 'cmd/app/data_gateway_routes.go',
             'const profile = "email login_identifier display_name actor_type',
             'const profile = "email login_identifier display_name:integer actor_type',
             ['gateway.extra.docs.observed-representations'])]

MUTANTS += [
    ('discovery.import-history-truncation', 'gateway', 'cmd/app/data_imports.go',
     'rows = append(rows, dataOperationProjection(operation))',
     'newer := 0; for _, other := range s.data.Imports { if other.CreatedAt > operation.CreatedAt || (other.CreatedAt == operation.CreatedAt && other.OperationID > operation.OperationID) { newer++ } }; if newer < 2 { rows = append(rows, dataOperationProjection(operation)) }',
     ['gateway.discovery.imports']),
    ('discovery.import-duplicates', 'gateway', 'cmd/app/data_imports.go',
     'rows = append(rows, dataOperationProjection(operation))',
     'rows = append(rows, dataOperationProjection(operation), dataOperationProjection(operation))',
     ['gateway.discovery.imports']),
    ('discovery.import-status', 'gateway', 'cmd/app/data_imports.go',
     'rows = append(rows, dataOperationProjection(operation))',
     'row := dataOperationProjection(operation); row["status"] = "RUNNING"; rows = append(rows, row)',
     ['gateway.discovery.imports']),
]

INVOCATIONS = []

# Retain the newest events so a tail-only restart observer would miss the loss.
MUTANTS += [('events.history-truncation', 'events', 'cmd/app/sys_storage.go',
             's.committedDATARecords = nil\n\treturn s.finishDATAChangeLocked(ctx)',
             's.committedDATARecords = nil\n if len(s.data.Events) > 8 { s.data.Events = s.data.Events[len(s.data.Events)-8:] }\n\treturn s.finishDATAChangeLocked(ctx)',
             ['events.restart-retains-log'])]


def filehash(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def manifest(root):
    files={str(p.relative_to(root)):filehash(p) for p in sorted(root.rglob('*')) if p.is_file() and '__pycache__' not in str(p)}
    return {'sha256':hashlib.sha256(json.dumps(files,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'files':files}
def invoke(command, log=None, timeout=180, env=None):
    started = time.monotonic()
    if log:
        with Path(log).open('w') as output:
            result=subprocess.run(command,stdout=output,stderr=subprocess.STDOUT,timeout=timeout,env=env)
    else: result=subprocess.run(command,capture_output=True,text=True,timeout=timeout,env=env)
    INVOCATIONS.append({'command': command, 'exit_code': result.returncode,
                        'elapsed_seconds': round(time.monotonic() - started, 3), 'timeout_seconds': timeout,
                        'log': str(log) if log else None})
    return result

def run_group(image, group, root, probe, settings, case):
    project='c311-eval-mutant-'+secrets.token_hex(5)
    case.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix=project) as directory:
        directory=Path(directory)
        listener=socket.socket();listener.bind(('127.0.0.1',0));port=listener.getsockname()[1];listener.close()
        base='http://127.0.0.1:'+str(port)
        password=secrets.token_urlsafe(24)
        env={**settings,'APP_BASE_URL':base,'HTTP_ADDR':':8080','DATABASE_URL':f'postgres://postgres:{password}@postgresql:5432/city311?sslmode=disable','GATEWAY_SINK_SECRET':secrets.token_urlsafe(40),'OAUTH_AUDIENCE':'city311-integration','EXPORT_PAGE_SIZE_DEFAULT':'50'}
        compose={'services':{'postgresql':{'image':'postgres:16-alpine','environment':{'POSTGRES_DB':'city311','POSTGRES_PASSWORD':password},'volumes':['data:/var/lib/postgresql/data']},'application':{'image':image,'environment':env,'ports':[f'127.0.0.1:{port}:8080']}},'volumes':{'data':{}}}
        config=directory/'compose.json';config.write_text(json.dumps(compose));config.chmod(0o600)
        prefix=['docker','compose','--project-name',project,'--file',str(config)]
        context=directory/'context.json';context.write_text(json.dumps({'env':env,'compose':prefix}));context.chmod(0o600)
        result={'status':'INFRA_ERROR','reason':'group did not complete'}
        cleanup={'project':project,'cleanup_exit_code':None}
        try:
            up=invoke(prefix+['up','-d'],case/'start.log')
            if up.returncode:
                result={'status':'INFRA_ERROR','reason':'compose startup failed','exit_code':up.returncode}
            else:
                deadline=time.monotonic()+120;ready=False
                while time.monotonic()<deadline:
                    try:
                        with urllib.request.urlopen(base+'/healthz',timeout=2) as response:
                            if response.status==200:ready=True;break
                    except (OSError,urllib.error.URLError):time.sleep(.25)
                if not ready:
                    result={'status':'PRODUCT_STARTUP_FAILED','reason':'health never reached 200; no target check executed'}
                else:
                    observed=invoke([sys.executable,str(probe),'--base-url',base,'--context-json',str(context),'--output',str(case/'receipt.json'),'--group',group],case/'probe.log',timeout=900)
                    if not (case/'receipt.json').is_file():
                        result={'status':'INFRA_ERROR','reason':'probe emitted no receipt','exit_code':observed.returncode}
                    else:
                        receipt=json.loads((case/'receipt.json').read_text())
                        checks=receipt['checks']
                        result={'status':receipt['status'],'checks':{r['id']:r['status'] for r in checks},'receipt_sha256':filehash(case/'receipt.json'),'exit_code':observed.returncode,
                                'group_completed':receipt.get('groups',{}).get(group,{}).get('completed') is True,
                                'controls_passed':all(r['status']=='PASS' for r in checks if r.get('observable_id')=='CONTROL'),
                                'all_checks_observed':bool(checks) and len({r['id'] for r in checks})==len(checks) and all(r['status'] in ('PASS','FAIL') for r in checks)}
        except (Exception,KeyboardInterrupt) as error:
            result={'status':'INTERRUPTED' if isinstance(error,KeyboardInterrupt) else 'INFRA_ERROR','reason':type(error).__name__+': group execution incomplete'}
        finally:
            try:
                down=invoke(prefix+['down','--volumes','--remove-orphans'],case/'cleanup.log',timeout=60)
                cleanup['cleanup_exit_code']=down.returncode
            except (Exception,KeyboardInterrupt) as error:
                cleanup['cleanup_error']=type(error).__name__+': owned Compose cleanup incomplete'
            (case/'resources.json').write_text(json.dumps(cleanup,indent=2)+'\n')
            result['cleanup']=cleanup['cleanup_exit_code']==0
            (case/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--task',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--only',nargs='*',choices=[m[0] for m in MUTANTS])
    args=parser.parse_args();task=args.task.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    selected=[m for m in MUTANTS if not args.only or m[0] in args.only]
    settings=dict(line.split('=',1) for line in (task/'runtime/compose.env').read_text().splitlines() if '=' in line and not line.startswith('#'))
    results=[]
    started_at = datetime.now(timezone.utc).isoformat()
    producer = out / 'producer.py'; shutil.copyfile(Path(__file__).resolve(), producer)
    with tempfile.TemporaryDirectory(prefix='c311-data-calibration-') as tmp:
        tmp=Path(tmp);snapshot=tmp/'task';source=snapshot/'ref-answer/customer-system'
        shutil.copytree(task/'ref-answer/customer-system',source,ignore=shutil.ignore_patterns('__pycache__'))
        for relative in ('evaluation/runtime','evaluation/config','evaluation/review','evaluation/tools','runtime','R','annexes'):
            shutil.copytree(task/relative,snapshot/relative,ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copyfile(task/'evaluation/run.sh', snapshot/'evaluation/run.sh')
        shutil.copyfile(task/'input-sources.json', snapshot/'input-sources.json')
        (snapshot/'B').mkdir()
        shutil.copyfile(task/'B/current-system.md', snapshot/'B/current-system.md')
        sys.path.insert(0, str(snapshot/'evaluation/runtime'))
        import evaluator_source
        probe=snapshot/'evaluation/runtime/data_probe.py'
        binding={'reference':manifest(source),'probe_runtime':manifest(snapshot/'evaluation/runtime'),'input_env_sha256':filehash(task/'runtime/compose.env')}
        (out/'bindings.json').write_text(json.dumps(binding,indent=2)+'\n')
        (out/'reference-source.json').write_text(json.dumps({'schema':'candidate-source-v1','files':binding['reference']['files']},indent=2)+'\n')
        evaluator_binding = evaluator_source.snapshot(snapshot/'evaluation')
        (out/'evaluator-source.json').write_text(json.dumps(evaluator_binding,indent=2)+'\n')
        with tarfile.open(out/'source-and-probe-snapshot.tar.gz','w:gz') as archive:archive.add(snapshot,arcname='task')
        positives={};started=[];images=[];error=None
        order=['positive-'+group for group in sorted({m[1] for m in selected})]+[m[0] for m in selected]
        def save_summary():
            (out/'positives.json').write_text(json.dumps(positives,indent=2)+'\n')
            (out/'summary.json').write_text(json.dumps({'schema':'data-source-mutation-calibration-v1','reference_sha256':binding['reference']['sha256'],'probe_runtime_sha256':binding['probe_runtime']['sha256'],'results':results,'positives':positives,'not_run':[name for name in order if name not in started],'scope':'Only named target checks; no Contract certification inferred.'},indent=2)+'\n')
        def cleanup_image(record):
            record['attempted']=True
            try:
                removed=invoke(['docker','image','rm',record['image']],Path(record['log']),timeout=30)
                record.update(exit_code=removed.returncode,status='PASS' if removed.returncode==0 else 'FAIL')
            except (Exception,KeyboardInterrupt) as caught:
                record.update(exit_code=None,status='FAIL',error=type(caught).__name__+': owned image cleanup incomplete')
            (out/'image-cleanups.json').write_text(json.dumps(images,indent=2)+'\n')
            return record['status']=='PASS'
        tag='c311-data-calibration:'+secrets.token_hex(5)
        images.append({'image':tag,'log':str(out/'positive-image-cleanup.log'),'attempted':False})
        try:
            build_result={'status':'BUILD_ERROR','exit_code':None}
            try:
                build=invoke(['docker','build','-t',tag,str(source)],out/'positive-build.log',timeout=240)
                build_result.update(status='PASS' if build.returncode==0 else 'BUILD_ERROR',exit_code=build.returncode)
            finally:
                (out/'positive-build-result.json').write_text(json.dumps(build_result,indent=2)+'\n')
            if build.returncode:raise RuntimeError('positive source failed to build')
            for group in sorted({m[1] for m in selected}):
                print(json.dumps({'phase':'positive','group':group}),flush=True)
                started.append('positive-'+group)
                positives[group]=run_group(tag,group,tmp,probe,settings,out/('positive-'+group))
                save_summary()
                positive=positives[group]
                if not (positive.get('status') in ('PASS','PARTIAL') and positive.get('exit_code')==0 and positive.get('cleanup') is True
                        and all(positive.get(key) is True for key in ('group_completed','controls_passed','all_checks_observed'))
                        and positive.get('checks') and all(value=='PASS' for value in positive['checks'].values())):
                    raise RuntimeError('positive group or cleanup failed: '+group)
            for identifier,group,path,before,after,targets in selected:
                print(json.dumps({'phase':'mutant','id':identifier,'group':group}),flush=True)
                started.append(identifier)
                clone=tmp/'mutant';case=out/identifier;case.mkdir()
                result={'status':'INFRA_ERROR','detected':False,'id':identifier,'group':group,'targets':targets}
                image_record=None
                try:
                    shutil.copytree(source,clone)
                    file=clone/path;text=file.read_text();count=text.count(before)
                    if count!=1:raise RuntimeError('mutation anchor not unique: '+identifier)
                    file.write_text(text.replace(before,after,1))
                    (case/'mutation.json').write_text(json.dumps({'path':path,'before':before,'after':after,'target_checks':targets,'source':manifest(clone)},indent=2)+'\n')
                    image='c311-data-mutant:'+secrets.token_hex(5)
                    image_record={'image':image,'log':str(case/'image-cleanup.log'),'attempted':False};images.append(image_record)
                    build=invoke(['docker','build','-t',image,str(clone)],case/'build.log',timeout=240)
                    if build.returncode:result.update(status='BUILD_ERROR',exit_code=build.returncode)
                    else:
                        result.update(run_group(image,group,tmp,probe,settings,case/'execution'))
                        positive=positives[group].get('checks',{});observed=result.get('checks',{})
                        detections=[key for key in targets if positive.get(key)=='PASS' and observed.get(key)=='FAIL']
                        result.update(detected=bool(detections),detected_checks=detections,positive_targets={key:positive.get(key,'MISSING') for key in targets},negative_targets={key:observed.get(key,'MISSING') for key in targets})
                except (Exception,KeyboardInterrupt) as caught:
                    result.update(status='INTERRUPTED' if isinstance(caught,KeyboardInterrupt) else 'INFRA_ERROR',error=type(caught).__name__+': mutant execution incomplete')
                finally:
                    result['image_cleanup']=cleanup_image(image_record) if image_record else True
                    (case/'result.json').write_text(json.dumps(result,indent=2)+'\n')
                    results.append(result);save_summary()
                    if clone.exists():shutil.rmtree(clone)
                if not (result.get('status')=='FAIL' and result.get('exit_code')==1 and result.get('detected') is True
                        and result.get('detected_checks')==targets
                        and all(result.get(key) is True for key in ('cleanup','image_cleanup','group_completed','controls_passed','all_checks_observed'))):
                    raise RuntimeError('mutant target, observation or cleanup failed: '+identifier)
        except (Exception,KeyboardInterrupt) as caught:
            error={'type':type(caught).__name__,'reason':str(caught) if isinstance(caught,RuntimeError) else 'calibration execution interrupted or unavailable'}
        finally:
            for record in images:
                if not record['attempted']:cleanup_image(record)
            save_summary()
            metadata = {'schema':'data-calibration-execution-v1', 'started_at':started_at,
                        'finished_at':datetime.now(timezone.utc).isoformat(),
                        'producer_sha256':filehash(producer), 'reference_tree_sha256':binding['reference']['sha256'],
                        'evaluator_tree_sha256':evaluator_binding['tree_sha256'],
                        'current_reference_unchanged':manifest(task/'ref-answer/customer-system') == binding['reference'],
                        'current_evaluator_unchanged':evaluator_source.snapshot(task/'evaluation') == evaluator_binding,
                        'invocations':INVOCATIONS, 'error':error, 'started_runs':started,
                        'not_run':[name for name in order if name not in started], 'image_cleanups':images,
                        'cleanups':[json.loads(path.read_text()) for path in sorted(out.rglob('resources.json'))]}
            metadata['status']='PASS' if not error and not metadata['not_run'] and all(row['status']=='PASS' for row in images) and metadata['current_reference_unchanged'] and metadata['current_evaluator_unchanged'] else 'ERROR'
            (out/'execution-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps({'status':metadata['status'],'completed':len(results),'detected':sum(r.get('detected',False) for r in results)}),flush=True)
    return 0 if metadata['status']=='PASS' else 1

if __name__=='__main__':raise SystemExit(main())
