"""Verify the actual image import command while the HTTP application is running."""
import argparse,pathlib,subprocess,tempfile,json,urllib.request,http.cookiejar,time
p=argparse.ArgumentParser();p.add_argument('--env',required=True);p.add_argument('--project',required=True);a=p.parse_args();assert a.project.startswith('data-cli-1022134602-')
env=dict(x.split('=',1) for x in pathlib.Path(a.env).read_text().splitlines() if x and not x.startswith('#'));base=env['APP_BASE_URL'];compose=['docker','compose','-p',a.project,'--env-file',a.env]
name='cli.'+str(time.time_ns());doc={'model':'resident_account','records':[{'email':name+'@example.test','login_identifier':name,'display_name':'CLI live resident','contact_category':'RESIDENT'}]}
# Docker exec stdin avoids mounting a host path into the deployed service.
subprocess.run(compose+['exec','-T','application','sh','-c','cat > /tmp/city311-import.json'],input=json.dumps(doc).encode(),check=True,capture_output=True)
try:
 for index in range(2):
  result=subprocess.run(compose+['exec','-T','application','c311-ref-stage','import','/tmp/city311-import.json'],capture_output=True,timeout=30)
  assert result.returncode==0 and not result.stderr
  operation=json.loads(result.stdout);assert operation['status']=='SUCCEEDED'
  if index:assert operation['result']['changed_count']==0
 print('PASS real CLI import and repeat convergence',flush=True)
 jar=http.cookiejar.CookieJar();client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
 login=urllib.request.Request(base+'/api/v1/session',data=json.dumps({'login_identifier':'platform.admin','password':env['SEED_STAFF_PASSWORD']}).encode(),headers={'Origin':base,'Content-Type':'application/json'})
 with client.open(login,timeout=10) as response:assert response.status==200
 with client.open(base+'/api/v1/admin/accounts',timeout=10) as response:accounts=json.load(response)['items']
 assert sum(x['email']==name+'@example.test' for x in accounts)==1
 print('PASS running HTTP service observes CLI committed record without restart',flush=True)
 # Same validator rejects a pre-existing non-imported account; no stdout on failure.
 doc['records'][0]['email']='platform.admin@city.example'
 subprocess.run(compose+['exec','-T','application','sh','-c','cat > /tmp/city311-import.json'],input=json.dumps(doc).encode(),check=True,capture_output=True)
 result=subprocess.run(compose+['exec','-T','application','c311-ref-stage','import','/tmp/city311-import.json'],capture_output=True,timeout=30)
 assert result.returncode!=0 and not result.stdout and json.loads(result.stderr)['error']['errors'][0]['code']=='DUPLICATE'
 print('PASS CLI duplicate rejection uses HTTP validator and stderr',flush=True)
finally:subprocess.run(compose+['exec','-T','application','rm','-f','/tmp/city311-import.json'],check=True,capture_output=True)
