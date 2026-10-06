#!/usr/bin/env python3
"""Candidate probes, fixed scenario allowlist, no shell execution and no synthetic PASS."""
import argparse, copy, smtplib, ssl, hashlib, hmac, json, os, re, subprocess, sys, tarfile, tempfile, time, urllib.error, urllib.parse, urllib.request, zipfile
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from ops_store_observation import BUSINESS_SQL,execute,sql,attachment_hashes
from ops_safe_stage_diff import safe_diff
SCENARIOS=['09_C311-CUMULATIVE:'+n for n in ['service-request','accepted-surfaces','callback','external-observation']]+['10_OPS-CUMULATIVE:'+n for n in ['seed-migrate','backup','restore','dependency-outage']]
class Blocked(Exception):pass
def http(base,path,method='GET',body=None,headers=None,body_encoding='json',timeout=15):
    if body_encoding not in ('json','form'):raise ValueError('Unsupported consumer body encoding')
    payload=(urllib.parse.urlencode(body).encode() if body_encoding=='form' else json.dumps(body).encode()) if body is not None else None
    content_type='application/x-www-form-urlencoded' if body_encoding=='form' else 'application/json'
    req=urllib.request.Request(base.rstrip('/')+path,data=payload,method=method,headers={'Content-Type':content_type,**(headers or {})})
    try:
        with urllib.request.urlopen(req,timeout=timeout) as response:code=response.status; raw=response.read()
    except urllib.error.HTTPError as e:code=e.code;raw=e.read()
    try:parsed=json.loads(raw)
    except ValueError:parsed=None
    return code,parsed,raw
def wait_restored_readiness(base,budget=20):
    started=time.monotonic();deadline=started+budget;attempts=0;errors=Counter();last_status=None
    while time.monotonic()<deadline:
        attempts+=1
        try:
            last_status=http(base,'/healthz',timeout=min(2,deadline-time.monotonic()))[0]
            if last_status==200:
                return {'ready':True,'attempts':attempts,'elapsed_seconds':round(time.monotonic()-started,3),'transport_errors':dict(errors),'last_status':last_status}
        except (urllib.error.URLError,ConnectionError,TimeoutError) as e:
            # Docker can publish a port before its application accepts HTTP.
            # Only readiness retries transport failures; business reads stay strict.
            errors[type(e).__name__]+=1
        remaining=deadline-time.monotonic()
        if remaining>0:time.sleep(min(.2,remaining))
    return {'ready':False,'attempts':attempts,'elapsed_seconds':round(time.monotonic()-started,3),'transport_errors':dict(errors),'last_status':last_status}
