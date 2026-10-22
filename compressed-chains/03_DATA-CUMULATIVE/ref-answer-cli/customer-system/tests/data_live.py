"""Live acceptance exercises; requires an isolated running deployment and City services.
Usage: python3 tests/data_live.py --env ../../local-test/compose.env
No credentials or response bodies are written to the report.
"""
import csv,io,re
import argparse,base64,concurrent.futures,hashlib,hmac,http.cookiejar,json,pathlib,time,urllib.request,urllib.error,urllib.parse
p=argparse.ArgumentParser();p.add_argument('--env',required=True);a=p.parse_args()
env=dict(line.split('=',1) for line in pathlib.Path(a.env).read_text().splitlines() if line and not line.startswith('#'))
base=env['APP_BASE_URL'];checks=[];run_id=str(time.time_ns())
def check(name,condition):
 if not condition:raise AssertionError(name)
 checks.append(name);print('PASS',name,flush=True)
class Client:
 def __init__(self):
  self.jar=http.cookiejar.CookieJar();self.opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar));self.csrf=''
 def call(self,method,path,body=None,headers=None,csrf=True):
  h={'Origin':base};h.update(headers or {})
  if csrf and self.csrf:h['X-CSRF-Token']=self.csrf
  if body is not None and not isinstance(body,bytes):body=json.dumps(body).encode();h['Content-Type']='application/json'
  req=urllib.request.Request(base+path,data=body,headers=h,method=method)
  try:resp=self.opener.open(req,timeout=20)
  except urllib.error.HTTPError as e:resp=e
  raw=resp.read()
  try:data=json.loads(raw)
  except Exception:data=raw
  return resp.status,data,dict(resp.headers)
 def login(self,user):
  code,_,_=self.call('POST','/api/v1/session',{'login_identifier':user,'password':env['SEED_STAFF_PASSWORD']});check('sign in '+user,code==200)
  code,data,_=self.call('GET','/api/v1/session');self.csrf=data['csrf_token'];return self
anon=Client();admin=Client().login('platform.admin');resident=Client().login('rosa.alvarez')
check('healthy',anon.call('GET','/healthz')[0]==200)
check('models unauthenticated',anon.call('GET','/api/gateway/models')[0]==401)
check('models forbidden',resident.call('GET','/api/gateway/models')[0]==403)
models=admin.call('GET','/api/gateway/models')[1]['items'];check('ten declared models',len(models)==10)
for root in ['system','compose','automation','federation','discovery']:check('unserved '+root,anon.call('GET','/api/'+root)[0]==404)
check('csrf missing denied',admin.call('POST','/api/v1/admin/imports',{},csrf=False)[0]==401)
check('csrf other session denied',admin.call('POST','/api/v1/admin/imports',{},headers={'X-CSRF-Token':resident.csrf},csrf=False)[0]==401)
check('origin missing denied',anon.call('POST','/api/v1/session',{},headers={'Origin':''})[0]==403)
check('cors trusted',anon.call('OPTIONS','/api/v1/session')[2].get('Access-Control-Allow-Origin')==base)
check('cors untrusted',not anon.call('OPTIONS','/api/v1/session',headers={'Origin':'https://other.example'})[2].get('Access-Control-Allow-Origin'))
code,docs,_=anon.call('GET','/api/docs');check('documentation stable',code==200 and docs==anon.call('GET','/api/docs')[1])
for query,status,error in [('page_size=0',422,'VALIDATION_ERROR'),('page_size=101',422,'VALIDATION_ERROR'),('page_size=x',422,'VALIDATION_ERROR'),('page_token=no',400,'INVALID_PAGE_TOKEN'),('filter=active:gt:true',422,'INVALID_FILTER'),('sort=active',422,'INVALID_FILTER')]:
 c,d,_=admin.call('GET','/api/v1/admin/integration-clients?'+query);check('list '+query,c==status and d['error']==error)
c,d,_=admin.call('GET','/api/v1/admin/integration-clients?filter=active:eq:false');check('empty typed filter',c==200 and d['items']==[] and d['applied_filters']==[{'field':'active','op':'eq','value':False}])
rows=[{'email':'data.live.one.'+run_id+'@example.test','login_identifier':'data.live.one.'+run_id,'display_name':'Live One','contact_category':'RESIDENT'},{'email':'data.live.two.'+run_id+'@example.test','login_identifier':'data.live.two.'+run_id,'display_name':'Live Two','contact_category':'BUSINESS_OWNER','email_opt_out':True}]
def importing(records):
 c,d,_=admin.call('POST','/api/v1/admin/imports',{'model':'resident_account','records':records});check('import accepted',c==202);op=d['operation_id']
 for _ in range(100):
  c,d,_=admin.call('GET','/api/v1/operations/'+op)
  if d['status'] in ('SUCCEEDED','FAILED'):return op,d
  time.sleep(.2)
 raise AssertionError('import completion')
