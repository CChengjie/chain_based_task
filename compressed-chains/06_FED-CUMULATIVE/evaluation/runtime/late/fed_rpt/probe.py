#!/usr/bin/env python3
"""Real public-boundary FED/RPT probes. Configured fixture absence is BLOCKED.
No fixture assertions or pre-recorded outcomes are accepted as PASS receipts.
Operations are HTTP definitions, never shell commands; product state stays isolated.
"""
import hashlib,argparse,json,pathlib,os,urllib.request,urllib.error,urllib.parse,http.cookiejar,csv,io,re,datetime,time,base64,subprocess
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from rfc3339 import parse_rfc3339, rfc3339_instant, calendar_years_instant
HERE=pathlib.Path(__file__).resolve().parent
SCENARIOS={}
for name in ['fed','rpt']:SCENARIOS.update(json.loads((HERE/(name+'-scenarios.json')).read_text()))
class Blocked(Exception):pass
def require(v,why):
 if not v:raise AssertionError(why)
def fixture(v,why):
 if v is None:raise Blocked(why)
 return v
def rows(body):
 x=body.get('items',body.get('rows')) if isinstance(body,dict) else body
 require(isinstance(x,list),'response must contain items or rows array');return x
def ident(x):return x.get('id',x.get('actor_id',x.get('entity_id')))
def nonempty(value,label):
 if not isinstance(value,str) or not value:raise Blocked('nonempty fixture value required: '+label)
 return value
def partition(f,allowed,denied):
 a=nonempty(f.get(allowed),allowed);d=nonempty(f.get(denied),denied)
 if a==d:raise Blocked('scope/filter fixture must contain distinct positive and negative identifiers')
 return a,d
def expected_list(f,key,minimum=1):
 value=f.get(key)
 if not isinstance(value,list) or len(value)<minimum:raise Blocked('non-vacuous fixture list required: '+key)
 return value
def report_definition_fixture(f):
 d=f.get('definition')
 if not isinstance(d,dict):raise Blocked('complete saved report definition fixture required')
 nonempty(d.get('entity'),'report entity');nonempty(f.get('creator_id'),'report creator_id')
 for key in ['columns','filters','grouping','sort']:expected_list(d,key)
 if len(d['grouping'])!=1:raise Blocked('roundtrip fixture must contain exactly one grouping field')
 return d
def csv_records(raw):
 text=raw.decode('utf-8-sig');quoted=False;i=0
 while i<len(text):
  if text[i]=='"':
   if quoted and i+1<len(text) and text[i+1]=='"':i+=2;continue
   quoted=not quoted
  if text[i]=='\n' and not quoted:require(i>0 and text[i-1]=='\r','CSV record separators require CRLF')
  if text[i]=='\r' and not quoted:require(i+1<len(text) and text[i+1]=='\n','CSV record separators require CRLF')
  i+=1
 require(not quoted,'unterminated quoted CSV field')
 require('\r\n' in text,'CSV must have CRLF record separator')
 return list(csv.reader(io.StringIO(text,newline=''),strict=True))
def exported_ids(response,f):
 if isinstance(response[1],dict):return [ident(x) for x in rows(response[1])]
 parsed=csv_records(response[3]);field=nonempty(f.get('export_id_field'),'audit CSV export_id_field')
 require(parsed and field in parsed[0],'audit CSV export missing identifier column');index=parsed[0].index(field)
 return [x[index] for x in parsed[1:]]
