#!/usr/bin/env python3
"""Actual product/PG backup and clean recovery with a controlled launch clock."""
import json,os,pathlib,secrets,socket,subprocess,tempfile,time
from fed_retained_restart import PublicClient,command,require
ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
 projects=['ops-product-'+secrets.token_hex(6)+suffix for suffix in ['-source','-restore','-rollback']]
 with tempfile.TemporaryDirectory(prefix='ops-product-') as directory:
  td=pathlib.Path(directory);baseline='2026-10-05T00:00:00Z';password='Ops-'+secrets.token_hex(12)+'Aa1!'
  architecture=command(['docker','info','--format','{{.Architecture}}']).stdout.strip()
  command(['go','build','-o',str(td/'app'),'./cmd/app'],180,cwd=ROOT,env={**os.environ,'CGO_ENABLED':'0','GOOS':'linux','GOARCH':'arm64' if architecture in ('arm64','aarch64') else 'amd64'})
  (td/'app').chmod(0o755)
  env=json.loads(command(['docker','compose','-f',str(ROOT/'docker-compose.yml'),'config','--format','json'],cwd=ROOT).stdout)['services']['application']['environment']
  env.update({'DATABASE_URL':'postgres://ops:local@postgresql:5432/ops?sslmode=disable','BENCHMARK_NOW':baseline,'SEED_STAFF_PASSWORD':password,'DATA_PATH':'/data','ATTACHMENT_STORE_PATH':'/attachments','WORKFLOW_OAUTH_TOKEN_URL':'http://object:8080/oauth/token','WORKFLOW_API_BASE_URL':'http://object:8080','WORKFLOW_CLIENT_ID':'local-ops','WORKFLOW_CLIENT_SECRET':secrets.token_hex(24),'SCHEDULER_TICK_SECONDS':'60'})
  declarations=[]
  for project in projects:
   with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
   appenv={**env,'APP_BASE_URL':'http://127.0.0.1:'+str(port)}
   if project==projects[2]:appenv['BENCHMARK_NOW']='2026-10-04T00:00:00Z'
   data={'services':{'postgresql':{'image':'postgres:16-alpine','environment':{'POSTGRES_USER':'ops','POSTGRES_DB':'ops','POSTGRES_PASSWORD':'local'},'volumes':['db:/var/lib/postgresql/data']},'application':{'image':'alpine:3.20','entrypoint':['/delivery/app'],'working_dir':'/delivery','environment':appenv,'volumes':[str(td)+':/delivery:ro','data:/data','attachments:/attachments'],'ports':['127.0.0.1:'+str(port)+':8080']}},'volumes':{'db':{},'data':{},'attachments':{}}}
   file=td/(project+'.json');file.write_text(json.dumps(data));file.chmod(0o600);declarations.append((['docker','compose','-p',project,'-f',str(file)],file,appenv['APP_BASE_URL']))
  try:
   for prefix,_,_ in declarations:
    command(prefix+['up','-d','postgresql'],90)
    for _ in range(100):
     if command(prefix+['exec','-T','postgresql','pg_isready','-U','ops','-d','ops'],5,check=False).returncode==0:break
     time.sleep(.2)
    else:raise RuntimeError('isolated PG never ready')
   source,sourcefile,sourcebase=declarations[0];target,targetfile,targetbase=declarations[1];negative,negativefile,_=declarations[2]
   command(source+['up','-d','application'],90);client=PublicClient(sourcebase);client.ready()
   session=client.call('POST','/api/v1/session',{'login_identifier':'platform.admin','password':password});account=client.call('GET','/api/v1/account/profile')
   ns=client.call('POST','/api/compose/namespaces',{'slug':'ops'+secrets.token_hex(5),'name':'Actual OPS controlled fixture'},expected=201)
   module=client.call('POST','/api/compose/namespaces/'+ns['namespace_id']+'/modules',{'handle':'ops-actual','name':'Actual OPS module','fields':[{'handle':'files','label':'Files','type':'FILE','required':False,'unique':False,'multi_value':True,'active':True}]},expected=201)
   workflow=client.call('POST','/api/v1/admin/workflows',{'handle':'ops'+secrets.token_hex(8),'name':'Actual controlled-clock backup workflow','run_as':session['actor_id'],'trigger':{'event_type':'record.created','namespace':ns['slug'],'module':module['handle']},'conditions':[],'actions':[{'kind':'HTTP_CALL','path':'/not-executed','body':{}}]},expected=201)
   archive=td/'backup.tar.gz'
   backup_result=command([str(ROOT/'backup'),str(archive),'--compose-file',str(sourcefile),'--compose-project',projects[0]],180,check=False)
   require(backup_result.returncode==0,'backup failed: '+backup_result.stderr)
   client.ready();require(client.call('GET','/api/v1/account/profile')==account,'source account not usable after real backup relaunch')
   require(client.call('GET','/api/v1/admin/workflows/'+workflow['workflow_id'])==workflow,'source workflow changed after relaunch')
   command([str(ROOT/'restore'),str(archive),'--compose-file',str(targetfile),'--compose-project',projects[1]],180)
   restored=PublicClient(targetbase)
   for cookie in client.jar:restored.jar.set_cookie(cookie)
   restored.csrf=client.csrf;restored.ready()
   require(restored.call('GET','/api/v1/account/profile')==account,'restored original account/session not usable')
   require(restored.call('GET','/api/v1/admin/workflows/'+workflow['workflow_id'])==workflow,'restored real workflow/clock metadata changed')
   require(command([str(ROOT/'restore'),str(archive),'--compose-file',str(negativefile),'--compose-project',projects[2]],120,check=False).returncode!=0,'earlier explicitly supplied controlled baseline was accepted')
   malformed=td/'malformed.json';data=json.loads(targetfile.read_text());data['services']['application']['environment']['BENCHMARK_NOW']='not-an-instant';malformed.write_text(json.dumps(data))
   require(command([str(ROOT/'restore'),str(archive),'--compose-file',str(malformed),'--compose-project',projects[2]],120,check=False).returncode!=0,'malformed controlled baseline was repaired')
   print(json.dumps({'status':'PASS','slice':'real controlled-clock product workflow -> backup -> source ready/session -> clean PG restore -> target ready/original session/workflow; earlier and malformed supplied clock rejected'}))
  finally:
   for prefix,_,_ in declarations:command(prefix+['down','--volumes','--remove-orphans'],90)
if __name__=='__main__':main()
