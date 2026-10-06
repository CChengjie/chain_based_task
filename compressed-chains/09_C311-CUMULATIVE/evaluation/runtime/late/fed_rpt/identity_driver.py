import time
"""Real supplied Keycloak browser Code/PKCE flow, with isolated role cookies."""
import hashlib,json,sys,urllib.parse,urllib.request,urllib.error
from pathlib import Path
RUNTIME=Path(__file__).resolve().parents[2]
SYS=RUNTIME/'foundation/sys-body'
sys.path.insert(0,str(SYS))
import evaluate
import external_cases as external

class IdentityBlocked(RuntimeError):pass

def check(value,message):
 if not value:raise AssertionError(message)

def owned_context(context_file):
 p=Path(context_file);c=json.loads(p.read_text())
 if not c.get('fixture_root') or not c.get('network_project') or not c.get('services_compose'):raise IdentityBlocked('owned provider context required')
 project=c['network_project'];network=c.get('network')
 chain_owned=network==project+'-default'
 sys_owned=project.startswith('sys-pilot-') and network=='sys-pilot-net-'+project[len('sys-pilot-'):]
 command=c['services_compose']
 if not (chain_owned or sys_owned) or '--project-name' not in command or command[command.index('--project-name')+1]!=project+'-city':raise IdentityBlocked('provider ownership network mismatch')
 if not (Path(c['fixture_root'])/'realm/city311-realm.json').is_file():raise IdentityBlocked('owned provider realm source absent')
 return c

def provider_json(c,path,method='GET',form=None,token=None):
 origin=c['identity_origin'].rstrip('/')
 parsed=urllib.parse.urlsplit(origin)
 if parsed.hostname not in ('identity.city.example','127.0.0.1','localhost'):raise IdentityBlocked('isolated provider required')
 headers={}
 if token:headers['Authorization']='Bearer '+token
 data=None
 if form is not None:data=urllib.parse.urlencode(form).encode();headers['Content-Type']='application/x-www-form-urlencoded'
 req=urllib.request.Request(origin+path,data=data,method=method,headers=headers)
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),evaluate.AliasHTTPHandler(),external.NoRedirect())
 with opener.open(req,timeout=10) as r:return json.load(r)

def expected_claims(c,username):
 admin=c.get('identity_admin')
 if not admin:raise IdentityBlocked('owned provider administrator missing')
 access=provider_json(c,'/realms/master/protocol/openid-connect/token','POST',{'grant_type':'password','client_id':'admin-cli',**admin})['access_token']
 users=provider_json(c,'/admin/realms/city311/users?'+urllib.parse.urlencode({'username':username,'exact':'true'}),token=access)
 check(len(users)==1 and users[0]['username']==username,'unique actual provider user missing')
 user=provider_json(c,'/admin/realms/city311/users/'+urllib.parse.quote(users[0]['id'],safe=''),token=access)
 supplied=json.loads((Path(c['fixture_root'])/'realm/city311-realm.json').read_text())
 source=next((u for u in supplied['users'] if u['username']==username),None)
 check(source and source['email']==user['email'],'actual provider user differs from imported source')
 # Keycloak admin UserProfile may omit unmanaged attributes from its public
 # representation. Expectations remain the exact owned imported realm values.
 attrs=source['attributes']
 check(user.get('emailVerified') is True and user.get('enabled') is True,'provider user not eligible')
 result={'sub':user['id'],'email':user['email'],'email_verified':user['emailVerified'],'name':(user.get('firstName','')+' '+user.get('lastName','')).strip(),'actor_type':attrs['actor_type'][0],'department_codes':attrs['department_codes'],'district_codes':attrs['district_codes'],'roles':attrs['city_roles']}
 return result

