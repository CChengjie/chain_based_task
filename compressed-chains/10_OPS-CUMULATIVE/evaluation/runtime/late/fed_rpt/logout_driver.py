"""Owned Keycloak per-session logout; product callback verifies actual provider JWT."""
import hashlib,datetime,json,subprocess,urllib.request,urllib.parse
from identity_driver import owned_context,provider_json,IdentityBlocked,check
import evaluate,external_cases

def logout(base,context_file,username,app_service,compose_project,observer=None):
 c=owned_context(context_file)
 if c['network_project']!=compose_project or not app_service:raise IdentityBlocked('exact owned candidate service/project required')
 def docker(args):
  result=subprocess.run(['docker',*args],check=True,timeout=10,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  return result.stdout+'\n'+result.stderr if args[0]=='logs' else result.stdout
 containers=docker(['ps','--filter','label=com.docker.compose.project='+compose_project,'--filter','label=com.docker.compose.service='+app_service,'--format','{{.ID}}']).splitlines()
 if len(containers)!=1:raise IdentityBlocked('exact running owned candidate container required')
 info=json.loads(docker(['inspect',containers[0]]))[0]
 labels=info['Config']['Labels'];network=c['network']
 if labels.get('com.docker.compose.project')!=compose_project or labels.get('com.docker.compose.service')!=app_service or not info['State']['Running']:raise IdentityBlocked('candidate ownership mismatch')
 ip=info['NetworkSettings']['Networks'].get(network,{}).get('IPAddress')
 if not ip:raise IdentityBlocked('candidate missing exact owned provider network')
 secret=c.get('identity_admin')
 if not secret:raise IdentityBlocked('owned provider admin unavailable')
 access=provider_json(c,'/realms/master/protocol/openid-connect/token','POST',{'grant_type':'password','client_id':'admin-cli',**secret})['access_token']
 origin=c['identity_origin'].rstrip('/')
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),evaluate.AliasHTTPHandler(),external_cases.NoRedirect())
 started=datetime.datetime.now(datetime.timezone.utc).isoformat()
 def admin(path,method='GET',body=None):
  req=urllib.request.Request(origin+path,method=method,data=json.dumps(body).encode() if body is not None else None,headers={'Authorization':'Bearer '+access,'Content-Type':'application/json'})
  with opener.open(req,timeout=15) as response:
   raw=response.read()
   if observer:
    safe_path=urllib.parse.urlsplit(path).path
    if '/clients/' in safe_path:safe_path=safe_path.split('/clients/')[0]+'/clients/{client}'
    if '/sessions/' in safe_path:safe_path=safe_path.split('/sessions/')[0]+'/sessions/{provider_session}'
    observer({'surface':'owned_provider','operation':'idp_logout','method':method,'path':safe_path,'status':response.status,'response_sha256':hashlib.sha256(raw).hexdigest()})
   return response.status,json.loads(raw) if raw else None,dict(response.headers),raw
 # The current owned realm client has to match the real product's configured
 # Code client; no client or realm is created and no arbitrary callback allowed.
 client_id=c.get('env',{}).get('OIDC_CLIENT_ID')
 if not client_id:raise IdentityBlocked('actual configured product OIDC client missing')
 clients=admin('/admin/realms/city311/clients?clientId='+urllib.parse.quote(client_id,safe=''))[1]
 check(len(clients)==1,'unique actual owned client required')
 original=admin('/admin/realms/city311/clients/'+clients[0]['id'])[1];modified=json.loads(json.dumps(original));attributes=modified.setdefault('attributes',{})
 attributes.update({'backchannel.logout.url':'http://'+ip+':8080/api/v1/auth/oidc/backchannel-logout','backchannel.logout.session.required':'true','backchannel.logout.revoke.offline.tokens':'false'})
 users=admin('/admin/realms/city311/users?'+urllib.parse.urlencode({'username':username,'exact':'true'}))[1]
 check(len(users)==1 and users[0]['username']==username,'unique provider username required')
 sessions=admin('/admin/realms/city311/users/'+urllib.parse.quote(users[0]['id'],safe='')+'/sessions')[1]
 check(sessions,'real provider session required before IdP logout')
 try:
  check(admin('/admin/realms/city311/clients/'+original['id'],'PUT',modified)[0]==204,'provider callback configuration failed')
  last=None
  for session in sessions:
   last=admin('/admin/realms/city311/sessions/'+urllib.parse.quote(session['id'],safe=''),'DELETE')
   check(last[0]==204,'actual provider session logout failed')
  remaining=admin('/admin/realms/city311/users/'+urllib.parse.quote(users[0]['id'],safe='')+'/sessions')[1]
  check(not remaining,'provider retained logged-out sessions')
  return last
 finally:
  # Keycloak merges client attributes: omitting a temporary key does not
  # remove it. An explicit null clears only keys absent from the real baseline.
  restore_payload=json.loads(json.dumps(original))
  restored_attributes=restore_payload.setdefault('attributes',{})
  for key in ('backchannel.logout.url','backchannel.logout.session.required','backchannel.logout.revoke.offline.tokens'):
   if key not in original.get('attributes',{}):restored_attributes[key]=None
  check(admin('/admin/realms/city311/clients/'+original['id'],'PUT',restore_payload)[0]==204,'owned provider callback restore failed')
  restored=admin('/admin/realms/city311/clients/'+original['id'])[1]
  before_hash=hashlib.sha256(json.dumps(original.get('attributes',{}),sort_keys=True,separators=(',',':')).encode()).hexdigest()
  after_hash=hashlib.sha256(json.dumps(restored.get('attributes',{}),sort_keys=True,separators=(',',':')).encode()).hexdigest()
  if observer:observer({'surface':'owned_provider','kind':'callback_configuration_restored','restored':before_hash==after_hash,'before_sha256':before_hash,'after_sha256':after_hash})
  check(before_hash==after_hash,'owned provider callback configuration readback did not restore baseline')
  if observer:
   # Retain only callback HTTP completion lines. A successful public boundary
   # does not constitute independent inspection of the provider's private JWT.
   logs=docker(['logs','--since',started,containers[0]])
   count=0
   for line in logs.splitlines():
    try:event=json.loads(line)
    except ValueError:continue
    if event.get('method')=='POST' and event.get('path')=='/api/v1/auth/oidc/backchannel-logout' and isinstance(event.get('status'),int):
     count+=1;observer({'surface':'product','kind':'backchannel_callback_http','method':'POST','path':event['path'],'status':event['status'],'log_event_sha256':hashlib.sha256(line.encode()).hexdigest()})
   observer({'surface':'product','kind':'backchannel_callback_delivery_observed','callback_count':count})
