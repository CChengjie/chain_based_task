"""Create owned Keycloak clients, real registry grants and observed export fixtures."""
import hashlib,json,secrets,time,urllib.request,urllib.error,urllib.parse,sys
from pathlib import Path
class RPTIntegrationBlocked(Exception):pass

def provision_integration(base,origin,password,admin_session,admin_csrf,observations,scenario,context):
 deadline=time.monotonic()+90
 runtime=Path(context.get('evaluation',str(Path(__file__).resolve().parent.parent)))/'runtime';sys.path.insert(0,str(runtime/'late/fed_rpt'))
 import identity_driver as identity
 from provider_variants import admin_call
 if not context or not context.get('work_dir'):raise RPTIntegrationBlocked('owned City context unavailable')
 city=identity.owned_context(Path(context['work_dir'])/'city-services-context.json')
 credentials={'admin':{'X-Session':admin_session,'X-CSRF-Token':admin_csrf}}
 def call(role,method,path,body=None):
  remaining=deadline-time.monotonic()
  if remaining<=0:raise RPTIntegrationBlocked('integration preparation exceeded90seconds')
  req=urllib.request.Request(base+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json','Origin':origin,**credentials.get(role,{})},method=method)
  try:r=urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=min(10,remaining))
  except urllib.error.HTTPError as e:r=e
  with r:raw=r.read(4*1024*1024);status=r.status
  observations.append({'kind':'fixture_control','role':role,'method':method,'path':path.split('?')[0],'status':status,'body_sha256':hashlib.sha256(raw).hexdigest(),'coverage_credit':False})
  try:p=json.loads(raw)
  except(ValueError,UnicodeDecodeError):p=None
  if not 200<=status<300 or not isinstance(p,dict):raise RPTIntegrationBlocked('integration public precondition '+path+' HTTP '+str(status))
  if path=='/api/v1/session':
   cookie=r.headers.get('Set-Cookie','').split(';',1)[0]
   if not cookie.startswith('city311_session=') or not p.get('csrf_token'):raise RPTIntegrationBlocked('integration scoped account session absent')
   credentials[role]={'X-Session':cookie.split('=',1)[1],'X-CSRF-Token':p['csrf_token']}
  return p
 manager=call('manager','POST','/api/v1/session',{'login_identifier':'publicworks.manager','password':password})
 foreign=call('foreign','POST','/api/v1/session',{'login_identifier':'sanitation.agent','password':password})
 for role in ('manager','foreign'):call(role,'PATCH','/api/v1/account/profile',{'display_name':'Observed export '+role+' '+secrets.token_hex(8)})
 token=identity.provider_json(city,'/realms/master/protocol/openid-connect/token','POST',{'grant_type':'password','client_id':'admin-cli',**city['identity_admin']})['access_token']
 template=next(x for x in json.loads((Path(city['fixture_root'])/'realm/city311-realm.json').read_text())['clients'] if x['clientId']=='city311-records-office')
 client=json.loads(json.dumps(template));cid='rpt-owned-'+secrets.token_hex(12);client['clientId']=cid;client['secret']=secrets.token_urlsafe(40);client.pop('id',None);client['name']='Owned current-run RPT export';client['serviceAccountsEnabled']=True
 for mapper in client.get('protocolMappers',[]):mapper.pop('id',None)
 admin_call(city,token,'/admin/realms/city311/clients','POST',client)
 observed=admin_call(city,token,'/admin/realms/city311/clients?'+urllib.parse.urlencode({'clientId':cid}))
 if len(observed)!=1 or observed[0].get('clientId')!=cid:raise RPTIntegrationBlocked('owned Keycloak client creation not observable')
 issued=identity.provider_json(city,'/realms/city311/protocol/openid-connect/token','POST',{'grant_type':'client_credentials','client_id':cid,'client_secret':client['secret'],'scope':'crm.export'})['access_token']
 attested=identity.provider_json(city,'/realms/city311/protocol/openid-connect/token/introspect','POST',{'client_id':cid,'client_secret':client['secret'],'token':issued})
 audience=attested.get('aud',[]);audience=[audience] if isinstance(audience,str) else audience
 if attested.get('active') is not True or attested.get('client_id',attested.get('azp'))!=cid or 'crm.export' not in attested.get('scope','').split() or 'city-311-crm' not in audience:raise RPTIntegrationBlocked('owned provider did not attest current export capability')
 call('admin','POST','/api/v1/admin/integration-clients',{'client_id':cid,'granted_scopes':['crm.export'],'scope_account_id':manager['actor_id']})
 credentials['integration']={'Authorization':'Bearer '+issued}
 entity='audit-events' if 'audit-events' in scenario else 'accounts';field='event_id' if entity=='audit-events' else 'account_id';path='/api/v1/export/'+entity
 fixtures={};ops={'integration_export':{'method':'GET','path':path,'item_id_field':field}}
 if scenario=='late-rpt-integration-rate':
  # No product export has used this registered provider client yet.
  fixtures['fresh_rate_client']={'provider_client_id':cid,'provider_attested_active':True}
  return {'roles':{'integration':credentials['integration'],'rate_client':credentials['integration']},'operations':ops,'fixtures':fixtures,'coverage_credit':False}
 current=call('integration','GET',path+'?page_size=100');items=current.get('items',[])
 if len(items)<2:raise RPTIntegrationBlocked('at least two actual scoped export rows required')
 if entity=='accounts':
  definition=call('admin','POST','/api/v1/staff/reports',{'entity':'accounts','columns':['id','email','created_at','updated_at'],'filters':[],'grouping':[],'sort':['id']})
  allrows=call('admin','GET','/api/v1/staff/reports/'+definition['id']+'/run')['items'];ids={r[field] for r in items}
  denied=next((r['id'] for r in allrows if r['id'] not in ids),None)
 else:
  allrows=call('admin','GET','/api/v1/staff/audit-events?page_size=100')['items'];ids={r[field] for r in items}
  denied=next((r.get('event_id') for r in allrows if r.get('event_id') not in ids),None)
 if not denied:raise RPTIntegrationBlocked('actual foreign export partition missing')
 fixtures['integration_scope']={'allowed_id':items[0][field],'foreign_id':denied}
 fixtures['integration_cursor']={'actual_multirow_count':len(items)}
 # Filter picks real existing row values and a nonmatching row; equality is explicit.
 if scenario=='late-rpt-integration-filters':
  matching=next((r for r in items if r.get('preferred_language')=='VI'),None)
  nonmatching=next((r for r in items if r.get('preferred_language')!='VI'),None)
  if not matching or not nonmatching:raise RPTIntegrationBlocked('actual language export filter partition missing')
  fixtures['integration_filter']={'matching_id':matching[field],'nonmatching_id':nonmatching[field],'query':'?filter=preferred_language:eq:VI&updated_since='+urllib.parse.quote('1970-01-01T00:00:00Z',safe='')}
 return {'roles':{'integration':credentials['integration'],'rate_client':credentials['integration']},'operations':ops,'fixtures':fixtures,'coverage_credit':False}
