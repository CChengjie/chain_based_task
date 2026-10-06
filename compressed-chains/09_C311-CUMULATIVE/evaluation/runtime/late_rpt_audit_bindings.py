"""Real public HTTP audit fixtures. Preparation never earns evaluation credit."""
import datetime
import hashlib
import http.cookiejar
import json
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request

class RPTAuditBindingBlocked(Exception):
    pass

def provision_rpt_audit(base, origin, password, admin_session, admin_csrf, observations, bindings=None, scenario=None):
    if urllib.parse.urlsplit(base).hostname not in {'127.0.0.1','localhost','::1'}:
        raise RPTAuditBindingBlocked('isolated loopback audit fixture required')
    started=time.monotonic()
    credentials={'admin':{'X-Session':admin_session,'X-CSRF-Token':admin_csrf}}
    openers={}
    def request(role,method,path,body=None,extra=None):
        remaining=75-(time.monotonic()-started)
        if remaining<=0:raise RPTAuditBindingBlocked('audit preparation total observation deadline exceeded')
        opener=openers.setdefault(role,urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())))
        headers={'Origin':origin,'Content-Type':'application/json',**credentials.get(role,{}),**(extra or {})}
        req=urllib.request.Request(base.rstrip('/')+path,method=method,data=json.dumps(body).encode() if body is not None else None,headers=headers)
        try:response=opener.open(req,timeout=min(10,remaining))
        except urllib.error.HTTPError as error:response=error
        with response:raw=response.read(4*1024*1024+1);status=response.status
        observations.append({'kind':'fixture_control','role':role,'method':method,'path':urllib.parse.urlsplit(path).path,'status':status,'body_sha256':hashlib.sha256(raw).hexdigest(),'coverage_credit':False})
        if len(raw)>4*1024*1024:raise RPTAuditBindingBlocked('audit fixture response byte limit exceeded')
        try:payload=json.loads(raw)
        except (ValueError,UnicodeDecodeError):payload=None
        if not 200<=status<300:raise RPTAuditBindingBlocked('audit public precondition '+method+' '+urllib.parse.urlsplit(path).path+' HTTP '+str(status))
        return payload
    def login(role,identifier):
        body=request(role,'POST','/api/v1/session',{'login_identifier':identifier,'password':password})
        session=None
        # Retrieve issued credentials from the opener's actual CookieJar handler.
        for handler in openers[role].handlers:
            jar=getattr(handler,'cookiejar',None)
            if jar is not None:
                session=next((c.value for c in jar if c.name in {'city311_session','c311_session'} and not c.is_expired()),None)
        if not session or not isinstance(body,dict) or not body.get('csrf_token') or not body.get('actor_id'):
            raise RPTAuditBindingBlocked('real audit role session/CSRF/actor unavailable')
        credentials[role]={'X-Session':session,'X-CSRF-Token':body['csrf_token']}
        return body
    def all_audit(role='admin',query=''):
        items=[];tokens=set();token=None;deadline=time.monotonic()+60
        for page in range(20):
            if time.monotonic()>deadline:raise RPTAuditBindingBlocked('audit full-page observation deadline exceeded')
            args=urllib.parse.parse_qsl(query.lstrip('?'),keep_blank_values=True)+[('page_size','100')]
            if token:args.append(('page_token',token))
            body=request(role,'GET','/api/v1/staff/audit-events?'+urllib.parse.urlencode(args))
            if not isinstance(body,dict) or not isinstance(body.get('items'),list):raise RPTAuditBindingBlocked('audit page structure unavailable')
            items.extend(body['items']);token=body.get('next_page_token')
            if len(items)>2000:raise RPTAuditBindingBlocked('audit full-page row bound exceeded')
            if not token:return items
            if not isinstance(token,str) or token in tokens:raise RPTAuditBindingBlocked('audit continuation cycle/invalid cursor')
            tokens.add(token)
        raise RPTAuditBindingBlocked('audit page limit reached before terminal page')
    def event_for(rows,actor,event):
        matches=[r for r in rows if r.get('actor_id')==actor and r.get('event_type')==event]
        if not matches:raise RPTAuditBindingBlocked('real causing event not visible in complete audit snapshot')
        return matches[-1]
    token=secrets.token_hex(8)
    admin_profile=request('admin','GET','/api/v1/account/profile')
    admin_email=admin_profile.get('email') if isinstance(admin_profile,dict) else None
    if not isinstance(admin_email,str) or not admin_email:raise RPTAuditBindingBlocked('real admin profile identity unavailable')
    manager=login('manager','publicworks.manager');foreign=login('foreign','sanitation.agent')
    # Actual unrelated account mutations create live own/foreign scope canaries.
    request('manager','PATCH','/api/v1/account/profile',{'display_name':'Audit manager '+token})
    own=event_for(all_audit(),manager['actor_id'],'account.profile.updated')
    until=time.time()+1.1
    own_second=int(datetime.datetime.fromisoformat(own['occurred_at'].replace('Z','+00:00')).timestamp())
    while int(time.time())<=own_second and time.time()<until:
        time.sleep(.02)
    request('foreign','PATCH','/api/v1/account/profile',{'display_name':'Audit foreign '+token})
    rows=all_audit();other=event_for(rows,foreign['actor_id'],'account.profile.updated')
    if own.get('event_id')==other.get('event_id'):raise RPTAuditBindingBlocked('audit scope fixture identities not distinct')
    ns=request('admin','POST','/api/compose/namespaces',{'slug':'rpt-audit-'+token,'name':'RPT audit fixture '+token})
    rows=all_audit();namespace=next((r for r in reversed(rows) if r.get('entity_id')==ns.get('namespace_id') and r.get('event_type')=='namespace.created'),None)
    if not namespace:raise RPTAuditBindingBlocked('namespace causing audit event unavailable')
    operations={'audit':{'method':'GET','path':'/api/v1/staff/audit-events','item_id_field':'event_id','full_pagination':True},'audit_event':{'method':'GET','path':'/api/v1/staff/audit-events/{id}','headers':{'Origin':origin,'X-CSRF-Token':admin_csrf}},'profile_update':{'method':'PATCH','path':'/api/v1/account/profile','headers':{'Origin':origin,'X-CSRF-Token':admin_csrf}}}
    fixtures={'audit_update':{'body':{'display_name':'Audit shape '+token},'entity_id':admin_email,'event_type':'account.profile.updated','before_field':'before_values','after_field':'after_values'},'audit_scope':{'own_id':own['event_id'],'foreign_id':other['event_id'],'export_id_field':'event_id'},'audit_id':own['event_id']}
    partitions={'entity':(own,namespace,'entity_type',own['entity_type']),'event':(own,namespace,'event_type',own['event_type']),'actor':(own,other,'actor_id',own['actor_id'])}
    for name,(yes,no,field,value) in partitions.items():
        fixtures['audit_filter_'+name]={'matching_id':yes['event_id'],'nonmatching_id':no['event_id'],'query':'?'+urllib.parse.urlencode({field:value})}
    if own['occurred_at']!=other['occurred_at']:
        fixtures['audit_filter_utc_range']={'matching_id':own['event_id'],'nonmatching_id':other['event_id'],'query':'?'+urllib.parse.urlencode({'occurred_at_from':own['occurred_at'],'occurred_at_to':own['occurred_at']})}
    # A live api event must appear under its own channel and disappear under
    # cli. This verifies both filter branches without injecting audit rows.
    channel=own.get('source_channel')
    if channel not in ('api','cli'):
        raise RPTAuditBindingBlocked('real audit event channel unavailable for complementary partition')
    fixtures['audit_filter_source_channel']={'matching_id':own['event_id'],'query':'?'+urllib.parse.urlencode({'source_channel':channel}),'excluded_query':'?'+urllib.parse.urlencode({'source_channel':'cli' if channel=='api' else 'api'})}
    unbound={}
    bound=list(fixtures)
    # Genuine scoped CSV export through a report definition and permitted role share.
    try:
        report=request('admin','POST','/api/v1/staff/reports',{'entity':'audit-events','columns':['event_id'],'filters':[],'grouping':[],'sort':['event_id']})
        request('admin','POST','/api/v1/staff/reports/'+report['id']+'/share',{'role':'department_manager'})
        operations['audit_export']={'method':'GET','path':'/api/v1/staff/reports/'+report['id']+'/csv'}
    except (RPTAuditBindingBlocked,KeyError,TypeError) as error:
        unbound['audit_scope']='BLOCKED_BY_PRODUCT_PRECONDITION: scoped audit CSV report preparation unavailable'
    def family(name,event,method,path,body=None,headers=None):
        operations['event_'+name]={'method':method,'path':path,'headers':{'Origin':origin,'X-CSRF-Token':admin_csrf,**(headers or {})}}
        fixtures['audit_family_'+name]={'event_type':event,'body':body}
        bound.append('audit_family_'+name)
    family('create','namespace.created','POST','/api/compose/namespaces',{'slug':'rpt-create-'+token,'name':'Actual namespace create '+token})
    family('update','account.profile.updated','PATCH','/api/v1/account/profile',{'display_name':'Actual account update '+token})
    family('attachment','attachment.created','POST','/api/v1/system/attachments',{'ID':'rpt-audit-'+token,'Name':'audit.txt','Owner':admin_email,'Sensitivity':'INTERNAL','MediaType':'text/plain','ContentBase64':'UmVhbCBhdWRpdCBhdHRhY2htZW50'})
    family('reminder','created','POST','/api/v1/system/reminders',{'due_at':'2099-01-01T00:00:00Z','recipient':'rpt-audit@example.test','channel':'email'})
    family('category_change','contact_category.updated','PATCH','/api/v1/admin/contact-categories/OTHER',{'labels':{'EN':'Other','ES':'Otro','VI':'Khác'},'active':True})
    family('email_send','mail.created','POST','/api/v1/staff/mail',{'sender':'noreply@city.example','recipients':['rpt-audit@example.test'],'subject':'RPT actual mail enqueue '+token,'text_body':'RPT mail body canary '+token},{'Idempotency-Key':'rpt-audit-mail-'+token})
    # Identity-mutating actions must never change reusable City seed accounts.
    mutable_identifier='rpt.mutable.'+token
    mutable_email='rpt-mutable-'+token+'@fixture.example'
    request('admin','POST','/api/v1/system/users',{'ID':secrets.token_hex(16),'Email':mutable_email,'Password':password,'Department':'STREETS','DepartmentCodes':['STREETS'],'DistrictCodes':['NORTH'],'LoginIdentifier':mutable_identifier,'DisplayName':'Isolated RPT identity '+token,'ActorType':'staff','Active':True})
    login('mutable_identity',mutable_identifier)
    family('identifier_change','login_identifier.changed','POST','/api/v1/account/login-identifier',{'login_identifier':'rpt.changed.'+token,'current_password':password},credentials['mutable_identity'])
    family('data_export','export.completed','POST','/api/v1/staff/contact-email-export',{})
    if 'audit_export' in operations:family('report_export','report_export','GET',operations['audit_export']['path'])
    # Prepare a real generic module/record; upcoming case action causes the event.
    try:
        path='/api/compose/namespaces/'+ns['namespace_id']+'/modules'
        module=request('admin','POST',path,{'handle':'audit-'+token,'name':'Audit fixture module','fields':[{'handle':'marker','label':'Marker','type':'TEXT','required':False,'unique':False,'multi_value':False,'active':True}]})
        module_path=path+'/'+module['module_id']
        record=request('admin','POST',module_path+'/records',{'values':{'marker':'Fixture '+token}})
        family('note','comment.created','POST',module_path+'/records/'+record['record_id']+'/comments',{'body':'Actual audit note '+token,'visibility':'INTERNAL'})
        family('custom_field_definition','custom_field.created','POST','/api/v1/admin/custom-fields',{'field_key':'audit_'+token,'module_id':module['module_id'],'type':'TEXT','labels':{'EN':'Audit field','ES':'Audit field','VI':'Audit field'}})
    except (RPTAuditBindingBlocked,KeyError,TypeError):
        for name in ('note','custom_field_definition'):unbound['audit_family_'+name]='BLOCKED_BY_PRODUCT_PRECONDITION: real Compose module/record preparation unavailable'
    try:
        workflow=request('admin','POST','/api/v1/admin/workflows',{'handle':'audit-'+token,'name':'Actual audit activation','run_as':admin_email,'trigger':{'event_type':'schedule.due','schedule':{'every_seconds':3600}},'actions':[{'kind':'HTTP_CALL','path':'/api/v1/actions/accepted','body':{}}]})
        family('workflow_activation','workflow.updated','POST','/api/v1/admin/workflows/'+workflow['workflow_id']+'/activate',None,{'If-Match':'"'+str(workflow['version'])+'"'})
    except (RPTAuditBindingBlocked,KeyError,TypeError):
        unbound['audit_family_workflow_activation']='BLOCKED_BY_PRODUCT_PRECONDITION: actual workflow activation preparation unavailable'
    for name in ('status_transition','assignment','collaborator_change','workflow_execution','identity_link','password_reset','origin_class_override'):
        unbound['audit_family_'+name]='BLOCKED_BY_FIXTURE: corresponding real public causal fixture not bound; no fabricated event'
    bound=[name for name in bound if name not in unbound]
    return {'roles':{role:{'X-Session':headers['X-Session']} for role,headers in credentials.items()},'operations':operations,'fixtures':fixtures,'bound':bound,'unbound':unbound,'limits':'Live self-attributed manager/foreign events; no injected department metadata. Full preparation scans require terminal pagination. Email family is actual accepted outbound queue, not SMTP delivery proof.'}
