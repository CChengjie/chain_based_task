#!/usr/bin/env python3
"""Candidate probes, fixed scenario allowlist, no shell execution and no synthetic PASS."""
import argparse, hashlib, hmac, json, os, re, subprocess, tarfile, tempfile, time, urllib.error, urllib.request, zipfile
from pathlib import Path
SCENARIOS=['09_C311-CUMULATIVE:'+n for n in ['service-request','accepted-surfaces','callback','external-observation']]+['10_OPS-CUMULATIVE:'+n for n in ['seed-migrate','backup','restore','dependency-outage']]
class Blocked(Exception):pass
def http(base,path,method='GET',body=None,headers=None):
    payload=json.dumps(body).encode() if body is not None else None
    req=urllib.request.Request(base.rstrip('/')+path,data=payload,method=method,headers={'Content-Type':'application/json',**(headers or {})})
    try:
        with urllib.request.urlopen(req,timeout=15) as response:code=response.status; raw=response.read()
    except urllib.error.HTTPError as e:code=e.code;raw=e.read()
    try:parsed=json.loads(raw)
    except ValueError:parsed=None
    return code,parsed,raw
def run(scenario,step,ctx,base):
    results={a['id']:{'status':'BLOCKED','reason':'Scenario prerequisite not yet established'} for a in step['assertions']}
    def record(key,good,reason):
        aid=next(a for a in results if a.endswith('.'+key))
        results[aid]={'status':'PASS' if good else 'FAIL','reason':reason}
    def block(key,reason):
        aid=next(a for a in results if a.endswith('.'+key));results[aid]={'status':'BLOCKED','reason':reason}
    env={**os.environ,**{str(k):str(v) for k,v in ctx.get('env',{}).items()}}
    fixture_file=env.get('LATE_C311_OPS_FIXTURE_JSON')
    fixture_before=hashlib.sha256(Path(fixture_file).read_bytes()).hexdigest() if fixture_file else None
    fixture=json.loads(Path(fixture_file).read_text()) if fixture_file else {}
    def required(key):
        if key not in fixture:raise Blocked('Missing reviewed LATE_C311_OPS_FIXTURE_JSON capability: '+key)
        return fixture[key]
    def read(path):
        token=fixture.get('bearer_token'); headers={'Authorization':'Bearer '+token} if token else {}
        return http(base,path,headers=headers)
    def observe(key):
        route=required(key)['path'];return read(route)
    name=scenario.split(':')[1]
    try:
        if name=='service-request':
            token=required('bearer_token'); body=required('service_request_body'); key='late-eval-'+os.urandom(10).hex()
            headers={'Authorization':'Bearer '+token,'Idempotency-Key':key}
            status,b,raw=http(base,'/api/v1/service-requests','POST',body,headers)
            good=status==201 and isinstance(b,dict) and b.get('status')=='SUBMITTED' and isinstance(b.get('request_id'),str)
            baseline=None
            if good:
                read_status,baseline,_=read('/api/v1/service-requests/'+b['request_id'])
                good=read_status==200 and isinstance(baseline,dict) and baseline.get('request_id')==b['request_id'] and baseline.get('status')=='SUBMITTED'
            record('create',good,'POST source-required 201/SUBMITTED/request_id and authenticated readback same stable ID/status')
            if not good:raise Blocked('Create prerequisite failed; no business resource for relational probes')
            status2,b2,raw2=http(base,'/api/v1/service-requests','POST',body,headers)
            record('replay',status2==200 and b2==b,'Equivalent replay returns original entire representation and ID')
            invalid={**body};invalid.pop('summary',None)
            bad,_,_=http(base,'/api/v1/service-requests','POST',invalid,{**headers,'Idempotency-Key':key+'-invalid'})
            current,observed,_=read('/api/v1/service-requests/'+b['request_id'])
            record('invalid',bad==422 and current==200 and observed==baseline,'Invalid required-field partition rejected; prior request remains usable unchanged')
        elif name=='accepted-surfaces':
            for key in ['records','workflow','report']:
                try:
                    f=required(key);status,b,_=observe(key)
                    # Fixture pins a concrete newly created entity ID; a generic HTTP200 never suffices.
                    obj=b
                    for part in f.get('json_path',[]):obj=obj[part]
                    record(key,status==200 and isinstance(obj,dict) and obj.get(f['id_field'])==f['id'] and all(obj.get(k)==v for k,v in f['expected_fields'].items()),'Inspect concrete accepted entity, ID and fixture-authored business fields')
                except Blocked as e:block(key,str(e))
        elif name=='callback':
            f=required('callback'); secret=required('webhook_secret').encode();path='/integrations/civicworks/events'
            original=read(f['record_path'])
            if original[0]!=200 or not isinstance(original[1],dict):raise Blocked('Existing protected callback record fixture unavailable')
            event=f['next_event']
            if not isinstance(event.get('version'),int) or event['version']<2:raise Blocked('Callback fixture must allow a positive stale external version; next_event version >=2')
            payload=json.dumps(event,separators=(',',':')).encode()
            def send(e,valid=True):
                raw=json.dumps(e,separators=(',',':')).encode();sig='sha256='+hmac.new(secret,raw,hashlib.sha256).hexdigest() if valid else 'sha256='+'0'*64
                request=urllib.request.Request(base.rstrip('/')+path,data=raw,method='POST',headers={'Content-Type':'application/json','X-CivicWorks-Signature':sig,'X-CivicWorks-Event-Id':e['event_id']})
                try:
                    with urllib.request.urlopen(request,timeout=15) as r:return r.status
                except urllib.error.HTTPError as e:return e.code
            code=send(event,False);after=read(f['record_path']);record('signature',code==401 and after[1]==original[1],'Invalid signature rejected before state mutation')
            accepted=send(event)
            if not 200<=accepted<300:raise Blocked('Valid signed event prerequisite failed: HTTP '+str(accepted))
            snapshot=read(f['record_path'])[1]
            stale={**event,'event_id':event['event_id']+'-stale','version':event['version']-1}
            sc=send(stale);record('version',sc==409 and read(f['record_path'])[1]==snapshot,'Lower external version yields conflict and unchanged state')
            older={**stale,'event_id':event['event_id']+'-older','previous_status':f['older_previous_status']}
            oc=send(older);record('order',oc==409 and read(f['record_path'])[1]==snapshot,'Older prior-state event cannot roll back current state')
            audit_before=read(f['audit_path'])[1];replay=send(event);audit_after=read(f['audit_path'])[1]
            record('replay',200<=replay<300 and read(f['record_path'])[1]==snapshot and audit_after==audit_before,'Duplicate acknowledged without record/audit transition')
        elif name=='external-observation':
            # Observation requires the actual initiating product call, supplied external snapshot and durable counterpart.
            for key in ['mapping','civicworks','mail']:
                try:
                    f=required(key+'_integration');before=http(f['fixture_base'],f['observation_path'],headers=f['observation_headers'])[1]
                    status,b,_=http(base,f['product_path'],f['method'],f.get('body'),f.get('headers'))
                    after=http(f['fixture_base'],f['observation_path'],headers=f['observation_headers'])[1]
                    entries=after
                    for part in f['entries_path']:entries=entries[part]
                    match=[x for x in entries if all(x.get(k)==v for k,v in f['expected_business_fields'].items())]
                    durable=read(f['durable_record_path'])[1]
                    record(key,200<=status<300 and after!=before and len(match)==1 and all(durable.get(k)==v for k,v in f['expected_durable_fields'].items()),'Product initiation observed by supplied fixture and durable business record; exact one effect')
                except Blocked as e:block(key,str(e))
            try:
                outcomes=required('named_outcomes');good=bool(outcomes)
                for row in outcomes:
                    code,b,_=http(row['fixture_base'],row['control_path'],'POST',row.get('body'),row['headers']);good=good and code==row['expected_status'] and b.get('outcome')==row['outcome']
                record('outcomes',good,'Each pinned named outcome is reached through supplied candidate-usable fixture controls')
            except Blocked as e:block('outcomes',str(e))
        elif name in ['seed-migrate','dependency-outage']:
            f=required('operational_controls')
            if not f.get('isolated_owned_stores'):raise Blocked('Operational controls require explicit isolated evaluator-owned stores')
            def control(key):
                argv=f[key]
                if not isinstance(argv,list) or not argv or Path(argv[0]).name not in ['docker','podman']:raise Blocked('Control must be owned Compose docker/podman argv')
                if 'compose' not in argv or '-p' not in argv:raise Blocked('Control must target explicitly owned Compose project')
                owned=ctx.get('compose_project',ctx.get('project_name'))
                if not owned or argv[argv.index('-p')+1]!=owned:raise Blocked('Control Compose project does not match evaluator-owned context project')
                if any(x in argv for x in ['--volumes','-v']):raise Blocked('Persistent-volume deletion forbidden in non-clean control')
                code=subprocess.run(argv,capture_output=True,timeout=90).returncode
                if key in ['restart','start_dependency','migrate','provision'] and code==0:
                    for _ in range(50):
                        try:
                            if read('/healthz')[0]==200:break
                        except Exception:pass
                        time.sleep(.2)
                return code
            before=observe('state_snapshot')[1]
            if name=='seed-migrate':
                code,seed,_=observe('public_seed');expected=required('public_seed')['expected']
                replay=control('provision');after=observe('public_seed')[1]
                record('seed',code==200 and seed==expected and replay==0 and seed==after,'Public seed representation pinned to runtime; provisioning replay preserves identifiers')
                migration=control('migrate');record('migration',migration==0 and observe('state_snapshot')[1]==before,'Real declared migration command preserves entire selected business snapshot')
                restart=control('restart');record('restart',restart==0 and observe('state_snapshot')[1]==before,'Actual application-only Compose restart preserves selected persistent entities')
            else:
                try:
                    stopped=control('stop_dependency');code,b,raw=observe('dependency_operation');expected=required('dependency_operation')['degraded_status']
                    canaries=required('runtime_only_secret_canaries');record('degraded',stopped==0 and code==expected and all(x.encode() not in raw for x in canaries),'Controlled supplied dependency outage returns sourced degraded status and no canary')
                finally:restored=control('start_dependency')
                healthy,b,_=observe('dependency_operation');record('recovery',restored==0 and healthy==200 and observe('state_snapshot')[1]==before,'Recovered supplied dependency and committed snapshot remains identical')
        elif name in ['backup','restore']:
            f=required('backup_restore')
            if not f.get('isolated_owned_stores'):raise Blocked('Backup/restore requires clean evaluator-owned isolated stores')
            notes=Path(ctx.get('candidate_path',ctx.get('candidate','')))/'DELIVERY-NOTES.md'
            if not notes.is_file():record('command',False,'Required DELIVERY-NOTES.md absent');raise Blocked('No documented candidate command')
            text=notes.read_text()
            def command(kind,invalid=False):
                argv=f[kind+('_invalid_argv' if invalid else '_argv')]
                if not isinstance(argv,list) or not argv:raise Blocked('Missing noninteractive command argv')
                program=Path(argv[0]).resolve()
                candidate=Path(ctx.get('candidate_path',ctx.get('candidate',''))).resolve()
                if not program.is_relative_to(candidate) or kind not in program.name.lower() or str(f[kind+'_documented_command']) not in text:raise Blocked('Command must be documented fixed candidate-owned '+kind+' executable; no arbitrary shell')
                return subprocess.run(argv,cwd=candidate,env=env,capture_output=True,timeout=120).returncode
            if name=='backup':
                code=command('backup');archive=Path(f['archive_path']);record('command',code==0 and archive.is_file(),'Actual documented noninteractive backup command outcome')
                if code!=0 or not archive.is_file():raise Blocked('Completed backup archive missing')
                if tarfile.is_tarfile(archive):
                    with tarfile.open(archive) as t:members={x.name:t.extractfile(x).read() for x in t.getmembers() if x.isfile()}
                elif zipfile.is_zipfile(archive):
                    with zipfile.ZipFile(archive) as z:members={x:z.read(x) for x in z.namelist() if not x.endswith('/')}
                else:raise Blocked('Opaque backup format needs reviewed manifest adapter; not automatically rejected')
                for key in ['postgres','attachments','recovery']:
                    expected=f[key+'_members'];record(key,bool(expected) and all(k in members and hashlib.sha256(members[k]).hexdigest()==v for k,v in expected.items()),'Backup bytes/metadata equal fixture-pinned member SHA256; not mere filename presence')
                secrets=required('runtime_only_secret_canaries');record('secrets',bool(secrets) and all(s.encode() not in v for s in secrets for v in members.values()),'Full decompressed archive omits runtime-only canaries')
                bad=command('backup',True);record('failure',bad!=0 and not Path(f['invalid_archive_path']).exists(),'Failed-store command nonzero and no completed archive')
            else:
                code=command('restore');record('command',code==0,'Actual documented noninteractive restore into fixture-owned clean stores')
                if code!=0:raise Blocked('Restore failed; restored entities unavailable')
                for key in ['accounts','records','attachments','audit','workflows','recovery']:
                    obs=f['restore_observations'][key];status,b,raw=read(obs['path'])
                    good=status==200 and (hashlib.sha256(raw).hexdigest()==obs['sha256'] if 'sha256' in obs else b==obs['expected'])
                    record(key,good,'Compare restored actual representation/bytes to snapshot pinned before backup')
                negative=required('negative_restore')
                negative_base=negative['base_url']
                owned=ctx.get('compose_project',ctx.get('project_name'))
                argv=negative['cleanup_argv']
                expected_project=str(owned)+'-restore-negative'
                if negative_base.rstrip('/')==base.rstrip('/') or not owned:raise Blocked('Failed-restore fixture must use distinct isolated endpoint')
                if not isinstance(argv,list) or not argv or Path(argv[0]).name not in ['docker','podman'] or 'compose' not in argv or '-p' not in argv or argv[argv.index('-p')+1]!=expected_project or 'down' not in argv:raise Blocked('Failed-restore cleanup must target separate evaluator-owned negative Compose project')
                if f.get('restore_invalid_target_project')!=expected_project:raise Blocked('Invalid restore command target not pinned to owned negative project')
                try:
                    bad=command('restore',True)
                    try:health,_,_=http(negative_base,'/healthz')
                    except urllib.error.URLError:health=0
                    record('failure',bad!=0 and health!=200,'Corrupt archive restore fails nonzero and separate negative target cannot report ready')
                finally:
                    cleaned=subprocess.run(argv,capture_output=True,timeout=90).returncode
                    if cleaned!=0:
                        block('failure','Failed-restore negative target cleanup failed; execution invalid')
                        raise Blocked('Failed-restore negative target cleanup failed')
    except Blocked as e:
        for a,r in results.items():
            if r['status']=='BLOCKED':r['reason']=str(e)
    except Exception as e:
        for a,r in results.items():
            if r['status']=='BLOCKED':r['reason']='Probe prerequisite/observation unavailable: '+type(e).__name__
    status='fail' if any(x['status']=='FAIL' for x in results.values()) else 'blocked' if any(x['status']=='BLOCKED' for x in results.values()) else 'pass'
    fixture_after=hashlib.sha256(Path(fixture_file).read_bytes()).hexdigest() if fixture_file and Path(fixture_file).is_file() else None
    stable=fixture_before==fixture_after
    if not stable:
        results={a:{'status':'BLOCKED','reason':'Fixture definition changed during execution; receipt invalid'} for a in results};status='blocked'
    return {'status':status,'assertions':results,'fixture_bindings':{'descriptor_sha256':fixture_before,'after_sha256':fixture_after,'stable':stable}}
def main():
    p=argparse.ArgumentParser();p.add_argument('--list-scenarios',action='store_true');p.add_argument('--base-url');p.add_argument('--scenario');p.add_argument('--step-json');p.add_argument('--context-json');a=p.parse_args()
    if a.list_scenarios:print(json.dumps(SCENARIOS));return
    if a.scenario not in SCENARIOS:p.error('Unknown scenario')
    print(json.dumps(run(a.scenario,json.loads(Path(a.step_json).read_text()),json.loads(Path(a.context_json).read_text()),a.base_url)))
if __name__=='__main__':main()
