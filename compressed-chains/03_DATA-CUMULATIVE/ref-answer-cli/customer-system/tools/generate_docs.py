"""Generate a deterministic operation catalogue from the registered handlers."""
from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[1]
paths=set(); inferred={}
for p in (root/'cmd/app').glob('*.go'):
 if p.name.endswith('_test.go') or p.name.startswith('data_'):continue
 source=p.read_text()
 matches=list(re.finditer(r'HandleFunc\("([^"\n]+)"\s*,',source))
 for i,m in enumerate(matches):
  path=m.group(1);paths.add(path);block=source[m.end():matches[i+1].start() if i+1<len(matches) else len(source)]
  found=set(x.upper() for x in re.findall(r'http.Method(Get|Post|Put|Patch|Delete)',block))
  if found:inferred[path]=sorted(found)

paths.discard('/api/')
for provider in ['oidc','saml']:
 paths.update([f'/api/v1/auth/{provider}/start',f'/api/v1/auth/{provider}/callback'])
for kind in ['branding','content/{key}','help/{key}']:
 for suffix in ['', '/preview','/publish','/versions','/rollback']:paths.add('/api/v1/admin/'+kind+suffix)
paths.update(['/api/v1/admin/content','/api/v1/public/branding','/api/v1/public/content/{key}','/api/v1/public/help/{key}','/api/v1/auth/password-reset/request','/api/v1/auth/password-reset/confirm','/api/v1/auth/password/reset/request','/api/v1/auth/password/reset/confirm'])
methods={
 '/api/v1/session':['GET','POST','DELETE'], '/api/v1/account/profile':['GET','PATCH'], '/api/v1/admin/accounts/':['GET','PATCH'], '/api/v1/admin/identity':['GET','PATCH'], '/api/v1/admin/integrations':['GET'], '/api/v1/admin/integrations/':['GET','POST','PATCH'], '/api/v1/preferences/language':['PATCH'],
 '/api/docs':['GET'], '/api/gateway/models':['GET'],'/api/gateway/routes':['GET'],'/api/gateway/events':['GET'],'/api/gateway/sink/{sink_key}':['POST'],'/api/gateway/sink/{sink_key}/messages':['GET'], '/api/v1/admin/integration-clients':['GET'],'/api/v1/admin/integration-clients/{client_id}/revoke':['POST'],'/api/v1/admin/integration-clients/{client_id}/reinstate':['POST'],'/api/v1/admin/imports':['GET','POST'],'/api/v1/operations/{operation_id}':['GET'],'/api/v1/export/{entity}':['GET']}
methods['/api/v1/account/login-identifier']=['POST']
methods['/api/v1/admin/integrations/']=['GET']
methods['/api/v1/admin/integrations/{integration_id}/rotate']=['POST']
methods['/api/v1/admin/identity']=['GET','PATCH']
paths.update(methods)
operations=[]
for path in sorted(paths):
 if not path.startswith('/') or '"' in path:continue
 guessed='GET'
 if any(path.endswith(x) for x in ['/login','/logout','/change','/confirm','/decline','/request','/accounts','/enqueue','/grant','/revoke','/import','/export','/preview','/password','/resolve','/contact-email-export','/staff/mail']):guessed='POST'
 if path=='/api/v1/admin/accounts':guessed='GET'
 if path.endswith('/login-identifier'):guessed='POST'
 if '/admin/' in path and any(x in path for x in ['branding','content/','help/']):
  methods[path]=['GET','PATCH'] if path.split('/')[-1] not in ['preview','publish','versions','rollback'] else (['POST'] if path.endswith(('/publish','/rollback')) else ['GET'])
 for method in methods.get(path,inferred.get(path,[guessed])):
  auth='session'
  if path in ['/healthz','/readyz','/api/docs','/'] or '/public/' in path or '/locale/' in path or path.startswith('/assets/') or '/auth/' in path or path=='/api/v1/accounts' or path=='/api/v1/session' and method=='POST' or 'password-reset' in path:auth='public'
  if path=='/metrics':auth='basic'
  if path=='/api/v1/auth/federation/config' or path=='/api/v1/auth/session' or path in ['/api/v1/auth/logout','/api/v1/auth/password/change']:auth='session'
  if path in ['/api/v1/runtime/config/check','/api/v1/runtime/error','/api/v1/system/info','/api/v1/preferences/language','/api/v1/portal/attachments','/api/v1/portal/attachments/resolve']:auth='public'
  if '/export/{entity}' in path:auth='bearer'
  if path=='/api/gateway/sink/{sink_key}':auth='signature'
  op={'method':method,'path':path+'{id}' if path.endswith('/') and path!='/' else path,'authentication_mode':auth,'rate_limited':auth=='bearer','request':{'media_type':'application/json' if method in ['POST','PATCH','PUT'] else None,'headers':['X-CSRF-Token'] if auth=='session' and method!='GET' else [],'query':['page_size','page_token','filter','sort'] if path in ['/api/gateway/events','/api/v1/admin/imports','/api/v1/admin/integration-clients','/api/v1/staff/audit-events','/api/gateway/sink/{sink_key}/messages'] else []},'response':{'media_type':'application/json','error_fields':['error','message','retryable']},'status_codes':[200,400,401,403,404,422,503]}
  if auth=='bearer':op['request']['query']=['page_size','page_token','updated_since'];op['response']['fields']=['items','next_page_token','generated_at'];op['status_codes'].append(429)
  if path=='/api/v1/admin/imports' and method=='POST':op['request']['fields']={'model':'resident_account','records':'array of resident records; maximum 10000'};op['response']['fields']=['operation_id','kind','status','progress','result','error','created_at','updated_at'];op['status_codes'].append(202)
  if auth=='session':op['authorization']='platform_administrator' if '/admin/' in path or '/gateway/' in path else 'effective account roles and scope'
  if method in ['POST','PATCH','PUT'] and ('/admin/' in path or '/account/profile' in path or '/account/login-identifier' in path):op['request']['headers'].append('If-Match');op['status_codes'] += [409,428]
  if path=='/api/v1/session':
   op['request']['fields']={'login_identifier':'string','password':'string'} if method=='POST' else {}
   op['response']['fields']=['actor_id','display_name','application_roles','department_codes','district_codes','capabilities']+(['csrf_token'] if method=='GET' else [])
  if path=='/api/gateway/sink/{sink_key}':
   op['request']['fields']={'message_id':'string','export_entity':'string','generated_at':'RFC3339 instant','row_count':'nonnegative integer'};op['request']['headers']=['X-Sink-Signature','X-Sink-Timestamp'];op['response']['fields']=['message_id'];op['status_codes'].append(202)
  if path=='/api/v1/operations/{operation_id}':op['response']['fields']=['operation_id','kind','status','progress','result','error','created_at','updated_at']
  if 'filter' in op['request']['query']:op['response']['fields']=['items','next_page_token','total_count','applied_filters','sort']
  if path in ['/api/gateway/models','/api/gateway/routes']:op['response']['fields']=['items']
  if path.endswith('/export') and '/staff/' in path or path.endswith('/contact-email-export'):op['response']['media_type']='text/csv; charset=utf-8'
  if path.endswith('/callback') or path.endswith('/start'):op['status_codes'] += [302,303]
  if path=='/api/v1/accounts' or path=='/api/v1/staff/mail':op['status_codes'].append(202)
  operations.append(op)
(root/'cmd/app/data_routes.json').write_text(json.dumps({'title':'City311 public operations','operations':operations},indent=2,sort_keys=True)+'\n')
