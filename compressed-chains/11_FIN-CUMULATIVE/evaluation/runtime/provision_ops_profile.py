#!/usr/bin/env python3
"""Prepare real isolated OPS journeys. Private descriptors provide no PASS credit."""
import argparse,signal,base64,hashlib,http.cookiejar,json,os,secrets,socket,subprocess,time,urllib.error,urllib.parse,urllib.request
from pathlib import Path
from provision_c311_profile import provision as provision_c311
from provision_late_fed_bindings import runtime_credentials,FixtureBlocked
from ops_store_observation import BUSINESS_SQL,RECOVERY_SQL,execute,sql,attachment_hashes
from ops_quiescent_baseline import quiescent_snapshot
from compose_clock import shared_monotonic

def provision(base,context,scenario,output):
    work=Path(context['work_dir']).resolve();candidate=Path(context['candidate']).resolve();owned=context['compose_project']
    if output.parent.resolve()!=work or output.is_symlink():raise FixtureBlocked('private owned descriptor location required')
    if urllib.parse.urlsplit(base).hostname not in ('127.0.0.1','localhost','::1'):raise FixtureBlocked('owned loopback target required')
    # Accepted public surfaces are created through the ordinary product and provider.
    receipt=provision_c311(base,context,'09_C311-CUMULATIVE:accepted-surfaces',output)
    fixture=json.loads(output.read_text());launch=runtime_credentials(context)
    prefix=['docker','compose','-p',owned,'-f',context['compose'][-1]]
    configured=json.loads((work/'coverage90-compose.json').read_text());app=context['app_service']
    env=configured['services'][app]['environment'];env=dict(x.split('=',1) for x in env) if isinstance(env,list) else env
    origin=urllib.parse.urlsplit(launch['APP_BASE_URL']);origin=origin.scheme+'://'+origin.netloc
    jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(jar));csrf='';observations=[]
    def call(method,path,body=None,raw=None,content_type='application/json'):
        h={'Content-Type':content_type,'Origin':origin}
        if csrf:h['X-CSRF-Token']=csrf
        if path.startswith('/api/v1/service-requests/'):
            h['Authorization']='Bearer '+fixture['bearer_token']
        req=urllib.request.Request(base+path,data=raw if raw is not None else (json.dumps(body).encode() if body is not None else None),method=method,headers=h)
        try:r=opener.open(req,timeout=10)
        except urllib.error.HTTPError as e:r=e
        with r:content=r.read(8<<20);status=r.status
        observations.append({'method':method,'path':path.split('?')[0],'status':status,'body_sha256':hashlib.sha256(content).hexdigest(),'coverage_credit':False})
        try:value=json.loads(content)
        except ValueError:value=None
        if not 200<=status<300 or not isinstance(value,dict):raise FixtureBlocked('ordinary OPS preparation failed HTTP '+str(status)+' '+path.split('?')[0])
        return value
    login=call('POST','/api/v1/session',{'login_identifier':'platform.admin','password':launch['SEED_STAFF_PASSWORD']});csrf=login['csrf_token']
    session=next(c.value for c in jar if c.name in ('city311_session','c311_session'));fixture['read_headers']={'X-Session':session}
    record_path='/api/v1/service-requests/'+fixture['records']['id']
    before=call('GET',record_path)
    # Accepted external mapping and queue/reminder state are real durable operations.
    def mutation(path,body,extra=None):
        req=urllib.request.Request(base+path,data=json.dumps(body).encode(),method='POST',headers={'Content-Type':'application/json','Origin':origin,'X-CSRF-Token':csrf,**(extra or {})})
        try:r=opener.open(req,timeout=15)
        except urllib.error.HTTPError as e:r=e
        with r:raw=r.read();status=r.status
        observations.append({'method':'POST','path':path,'status':status,'body_sha256':hashlib.sha256(raw).hexdigest(),'coverage_credit':False})
        if not 200<=status<300:raise FixtureBlocked('ordinary OPS mutation failed HTTP '+str(status)+' '+path)
        return json.loads(raw)
    triaged=mutation('/api/v1/staff/service-requests/'+before['request_id']+'/transitions',{'status':'TRIAGED'},{'If-Match':'"'+str(before['version'])+'"'})
    mutation('/api/v1/staff/service-requests/'+before['request_id']+'/assignment',{}, {'If-Match':'"'+str(triaged['version'])+'"'})
    mutation('/api/v1/system/reminders',{'due_at':'2099-01-01T00:00:00Z','channel':'email','recipient':'ops-recovery-'+secrets.token_hex(5)+'@fixture.example'})
    mutation('/api/v1/system/queues/enqueue',{'kind':'ops.accepted.recovery','status':'queued','due_at':'2099-01-01T00:00:00Z','correlation_id':secrets.token_hex(12)})
    mutation('/api/v1/store/migrations',{})
    mutation('/api/v1/store/transaction',{})
    file_body=('Actual declared attachment bytes '+secrets.token_hex(32)).encode()
    namespace=fixture['records']['path'].split('/')[4]
    module_base='/api/compose/namespaces/'+namespace+'/modules'
    files_module=mutation(module_base,{'handle':'opsfiles'+secrets.token_hex(6),'name':'Actual operations file fixture','fields':[{'handle':'files','label':'Files','type':'FILE','required':False,'unique':False,'multi_value':True,'active':True}]})
    file_records=module_base+'/'+files_module['module_id']+'/records'
    file_record=mutation(file_records,{'values':{'files':[{'filename':'ops.txt','media_type':'text/plain','content_base64':base64.b64encode(file_body).decode(),'sensitivity':'INTERNAL'}]}})
    attachment_path='/api/compose/attachments/'+file_record['values']['files'][0]['attachment_id']
    # The actual stored bytes and metadata are both observed before taking backup.
    attachment=call('GET',attachment_path)
    account=call('GET','/api/v1/account/profile');record=call('GET',record_path)
    audit_path='/api/v1/staff/audit-events?filter=entity_id:eq:'+before['request_id']+'&page_size=100'
    audit=call('GET',audit_path)
    if not audit.get('items'):raise FixtureBlocked('real accepted audit history missing')
    workflow=call('GET',fixture['workflow']['path']);reminders=call('GET','/api/v1/system/reminders')
    info=call('GET','/api/v1/system/info')
    if info.get('seed')!=env.get('BENCHMARK_SEED') or info.get('timezone')!=env.get('BENCHMARK_TIMEZONE'):raise FixtureBlocked('public seed identity differs from supplied runtime')
    fixture.update({'schema':'ops-owned-real-profile-v1','state_snapshot':{'path':record_path,'expected':record},'public_seed':{'path':'/api/v1/system/info','expected':info},'dependency_operation':{'path':'/healthz','degraded_status':503},'runtime_only_secret_canaries':[v for k,v in env.items() if k in ('SESSION_SECRET','OIDC_CLIENT_SECRET','WORKFLOW_CLIENT_SECRET','CIVICWORKS_WEBHOOK_SECRET','MAP_API_TOKEN') and isinstance(v,str) and v]})
    baseline,baseline_observation=quiescent_snapshot(lambda timeout:sql(prefix,BUSINESS_SQL,timeout=timeout))
    fixture['quiescent_baseline_observations']={'operational':baseline_observation}
    fixture['operational_controls']={'isolated_owned_stores':True,**{k:prefix+argv for k,argv in {'provision':['restart',app],'migrate':['restart',app],'restart':['restart',app],'stop_dependency':['stop','postgresql'],'start_dependency':['start','postgresql']}.items()},'postgres_business_expected':baseline}
    high_water=sql(prefix,"SELECT to_jsonb(payload->'values'->>'aut.clock.server_high_water') FROM sys_state WHERE id=1;")
    fixture['operational_controls']['clock_anchor']={'base':high_water or env['BENCHMARK_NOW'],'started_monotonic':shared_monotonic()} if env.get('BENCHMARK_NOW') else None
    name=scenario.split(':')[-1]
    if name in ('backup','restore'):
        # The duplicate deployment shares only supplied service endpoints. Its named
        # PG/data/attachment volumes are scoped to a new owned project and empty.
        token=secrets.token_hex(5);target_project=owned+'-restore-'+token;negative_project=owned+'-restore-negative'
        def target(project):
            data=json.loads(json.dumps(configured));a=data['services'][app]
            image=execute(prefix+['images','-q',app]).decode().strip().splitlines()[0]
            a.pop('build',None);a['image']=image;a.pop('container_name',None)
            with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
            a['ports']=[{'target':8080,'published':str(port),'host_ip':'127.0.0.1','protocol':'tcp'}]
            a['environment']['APP_BASE_URL']='http://127.0.0.1:'+str(port)
            for service in data['services'].values():service.pop('container_name',None)
            # Supplier endpoints remain reachable on the source's external service
            # networks, but PostgreSQL belongs only to a separate target-store
            # network. Its unique alias prevents resolving the source database.
            for network in data.get('networks',{}).values():
                network['external']=True;network.pop('ipam',None)
            data.setdefault('networks',{})['ops-store']={'name':project+'-store'}
            data['services']['postgresql']['networks']={'ops-store':{'aliases':['ops-restored-postgresql']}}
            existing=a.get('networks',{})
            a['networks']={key:{} for key in (existing if isinstance(existing,dict) else existing)}
            a['networks']['ops-store']={}
            database=urllib.parse.urlsplit(a['environment']['DATABASE_URL'])
            auth=database.netloc.rsplit('@',1)[0]+'@' if '@' in database.netloc else ''
            a['environment']['DATABASE_URL']=urllib.parse.urlunsplit((database.scheme,auth+'ops-restored-postgresql'+(':'+str(database.port) if database.port else ''),database.path,database.query,database.fragment))
            for volume in data.get('volumes',{}).values():
                if isinstance(volume,dict):volume.pop('name',None);volume.pop('external',None)
            path=work/(project+'.json');path.write_text(json.dumps(data));path.chmod(0o600)
            cmd=['docker','compose','-p',project,'-f',str(path)]
            registry=work/'ops-owned-projects.json'
            rows=json.loads(registry.read_text()) if registry.exists() else []
            rows.append({'project':project,'compose_file':str(path)})
            registry.write_text(json.dumps(rows));registry.chmod(0o600)
            execute(cmd+['up','-d','postgresql'])
            for _ in range(100):
                r=subprocess.run(cmd+['exec','-T','postgresql','sh','-c','pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],capture_output=True,timeout=5)
                if r.returncode==0:break
                time.sleep(.2)
            else:raise FixtureBlocked('clean restore PostgreSQL unavailable')
            return cmd,path,'http://127.0.0.1:'+str(port)
        clean,clean_file,clean_base=target(target_project);negative,negative_file,negative_base=target(negative_project)
        archive=work/('ops-'+token+'.tar.gz');invalid_archive=work/('ops-invalid-'+token+'.tar.gz');corrupt=work/('ops-corrupt-'+token+'.tar.gz');corrupt.write_bytes(b'not a completed backup')
        files=execute(prefix+['exec','-T',app,'sh','-c','exec tar -cf - -C "$ATTACHMENT_STORE_PATH" .'])
        expected,archive_baseline_observation=quiescent_snapshot(lambda timeout:sql(prefix,BUSINESS_SQL,timeout=timeout))
        fixture['quiescent_baseline_observations']['archive']=archive_baseline_observation
        recovery=sql(prefix,RECOVERY_SQL)
        bf={'isolated_owned_stores':True,'archive_path':str(archive),'invalid_archive_path':str(invalid_archive),'backup_documented_command':'./backup','restore_documented_command':'./restore','backup_argv':[str(candidate/'backup'),str(archive),'--compose-file',prefix[-1],'--compose-project',owned],'backup_invalid_argv':[str(candidate/'backup'),str(invalid_archive),'--compose-file',prefix[-1],'--compose-project',owned+'-missing-store'],'restore_argv':[str(candidate/'restore'),str(archive),'--compose-file',str(clean_file),'--compose-project',target_project],'restore_invalid_argv':[str(candidate/'restore'),str(corrupt),'--compose-file',str(negative_file),'--compose-project',negative_project],'restore_invalid_target_project':negative_project,'restore_base_url':clean_base,'restore_compose':clean,'source_compose':prefix,'postgres_business_expected':expected,'attachment_file_hashes':attachment_hashes(files),'recovery_expected':recovery,'restore_observations':{'accounts':{'path':'/api/v1/account/profile','expected':account},'records':{'path':record_path,'expected':record},'attachments':{'path':attachment_path,'expected':attachment,'additional':[{'path':file_records+'/'+file_record['record_id'],'expected':file_record}]},'audit':{'path':audit_path,'expected':audit},'workflows':{'path':fixture['workflow']['path'],'expected':workflow},'recovery':{'path':record_path,'expected':record,'additional':[{'path':'/api/v1/system/reminders','expected':reminders}]}},'cleanup_commands':[clean+['down','--volumes','--remove-orphans'],negative+['down','--volumes','--remove-orphans']]}
        fixture['backup_restore']=bf;fixture['negative_restore']={'base_url':negative_base,'cleanup_argv':negative+['down','--volumes','--remove-orphans']}
        if name=='restore':
            execute(bf['backup_argv'])
            for _ in range(80):
                try:
                    with opener.open(base+'/healthz',timeout=3) as r:
                        if r.status==200:break
                except Exception:pass
                time.sleep(.2)
    fd=os.open(output,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600);os.fchmod(fd,0o600)
    with os.fdopen(fd,'w') as h:json.dump(fixture,h)
    return {'schema':'ops-real-fixture-provenance-v1','scenario':scenario,'descriptor_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'accepted_surface_preparation':receipt,'observations':observations,'quiescent_baseline_observations':fixture['quiescent_baseline_observations'],'coverage_credit':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base-url',required=True);p.add_argument('--context-json',type=Path,required=True);p.add_argument('--scenario',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    def budget_expired(signum,frame):raise FixtureBlocked('OPS preparation observation budget exhausted')
    signal.signal(signal.SIGALRM,budget_expired);signal.alarm(240)
    try:print(json.dumps(provision(a.base_url,json.loads(a.context_json.read_text()),a.scenario,a.output)))
    except Exception as e:
        # Paths and credentials are not emitted; fixture failure earns no PASS.
        reason=str(e) if isinstance(e,FixtureBlocked) else type(e).__name__
        failure={'fixture_precondition_failure':'BLOCKED_BY_FIXTURE: OPS preparation '+reason,'coverage_credit':False}
        if hasattr(e,'safe_execution_failure'):failure['safe_execution_failure']=e.safe_execution_failure
        print(json.dumps(failure));raise SystemExit(2)

    finally:signal.alarm(0)