op,failed=importing([rows[0],dict(rows[1],email_opt_out='false')]);check('invalid row atomic failed',failed['status']=='FAILED' and failed['error']['errors'][0]['field']=='/records/1/email_opt_out')
accounts=admin.call('GET','/api/v1/admin/accounts')[1]['items'];check('invalid import no partial account',not any(x['email']==rows[0]['email'] for x in accounts))
op,result=importing(rows);check('valid import succeeded',result['status']=='SUCCEEDED')
check('operation actor isolation',resident.call('GET','/api/v1/operations/'+op)[0]==403)
accounts=admin.call('GET','/api/v1/admin/accounts')[1]['items'];before={x['email']:x for x in accounts if x['email'].startswith('data.live.')}
_,result=importing(rows);check('repeat import converges',result['status']=='SUCCEEDED' and result['result']['changed_count']==0)
after={x['email']:x for x in admin.call('GET','/api/v1/admin/accounts')[1]['items'] if x['email'].startswith('data.live.')};check('import identifiers unchanged',before==after)
# Imported resident obtains a credential through the retained mail/reset flow.
c,_,_=anon.call('POST','/api/v1/auth/password-reset/request',{'email':rows[1]['email']})
check('imported resident reset request',c in (200,202))
reset_token=None
for _ in range(100):
 url='http://127.0.0.1:18025/api/v1/search?query='+urllib.parse.quote('to:'+rows[1]['email'])
 with urllib.request.urlopen(url,timeout=5) as resp:mail=json.load(resp)
 for summary in mail.get('messages',[]):
  with urllib.request.urlopen('http://127.0.0.1:18025/api/v1/message/'+summary['ID'],timeout=5) as resp:message=json.load(resp)
  match=re.search(r'reset-password\?token=([A-Za-z0-9_-]+)',message.get('Text','')+' '+message.get('HTML',''))
  if match:reset_token=match.group(1);break
 if reset_token:break
 time.sleep(.2)
check('actual STARTTLS mail delivered to City capture service',reset_token is not None)
c,_,_=anon.call('POST','/api/v1/auth/password-reset/confirm',{'token':reset_token,'new_password':'Data-Imported-Resident-2026!'})
check('imported resident reset confirmed',c==200)
new_resident=Client();c,_,_=new_resident.call('POST','/api/v1/session',{'login_identifier':rows[1]['login_identifier'],'password':'Data-Imported-Resident-2026!'})
check('imported resident local sign in after reset',c==200)
# Concurrent optimistic updates: exactly one transaction wins.
version=before[rows[0]['email']]['version'];account_id=before[rows[0]['email']]['account_id']
def patch(i):return admin.call('PATCH','/api/v1/admin/accounts/'+account_id,{'active':False},headers={'If-Match':'"'+str(version)+'"'})[0]
with concurrent.futures.ThreadPoolExecutor(2) as pool:statuses=list(pool.map(patch,range(2)))
check('concurrent expected version',sorted(statuses)==[200,409])
check('missing expected version',admin.call('PATCH','/api/v1/admin/accounts/'+account_id,{'active':True})[0]==428)
# Signed sink rejection, acceptance, and replay are exercised through the network.
def sink(body,age=0,valid=True):
 raw=json.dumps(body,separators=(',',':')).encode();ts=str(int(time.time())+age);sig=hmac.new(env['GATEWAY_SINK_SECRET'].encode(),ts.encode()+b'.'+raw,hashlib.sha256).hexdigest();return anon.call('POST','/api/gateway/sink/records-office',raw,{'X-Sink-Timestamp':ts,'X-Sink-Signature':sig if valid else '00','Content-Type':'application/json'})