def run(scenario,step,ctx,base):
    outcome_observations=[]
    restore_readiness_observation=None
    operational_stage_observations=[]
    results={a['id']:{'status':'BLOCKED','reason':'Scenario prerequisite not yet established'} for a in step['assertions']}
    def record(key,good,reason):
        aid=next(a for a in results if a.endswith('.'+key))
        results[aid]={'status':'PASS' if good else 'FAIL','reason':reason}
    def block(key,reason):
        aid=next(a for a in results if a.endswith('.'+key));results[aid]={'status':'BLOCKED','reason':reason}
    env={**os.environ,**{str(k):str(v) for k,v in ctx.get('env',{}).items()}}
    if ctx.get('fixture_precondition_failure'):
        return {'status':'blocked','assertions':{a:{'status':'BLOCKED','reason':ctx['fixture_precondition_failure']} for a in results}}
    fixture_file=env.get('LATE_C311_OPS_FIXTURE_JSON')
    fixture_before=hashlib.sha256(Path(fixture_file).read_bytes()).hexdigest() if fixture_file else None
    fixture=json.loads(Path(fixture_file).read_text()) if fixture_file else {}
    def required(key):
        if key not in fixture:raise Blocked('Missing reviewed LATE_C311_OPS_FIXTURE_JSON capability: '+key)
        return fixture[key]
    def read(path):
        token=fixture.get('bearer_token'); headers={'Authorization':'Bearer '+token} if token and (scenario.startswith('09_') or path.startswith('/api/v1/service-requests/')) else {}
        headers.update(fixture.get('read_headers',{}))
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
            audit_before_status,audit_before,_=read(f['audit_path']);replay=send(event);audit_after_status,audit_after,_=read(f['audit_path'])
            audit_rows=audit_before.get('items') if isinstance(audit_before,dict) else None
            valid_audit=audit_before_status==200 and audit_after_status==200 and isinstance(audit_rows,list) and bool(audit_rows) and all(row.get('entity_id')==snapshot.get('request_id') for row in audit_rows)
            record('replay',valid_audit and 200<=replay<300 and read(f['record_path'])[1]==snapshot and audit_after==audit_before,'Duplicate acknowledged without record/audit transition; actual protected audit rows are filtered to this request')
        elif name=='external-observation':
            # The mapping proposal is confirmed through the normal submit API.
            # SMTP acceptance is asynchronous; wait within a fixed budget.
            for key in ['mapping','civicworks','mail']:
                try:
                    f=required(key+'_integration')
                    def external_entries():
                        code,body,_=http(f['fixture_base'],f['observation_path'],headers=f['observation_headers'])
                        if code!=200 or not isinstance(body,dict):raise Blocked('External observation did not return authenticated HTTP200 JSON')
                        rows=body
                        for part in f['entries_path']:rows=rows[part]
                        if not isinstance(rows,list) or any(not isinstance(x,dict) for x in rows):raise Blocked('External observation rows are not objects')
                        return body,rows
                    before,before_rows=external_entries()
                    status,b,_=http(base,f['product_path'],f['method'],f.get('body'),f.get('headers'))
                    initiated=200<=status<300 and isinstance(b,dict)
                    if 'expected_product_status' in f:initiated=initiated and status==f['expected_product_status']
                    durable_path=f.get('durable_record_path');durable_id_field=durable_id=None
                    if key=='mapping' and 'confirmed_service_request' in f:
                        confirmation=f['confirmed_service_request']
                        mapped=isinstance(b,dict) and isinstance(b.get('address'),str) and bool(b['address']) and all(isinstance(b.get(k),(int,float)) and not isinstance(b.get(k),bool) for k in ['latitude','longitude'])
                        mapped=mapped and all(b.get(k)==v for k,v in f.get('expected_mapping_fields',{}).items())
                        if not initiated or not mapped:raise Blocked('Mapping did not provide a valid proposal to confirm')
                        body=copy.deepcopy(confirmation['body'])
                        if confirmation.get('location_from_mapping') is not True:raise Blocked('Explicit confirmation must use the actual mapping response')
                        body['location']={k:b[k] for k in ['address','latitude','longitude']}
                        confirm_status,confirmed,_=http(base,confirmation['product_path'],confirmation.get('method','POST'),body,confirmation['headers'])
                        initiated=confirm_status==201 and isinstance(confirmed,dict) and isinstance(confirmed.get('request_id'),str) and bool(confirmed['request_id'])
                        if not initiated:raise Blocked('Explicit confirmed request creation did not return201 and a real stableID')
                        durable_id_field='request_id';durable_id=confirmed['request_id']
                        durable_path='/api/v1/service-requests/'+urllib.parse.quote(confirmed['request_id'],safe='')
                    elif 'durable_record_path_template' in f:
                        entity_id=b.get(f['durable_id_field']) if isinstance(b,dict) else None
                        if not isinstance(entity_id,str) or not entity_id:raise Blocked('Product did not return a durable entity ID')
                        durable_id_field=f['durable_id_field'];durable_id=entity_id
                        durable_path=f['durable_record_path_template'].replace('{id}',urllib.parse.quote(entity_id,safe=''))
                    if not durable_path:raise Blocked('Real durable counterpart path was not established')
                    deadline=time.monotonic()+min(12,max(0,float(f.get('durable_poll_seconds',0))))
                    while True:
                        after,after_rows=external_entries()
                        # Count effects introduced by this operation, including identical duplicates.
                        encode=lambda row:json.dumps(row,sort_keys=True,separators=(',',':'))
                        old=Counter(encode(row) for row in before_rows)
                        additions=[]
                        for row in after_rows:
                            encoded=encode(row)
                            if old[encoded]:old[encoded]-=1
                            else:additions.append(row)
                        match=[x for x in additions if all(x.get(k)==v for k,v in f['expected_business_fields'].items())]
                        durable_status,durable,_=read(durable_path)
                        durable_ok=durable_status==200 and isinstance(durable,dict) and all(durable.get(k)==v for k,v in f['expected_durable_fields'].items())
                        if durable_id_field:durable_ok=durable_ok and durable.get(durable_id_field)==durable_id
                        if key=='mail':durable_ok=durable_ok and len(match)==1 and isinstance(durable.get('delivery_key'),str) and bool(durable['delivery_key']) and match[0].get('delivery_key')==durable['delivery_key']
                        good=initiated and after!=before and len(match)==1 and durable_ok
                        if good or len(match)>1 or time.monotonic()>=deadline:break
                        time.sleep(min(.2,max(0,deadline-time.monotonic())))
                    record(key,good,'Actual product operation and exactly one new external effect agree with the durable record; mapping explicitly confirmed and SMTP acceptance bounded')
                except Blocked as e:block(key,str(e))
            try:
                outcomes=required('named_outcomes');catalog=required('named_outcome_catalog')
                names=[row['name'] for row in outcomes]
                source_catalog=json.loads((Path(__file__).resolve().parents[2]/'c311_named_outcomes.json').read_text())
                required_names={row['id'] for row in source_catalog['json_consumer_outcomes']+source_catalog['smtp_protocol_outcomes']}|set(source_catalog['required_positive_ids'])
                good=set(catalog)==required_names and len(catalog)==len(set(catalog)) and len(names)==len(set(names)) and set(names)==set(catalog)
                def control(row):
                    code,b,_=http(row['fixture_base'],row['control_path'],row.get('method','POST'),row.get('body'),row['headers'],body_encoding=row.get('body_encoding','json'))
                    return code==row['expected_status'] and all(isinstance(b,dict) and b.get(k)==v for k,v in row.get('expected_fields',{}).items())
                negative_policies={row['id']:(row['expected_status'],row['outcome'],row['response_field']) for row in source_catalog['json_consumer_outcomes']}
                positive_policies={'mapping:SUCCESS':(200,'BENCHMARK_MAP','provider',['address','latitude','longitude','precision_digits']),
                    'civicworks:CREATED':(201,'ASSIGNED','status',['work_order_id','source_case_id','version']),
                    'civicworks:REPLAY':(200,'ASSIGNED','status',['work_order_id','source_case_id','version']),
                    'workflow:ACCEPTED':(202,None,'outcome',['execution_id','accepted_at']),
                    'smtp:ACCEPTED':(250,'ACCEPTED','outcome',[])}
                for row in outcomes:
                    policy=negative_policies.get(row['name'])
                    if policy:
                        good=good and row.get('protocol','http')=='http' and (row['expected_status'],row['outcome'],row.get('outcome_field','outcome'))==policy
                    if row['name'].startswith('smtp:'):
                        smtp_expected=250 if row['name']=='smtp:ACCEPTED' else int(row['name'].split(':')[1])
                        good=good and row.get('protocol')=='smtp' and row['expected_status']==smtp_expected and row['outcome']==('ACCEPTED' if smtp_expected==250 else str(smtp_expected))
                    positive=positive_policies.get(row['name'])
                    if positive:good=good and (row['expected_status'],row['outcome'],row.get('outcome_field','outcome'))==positive[:3]
                    try:
                        if row.get('control_before') and not control(row['control_before']):
                            good=False
                            continue
                        if row.get('protocol')=='smtp':
                            smtp=row['smtp'];tls=ssl.create_default_context(cafile=smtp['ca_file'])
                            started=authenticated=False
                            try:
                                with smtplib.SMTP(smtp['host'],int(smtp['port']),timeout=5) as connection:
                                    connection.ehlo();connection.starttls(context=tls);started=True;connection.ehlo()
                                    connection.login(smtp['username'],smtp['password']);authenticated=True
                                    refused=connection.sendmail(smtp['sender'],smtp['recipients'],smtp['message'])
                                    code=250 if not refused else next(iter(refused.values()))[0]
                            except smtplib.SMTPRecipientsRefused as e:code=next(iter(e.recipients.values()))[0]
                            except smtplib.SMTPResponseException as e:code=e.smtp_code
                            b={'outcome':'ACCEPTED' if code==250 else str(code),'starttls':started,'authenticated':authenticated}
                            good=good and started and authenticated
                        else:
                            code,b,_=http(row['fixture_base'],row['control_path'],row.get('method','POST'),row.get('body'),row['headers'],body_encoding=row.get('body_encoding','json'))
                        observed=b.get(row.get('outcome_field','outcome')) if isinstance(b,dict) else None
                        outcome_observations.append({'name':row['name'],'actual_status':code,'actual_outcome':observed,'protocol':row.get('protocol','http')})
                        good=good and code==row['expected_status'] and isinstance(b,dict) and observed==row['outcome']
                        good=good and all(b.get(k)==v for k,v in row.get('expected_fields',{}).items())
                        if positive:good=good and all(k in b and b[k] is not None and b[k]!='' for k in positive[3])
                    finally:
                        if row.get('control_after') and not control(row['control_after']):good=False
                record('outcomes',good,'Every distinct pinned named outcome is returned by a real consumer request; any owned fault controls are restored')
            except Blocked as e:block('outcomes',str(e))
        elif name in ['seed-migrate','dependency-outage']:
            f=required('operational_controls')
            if not f.get('isolated_owned_stores'):raise Blocked('Operational controls require explicit isolated evaluator-owned stores')
            control_observations={}
            def control(key):
                argv=f[key]
                if not isinstance(argv,list) or not argv or Path(argv[0]).name not in ['docker','podman']:raise Blocked('Control must be owned Compose docker/podman argv')
                if 'compose' not in argv or '-p' not in argv:raise Blocked('Control must target explicitly owned Compose project')
                owned=ctx.get('compose_project',ctx.get('project_name'))
                if not owned or argv[argv.index('-p')+1]!=owned:raise Blocked('Control Compose project does not match evaluator-owned context project')
                if any(x in argv for x in ['--volumes','-v']):raise Blocked('Persistent-volume deletion forbidden in non-clean control')
                anchor=f.get('clock_anchor')
                if key in ('restart','migrate','provision') and anchor:
                    helper=Path(ctx['evaluation'])/'runtime/compose_clock.py'
                    invocation=['python3',str(helper),'--project',owned,'--file',argv[argv.index('-f')+1],'--app',ctx['app_service'],'--benchmark-base',anchor['base'],'--started-at-monotonic',str(anchor['started_monotonic']),'--owned-root',ctx['work_dir'],'--',*argv[argv.index('-f')+2:]]
                else:invocation=argv
                code=subprocess.run(invocation,capture_output=True,timeout=90).returncode
                health_status=None;health_errors=Counter()
                if key in ['restart','start_dependency','migrate','provision'] and code==0:
                    for _ in range(50):
                        try:
                            health_status=read('/healthz')[0]
                            if health_status==200:break
                        except Exception as error:health_errors[type(error).__name__]+=1
                        time.sleep(.2)
                control_observations[key]={'exit_code':code,'readiness_http_status':health_status,'readiness_transport_errors':dict(health_errors)}
                return code
            original_status,before,_=observe('state_snapshot')
            if original_status!=200 or not isinstance(before,dict):raise Blocked('Accepted business snapshot unavailable')
            def business_unchanged():
                owned_prefix=f['restart'][:-2]
                return sql(owned_prefix,BUSINESS_SQL)==f['postgres_business_expected']
            def start_stage(stage):
                actual=sql(f['restart'][:-2],BUSINESS_SQL)
                row={'stage':stage,'before_vs_fixture':safe_diff(f['postgres_business_expected'],actual),'raw_values_saved':False,'coverage_credit':False}
                operational_stage_observations.append(row)
                return actual,row
            def finish_stage(stage,before_sql,row,state_status,state_equal):
                actual=sql(f['restart'][:-2],BUSINESS_SQL)
                row.update({'control':control_observations[stage],'snapshot_http_status':state_status,'snapshot_equal':state_equal,'business_equal':actual==f['postgres_business_expected'],'after_vs_fixture':safe_diff(f['postgres_business_expected'],actual),'after_vs_immediate_before':safe_diff(before_sql,actual)})
                return row['business_equal']
            if name=='seed-migrate':
                pre,row=start_stage('provision')
                code,seed,_=observe('public_seed');expected=required('public_seed')['expected']
                replay=control('provision');after=observe('public_seed')[1]
                equal_business=finish_stage('provision',pre,row,code,seed==after);row['public_seed_matches_fixture']=seed==expected
                record('seed',code==200 and seed==expected and replay==0 and seed==after and equal_business,'Runtime seed identity and complete durable business inventory preserved by repeated provisioning')
                pre,row=start_stage('migrate');migration=control('migrate');snapshot_status=observe('state_snapshot')[0];snapshot_equal=observe('state_snapshot')[1]==before
                equal_business=finish_stage('migrate',pre,row,snapshot_status,snapshot_equal)
                record('migration',migration==0 and snapshot_status==200 and snapshot_equal and equal_business,'Real declared startup migration preserves durable business rows and stable identifiers')
                pre,row=start_stage('restart');restart=control('restart');snapshot_status=observe('state_snapshot')[0];snapshot_equal=observe('state_snapshot')[1]==before
                equal_business=finish_stage('restart',pre,row,snapshot_status,snapshot_equal)
                record('restart',restart==0 and snapshot_status==200 and snapshot_equal and equal_business,'Actual application-only Compose restart preserves durable business inventory')
            else:
                try:
                    stopped=control('stop_dependency');code,b,raw=observe('dependency_operation');expected=required('dependency_operation')['degraded_status']
                    canaries=required('runtime_only_secret_canaries');record('degraded',stopped==0 and code==expected and all(x.encode() not in raw for x in canaries),'Controlled supplied dependency outage returns sourced degraded status and no canary')
                finally:restored=control('start_dependency')
                healthy,b,_=observe('dependency_operation');record('recovery',restored==0 and healthy==200 and observe('state_snapshot')[0]==200 and observe('state_snapshot')[1]==before and business_unchanged(),'Recovered actual PostgreSQL dependency and all committed business state remains identical')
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
                # PostgreSQL custom dumps contain variable creation metadata. Prove
                # recoverability by actually restoring into an owned witness DB and
                # comparing business rows, rather than pinning a random dump hash.
                compose=f['source_compose'];witness='ops_witness_'+os.urandom(6).hex()
                owned=ctx.get('compose_project',ctx.get('project_name'))
                if compose[:3]!=['docker','compose','-p'] or compose[3]!=owned:raise Blocked('Backup witness must target the owned source PostgreSQL')
                pg=compose+['exec','-T','postgresql']
                dump=members.get('postgres/database.dump',b'');restored_state=None
                try:
                    execute(pg+['sh','-c','exec createdb -U "$POSTGRES_USER" "$1"','sh',witness])
                    execute(pg+['sh','-c','exec pg_restore --single-transaction --exit-on-error --no-owner --no-privileges -U "$POSTGRES_USER" -d "$1"','sh',witness],dump)
                    restored_state=sql(compose,BUSINESS_SQL,witness)
                    record('postgres',bool(dump) and restored_state==f['postgres_business_expected'],'Actual pg_restore into isolated witness database reproduces complete durable business rows')
                except Exception:
                    record('postgres',False,'Backup PostgreSQL dump could not reproduce accepted durable state')
                finally:
                    execute(pg+['sh','-c','exec dropdb --if-exists -U "$POSTGRES_USER" "$1"','sh',witness])
                files=members.get('attachments/files.tar',b'')
                try:files_match=bool(f['attachment_file_hashes']) and attachment_hashes(files)==f['attachment_file_hashes']
                except (tarfile.TarError,ValueError,RuntimeError):files_match=False
                record('attachments',files_match,'Every real attachment file checksum and path matches declared persistent storage; metadata included in PostgreSQL comparison')
                try:recovery=json.loads(members.get('recovery/state.json',b'null'))
                except (ValueError,UnicodeDecodeError):recovery=None
                if isinstance(recovery,dict) and isinstance(recovery.get('values'),dict):recovery['values'].pop('aut.clock.server_high_water',None)
                record('recovery',isinstance(recovery,dict) and recovery==f['recovery_expected'] and bool(recovery.get('queues')) and bool(recovery.get('reminders')) and bool(recovery.get('integration_clients')),'Nonempty real queued work, reminders and integration mappings match pre-backup persistent state')
                secrets=required('runtime_only_secret_canaries');record('secrets',bool(secrets) and all(s.encode() not in v for s in secrets for v in members.values()),'Full decompressed archive omits runtime-only canaries')
                if restored_state is not None and any(s in json.dumps(restored_state) for s in secrets):record('secrets',False,'Restored SQL contains runtime-only credential canary')
                bad=command('backup',True);record('failure',bad!=0 and not Path(f['invalid_archive_path']).exists(),'Failed-store command nonzero and no completed archive')
            else:
                target=f['restore_compose'];owned=ctx.get('compose_project',ctx.get('project_name'))
                if target[:3]!=['docker','compose','-p'] or not isinstance(owned,str) or not re.fullmatch(re.escape(owned)+r'-restore-[a-f0-9]{10}',target[3]):raise Blocked('Restore must target a separately owned clean deployment')
                restored_base=f['restore_base_url'];parsed=urllib.parse.urlsplit(restored_base)
                if parsed.scheme!='http' or parsed.hostname not in ('127.0.0.1','localhost') or restored_base.rstrip('/')==base.rstrip('/'):raise Blocked('Restore observations must use a distinct owned loopback deployment')
                code=command('restore');record('command',code==0,'Actual documented noninteractive restore into fixture-owned clean stores')
                if code!=0:raise Blocked('Restore failed; restored entities unavailable')
                published=execute(target+['port',ctx['app_service'],'8080']).decode().strip()
                if published.rsplit(':',1)[-1]!=str(parsed.port):raise Blocked('Restored HTTP endpoint is not the actual owned Compose publication')
                restore_readiness_observation=wait_restored_readiness(restored_base)
                if not restore_readiness_observation['ready']:raise Blocked('Restored target never became ready within bounded startup observation')
                def restored_read(path):
                    headers={**fixture.get('read_headers',{})}
                    if fixture.get('bearer_token') and path.startswith('/api/v1/service-requests/'):
                        headers['Authorization']='Bearer '+fixture['bearer_token']
                    return http(restored_base,path,headers=headers)
                for key in ['accounts','records','attachments','audit','workflows','recovery']:
                    obs=f['restore_observations'][key];status,b,raw=restored_read(obs['path'])
                    good=status==200 and (hashlib.sha256(raw).hexdigest()==obs['sha256'] if 'sha256' in obs else b==obs['expected'])
                    for extra in obs.get('additional',[]):
                        ec,eb,_=restored_read(extra['path']);good=good and ec==200 and eb==extra['expected']
                    if key=='recovery':good=good and sql(f['restore_compose'],BUSINESS_SQL)==f['postgres_business_expected']
                    record(key,good,'Read restored target itself and compare accepted identities, business facts and bytes to pre-backup observations')
                negative=required('negative_restore')
                negative_base=negative['base_url']
                owned=ctx.get('compose_project',ctx.get('project_name'))
                argv=negative['cleanup_argv']
                expected_project=str(owned)+'-restore-negative'
                if negative_base.rstrip('/') in (base.rstrip('/'),restored_base.rstrip('/')) or not owned:raise Blocked('Failed-restore fixture must use distinct isolated endpoint')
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
    return {'status':status,'assertions':results,'fixture_bindings':{'descriptor_sha256':fixture_before,'after_sha256':fixture_after,'stable':stable},'external_outcome_observations':outcome_observations,'restore_readiness_observation':restore_readiness_observation,'operational_stage_observations':operational_stage_observations}
def main():
    p=argparse.ArgumentParser();p.add_argument('--list-scenarios',action='store_true');p.add_argument('--base-url');p.add_argument('--scenario');p.add_argument('--step-json');p.add_argument('--context-json');a=p.parse_args()
    if a.list_scenarios:print(json.dumps(SCENARIOS));return
    if a.scenario not in SCENARIOS:p.error('Unknown scenario')
    print(json.dumps(run(a.scenario,json.loads(Path(a.step_json).read_text()),json.loads(Path(a.context_json).read_text()),a.base_url)))
if __name__=='__main__':main()
