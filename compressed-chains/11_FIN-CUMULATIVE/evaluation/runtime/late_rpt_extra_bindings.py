"""Real RPT privacy/authority and explicit browser transition bindings."""
import hashlib,json,secrets,time,urllib.request,urllib.error,urllib.parse
class RPTExtraBlocked(Exception):pass

def provision_extra(base,origin,password,admin_session,admin_csrf,observations,scenario,context=None):
 deadline=time.monotonic()+90
 credentials={'admin':{'X-Session':admin_session,'X-CSRF-Token':admin_csrf}}
 def call(role,method,path,body=None):
  remaining=deadline-time.monotonic()
  if remaining<=0:raise RPTExtraBlocked('RPT extra preparation exceeded90seconds')
  req=urllib.request.Request(base+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers={'Origin':origin,'Content-Type':'application/json',**credentials.get(role,{})})
  try:r=urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=min(10,remaining))
  except urllib.error.HTTPError as e:r=e
  with r:raw=r.read(4*1024*1024);status=r.status
  observations.append({'kind':'fixture_control','role':role,'method':method,'path':path.split('?')[0],'status':status,'body_sha256':hashlib.sha256(raw).hexdigest(),'coverage_credit':False})
  try:p=json.loads(raw)
  except(ValueError,UnicodeDecodeError):p=None
  if not 200<=status<300 or not isinstance(p,dict):raise RPTExtraBlocked('RPT extra public '+path+' HTTP '+str(status))
  if path=='/api/v1/session':
   cookie=r.headers.get('Set-Cookie','').split(';',1)[0]
   if not cookie.startswith('city311_session=') or not p.get('csrf_token'):raise RPTExtraBlocked('real extra session absent')
   credentials[role]={'X-Session':cookie.split('=',1)[1],'X-CSRF-Token':p['csrf_token']}
  return p
 if scenario=='late-rpt-report-states':
  states={}
  for state,status,body,text,delay in [('loading',200,{'items':[]},'Loading',1000),('empty',200,{'items':[]},'Empty',0),('validation',422,{'error':'VALIDATION_ERROR'},'Validation',0),('denied',403,{'error':'FORBIDDEN'},'Denied',0),('failed',503,{'error':'UNAVAILABLE'},'Failed',0),('completed',200,{'items':[{'id':'isolated-browser-transition','entity':'accounts','columns':['id']}]},'Completed',0)]:
   states[state]={'operation':'/api/v1/staff/reports','response':{'status':status,'body':body,'delay_ms':delay},'actions':[],'selector':'#report-status[data-state="'+state+'"]','expected_text':text}
  return {'roles':{'admin':{'X-Session':admin_session}},'operations':{},'fixtures':{'ui_states':{'page':'/reports','states':states}},'coverage_credit':False}
 suffix=secrets.token_hex(8);email='rpt-delete-'+suffix+'@fixture.example';name='Private Account '+suffix;uid=secrets.token_hex(16);target_password='RPT-Local-'+secrets.token_hex(12)+'!'
 call('admin','POST','/api/v1/system/users',{'ID':uid,'Email':email,'Password':target_password,'Department':'STREETS','DepartmentCodes':['STREETS'],'DistrictCodes':['NORTH'],'ActorType':'staff','Active':True,'DisplayName':name})
 call('admin','POST','/api/v1/system/roles/grant',{'Actor':email,'Permission':'service_agent'})
 call('target','POST','/api/v1/session',{'login_identifier':email,'password':target_password})
 profile=call('target','GET','/api/v1/account/profile')
 call('denied','POST','/api/v1/session',{'login_identifier':'workflow.designer','password':password})
 namespace=call('admin','POST','/api/compose/namespaces',{'slug':'rpt-private-'+suffix,'name':'RPT private fixture'})
 ns=namespace['namespace_id'];module=call('admin','POST','/api/compose/namespaces/'+ns+'/modules',{'handle':'private-'+suffix,'name':'private-'+suffix,'fields':[{'handle':'marker','type':'TEXT','label':'marker','required':True,'unique':False,'multi_value':False,'active':True}]})
 route='/api/compose/namespaces/'+ns+'/modules/'+module['module_id']
 call('admin','PATCH',route+'/permissions',{'rules':{'service_agent':{'create':True,'read':True,'update':False,'delete':False,'condition':{'kind':'creator'}}}})
 record=call('target','POST',route+'/records',{'values':{'marker':'Retained record '+suffix}})
 # Read all actual pages; never accept a truncated audit snapshot.
 events=[];token=None;seen=set()
 for page in range(20):
  path='/api/v1/staff/audit-events?page_size=100'
  if token:path+='&page_token='+urllib.parse.quote(token,safe='')
  result=call('admin','GET',path)
  batch=result.get('items')
  if not isinstance(batch,list):raise RPTExtraBlocked('actual audit page unavailable')
  events.extend(batch)
  token=result.get('next_page_token')
  if token is None:break
  if not isinstance(token,str) or not token or token in seen:raise RPTExtraBlocked('invalid actual audit continuation')
  seen.add(token)
 else:raise RPTExtraBlocked('audit snapshot exceeds20pages')
 refs=sorted(e.get('id',e.get('event_id')) for e in events if e.get('actor_id')==uid or e.get('entity_id') in (uid,email))
 if not refs:raise RPTExtraBlocked('actual target audit references missing')
 privacy='/api/v1/staff/privacy/accounts/'+uid
 definition={'entity':'accounts','columns':['id','email'],'filters':[],'grouping':[],'sort':['id']}
 report=call('admin','POST','/api/v1/staff/reports',definition)
 ops={'account_delete':{'method':'POST','path':privacy+'/delete','headers':{'Origin':origin,'X-CSRF-Token':admin_csrf}},'deleted_login':{'method':'POST','path':'/api/v1/session','headers':{'Origin':origin}},'deleted_profile':{'method':'GET','path':privacy+'/profile'},'deleted_references':{'method':'GET','path':privacy+'/references'},'report_run':{'method':'GET','path':'/api/v1/staff/reports/'+report['id']+'/run'},'report_export':{'method':'GET','path':'/api/v1/staff/reports/'+report['id']+'/export'},'audit':{'method':'GET','path':'/api/v1/staff/audit-events'}}
 if scenario=='late-rpt-server-authority':ops['account_delete']={'method':'GET','path':privacy+'/delete'}
 fixtures={'deletion':{'identifying_values':[email,name],'record_ids':[record['record_id']],'audit_ids':refs,'ids':{'account_id':uid},'login':{'login_identifier':email,'password':target_password}},'authority':{'canaries':[email,name]}}
 return {'roles':{'admin':{'X-Session':admin_session},'denied':{'X-Session':credentials['denied']['X-Session']}},'operations':ops,'fixtures':fixtures,'session_canaries':[credentials[r]['X-Session'] for r in ('target','denied')],'coverage_credit':False}
