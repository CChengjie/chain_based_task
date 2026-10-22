"""Runs only against the explicitly named isolated product Compose project."""
import argparse,json,pathlib,subprocess,time,urllib.request,urllib.error,http.cookiejar
p=argparse.ArgumentParser();p.add_argument('--env',required=True);p.add_argument('--project',required=True);a=p.parse_args()
assert a.project.startswith('data-cli-1022134602-')
env=dict(x.split('=',1) for x in pathlib.Path(a.env).read_text().splitlines() if x and not x.startswith('#'));base=env['APP_BASE_URL']
compose=['docker','compose','-p',a.project,'--env-file',a.env];jar=http.cookiejar.CookieJar();client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar));csrf=''
def call(path,method='GET',body=None,extra={}):
 headers={'Origin':base,'Content-Type':'application/json','X-CSRF-Token':csrf};headers.update(extra)
 req=urllib.request.Request(base+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers=headers)
 try:r=client.open(req,timeout=10)
 except urllib.error.HTTPError as e:r=e
 return r.status,json.loads(r.read())
def run(*args):return subprocess.run(compose+list(args),check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
def health(want):
 start=time.monotonic()
 while time.monotonic()-start<120:
  try:
   if call('/healthz')[0]==want:return round(time.monotonic()-start,3)
  except Exception:pass
  time.sleep(.3)
 raise AssertionError('health deadline')
assert call('/api/v1/session','POST',{'login_identifier':'platform.admin','password':env['SEED_STAFF_PASSWORD']})[0]==200
csrf=call('/api/v1/session')[1]['csrf_token'];profile=call('/api/v1/account/profile')[1];before=sorted(call('/api/v1/admin/accounts')[1]['items'],key=lambda x:x['account_id'])
run('stop','postgresql')
try:
 assert call('/healthz')[0]==503
 code,error=call('/api/v1/account/profile','PATCH',{'display_name':'must-not-commit'},{'If-Match':'"'+str(profile['version'])+'"'})
 assert code==503 and error['error']=='TEMPORARILY_UNAVAILABLE'
 print('PASS outage denies mutation and sanitizes dependency error',flush=True)
finally:run('start','postgresql')
seconds=health(200);assert call('/api/v1/account/profile')[1]==profile
print('PASS database recovery and rollback, seconds='+str(seconds),flush=True)
state=json.loads(pathlib.Path('test-results/live-state.json').read_text());op=call('/api/v1/operations/'+state['operation_id'])[1]
run('restart','application');health(200)
assert sorted(call('/api/v1/admin/accounts')[1]['items'],key=lambda x:x['account_id'])==before
assert call('/api/v1/operations/'+state['operation_id'])[1]==op
assert call('/api/gateway/events?page_token='+state['event_tail'])[0]==200
print('PASS restart retains accounts, sessions, operations and event cursor',flush=True)
run('up','-d','--force-recreate','--no-deps','application');health(200)
assert sorted(call('/api/v1/admin/accounts')[1]['items'],key=lambda x:x['account_id'])==before
print('PASS recreation preserves provisioned identifiers and values',flush=True)
# CLI export does not listen; invalid import is diagnosed on stderr, nonzero.
result=run('exec','-T','application','c311-ref-stage','export','accounts')
for line in result.stdout.splitlines():
 page=json.loads(line);assert set(page)=={'items','next_page_token','generated_at'}
assert b'PasswordHash' not in result.stdout
print('PASS CLI export stdout JSON without listener collision',flush=True)
bad=subprocess.run(compose+['exec','-T','application','c311-ref-stage','import','/missing-file'],capture_output=True,timeout=30)
assert bad.returncode!=0 and not bad.stdout and bad.stderr
assert b'/missing-file' not in bad.stderr
print('PASS CLI failure nonzero with sanitized stderr',flush=True)
