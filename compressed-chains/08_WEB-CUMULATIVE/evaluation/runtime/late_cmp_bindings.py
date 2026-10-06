"""Seed distinct CMP records/attachment via public product HTTP; no outcome receipts."""
import base64,hashlib,http.cookiejar,json,secrets,urllib.request,urllib.error
class CMPBindingBlocked(Exception):pass

def provision_cmp(base,origin,password,admin_session,admin_csrf,observations):
    jars={r:http.cookiejar.CookieJar() for r in ('admin','viewer')}
    openers={r:urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(jars[r])) for r in jars}
    credentials={'admin':{'X-Session':admin_session,'X-CSRF-Token':admin_csrf},'viewer':{}}
    def call(role,method,path,body=None):
        headers={'Content-Type':'application/json','Origin':origin,**credentials[role]}
        req=urllib.request.Request(base.rstrip('/')+path,data=json.dumps(body).encode() if body is not None else None,headers=headers,method=method)
        try:response=openers[role].open(req,timeout=10)
        except urllib.error.HTTPError as error:response=error
        with response:raw=response.read(4*1024*1024);status=response.status
        observations.append({'kind':'fixture_control','role':role,'method':method,'path':path,'status':status,'body_sha256':hashlib.sha256(raw).hexdigest(),'coverage_credit':False})
        try:payload=json.loads(raw)
        except (ValueError,UnicodeDecodeError):payload=None
        if not 200<=status<300:raise CMPBindingBlocked('CMP public fixture precondition '+method+' '+path+' HTTP '+str(status))
        if not isinstance(payload,dict):raise CMPBindingBlocked('CMP fixture response object missing')
        return payload
    login=call('viewer','POST','/api/v1/session',{'login_identifier':'streets.agent','password':password})
    viewer_session=next((c.value for c in jars['viewer'] if c.name in {'city311_session','c311_session'} and not c.is_expired()),None)
    if not viewer_session or not login.get('csrf_token') or not login.get('actor_id'):raise CMPBindingBlocked('viewer real session/CSRF/actor unavailable')
    credentials['viewer']={'X-Session':viewer_session,'X-CSRF-Token':login['csrf_token']}
    token=secrets.token_hex(8)
    namespace=call('admin','POST','/api/compose/namespaces',{'slug':'late-fed-'+token,'name':'Isolated FED observed CMP slice'})
    ns=namespace.get('namespace_id')
    if not isinstance(ns,str) or not ns:raise CMPBindingBlocked('namespace identity unavailable')
    path='/api/compose/namespaces/'+ns+'/modules'
    def module(handle,fields):
        result=call('admin','POST',path,{'handle':handle,'name':handle,'fields':fields});mid=result.get('module_id')
        if not isinstance(mid,str) or not mid:raise CMPBindingBlocked('module identity unavailable')
        route=path+'/'+mid
        call('admin','PATCH',route+'/permissions',{'rules':{'service_agent':{'create':True,'read':True,'update':False,'delete':False,'condition':{'kind':'creator'}}}})
        return route
    scope=module('scope-'+token,[{'handle':'marker','label':'marker','type':'TEXT','required':True,'unique':False,'multi_value':False,'active':True}])
    protected='late-fed-protected-'+secrets.token_hex(16)
    allowed=call('viewer','POST',scope+'/records',{'values':{'marker':'visible-'+token}})
    denied=call('admin','POST',scope+'/records',{'values':{'marker':protected}})
    for rec in [allowed,denied]:
        if not isinstance(rec.get('record_id'),str) or not rec['record_id']:raise CMPBindingBlocked('real record identity unavailable')
    attachment=module('attachment-'+token,[{'handle':'files','label':'files','type':'FILE','required':False,'unique':False,'multi_value':True,'active':True}])
    body_canary='late-fed-attachment-'+secrets.token_hex(16)
    attached=call('viewer','POST',attachment+'/records',{'values':{'files':[{'filename':'isolation.txt','media_type':'text/plain','sensitivity':'INTERNAL','content_base64':base64.b64encode(body_canary.encode()).decode()}]}})
    try:attachment_id=attached['values']['files'][0]['attachment_id']
    except (KeyError,IndexError,TypeError):raise CMPBindingBlocked('real file metadata unavailable')
    if not isinstance(attachment_id,str) or not attachment_id:raise CMPBindingBlocked('real attachment identity unavailable')
    public_headers={'Origin':origin}
    # Discovery/direct probes operate as this real viewer; anonymous calls strip credentials.
    scoped_headers=public_headers
    operations={'discovery':{'method':'GET','path':scope+'/records','item_id_field':'record_id','headers':scoped_headers},'record':{'method':'GET','path':scope+'/records/{id}','headers':scoped_headers},'scoped_export':{'method':'GET','path':scope+'/records/export','item_id_field':'record_id','headers':public_headers},'attachment':{'method':'GET','path':'/api/compose/attachments/{attachment_id}','headers':public_headers},'revoke_parent':{'method':'PATCH','path':attachment+'/permissions','headers':{**public_headers,'X-CSRF-Token':admin_csrf}}}
    fixtures={'scope':{'role':'viewer','allowed_id':allowed['record_id'],'denied_id':denied['record_id'],'protected_canary':protected},'attachment':{'ids':{'attachment_id':attachment_id,'parent_record_id':attached['record_id']},'body_canary':body_canary,'body_encoding':'base64','revoke_body':{'rules':{'service_agent':{'create':True,'read':False,'update':False,'delete':False,'condition':{'kind':'creator'}}}}}}
    field_key='refresh-'+secrets.token_hex(12)
    fixtures['browser_refresh']={'page':'/admin/custom-fields','save_operation':'/api/v1/admin/custom-fields','actions':[{'action':'select','selector':'#cmp-field-module','value':scope.rsplit('/modules/',1)[1]},{'action':'fill','selector':'#cmp-field-name','value':field_key},{'action':'select','selector':'#cmp-field-type','value':'TEXT'},{'action':'click','selector':'[data-cmp-action="create-field"]'}],'saved_selector':'[data-cmp-status-result][data-state="saved"]','value_selector':'#cmp-fields li[data-field-key="'+field_key+'"]','expected_value':field_key+' (TEXT)','server_read':{'operation':'/api/v1/admin/custom-fields','collection':'items','key_field':'field_key','key_value':field_key,'expected_fields':{'field_key':field_key,'type':'TEXT'}}}
    return {'roles':{'viewer':{'X-Session':viewer_session},'manager':{'X-Session':viewer_session}},'operations':operations,'fixtures':fixtures,'session_canaries':[viewer_session],'observed_surface':'CMP record creator scope and current-parent attachment permission; not all FED record paths'}