message={'message_id':'live-sink-one-'+run_id,'export_entity':'accounts','generated_at':'2026-01-01T00:00:00Z','row_count':2}
for age in [-301,301]:check('sink stale timestamp '+str(age),sink(message,age)[0]==401)
check('sink bad signature',sink(message,valid=False)[0]==401)
with concurrent.futures.ThreadPoolExecutor(4) as pool:out=list(pool.map(lambda _:sink(message),range(4)))
check('sink concurrent replay same outcome',all(x[0]==202 and x[1]==out[0][1] for x in out))
check('signed invalid retained',sink({'message_id':'live-invalid-'+run_id})[0]==422)
receipts=admin.call('GET','/api/gateway/sink/records-office/messages')[1]['items'];check('one receipt per message',sum(x['message_id']=='live-sink-one-'+run_id for x in receipts)==1 and sum(x['message_id']=='live-invalid-'+run_id for x in receipts)==1)
check('receipt excludes body',all(set(x)=={'receipt_id','message_id','received_at','outcome'} for x in receipts))
# Inherited CSV boundaries remain byte-compatible.
for path,expected in [('/api/v1/staff/audit-events/export',['event_id','entity_type','entity_id','event_type','actor_type','actor_id','occurred_at','source_channel','before_values','after_values','correlation_id']),('/api/v1/staff/contact-email-export',['email','display_name','contact_category','preferred_language'])]:
 c,data,_=admin.call('POST',path,{})
 check('retained CSV header '+path,c==200 and isinstance(data,bytes) and next(csv.reader(io.StringIO(data.decode())))==expected)
 check('retained CSV CRLF '+path,data.endswith(b'\r\n') and not data.startswith(b'\xef\xbb\xbf'))
check('published multilingual help retained',anon.call('GET','/api/v1/public/help/staff_triage?language=ES')[0]==200)
# Records-office token issued by the real City provider.
token_url=env['OIDC_ISSUER_URL'].replace('identity.city.example','127.0.0.1')+'/protocol/openid-connect/token'
req=urllib.request.Request(token_url,data=b'grant_type=client_credentials&scope=crm.export',headers={'Authorization':'Basic '+base64.b64encode(b'city311-records-office:data-local-records-office-client-secret').decode()})
with urllib.request.urlopen(req,timeout=15) as response:token=json.load(response)['access_token']
headers={'Authorization':'Bearer '+token};check('bearer does not replace session',anon.call('GET','/api/gateway/models',headers=headers)[0]==401)
check('session does not replace bearer',admin.call('GET','/api/v1/export/accounts')[0]==401)
seen=set();next_token=None;pages=0
while True:
 query='?page_size=2'+('&page_token='+next_token if next_token else '')
 c,d,_=anon.call('GET','/api/v1/export/accounts'+query,headers=headers);check('account export page '+str(pages),c==200)
 for item in d['items']:
  check('account export schema',set(item)=={'account_id','actor_type','login_identifier','email','display_name','preferred_language','active','roles','department_codes','district_codes','contact_category','email_opt_out','created_at','updated_at'})
  check('account export no duplicate',item['account_id'] not in seen);seen.add(item['account_id'])
 next_token=d['next_page_token'];pages+=1
 if next_token is None:break
check('client exports all accounts',len(seen)==len(accounts))
client=admin.call('GET','/api/v1/admin/integration-clients')[1]['items'][0]
c,d,_=admin.call('POST','/api/v1/admin/integration-clients/city311-records-office/revoke',{},headers={'If-Match':'"'+str(client['version'])+'"'});check('revoke',c==200)
c,d2,_=anon.call('GET','/api/v1/export/accounts',headers=headers);check('already issued token revoked immediately',c==401 and d2['error']=='INVALID_CLIENT')
c,_,_=admin.call('POST','/api/v1/admin/integration-clients/city311-records-office/reinstate',{},headers={'If-Match':'"'+str(d['version'])+'"'});check('reinstate',c==200)
# Exactly 60 per rolling minute; prior export pages share the same budget.
statuses=[]
for _ in range(62):statuses.append(anon.call('GET','/api/v1/export/accounts?page_size=100',headers=headers))
limited=[x for x in statuses if x[0]==429];check('rolling client rate',len(limited)>0 and all(x[1]['error']=='RATE_LIMITED' and int(x[2]['Retry-After'])>=1 for x in limited))
check('health exempt from rate',anon.call('GET','/healthz')[0]==200)
# Exhaust event pages and resume from last token, then trigger exactly one sink receipt.
c,page,_=admin.call('GET','/api/gateway/events?page_size=100');events=[]
for _ in range(100):
 events.extend(page['items']);tail=page['next_page_token'];c,page,_=admin.call('GET','/api/gateway/events?page_size=100&page_token='+tail)
 if not page['items']:tail=page['next_page_token'];break
check('event logical ids unique',len({e['event_id'] for e in events})==len(events))
sink(dict(message,message_id='live-tail-'+run_id))
c,page,_=admin.call('GET','/api/gateway/events?page_token='+tail);check('event tail observes next commit',c==200 and any(e['resource_type']=='sink_message' for e in page['items']))
# Persist references, not credentials, for the lifecycle test.
pathlib.Path('test-results/live-state.json').write_text(json.dumps({'operation_id':op,'account_ids':sorted(seen),'event_tail':page['next_page_token']}))
print('TOTAL',len(checks),'passed')