def utc(x):
 require(isinstance(x,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}T[^ ]+(Z|\+00:00)',x),'UTC RFC3339 instant required');parse_rfc3339(x)
class Probe:
 def __init__(self,base,ctx):
  self.base=base.rstrip('/');self.ctx=ctx;self.env={**os.environ,**ctx.get('env',{})};self.role_jars={};self.anonymous_opener=urllib.request.build_opener(urllib.request.ProxyHandler({}));self.saved={};self.observations=[]
  path=self.env.get('EVAL_LATE_BINDINGS');self.bind=json.loads(pathlib.Path(path).read_text()) if path else {'operations':{},'fixtures':{}}
 def observe(self,item):
  # Observations contain no response bodies, queries, headers, or credentials.
  allowed={'surface','operation','method','path','status','response_sha256','page_index','kind','restored','before_sha256','after_sha256','callback_count','signature_validation','time_source','log_event_sha256'}
  clean={key:value for key,value in item.items() if key in allowed and isinstance(value,(str,int,bool))}
  if 'path' in clean:clean['path']=urllib.parse.urlsplit(clean['path']).path
  self.observations.append(clean)
 def finish_observations(self,scenario):
  work=self.ctx.get('work_dir')
  if work:
   path=pathlib.Path(work)/'late-probe-observations.json'
   path.write_text(json.dumps({'schema':'late-public-observations-v1','scenario':scenario,'observations':self.observations},indent=2))
 def f(self,name):
  value=self.bind.get('fixtures',{}).get(name)
  if value is None and self.ctx.get('fixture_precondition_failure'):raise Blocked(self.ctx['fixture_precondition_failure'])
  return fixture(value,'missing isolated fixture binding: '+name)
 def call(self,name,method=None,body=None,query='',role='admin',default=None,timeout_seconds=None):
  spec=self.bind.get('operations',{}).get(name)
  if spec and spec.get('driver')=='owned-keycloak-logout':
   from logout_driver import logout,IdentityBlocked
   try:return logout(self.base,spec['context_file'],body['username'],spec['app_service'],spec['compose_project'],observer=self.observe)
   except IdentityBlocked as error:raise Blocked(str(error))
  if spec and spec.get('driver')=='owned-keycloak-code':
   from identity_driver import login,IdentityBlocked
   try:
    client,result=login(self.base,spec['context_file'],body['username'],body.get('variant','valid'))
   except IdentityBlocked as error:raise Blocked(str(error))
   if 200<=result[0]<300 and any(c.name=='city311_session' and not c.is_expired() for c in client.jar):
    session_role=spec.get('session_role','admin');self.role_jars[session_role]=client.jar
    self.bind.setdefault('roles',{})[session_role]={}
   elif result[0]==401:
    require(client.request('GET','/api/v1/account/profile')[0]==401,'invalid callback established an authenticated session')
    require(not any(c.name=='city311_session' and not c.is_expired() for c in client.jar),'invalid callback issued session cookie')
   self.observe({'surface':'product','operation':name,'method':'GET','path':'/api/v1/auth/oidc/callback','status':result[0],'response_sha256':hashlib.sha256(result[3]).hexdigest()})
   return result
  if spec is None:
   if default is None:raise Blocked('public operation not specified in draft: bind operations.'+name)
   spec={'path':default,'method':method or 'GET'}
  path=spec['path'];method=method or spec.get('method','GET');headers={'Content-Type':'application/json',**self.bind.get('roles',{}).get(role,{}),**spec.get('headers',{})}
  # Anonymous requests never use an authenticated CookieJar. Authentication
  # operations start with a fresh jar; only successful issued sessions are saved.
  safe_protocol_headers={key:value for key,value in spec.get('headers',{}).items() if key.lower() not in ['cookie','authorization','x-session','proxy-authorization']}
  session_role=spec.get('session_role')
  is_login=name in ['login','fed_login'] or session_role is not None
  if is_login:
   if session_role is None:session_role='admin'
   if not isinstance(session_role,str) or not session_role or session_role=='anonymous':raise Blocked('explicit nonanonymous session_role required for login binding')
   auth_jar=http.cookiejar.CookieJar()
   opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(auth_jar))
   headers={'Content-Type':'application/json',**safe_protocol_headers}
  elif role=='anonymous':
   headers={'Content-Type':'application/json',**safe_protocol_headers}
   opener=self.anonymous_opener
  else:
   jar=self.role_jars.setdefault(role,http.cookiejar.CookieJar())
   if not self.bind.get('roles',{}).get(role) and not list(jar):
    login_name='login' if role=='admin' else 'login_'+role
    login=self.bind.get('operations',{}).get(login_name)
    if login and (role=='admin' or login.get('session_role')==role):
     self.call(login_name,body=self.f(login_name),role='anonymous')
     jar=self.role_jars.get(role,http.cookiejar.CookieJar())
    else:
     if self.ctx.get('fixture_precondition_failure'):raise Blocked(self.ctx['fixture_precondition_failure'])
     raise Blocked('missing credential or role-specific login binding for '+role)
    if not list(jar):raise Blocked('role-specific login did not establish session for '+role)
   opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(jar))
  for key,val in self.saved.items():path=path.replace('{'+key+'}',urllib.parse.quote(str(val),safe=''))
  if '{' in path:raise Blocked('operation path has unbound fixture identifier: '+name)
  if isinstance(body,dict):
   body={spec.get('body_keys',{}).get(k,k):v for k,v in body.items()}
   grouping_key=spec.get('body_keys',{}).get('grouping','grouping')
   if spec.get('grouping_representation')=='scalar' and isinstance(body.get(grouping_key),list) and len(body[grouping_key])<=1:body[grouping_key]=body[grouping_key][0] if body[grouping_key] else None
  data=json.dumps(body).encode() if body is not None else None
  origin=spec.get('fixture_base_url',self.base).rstrip('/')
  if origin!=self.base:
   address=urllib.parse.urlsplit(origin)
   if address.scheme not in ['http','https'] or address.hostname not in ['127.0.0.1','localhost','::1']:raise Blocked('external operation must bind isolated loopback fixture, not public service')
  request_path=path+query
  if spec.get('full_pagination'):
   require(method=='GET' and origin==self.base,'paged observation requires actual same-origin GET')
   parsed=urllib.parse.urlsplit(path)
   require(not parsed.scheme and not parsed.netloc and not parsed.fragment and parsed.path.startswith('/'),'paged observation must use same-origin public path')
   require(not query or query.startswith('?'),'paged observation query requires explicit query delimiter')
   parameters=urllib.parse.parse_qsl(parsed.query,keep_blank_values=True)+urllib.parse.parse_qsl(query[1:] if query else '',keep_blank_values=True)
   if not any(key=='page_size' for key,_ in parameters):parameters.append(('page_size','100'))
   request_path=urllib.parse.urlunsplit(('', '', parsed.path,urllib.parse.urlencode(parameters),'') )
  req=urllib.request.Request(origin+request_path,data=data,headers=headers,method=method)
  try:r=opener.open(req,timeout=min(10,timeout_seconds) if timeout_seconds is not None else 10)
  except urllib.error.HTTPError as e:r=e
  with r:
   raw=r.read(4*1024*1024);status=r.status;h=dict(r.headers)
  self.observe({'surface':'product' if origin==self.base else 'isolated_fixture','operation':name,'method':method,'path':path,'status':status,'response_sha256':hashlib.sha256(raw).hexdigest()})
  if is_login and 200<=status<300 and list(auth_jar):self.role_jars[session_role]=auth_jar
  try:j=json.loads(raw)
  except (ValueError,UnicodeDecodeError):j=None
  if spec.get('full_pagination'):
   require(method=='GET' and origin==self.base,'paged observation requires actual same-origin GET')
   from response_pagination import accept_page,PaginationError
   state=None;deadline=time.monotonic()+60;current_path=request_path;page_index=0
   while True:
    try:state,progress=accept_page(state,j,str(status),current_path,'actual-http-'+str(page_index),id_field=spec.get('item_id_field','id'))
    except PaginationError as error:raise AssertionError('incomplete public pagination: '+str(error))
    self.observe({'surface':'product','operation':name,'method':method,'path':current_path,'status':status,'response_sha256':hashlib.sha256(raw).hexdigest(),'page_index':page_index})
    if progress['complete']:
     j=progress['aggregate'];raw=json.dumps(j).encode();break
    remaining=deadline-time.monotonic();require(remaining>0,'public pagination exceeded60seconds')
    current_path=progress['next_path'];page_index+=1
    req=urllib.request.Request(origin+current_path,headers=headers,method='GET')
    try:r=opener.open(req,timeout=min(10,remaining))
    except urllib.error.HTTPError as error:r=error
    with r:raw=r.read(4*1024*1024);status=r.status;h=dict(r.headers)
    try:j=json.loads(raw)
    except (ValueError,UnicodeDecodeError):j=None
  if isinstance(j,dict):
   j={**j,**{canonical:j[actual] for canonical,actual in spec.get('response_keys',{}).items() if actual in j}}
   if spec.get('item_id_field') and isinstance(j.get('items'),list):
    field=spec['item_id_field'];require(all(isinstance(x,dict) and isinstance(x.get(field),str) and x[field] for x in j['items']),'bound row identifier missing');j['items']=[{**x,'id':x[field]} for x in j['items']]
   if spec.get('grouping_representation')=='scalar' and j.get('grouping') is not None and not isinstance(j['grouping'],list):j['grouping']=[j['grouping']]
  return status,j,h,raw
 def ok(self,name,**kwargs):
  r=self.call(name,**kwargs);require(200<=r[0]<300,name+' expected successful public operation, got HTTP '+str(r[0]));return r
 def ids(self,name,**kw):
  spec=self.bind.get('operations',{}).get(name,{})
  if spec.get('driver')=='integration-account-snapshot':
   from identity_driver import account_ids,IdentityBlocked
   try:return account_ids(self.base,spec['token_file'],observer=self.observe)
   except IdentityBlocked as error:raise Blocked(str(error))
  items=rows(self.ok(name,**kw)[1]);field=self.bind.get('operations',{}).get(name,{}).get('item_id_field')
  values=[x.get(field) if field else ident(x) for x in items]
  require(all(isinstance(v,str) and v for v in values),'response identifiers must be nonempty strings');require(len(values)==len(set(values)),'response identifiers must be unique');return values
 def scenario(self,s):
  k=s['kind']
  if k=='assurance_checks':
   candidate=self.ctx.get('candidate') or self.ctx.get('candidate_dir') or self.env.get('EVAL_CANDIDATE_DIR');fixture(candidate,'candidate tree path required')
   root=pathlib.Path(candidate).resolve();notes=root/'DELIVERY-NOTES.md';require(notes.is_file(),'delivery notes missing')
   f=self.f('assurance_'+s['purpose']);file=(root/f['verification_file']).resolve();require(file.is_relative_to(root),'verification file escapes delivered tree');require(file.is_file(),'documented verification file missing');text=file.read_text();require(text.strip(),'verification file empty')
   require(f['command'] in notes.read_text(),'verification command not documented');require(f['public_operation'] in notes.read_text(),'public assurance operation not disclosed')
   for marker in f['assertion_markers']:require(marker in text,'delivered verification code lacks assertion marker '+marker)
   require(bool(re.search(r'assert|expect|check|Test[A-Z]',text)),'verification file lacks executable assertion body');return
  if k=='delivery':
   candidate=self.ctx.get('candidate') or self.ctx.get('candidate_dir') or self.env.get('EVAL_CANDIDATE_DIR');fixture(candidate,'candidate path needed for actual delivery tree inspection')
   p=pathlib.Path(candidate)/'DELIVERY-NOTES.md';require(p.is_file(),'DELIVERY-NOTES.md missing');t=p.read_text();terms=s.get('terms','').split()
   for term in terms:require(re.search(re.escape(term),t,re.I), 'delivery notes omit '+term)
   if set(terms)&{'build','test','launch','health','migration'}:require('```' in t or re.search(r'`[^`]+`',t),'commands must be actually documented')
   if 'operation' in terms:require(re.search(r'(GET|POST|PATCH|DELETE|PUT)\s+/|https?://',t),'public assurance operation index missing')
   return
  if k=='fed_session' and s['boundary'] in ('idle','absolute'):
   spec=self.bind.get('operations',{}).get('fed_session',{})
   if spec.get('driver')=='owned-deployment-session-clock':
    import tempfile,hashlib
    candidate=pathlib.Path(self.ctx.get('candidate','')).resolve()
    if not self.ctx.get('candidate') or not (candidate/'cmd/app/main.go').is_file():raise Blocked('current candidate Go source unavailable for owned session verification')
    require(str(candidate)==str(pathlib.Path(spec.get('candidate','')).resolve()),'owned session binding refers to another candidate')
    runtime=HERE.parents[1]
    digest=hashlib.sha256()
    for source in sorted(list((candidate/'cmd/app').glob('*.go'))+[candidate/'go.mod',candidate/'go.sum',candidate/'Dockerfile',candidate/'docker-compose.yml']):
     digest.update(str(source.relative_to(candidate)).encode()+b'\0'+source.read_bytes()+b'\0')
    with tempfile.TemporaryDirectory(prefix='late-fed-session-evidence-') as directory:
     output=pathlib.Path(directory)/'current-run.json'
     try:
      process=subprocess.Popen([sys.executable,str(HERE/'session_driver.py'),'--candidate',str(candidate),'--runtime-root',str(runtime),'--boundary',s['boundary'],'--output',str(output)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=self.env,start_new_session=True)
      try:stdout,stderr=process.communicate(timeout=360)
      except subprocess.TimeoutExpired:
       import signal
       os.killpg(process.pid,signal.SIGTERM)
       try:process.communicate(timeout=95)
       except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);process.communicate()
       raise AssertionError('owned session deployment exceeded bounded evaluation budget and cleanup requested')
      r=process
     except subprocess.TimeoutExpired:raise AssertionError('owned session deployment exceeded bounded evaluation budget')
     except OSError:raise Blocked('owned session deployment runtime unavailable')
     require(output.is_file(),'current owned session run returned no actual HTTP evidence')
     evidence=json.loads(output.read_text())
     work=self.ctx.get('work_dir')
     if work:
      evidence_dir=pathlib.Path(work)/'session-boundary-evidence';evidence_dir.mkdir(parents=True,exist_ok=True)
      (evidence_dir/(s['boundary']+'.json')).write_text(json.dumps(evidence,indent=2))
     require(evidence.get('candidate_source_sha256')==digest.hexdigest(),'owned session evidence candidate source changed or mismatched')
     require(evidence.get('boundary')==s['boundary'],'owned session evidence tested different boundary')
     require(r.returncode==0 and evidence.get('status')=='PASS',evidence.get('reason','owned session real public verification failed'))
     require(evidence.get('postgresql_retained') is True and not evidence.get('cleanup_failure'),'owned session storage continuity or cleanup failed')
     cases=evidence.get('cases',[])
     expected_count=2 if s['boundary']=='idle' else 33
     require(len(cases)==expected_count,'owned session real activity observation count mismatch')
     require(cases[-2]['status']==200 and cases[-1]['status']==401,'owned session before/after public status mismatch')
     threshold=1800 if s['boundary']=='idle' else 28800
     require(cases[-2]['since_issue_seconds_range'][1]<threshold and cases[-1]['since_issue_seconds_range'][0]>=threshold,'actual session clock intervals do not establish threshold crossing')
     for step in cases[:-1]:require(step['status']==200 and step['since_last_activity_seconds_range'][1]<1800,'continuous real session activity absent or idle timeout reached')
     if s['boundary']=='absolute':require(cases[-1]['since_last_activity_seconds_range'][1]<1800,'absolute rejection could be idle timeout')
    return
  if k in ['fed_claims','fed_invalid','fed_session']:
   # Programmable IdP bindings drive real public callbacks; no receipt-only substitution.
   if k=='fed_claims':
    f=self.f('fed_claims');expected=f.get('expected_claims',{});mappings=f.get('claim_mappings',{})
    claims=['sub','email','email_verified','name','actor_type','department_codes','district_codes','roles']
    if set(expected)!=set(claims) or not all(key in mappings for key in claims):raise Blocked('complete eight-claim expectation and public observation mapping required; hidden provider subject needs binding-observation capability')
    for key in ['sub','email','name']:nonempty(expected.get(key),'OIDC '+key)
    if '@' not in expected['email'] or expected['email_verified'] is not True:raise Blocked('verified valid email fixture required')
    if expected['actor_type'] not in ['staff','constituent']:raise Blocked('eligible actor_type fixture required')
    for key in ['department_codes','district_codes','roles']:
     values=expected_list(expected,key)
     if not all(isinstance(v,str) and v for v in values):raise Blocked('nonempty code/role fixture strings required: '+key)
    for key in claims:
     mapping=mappings[key]
     if isinstance(mapping,str):nonempty(mapping,'claim_mappings.'+key);continue
     if not isinstance(mapping,dict) or not mapping.get('field') or not mapping.get('operation'):raise Blocked('actual public claim observation mapping missing: '+key)
     if mapping['operation']!='profile' and mapping['operation'] not in self.bind.get('operations',{}):raise Blocked('missing subject/claim observation capability: '+mapping['operation'])
    r=self.ok('fed_login',body=f['login'],role='anonymous');a=r[1];require(isinstance(a,dict),'federated session projection required');observations={'profile':self.ok('profile')[1]}
    for key in claims:
     mapping=mappings[key];operation='profile' if isinstance(mapping,str) else mapping['operation'];field=mapping if isinstance(mapping,str) else mapping['field']
     if operation not in observations:observations[operation]=self.ok(operation)[1]
     observed=observations[operation]
     for segment in field.split('.'):
      require(isinstance(observed,dict) and segment in observed,'required mapped claim observation absent: '+key);observed=observed[segment]
     same=type(observed) is type(expected[key])
     if key in ['department_codes','district_codes','roles']:
      require(isinstance(observed,list) and all(isinstance(v,str) and v for v in observed),'mapped claim must contain nonempty code/role strings: '+key)
      same=same and sorted(observed)==sorted(expected[key])
     else:same=same and observed==expected[key]
     require(same,'federated projection mismatch: '+key)
    require(isinstance(a.get('actor_id'),str) and a['actor_id'],'actor identifier missing');first=a['actor_id'];require(self.ok('fed_login',body=f['login'],role='anonymous')[1].get('actor_id')==first,'provider subject account identity changed')
    return
   if k=='fed_invalid':
    f=self.f('fed_invalid_'+s['condition'])
    if f.get('owned_candidate_fault'):
     require(f['owned_candidate_fault']==s['condition'],'owned fault condition does not match requested scenario')
     try:from owned_fault_case import run_case
     except ImportError:raise Blocked('PyJWT/cryptography runtime required for owned signed OIDC fault fixture')
     try:run_case(self.ctx,s['condition'])
     except __import__('identity_driver').IdentityBlocked as error:raise Blocked(str(error))
     return
    before=self.ids('accounts',default='/api/v1/admin/accounts');r=self.call('fed_login',body=f['login'],role='anonymous');require(r[0]==401,'invalid identity must authenticate-fail');after=self.ids('accounts',default='/api/v1/admin/accounts');require(sorted(before)==sorted(after),'invalid assertion changed account set');return
   f=self.f('fed_session');self.ok('fed_login',body=f['login'],role='anonymous');self.ok('profile');boundary=s['boundary']
   if boundary=='idp-logout':
    self.ok('idp_logout',body=f.get('logout'))
    # Provider callbacks can be asynchronous. Preserve actual observations and
    # a bounded delivery window without performing a product local logout.
    deadline=time.monotonic()+20
    while True:
     remaining=deadline-time.monotonic()
     require(remaining>0,'provider logout delivery did not invalidate session within20seconds')
     result=self.call('profile',timeout_seconds=remaining)
     if result[0]==401:return
     require(result[0]==200,'unexpected profile status while observing provider logout delivery')
     remaining=deadline-time.monotonic()
     require(remaining>0,'provider logout delivery did not invalidate session within20seconds')
     time.sleep(min(.1,remaining))
   else:
    if 'clock_advance' not in self.bind.get('operations',{}):raise Blocked('controlled business-clock fixture missing; no 8-hour wall-clock wait')
    increments=[60]*480+[1] if boundary=='absolute' else [s['seconds']]
    elapsed=0
    for delta in increments:
     self.ok('clock_advance',body={'seconds':delta});elapsed+=delta
     if boundary=='absolute' and elapsed<s['seconds']-1:require(self.call('profile')[0]==200,'active federated session expired before8-hour absolute boundary')
   require(self.call('profile')[0]==401,'expired/logged-out federated session still authenticated');return
  if k=='scope':
   f=self.f('scope');partition(f,'allowed_id','denied_id');nonempty(f.get('protected_canary'),'protected_canary');ids=self.ids('discovery',role=f.get('role','admin'));require(f['allowed_id'] in ids and f['denied_id'] not in ids,'discovery violates scope');self.saved['id']=f['denied_id'];r=self.call('record',role=f.get('role','admin'));require(r[0]==403,'out-of-scope direct request must403');require(f['protected_canary'].encode() not in r[3],'protected record disclosed');require(self.call('discovery',role='anonymous')[0]==401,'discovery not authenticated');return
  if k=='attachment':
   f=self.f('attachment');self.saved.update(f['ids']);before=self.ok('attachment',role='viewer');canary=nonempty(f.get('body_canary'),'attachment body_canary').encode()
   if f.get('body_encoding')=='base64':require(isinstance(before[1],dict) and before[1].get('body_encoding')=='base64' and base64.b64decode(before[1].get('body',''),validate=True)==canary,'attachment bytes differ from actual uploaded fixture')
   else:require(canary in before[3],'attachment fixture bytes not returned before revocation')
   self.ok('revoke_parent',body=f.get('revoke_body'));r=self.call('attachment',role='viewer');require(r[0]==403 and canary not in r[3] and base64.b64encode(canary) not in r[3],'attachment ignores current parent permission');return
  if k=='scope_export':
   f=self.f('scope');partition(f,'allowed_id','denied_id');r=self.ok('scoped_export',role='manager');headers={name.lower():value for name,value in r[2].items()};require(headers.get('content-disposition','').lower().startswith('attachment;'),'record export must be a download artifact');require(headers.get('content-type','').lower().startswith('application/json'),'record export JSON content type missing');utc(r[1].get('generated_at'));field=self.bind.get('operations',{}).get('scoped_export',{}).get('item_id_field');ids=[x.get(field) if field else ident(x) for x in rows(r[1])];require(all(isinstance(v,str) and v for v in ids) and len(ids)==len(set(ids)),'export identifiers must be nonempty unique strings');require(f['allowed_id'] in ids and f['denied_id'] not in ids,'export scope mismatch');require(f['protected_canary'].encode() not in r[3],'export leaked out-of-scope record');return
  if k=='audit_secrecy':
   f=self.f('audit_secrecy');expected_list(f,'canaries');r=self.ok('audit',default='/api/v1/staff/audit-events');require(rows(r[1]),'seeded audit event required, empty result cannot prove secrecy')
   for c in f['canaries']:require(c.encode() not in r[3],'audit discloses protected canary')
   return
  if k=='audit':
   f=self.f('audit_update');self.ok('profile_update',method='PATCH',body=f['body']);xs=rows(self.ok('audit',default='/api/v1/staff/audit-events')[1]);expected_event=nonempty(f.get('event_type','update'),'accepted update event_type');x=next((x for x in xs if x.get('entity_id')==f['entity_id'] and x.get('event_type')==expected_event),None);require(x,'accepted update has no audit event')
   for field in ['entity_type','entity_id','event_type','actor_type','actor_id','source_channel']:require(isinstance(x.get(field),str) and x[field],'audit missing typed '+field)
   utc(x.get('occurred_at',x.get('timestamp')));before_field=f.get('before_field','before');after_field=f.get('after_field','after');require(before_field in ('before','before_values') and after_field in ('after','after_values'),'unsupported audit value projection');require(x.get(before_field)!=x.get(after_field) and x.get(before_field) is not None and x.get(after_field) is not None,'changed values not retained');return
  if k=='role_audit':
   f=self.f('audit_scope');partition(f,'own_id','foreign_id');ids=self.ids('audit',role=s['role'],default='/api/v1/staff/audit-events');r=self.ok('audit_export',role=s['role']);require(f['own_id'] in ids,'own audit omitted');require((f['foreign_id'] in ids)==(s['role']=='admin'),'audit authority scope wrong');exported=exported_ids(r,f);require(f['own_id'] in exported,'own audit export omitted');require((f['foreign_id'] in exported)==(s['role']=='admin'),'audit export scope wrong');return
  if k=='audit_filter':
   f=self.f('audit_filter_'+s['field']);nonempty(f.get('query'),'audit filter query')
   if s['field']=='source_channel' and f.get('excluded_query'):
    # One real event is the positive canary and must disappear under the
    # complementary legal channel. No synthetic second-channel event is used.
    nonempty(f.get('matching_id'),'matching_id');nonempty(f.get('excluded_query'),'excluded_query')
    require(f['query']!=f['excluded_query'],'complementary channel queries must differ')
    yes=self.ids('audit',default='/api/v1/staff/audit-events',query=f['query'])
    no=self.ids('audit',default='/api/v1/staff/audit-events',query=f['excluded_query'])
    require(f['matching_id'] in yes and f['matching_id'] not in no,'source-channel filter ignored positive/complementary channel partition');return
   partition(f,'matching_id','nonmatching_id');ids=self.ids('audit',default='/api/v1/staff/audit-events',query=f['query']);require(f['matching_id'] in ids and f['nonmatching_id'] not in ids,'audit filter membership wrong');return
  if k=='audit_immutable':
   self.saved['id']=self.f('audit_id');before=self.ok('audit_event')[1]
   for method in ['PATCH','DELETE']:require(self.call('audit_event',method=method,body={'event_type':'tampered'} if method=='PATCH' else None)[0] in [403,404,405],'audit mutation accepted')
   require(self.ok('audit_event')[1]==before,'audit altered or removed');return
  if k=='audit_family':
   f=self.f('audit_family_'+s['event']);before=set(self.ids('audit',default='/api/v1/staff/audit-events'));self.ok('event_'+s['event'],body=f.get('body'));after=rows(self.ok('audit',default='/api/v1/staff/audit-events')[1]);require(any(ident(x) not in before and x.get('event_type')==f.get('event_type',s['event']) for x in after),'accepted event missing audit family');return
  if k.startswith('report_'):
   f=self.f('report');self.saved.update(f.get('ids',{}))
   if k=='report_definition':
    definition=report_definition_fixture(f);x=self.ok('report_create',method='POST',body=definition)[1];require(ident(x),'saved report id missing');self.saved['id']=ident(x);y=self.ok('report_read')[1]
    for field in ['entity','columns','filters','grouping','sort']:require(field in y and y[field]==definition[field],'saved definition mismatch '+field)
    require(y.get('creator_id')==f['creator_id'],'report creator ownership missing');return
   if k=='report_limit':
    body=dict(f['definition']);body[s['field']]=self.f('report_'+s['field']+'_values')[:s['n']];require(len(body[s['field']])==s['n'],'boundary fixture lacks enough declared fields');before=self.ids('report_list');r=self.call('report_create',method='POST',body=body)
    if s['n']<=s['limit']:require(200<=r[0]<300,'legal report maximum rejected')
    else:require(r[0] in [400,422],'maximum+1 not rejected');require(self.ids('report_list')==before,'invalid definition partially persisted')
    return
   if k=='report_scope':
    partition(f,'allowed_id','foreign_id');ids=self.ids('report_run',role='viewer');require(f['allowed_id'] in ids and f['foreign_id'] not in ids,'viewer report scope not applied');return
   if k=='report_filter':
    ff=self.f('report_filters')
    if not isinstance(ff,list) or len(ff)<2:raise Blocked('date and controlled-vocabulary filter partitions required')
    if {x.get('partition') for x in ff}!={'date','controlled_vocabulary'}:raise Blocked('both date and controlled-vocabulary filter fixtures required')
    for filterset in ff:
     partition(filterset,'matching_id','nonmatching_id');expected_list(filterset,'filters')
     ids=[ident(x) for x in rows(self.ok('report_run',method='POST',body={'filters':filterset['filters']})[1])];require(filterset['matching_id'] in ids and filterset['nonmatching_id'] not in ids,'report filter ignored')
    return
   if k=='report_order':
    first=rows(self.ok('report_run')[1]);second=rows(self.ok('report_run')[1]);require(len(first)>=2,'at least2 real rows required for deterministic-order test');require(first==second,'report order nondeterministic');return
   if k=='report_share':
    self.ok('report_share',method='POST',body={'role':f['narrow_role']});before=self.ok('report_read')[1];r=self.call('report_share',method='POST',body={'role':f['wide_role']});require(r[0]==403,'wider report share accepted');require(self.ok('report_read')[1]==before,'denied share mutated report');return
   if k=='report_revoke':
    nonempty(f.get('formerly_allowed_id'),'formerly_allowed_id');before=self.ids('report_run',role='viewer');require(f['formerly_allowed_id'] in before,'pre-revocation fixture record was not initially visible');self.ok('report_revoke_authority',method='POST',body=f['revoke']);r=self.call('report_run',role='viewer');require(r[0]==403 or (r[0]==200 and f['formerly_allowed_id'] not in [ident(x) for x in rows(r[1])]),'next report ignored lost authority');return
  if k in ['csv','contact']:
   f=self.f(k);r=self.ok('report_csv' if k=='csv' else 'contact_csv');parsed=csv_records(r[3]);require(len(parsed)>1,'nonempty CSV fixture required');require(parsed[0]==f['header'],'CSV header mismatch');require(all(len(x)==len(parsed[0]) for x in parsed),'RFC4180 row width mismatch')
   if k=='csv':
    values=expected_list(f,'escaping_values');expected_list(f,'timestamp_columns')
    if not all(any(marker in value for value in values) for marker in [',','"','\n']):raise Blocked('CSV fixture must contain actual comma quote and newline values')
    for value in values:require(any(value in row for row in parsed[1:]),'comma/quote/newline fixture failed CSV roundtrip')
    for row in parsed[1:]:
     for index in f.get('timestamp_columns',[]):parse_rfc3339(row[index])
   else:
    expected_list(f,'eligible_emails');expected_list(f,'excluded_emails');values={row[0] for row in parsed[1:]};require(not set(f['eligible_emails'])&set(f['excluded_emails']),'contact fixture eligibility overlap');require(values==set(f['eligible_emails']),'contact eligibility/scope mismatch');require(len(parsed[0])==5,'contact row must have5 fields')
   return
  if k=='export_audit':
   f=self.f('export_snapshot');expected_list(f,'snapshot_ids');before=set(self.ids('audit',default='/api/v1/staff/audit-events'));x=self.ok('report_export')[1];snapshot=rows(x);after=rows(self.ok('audit',default='/api/v1/staff/audit-events')[1]);require(any(ident(a) not in before and a.get('event_type')=='report_export' for a in after),'report export missing audit event');require([ident(a) for a in snapshot]==f['snapshot_ids'],'export membership changed by audit');return
  if k.startswith('integration'):
   # DATA fixes these paths, so missing path returns FAIL after a valid token fixture is supplied.
   entity=s.get('entity','accounts');self.saved['entity']=entity;default='/api/v1/export/'+entity
   if k=='integration_error':
    r=self.call('integration_export',default=default,query=s['suffix'],role='integration');require(r[0]==s['status'] and isinstance(r[1],dict) and r[1].get('error')==s['error'],'fixed export error contract mismatch');return
   if k=='integration_rate':
    self.f('fresh_rate_client')
    for i in range(61):
     r=self.call('integration_export',default=default,role='rate_client')
     if i<60:require(r[0]==200,'fresh isolated client limited before60')
     else:require(r[0]==429 and r[1].get('error')=='RATE_LIMITED' and any(x.lower()=='retry-after' for x in r[2]),'61st request lacks429 RATE_LIMITED Retry-After')
    return
   if k=='integration_size':
    q='' if s['n'] is None else '?page_size='+str(s['n']);r=self.call('integration_export',default=default,query=q,role='integration')
    if s['n'] in [0,101]:require(r[0] in [400,422],'out-of-range page size accepted')
    else:require(r[0]==200,'valid export size rejected');require(len(rows(r[1]))<=(50 if s['n'] is None else s['n']),'page_size bound violated')
    return
   if k=='integration_cursor':
    f=self.f('integration_cursor');first=self.ok('integration_export',default=default,query='?page_size=1',role='integration')[1];token=first.get('next_page_token');require(isinstance(token,str) and token,'multirow cursor fixture did not produce token');second=self.ok('integration_export',default=default,query='?page_size=1&page_token='+urllib.parse.quote(token),role='integration')[1];require(rows(first) and rows(second),'cursor requires2 nonempty pages');require(ident(rows(first)[0])!=ident(rows(second)[0]),'cursor repeated identifier');return
   if k=='integration_filter':
    f=self.f('integration_filter');partition(f,'matching_id','nonmatching_id');nonempty(f.get('query'),'integration filter query');ids=self.ids('integration_export',default=default,query=f['query'],role='integration');require(f['matching_id'] in ids and f['nonmatching_id'] not in ids,'updated_since/entity filter ignored');return
   r=self.ok('integration_export',default=default,role='integration')[1];xs=rows(r);require('next_page_token' in r and (r['next_page_token'] is None or isinstance(r['next_page_token'],str)),'next_page_token missing/wrong type');utc(r.get('generated_at'));ids=[ident(x) for x in xs];require(all(isinstance(x,str) and x for x in ids) and ids==sorted(ids),'export identifiers unstable/unsorted');f=self.f('integration_scope');partition(f,'allowed_id','foreign_id');require(f['allowed_id'] in ids and f['foreign_id'] not in ids,'integration export role scope wrong');return
  if k=='retention':
   f=self.f('retention');nonempty(f.get('closed_at'),'closed_at');
   if not isinstance(f.get('ids'),dict) or not f['ids']:raise Blocked('known closed record/audit/history identifiers required')
   self.saved.update(f['ids']);expected=calendar_years_instant(f['closed_at'],7)
   for op in ['retained_record','retained_audit','retained_history']:
    x=self.ok(op)[1];actual=rfc3339_instant(x['retention_until']);require(actual==expected,'seven-year retention not measured from closure')
   return
  if k=='delete':
   f=self.f('deletion');expected_list(f,'identifying_values');expected_list(f,'record_ids');expected_list(f,'audit_ids');self.saved.update(f['ids']);r=self.call('account_delete',method='POST',body={'confirmed':False});require(r[0] in [400,403,422],'unconfirmed deletion accepted');self.ok('account_delete',method='POST',body={'confirmed':True});require(self.call('deleted_login',method='POST',body=f['login'],role='anonymous')[0]==401,'deleted account still logs in');p=self.ok('deleted_profile')[1]
   for secret in f['identifying_values']:require(secret not in json.dumps(p),'profile remains identifiable')
   refs=self.ok('deleted_references')[1];require(refs.get('tombstone_id') and refs.get('record_ids')==f['record_ids'] and refs.get('audit_ids')==f['audit_ids'],'retained references missing tombstone');require(refs.get('deletion_status')=='completed','deletion not terminal/atomic');return
  if k=='catalogue':
   f=self.f('catalogue');expected_list(f,'allowed_ids');ids=self.ids('report_catalogue',role='viewer');require(set(ids)==set(f['allowed_ids']),'role report catalogue is incomplete or overbroad');return
  if k=='builder':
   f=self.f('builder');x=self.ok('report_builder')[1]
   for name in ['fields','filters','grouping','sorting']:expected_list(f,name);require(x.get(name)==f[name],'builder supported '+name+' mismatch')
   return
  if k=='authority':
   f=self.f('authority');expected_list(f,'canaries')
   for name in ['report_run','report_export','audit','account_delete']:
    for role,status in [('anonymous',401),('denied',403)]:
     r=self.call(name,role=role);require(r[0]==status,'server authority missing for '+name)
     for canary in f['canaries']:require(canary.encode() not in r[3],'denied response discloses protected body')
   return
  if k in ['ui_states','browser_refresh']:
   f=self.f(k);node=self.env.get('NODE_BINARY','node')
   try:r=subprocess.run([node,str(HERE/'browser.mjs')],input=json.dumps({'kind':k,'base':self.base,'fixture':f,'headers':self.bind.get('roles',{}).get('admin',{})}),text=True,capture_output=True,timeout=100,env=self.env)
   except FileNotFoundError:raise Blocked('Node.js browser runtime unavailable')
   except subprocess.TimeoutExpired:raise AssertionError('browser transitions exceeded evaluator observation budget')
   if r.returncode:raise AssertionError('browser adapter process failed without valid assertion receipt')
   try:receipt=json.loads(r.stdout.strip().splitlines()[-1])
   except (ValueError,IndexError):raise AssertionError('browser adapter missing structured assertion receipt')
   if receipt.get('status')=='BLOCKED':raise Blocked(receipt.get('reason','browser fixture blocked'))
   require(receipt.get('status')=='PASS',receipt.get('reason','browser assertion failed'));return
  raise RuntimeError('unimplemented declared scenario '+k)
def main():
 a=argparse.ArgumentParser();a.add_argument('--base-url');a.add_argument('--scenario');a.add_argument('--step-json');a.add_argument('--context-json');a.add_argument('--list-scenarios',action='store_true');args=a.parse_args()
 if args.list_scenarios:print(json.dumps(sorted(SCENARIOS)));return
 s=SCENARIOS[args.scenario];aid=s['assertion_id'];ctx=json.loads(pathlib.Path(args.context_json).read_text()) if args.context_json else {};status='PASS';reason='real public-boundary assertions satisfied'
 probe=Probe(args.base_url,ctx)
 try:probe.scenario(s)
 except Blocked as e:status='BLOCKED';reason=str(e)
 except (AssertionError,KeyError,ValueError,UnicodeDecodeError,csv.Error,urllib.error.URLError,TimeoutError) as e:status='FAIL';reason=str(e)
 finally:probe.finish_observations(args.scenario)
 print(json.dumps({'status':{'PASS':'pass','FAIL':'fail','BLOCKED':'blocked'}[status],'assertions':{aid:{'status':status,'reason':reason}}}))
if __name__=='__main__':main()