def login(base,context_file,username='federated.agent',variant='valid'):
 """Return (client, (status, JSON, headers, raw)); client.jar contains issued cookies.

 Only state/nonce request parameters change for negative variants. Every identity
 assertion and code originates from the real supplied provider.
 """
 if variant in ('missing-claim','disallowed-actor','invalid-audience'):
  try:from provider_variants import mapper_variant
  except ImportError:raise IdentityBlocked('PyJWT/cryptography runtime required for real signed variant attestation')
  with mapper_variant(context_file,username,variant,base_url=base):return login(base,context_file,username,'valid')
 if variant not in ('valid','invalid-state','invalid-nonce'):raise IdentityBlocked('unsupported real browser variant: '+variant)
 c=owned_context(context_file);client=evaluate.Client(base);c['client']=client
 allowed={urllib.parse.urlsplit(base).netloc,urllib.parse.urlsplit(c['identity_origin']).netloc}
 def browser(url,data=None):
  p=urllib.parse.urlsplit(url)
  check(p.scheme in ('http','https') and p.netloc in allowed and not p.username and not p.password,'identity redirect/form escaped owned origins')
  headers={'Content-Type':'application/x-www-form-urlencoded'} if data is not None else {}
  return external.browser_request(client,urllib.request.Request(url,data=data,headers=headers))
 status,raw,h=browser(base.rstrip('/')+'/api/v1/auth/oidc/start')
 check(status==302 and h.get('Location'),'OIDC start must redirect')
 url=urllib.parse.urljoin(base,h['Location']);parsed=urllib.parse.urlsplit(url);q=urllib.parse.parse_qs(parsed.query)
 check(q.get('response_type')==['code'] and q.get('code_challenge_method')==['S256'] and q.get('code_challenge'),'Code/PKCE required')
 check(q.get('state') and q.get('nonce') and set(q.get('scope',[''])[0].split())>={'openid','profile','email'},'state nonce scopes required')
 original_state=q['state'][0]
 if variant=='invalid-nonce':q['nonce']=['fixture-wrong-nonce-'+q['nonce'][0]];url=urllib.parse.urlunsplit(parsed._replace(query=urllib.parse.urlencode(q,doseq=True)))
 submitted=False
 for hop in range(12):
  # Intercept the real provider callback before dispatch to the product.
  target=urllib.parse.urlsplit(url)
  if target.netloc==urllib.parse.urlsplit(base).netloc and target.path=='/api/v1/auth/oidc/callback':
   params=urllib.parse.parse_qs(target.query)
   check(params.get('code') and params.get('state')==[original_state],'provider callback code/state missing')
   if variant=='invalid-state':params['state']=['fixture-wrong-state-'+original_state];url=urllib.parse.urlunsplit(target._replace(query=urllib.parse.urlencode(params,doseq=True)))
   status,raw,h=browser(url)
   try:body=json.loads(raw)
   except ValueError:body=None
   return client,(status,body,dict(h),raw)
  status,raw,h=browser(url)
  if status in (301,302,303,307,308):
   check(h.get('Location'),'provider redirect lacks destination');url=urllib.parse.urljoin(url,h['Location']);continue
  form=external.LoginForm();form.feed(raw.decode('utf-8'))
  check(status==200 and form.action and not submitted,'unexpected provider page/required action')
  action=urllib.parse.urljoin(url,form.action);password=external.provider_browser_password(c,username)
  data=urllib.parse.urlencode({'username':username,'password':password,'credentialId':''}).encode()
  status,raw,h=browser(action,data);submitted=True
  check(status in (302,303) and h.get('Location'),'provider password sign-in did not redirect')
  url=urllib.parse.urljoin(action,h['Location'])
 raise IdentityBlocked('real provider redirect budget exhausted')

def account_ids(base,token_file,page_size=100,observer=None):
 """Read the actual complete account snapshot within finite observation limits."""
 token=Path(token_file).read_text().strip();check(bool(token),'integration token missing')
 check(isinstance(page_size,int) and 1<=page_size<=100,'valid bounded export page size required')
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),external.NoRedirect())
 values=[];seen_ids=set();seen_tokens=set();continuation=None;deadline=time.monotonic()+60
 for page in range(20):
  remaining=deadline-time.monotonic()
  if remaining<=0:raise IdentityBlocked('account snapshot 60-second observation budget exhausted')
  query={'page_size':str(page_size)}
  if continuation:query['page_token']=continuation
  req=urllib.request.Request(base.rstrip('/')+'/api/v1/export/accounts?'+urllib.parse.urlencode(query),headers={'Authorization':'Bearer '+token})
  with opener.open(req,timeout=min(10,remaining)) as r:
   check(r.status==200,'actual integration account snapshot failed');parts=[];size=0
   while True:
    remaining=deadline-time.monotonic()
    if remaining<=0:raise IdentityBlocked('account snapshot 60-second total response budget exhausted')
    stream=getattr(getattr(r,'fp',None),'raw',None);sock=getattr(stream,'_sock',None)
    if sock:sock.settimeout(min(10,remaining))
    chunk=r.read1(min(65536,4*1024*1024+1-size))
    if not chunk:break
    parts.append(chunk);size+=len(chunk)
    if size>4*1024*1024:raise IdentityBlocked('account snapshot page exceeded observation byte budget')
   raw=b''.join(parts)
   body=json.loads(raw)
   if observer:observer({'surface':'account_export','method':'GET','path':'/api/v1/export/accounts','status':r.status,'page_index':page,'response_sha256':hashlib.sha256(raw).hexdigest()})
  items=body.get('items');check(isinstance(items,list),'account export items missing')
  for item in items:
   key=item.get('account_id');check(isinstance(key,str) and key and key not in seen_ids,'account identifiers absent/duplicate');values.append(key);seen_ids.add(key)
  if len(values)>2000:raise IdentityBlocked('account snapshot 2000-row observation budget exhausted')
  next_token=body.get('next_page_token')
  if next_token is None:return sorted(values)
  if len(values)>=2000:raise IdentityBlocked('account snapshot 2000-row budget exhausted before terminal page')
  check(isinstance(next_token,str) and next_token and next_token not in seen_tokens,'invalid/repeated pagination token');seen_tokens.add(next_token);continuation=next_token
 raise IdentityBlocked('account snapshot 20-page observation budget exhausted before terminal page')
