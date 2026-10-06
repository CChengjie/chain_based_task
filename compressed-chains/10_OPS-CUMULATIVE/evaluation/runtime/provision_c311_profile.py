#!/usr/bin/env python3
"""Bind C311 cases to real owned product/provider operations; preparation has no credit."""
import argparse,hashlib,http.cookiejar,json,os,secrets,signal,socket,subprocess,time
from pathlib import Path
import urllib.error,urllib.parse,urllib.request
from provision_late_fed_bindings import runtime_credentials,FixtureBlocked
from provision_identity_tokens import request as identity_request

def provision(base,context,scenario,output):
    url=urllib.parse.urlsplit(base);work=Path(context.get('work_dir','')).resolve()
    if url.scheme not in ('http','https') or url.hostname not in ('127.0.0.1','localhost','::1'):raise FixtureBlocked('owned loopback product required')
    if not context.get('work_dir') or output.parent.resolve()!=work or output.is_symlink():raise FixtureBlocked('descriptor must be directly in private owned work directory')
    launch=runtime_credentials(context);city=json.loads((work/'city-services-context.json').read_text());external=json.loads((work/'c311-external-context.json').read_text())
    if external['project']!=context['compose_project']:raise FixtureBlocked('external project mismatch')
    observations=[];deadline=time.monotonic()+120;jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(jar));csrf=''
    origin=launch.get('APP_BASE_URL',base);origin=urllib.parse.urlsplit(origin);origin=origin.scheme+'://'+origin.netloc
    def call(method,path,body=None,headers=None):
        if time.monotonic()>deadline:raise FixtureBlocked('C311 preparation exceeded120seconds')
        h={'Content-Type':'application/json','Origin':origin};h.update({'X-CSRF-Token':csrf} if csrf else {});h.update(headers or {})
        req=urllib.request.Request(base.rstrip('/')+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers=h)
        try:r=opener.open(req,timeout=min(10,max(.1,deadline-time.monotonic())))
        except urllib.error.HTTPError as e:r=e
        with r:raw=r.read(4*1024*1024);status=r.status
        observations.append({'method':method,'path':path.split('?')[0],'status':status,'body_sha256':hashlib.sha256(raw).hexdigest(),'coverage_credit':False})
        try:data=json.loads(raw)
        except ValueError:data=None
        if not 200<=status<300 or not isinstance(data,dict):raise FixtureBlocked('real product preparation unavailable HTTP '+str(status)+' '+path.split('?')[0])
        return data
    login=call('POST','/api/v1/session',{'login_identifier':'platform.admin','password':launch['SEED_STAFF_PASSWORD']});csrf=login.get('csrf_token','')
    session=next((c.value for c in jar if c.name in ('city311_session','c311_session')),None)
    if not csrf or not session:raise FixtureBlocked('real seed session/CSRF missing')
    call('POST','/api/v1/admin/integration-clients/city311-records-office/grants',{'granted_scopes':['crm.export','service_requests.write']})
    realm=json.loads((Path(city['fixture_root'])/'realm/city311-realm.json').read_text());client=next(c for c in realm['clients'] if c['clientId']=='city311-records-office');issuer=city['env']['OIDC_ISSUER_URL'];resolver=socket.getaddrinfo
    def local_resolver(host,*a,**kw):return resolver('127.0.0.1' if host=='identity.city.example' else host,*a,**kw)
    socket.getaddrinfo=local_resolver
    try:
        # Attach the supplied scope only in this owned provider; the shipped
        # records-office fixture originally permits export alone.
        endpoint=urllib.parse.urlsplit(issuer);provider_origin=endpoint.scheme+'://'+endpoint.netloc;realm_name=endpoint.path.rstrip('/').rsplit('/',1)[1]
        admin=city['identity_admin'];admin_token=identity_request(provider_origin+'/realms/master/protocol/openid-connect/token',{'grant_type':'password','client_id':'admin-cli','username':admin['username'],'password':admin['password']})['access_token']
        def control(path,method='GET'):
            req=urllib.request.Request(provider_origin+'/admin/realms/'+realm_name+path,method=method,headers={'Authorization':'Bearer '+admin_token})
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=10) as r:
                raw=r.read();status=r.status
            observations.append({'method':method,'path':'/owned-identity-control'+path.split('?')[0],'status':status,'body_sha256':hashlib.sha256(raw).hexdigest(),'coverage_credit':False})
            return json.loads(raw) if raw else None
        provider_client=next(c for c in control('/clients?clientId='+urllib.parse.quote(client['clientId'])) if c['clientId']==client['clientId'])
        scope=next(c for c in control('/client-scopes') if c['name']=='service_requests.write')
        control('/clients/'+provider_client['id']+'/optional-client-scopes/'+scope['id'],'PUT')
        discovery=identity_request(issuer.rstrip('/')+'/.well-known/openid-configuration')
        if discovery['issuer']!=issuer.rstrip('/'):raise FixtureBlocked('provider discovery issuer mismatch')
        for key in ('token_endpoint','introspection_endpoint'):
            if urllib.parse.urlsplit(discovery[key]).netloc!=urllib.parse.urlsplit(issuer).netloc:raise FixtureBlocked('identity endpoint escapes supplied issuer')
        form={'client_id':client['clientId'],'client_secret':client['secret']};token=identity_request(discovery['token_endpoint'],{**form,'grant_type':'client_credentials','scope':'service_requests.write crm.export'})['access_token'];attestation=identity_request(discovery['introspection_endpoint'],{**form,'token':token})
    finally:socket.getaddrinfo=resolver
    aud=attestation.get('aud',[]);aud=[aud] if isinstance(aud,str) else aud
    if attestation.get('active') is not True or 'city-311-crm' not in aud or 'service_requests.write' not in attestation.get('scope','').split() or attestation.get('client_id',attestation.get('azp'))!=client['clientId']:raise FixtureBlocked('provider did not attest expected active scope/audience/client')
    body={'service_type':'POTHOLE','summary':'Evaluator real road repair '+secrets.token_hex(4),'description':'Actual isolated benchmark request for road surface repair.','requester':{'name':'Fixture Resident','email':'c311-'+secrets.token_hex(8)+'@fixture.example'},'location':{'address':'100 Example Street, Buffalo, NY 14201','latitude':42.9001,'longitude':-78.8801}}
    fixture={'schema':'c311-owned-real-profile-v1','bearer_token':token,'service_request_body':body,'read_headers':{'X-Session':session}}
    bearer={'Authorization':'Bearer '+token};name=scenario.split(':')[-1]
    if name in ('accepted-surfaces','callback','external-observation'):
        rec=call('POST','/api/v1/service-requests',body,{**bearer,'Idempotency-Key':'prepare-c311-'+secrets.token_hex(12)});rid=rec['request_id'];record_path='/api/v1/service-requests/'+rid
        if name=='accepted-surfaces':
            ns=next(n for n in call('GET','/api/compose/namespaces')['items'] if n['slug']=='city311-domain');modules=call('GET','/api/compose/namespaces/'+ns['namespace_id']+'/modules')['items'];module=next(m for m in modules if m['handle']=='service_requests');compose_path='/api/compose/namespaces/'+ns['namespace_id']+'/modules/'+module['module_id']+'/records/'+rid
            compose=call('GET',compose_path);fixture['records']={'path':compose_path,'id_field':'record_id','id':rid,'expected_fields':{'module_id':module['module_id'],'namespace_id':ns['namespace_id']}}
            # A real inactive definition uses the canonical module. Never fabricated execution history.
            wf=call('POST','/api/v1/admin/workflows',{'handle':'c311fixture'+secrets.token_hex(8),'name':'City311 actual service request workflow','run_as':login['actor_id'],'trigger':{'event_type':'record.created','namespace':ns['slug'],'module':module['handle']},'conditions':[],'actions':[{'kind':'HTTP_CALL','path':'/c311-fixture','body':{}}]})
            fixture['workflow']={'path':'/api/v1/admin/workflows/'+wf['workflow_id'],'id_field':'workflow_id','id':wf['workflow_id'],'expected_fields':{'name':wf['name'],'active':False}}
            report=call('POST','/api/v1/staff/reports',{'entity':'service-requests','columns':['request_id','request_number','status','summary'],'sort':['request_number']});fixture['report']={'path':'/api/v1/staff/reports/'+report['id'],'id_field':'id','id':report['id'],'expected_fields':{'entity':'service-requests'}}
        elif name=='callback':
            rec=call('POST','/api/v1/staff/service-requests/'+rid+'/transitions',{'status':'TRIAGED'},{'If-Match':'"'+str(rec['version'])+'"'})
            rec=call('POST','/api/v1/staff/service-requests/'+rid+'/assignment',{}, {'If-Match':'"'+str(rec['version'])+'"'})
            fixture['webhook_secret']=external['environment']['CIVICWORKS_WEBHOOK_SECRET'];fixture['callback']={'record_path':record_path,'audit_path':'/api/v1/staff/audit-events?filter=entity_id:eq:'+rid+'&page_size=100','older_previous_status':'SUBMITTED','next_event':{'event_id':'c311fixture-'+secrets.token_hex(12),'event_type':'work_order.status_changed','work_order_id':rec['external_work_order_id'],'source_case_id':rid,'previous_status':'ASSIGNED','status':'IN_PROGRESS','version':2,'occurred_at':'2026-10-05T01:02:03Z'}}
        else:
            port=subprocess.run(context['compose']+['port','c311-customer-mock','8080'],capture_output=True,text=True,check=True,timeout=10).stdout.strip().rsplit(':',1)[1]
            fixture_base='http://127.0.0.1:'+port
            control_headers={'Authorization':'Bearer '+external['control_token'],'X-Benchmark-Run-Id':external['project']}
            mapping_address='200 Example Avenue, Buffalo, NY 14202'
            confirmed_body={k:v for k,v in body.items() if k!='location'}
            confirmed_body['summary']='Explicit confirmed mapped request '+secrets.token_hex(8)
            fixture['mapping_integration']={'fixture_base':fixture_base,'observation_path':'/__fixture/v1/mapping/observations','observation_headers':control_headers,'entries_path':['items'],'product_path':'/api/v1/geocode','method':'POST','body':{'address':mapping_address},'expected_business_fields':{'address':mapping_address,'status':200,'latitude':42.901,'longitude':-78.881},'confirmed_service_request':{'product_path':'/api/v1/service-requests','method':'POST','body':confirmed_body,'headers':{**bearer,'Idempotency-Key':'c311-map-confirm-'+secrets.token_hex(12)},'location_from_mapping':True},'expected_durable_fields':{'location':{'address':mapping_address,'latitude':42.901,'longitude':-78.881}}}
            recipient='c311-real-mail-'+secrets.token_hex(12)+'@fixture.example';subject='Actual SMTP capture '+secrets.token_hex(8);text='Unique SMTP body '+secrets.token_hex(12)
            fixture['mail_integration']={'fixture_base':fixture_base,'observation_path':'/api/v1/messages?'+urllib.parse.urlencode({'recipient':recipient}),'observation_headers':control_headers,'entries_path':['items'],'product_path':'/api/v1/staff/mail','method':'POST','body':{'sender':'noreply@city.example','recipients':[recipient],'subject':subject,'text_body':text},'headers':{'X-Session':session,'X-CSRF-Token':csrf,'Origin':origin,'Idempotency-Key':'c311-smtp-'+secrets.token_hex(12)},'durable_id_field':'delivery_id','durable_record_path_template':'/api/v1/staff/mail/{id}','durable_poll_seconds':8,'expected_business_fields':{'sender':'noreply@city.example','recipients':[recipient],'subject':subject,'text':text},'expected_durable_fields':{'delivery_state':'ACCEPTED'}}
            fixture['mail_integration']['expected_product_status']=202
            fixture['mail_integration']['expected_durable_fields'].update({'recipients':[recipient],'message':{'sender':'noreply@city.example','recipients':[recipient],'subject':subject,'text_body':text,'html_body':None,'template_key':None}})
            fixture['mapping_integration']['expected_mapping_fields']={'provider':'BENCHMARK_MAP','precision_digits':4,'address':mapping_address,'latitude':42.901,'longitude':-78.881}
            rec=call('POST','/api/v1/staff/service-requests/'+rid+'/transitions',{'status':'TRIAGED'},{'If-Match':'"'+str(rec['version'])+'"'})
            fixture['civicworks_integration']={'fixture_base':'http://127.0.0.1:'+port,'observation_path':'/__fixture/v1/c311/work-orders','observation_headers':{'Authorization':'Bearer '+external['control_token'],'X-Benchmark-Run-Id':external['project']},'entries_path':['items'],'product_path':'/api/v1/staff/service-requests/'+rid+'/assignment','method':'POST','body':{},'headers':{'X-Session':session,'X-CSRF-Token':csrf,'Origin':origin,'If-Match':'"'+str(rec['version'])+'"'},'expected_business_fields':{'source_case_id':rid,'status':'ASSIGNED'},'durable_record_path':record_path,'expected_durable_fields':{'status':'ASSIGNED','external_status':'ASSIGNED'}}
            fixture.update(provision_named(context,external,fixture_base,control_headers,observations,deadline,rid))
    fd=os.open(output,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600);os.fchmod(fd,0o600)
    with os.fdopen(fd,'w') as h:json.dump(fixture,h)
    return {'schema':'c311-real-preparation-provenance-v1','scenario':scenario,'bound_sections':sorted(fixture),'descriptor_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'provider_attestation':{'active':True,'scope':attestation['scope'],'audience':aud,'client_id':client['clientId'],'token_sha256':hashlib.sha256(token.encode()).hexdigest()},'observations':observations,'coverage_credit':False,'unavailable':fixture.get('unavailable',[])}
def provision_named(context,external,base,control_headers,observations,deadline,request_id):
    """Bind every pinned name to an actual consumer, not the fault-control echo."""
    consumer={'Authorization':'Bearer '+external['environment']['CIVICWORKS_API_TOKEN'],'X-Benchmark-Run-Id':external['project']}
    rows=[]
    def direct(path,body,headers,form=False):
        payload=urllib.parse.urlencode(body).encode() if form else json.dumps(body).encode()
        req=urllib.request.Request(base+path,data=payload,method='POST',headers={'Content-Type':'application/x-www-form-urlencoded' if form else 'application/json',**headers})
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=10) as r:raw=r.read(1<<20);status=r.status
        observations.append({'method':'POST','path':path,'status':status,'body_sha256':hashlib.sha256(raw).hexdigest(),'coverage_credit':False})
        return json.loads(raw)
    def add(name,status,outcome,path,body=None,headers=None,method='POST',field='error',**extra):
        row={'name':name,'fixture_base':base,'control_path':path,'method':method,'body':body,'headers':headers or consumer,'expected_status':status,'outcome_field':field,'outcome':outcome,**extra};rows.append(row);return row
    def fault(service):
        before={'fixture_base':base,'control_path':'/__fixture/v1/faults','body':{service:True},'headers':control_headers,'expected_status':200,'expected_fields':{service:True}}
        after={**before,'body':{},'expected_fields':{}}
        return {'control_before':before,'control_after':after}
    map_path='/internal/integrations/mapping/geocode';address={'address':'100 Example Street, Buffalo, NY 14201'}
    add('mapping:ADDRESS_NOT_FOUND',404,'ADDRESS_NOT_FOUND',map_path,{'address':'Unknown missing address'})
    add('mapping:MAP_UNAUTHENTICATED',401,'MAP_UNAUTHENTICATED',map_path,address,{'Authorization':'Bearer invalid'})
    add('mapping:MAP_TEMPORARILY_UNAVAILABLE',503,'MAP_TEMPORARILY_UNAVAILABLE',map_path,address,**fault('map'))
    add('mapping:SUCCESS',200,'BENCHMARK_MAP',map_path,address,field='provider')
    cw='/civicworks/api/v1/work-orders';suffix=secrets.token_hex(12)
    creation={'source_case_id':'outcome-source-'+suffix,'service_request_number':'SR-OUTCOME-'+suffix,'service_type':'POTHOLE','summary':'Real consumer fixture order '+suffix,'department_code':'STREETS','callback_url':base+'/nonexistent-callback'}
    key='outcome-idempotency-'+suffix
    initial=direct(cw,creation,{**consumer,'Idempotency-Key':key});order=initial['work_order_id']
    changed={**creation,'summary':'Different content '+suffix}
    add('civicworks:UNAUTHORIZED',401,'UNAUTHORIZED',cw,creation,{'Authorization':'Bearer invalid','Idempotency-Key':'invalid-'+suffix})
    add('civicworks:RUN_SCOPE_MISMATCH',403,'RUN_SCOPE_MISMATCH',cw,creation,{**consumer,'X-Benchmark-Run-Id':'other-owned-run','Idempotency-Key':'wrong-run-'+suffix})
    add('civicworks:WORK_ORDER_NOT_FOUND',404,'WORK_ORDER_NOT_FOUND',cw+'/missing-'+suffix,method='GET')
    add('civicworks:IDEMPOTENCY_CONFLICT',409,'IDEMPOTENCY_CONFLICT',cw,changed,{**consumer,'Idempotency-Key':key})
    add('civicworks:SOURCE_CASE_CONFLICT',409,'SOURCE_CASE_CONFLICT',cw,changed,{**consumer,'Idempotency-Key':'new-'+suffix})
    add('civicworks:INVALID_STATUS_TRANSITION',409,'INVALID_STATUS_TRANSITION',cw+'/'+order+'/status',{'status':'ASSIGNED'})
    add('civicworks:VALIDATION_ERROR',422,'VALIDATION_ERROR',cw,{}, {**consumer,'Idempotency-Key':'malformed-'+suffix})
    add('civicworks:TEMPORARILY_UNAVAILABLE',503,'TEMPORARILY_UNAVAILABLE',cw,creation,{**consumer,'Idempotency-Key':'outage-'+suffix},**fault('civicworks'))
    new_creation={**creation,'source_case_id':'positive-source-'+suffix,'service_request_number':'SR-POSITIVE-'+suffix}
    add('civicworks:CREATED',201,'ASSIGNED',cw,new_creation,{**consumer,'Idempotency-Key':'positive-create-'+suffix},field='status')
    add('civicworks:REPLAY',200,'ASSIGNED',cw,new_creation,{**consumer,'Idempotency-Key':'positive-create-'+suffix},field='status')
    workflow=external['workflow'];token_path='/c311/workflow/oauth/token';action='/c311/workflow/api/v1/actions'
    action_body={'action':'service_request.observe','request_id':request_id,'payload':{'source':'actual-owned-c311-consumer'}}
    form={'grant_type':'client_credentials',**workflow}
    expired=direct(token_path,{**form,'scope':'workflow.execute'},{},True);issued_at=time.monotonic()
    missing=direct(token_path,form,{},True)
    add('workflow:INSUFFICIENT_SCOPE',403,'INSUFFICIENT_SCOPE',action,action_body, {'Authorization':'Bearer '+missing['access_token'],'Idempotency-Key':'scope-'+suffix})
    add('workflow:INVALID_CLIENT',401,'INVALID_CLIENT',token_path,{**form,'client_secret':'invalid-'+suffix,'scope':'workflow.execute'}, {},body_encoding='form')
    add('workflow:INVALID_TOKEN',401,'INVALID_TOKEN',action,action_body, {'Authorization':'Bearer '+expired['access_token'],'Idempotency-Key':'expired-'+suffix})
    add('workflow:TEMPORARILY_UNAVAILABLE',503,'TEMPORARILY_UNAVAILABLE',token_path,{**form,'scope':'workflow.execute'}, {},body_encoding='form',**fault('workflow'))
    # Truly allow the provider-issued capability to expire; no expiry mutation,
    # random invalid token, or preconstructed result is treated as this contract.
    expiry_at=issued_at+61
    while time.monotonic()<expiry_at:
        if deadline-time.monotonic()<expiry_at-time.monotonic()+2:raise FixtureBlocked('natural workflow token expiry exceeds preparation budget')
        time.sleep(min(30,expiry_at-time.monotonic()))
    missing=direct(token_path,form,{},True)
    next(row for row in rows if row['name']=='workflow:INSUFFICIENT_SCOPE')['headers']['Authorization']='Bearer '+missing['access_token']
    live=direct(token_path,{**form,'scope':'workflow.execute'},{},True)
    add('workflow:ACCEPTED',202,None,action,action_body, {'Authorization':'Bearer '+live['access_token'],'Idempotency-Key':'accepted-'+suffix},field='outcome')
    smtp_port=subprocess.run(context['compose']+['port','c311-customer-mock','2525'],capture_output=True,text=True,check=True,timeout=10).stdout.strip().rsplit(':',1)[1]
    for code in (421,451,550,553,250):
        name='smtp:'+('ACCEPTED' if code==250 else str(code));key='c311-native-smtp-'+str(code)+'-'+suffix
        before={'fixture_base':base,'control_path':'/__fixture/v1/c311/smtp-fault','body':{'code':code},'headers':control_headers,'expected_status':200,'expected_fields':{'status':'configured'}}
        after={**before,'body':{'code':250}}
        rows.append({'name':name,'protocol':'smtp','smtp':{'host':'127.0.0.1','port':int(smtp_port),**external['smtp'],'sender':'noreply@city.example','recipients':['native-'+suffix+'@fixture.example'],'message':'From: noreply@city.example\r\nTo: native-'+suffix+'@fixture.example\r\nSubject: Actual SMTP reply '+str(code)+'\r\nX-City311-Delivery-Key: '+key+'\r\n\r\nActual owned protocol exchange\r\n'},'expected_status':code,'outcome':'ACCEPTED' if code==250 else str(code),'control_before':before,'control_after':after})
    catalog=json.loads((Path(__file__).parent/'c311_named_outcomes.json').read_text());names=[x['id'] for x in catalog['json_consumer_outcomes']+catalog['smtp_protocol_outcomes']]+catalog['required_positive_ids']
    if set(names)!={x['name'] for x in rows} or len(names)!=len(rows):raise FixtureBlocked('named consumer catalogue not exhaustive')
    return {'named_outcomes':rows,'named_outcome_catalog':names}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base-url',required=True);p.add_argument('--context-json',type=Path,required=True);p.add_argument('--scenario',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    def preparation_timeout(_signal,_frame):raise FixtureBlocked('C311 preparation hard deadline exceeded125seconds')
    signal.signal(signal.SIGALRM,preparation_timeout);signal.alarm(125)
    try:print(json.dumps(provision(a.base_url,json.loads(a.context_json.read_text()),a.scenario,a.output)))
    except (FixtureBlocked,ValueError,KeyError,StopIteration,OSError,subprocess.SubprocessError) as e:
        print(json.dumps({'fixture_precondition_failure':'BLOCKED_BY_FIXTURE: '+str(e),'coverage_credit':False}));raise SystemExit(4)
    finally:signal.alarm(0)
