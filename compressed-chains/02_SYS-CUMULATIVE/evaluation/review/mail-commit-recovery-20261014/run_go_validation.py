#!/usr/bin/env python3
import hashlib,json,secrets,subprocess,time,os,sys
from pathlib import Path
E=Path(__file__).resolve().parents[2];node=E.parent;source=node/'ref-answer/customer-system';root=Path(__file__).resolve().parent
name='sys-mail-commit-'+secrets.token_hex(5);network=name+'-network';pg=name+'-postgresql';mail=name+'-mail';cache=name+'-build-cache';test=name+'-go'
sys.path.insert(0,str(E/'runtime'))
from candidate_source import snapshot
(root/(os.environ.get('REVIEW_PHASE','after')+'-source.json')).write_text(json.dumps(snapshot(source),indent=2)+'\n')
created=[];cleanup=[];results=[]
def run(args,timeout=60):return subprocess.run(args,capture_output=True,text=True,timeout=timeout,check=True)
try:
 run(['docker','network','create',network]);created.append(('network',network))
 run(['docker','volume','create',cache]);created.append(('volume',cache))
 run(['docker','run','-d','--name',pg,'--network',network,'--network-alias','postgresql','--memory','384m','--cpus','1','--tmpfs','/var/lib/postgresql/data:rw,size=512m','-e','POSTGRES_DB=authz','-e','POSTGRES_USER=authz','-e','POSTGRES_PASSWORD=authz-regression-password','postgres:16-alpine']);created.append(('container',pg))
 run(['docker','run','-d','--name',mail,'--network',network,'--network-alias','mail.city.example','--memory','128m','--cpus','1','--mount','type=bind,src='+str(node/'runtime/mail/certs')+',dst=/certs,readonly','-e','MP_SMTP_AUTH=authz-regression-user:authz-regression-password','-e','MP_SMTP_REQUIRE_STARTTLS=true','-e','MP_SMTP_TLS_CERT=/certs/mail.crt','-e','MP_SMTP_TLS_KEY=/certs/mail.key','axllent/mailpit:v1.21']);created.append(('container',mail))
 deadline=time.monotonic()+30
 while True:
  ready=subprocess.run(['docker','exec',pg,'pg_isready','-U','authz','-d','authz'],capture_output=True)
  if ready.returncode==0:break
  if time.monotonic()>deadline:raise RuntimeError('isolated PostgreSQL readiness timeout')
  time.sleep(.2)
 prefix=['docker','run','--rm','--name',test,'--network',network,'--read-only','--cap-drop','ALL','--memory','2g','--cpus','2','--pids-limit','256','--tmpfs','/tmp:rw,exec,nosuid,size=1g','--mount','type=bind,src='+str(source)+',dst=/src,readonly','--mount','type=volume,src=city311-sys-go-modcache,dst=/go/pkg/mod,readonly','--mount','type=volume,src='+cache+',dst=/cache','-w','/src','-e','GOCACHE=/cache','-e','GOPROXY=off','-e','GOMAXPROCS=2','-e','SYS_TEST_DATABASE_URL=postgres://authz:authz-regression-password@postgresql:5432/authz?sslmode=disable','-e','SYS_MAIL_TEST_OBSERVER=http://mail.city.example:8025','-e','MAIL_SENDER=noreply@city.example','-e','MAIL_SMTP_ADDR=mail.city.example:1025','-e','MAIL_SMTP_USERNAME=authz-regression-user','-e','MAIL_SMTP_PASSWORD=authz-regression-password','golang:1.23']
 commands = [('before.log',['go','test','./cmd/app','-run','^TestMailAcceptanceIsNotRetriedAfterTerminalCommitFailure$','-count=1','-v'])] if os.environ.get('REVIEW_PHASE') == 'before' else [('postgresql-full-test.log',['go','test','./...','-count=1','-v']),('postgresql-race-test.log',['go','test','-race','./...','-count=1','-v'])]
 for filename,command in commands:
  started=time.monotonic()
  with (root/filename).open('w') as log:r=subprocess.run(prefix+command,stdout=log,stderr=subprocess.STDOUT,timeout=600)
  lines=(root/filename).read_text().splitlines();row={'log':filename,'command':command,'exit_code':r.returncode,'seconds':round(time.monotonic()-started,3),'pass_count':sum(line.startswith('--- PASS:') for line in lines),'skipped':[line for line in lines if line.startswith('--- SKIP:')],'failed':[line for line in lines if line.startswith('--- FAIL:')],'sha256':hashlib.sha256((root/filename).read_bytes()).hexdigest()};results.append(row);print(json.dumps(row),flush=True)
  if r.returncode:raise RuntimeError('Go validation failed; log preserved')
finally:
 subprocess.run(['docker','rm','-f',test],capture_output=True)
 for kind,value in reversed(created):
  command=['docker','rm','-f',value] if kind=='container' else ['docker',kind,'rm',value]
  r=subprocess.run(command,capture_output=True,text=True,timeout=60);cleanup.append({'kind':kind,'name':value,'exit_code':r.returncode})
 (root/(os.environ.get('REVIEW_PHASE','after')+'-validation.json')).write_text(json.dumps({'results':results,'cleanup':cleanup},indent=2)+'\n')
