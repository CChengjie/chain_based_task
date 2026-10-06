import json,sys,os,time,datetime,argparse,hashlib,secrets,subprocess,tempfile,signal
from pathlib import Path
parser=argparse.ArgumentParser(description='Real federated idle/absolute session deployment verification')
parser.add_argument('--candidate',type=Path,required=True)
parser.add_argument('--runtime-root',type=Path,default=Path(__file__).resolve().parents[2])
parser.add_argument('--output',type=Path,required=True)
parser.add_argument('--boundary',choices=['idle','absolute','all'],default='all')
args=parser.parse_args()
root=args.runtime_root.resolve()
args.output.parent.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root));sys.path.insert(0,str(root/'foundation/sys-body'));sys.path.insert(0,str(root/'late/fed_rpt'))
from rfc3339 import parse_rfc3339
import evaluate,identity_driver
UTC=datetime.timezone.utc
initial=datetime.datetime.now(UTC).replace(microsecond=0)+datetime.timedelta(days=1)
os.environ['BENCHMARK_NOW']=initial.isoformat().replace('+00:00','Z')
os.environ.update(WORKFLOW_OAUTH_TOKEN_URL='http://object:8080/oauth/token',WORKFLOW_API_BASE_URL='http://object:8080',WORKFLOW_CLIENT_ID='city311-workflows',WORKFLOW_CLIENT_SECRET='owned-session-clock-fixture',SCHEDULER_TICK_SECONDS='60')
candidate=args.candidate.resolve()
digest=hashlib.sha256()
for source in sorted(list((candidate/'cmd/app').glob('*.go'))+[candidate/'go.mod',candidate/'go.sum',candidate/'Dockerfile',candidate/'docker-compose.yml']):
 digest.update(str(source.relative_to(candidate)).encode()+b'\0'+source.read_bytes()+b'\0')
source_sha256=digest.hexdigest()
# Complete lawful launch inputs for the current cumulative candidate. Identity
# secrets come from the actual owned imported realm, never from product claims.
deadline=time.monotonic()+270
class OwnedSessionInterrupted(BaseException):
 pass
def terminated(signum,frame):raise OwnedSessionInterrupted('owned session verification interrupted; cleanup required')
signal.signal(signal.SIGTERM,terminated)
original_launch=evaluate.launch
original_command=evaluate.command
def command(args,env=None,timeout=300):
 remaining=deadline-time.monotonic()
 if remaining<=0:raise RuntimeError('owned session verification exceeded total observation budget')
 try:return original_command(args,env=env,timeout=min(timeout,remaining))
 except subprocess.TimeoutExpired:raise RuntimeError('owned operation exceeded bounded timeout') from None
 except subprocess.CalledProcessError:raise RuntimeError('owned operation returned non-zero status') from None
evaluate.command=command
# SYS helper compatibility: launch chooses its own project/network and fixture.
# Fix only the private launch env handed to compose, not the candidate source.
def compose_command(args,env=None,timeout=300):
 if env is not None and 'compose' in args:
  env.update(WORKFLOW_OAUTH_TOKEN_URL=os.environ['WORKFLOW_OAUTH_TOKEN_URL'],WORKFLOW_API_BASE_URL=os.environ['WORKFLOW_API_BASE_URL'],WORKFLOW_CLIENT_ID=os.environ['WORKFLOW_CLIENT_ID'],WORKFLOW_CLIENT_SECRET=os.environ['WORKFLOW_CLIENT_SECRET'],SCHEDULER_TICK_SECONDS=os.environ['SCHEDULER_TICK_SECONDS'])
  realm=json.loads((evaluate.EPISODE/'runtime/identity/city311-realm.json').read_text())
  env['OIDC_CLIENT_SECRET']=next(c['secret'] for c in realm['clients'] if c['clientId']==env['OIDC_CLIENT_ID'])
 return command(args,env=env,timeout=timeout)
evaluate.command=compose_command
cleanup_receipts=[]
def cleanup(co,net,en,fi=None):
 import re,shutil
 project=co[co.index('--project-name')+1]
 if not re.fullmatch(r'sys-pilot-[0-9a-f]{8}',project) or net!='sys-pilot-net-'+project[len('sys-pilot-'):]:raise RuntimeError('owned deployment identity mismatch')
 if fi:
  services=fi['services_compose'];fixture_root=Path(fi['fixture_root']).resolve()
  if services[services.index('--project-name')+1]!=project+'-city' or not fixture_root.name.startswith('sys-city-runtime-') or Path(services[services.index('-f')+1]).resolve().parent!=fixture_root:raise RuntimeError('owned fixture identity mismatch')
 started=time.monotonic();cleanup_deadline=started+85;failures=[];steps=[];remaining_resources={}
 def invoke(argv,label,budget=5,check=True):
  remaining=cleanup_deadline-time.monotonic()
  if remaining<=0:
   failures.append(label+' cleanup budget exhausted');steps.append({'operation':label,'status':'TIMEOUT'});return None
  try:
   result=subprocess.run(argv,env=en,capture_output=True,text=True,timeout=min(budget,remaining))
   steps.append({'operation':label,'status':'PASS' if result.returncode==0 else 'NONZERO'})
   if check and result.returncode:failures.append(label+' returned non-zero')
   return result
  except Exception:
   failures.append(label+' bounded operation failed');steps.append({'operation':label,'status':'ERROR'});return None
 invoke(co+['down','--volumes','--remove-orphans'],'application-down',45)
 if fi:invoke(fi['services_compose']+['down','--volumes','--remove-orphans'],'provider-down',30)
 # A legacy helper may already have removed its private compose file. Scope any
 # rescue removal to actual resources carrying this exact generated project label.
 for owned in (project,project+'-city'):
  for kind,query,remove in [('containers',['docker','ps','-aq'],['docker','rm','-f']),('volumes',['docker','volume','ls','-q'],['docker','volume','rm'])]:
   found=invoke(query+['--filter','label=com.docker.compose.project='+owned],owned+'-'+kind+'-before',3)
   if found is not None and found.returncode==0 and found.stdout.split():invoke(remove+found.stdout.split(),owned+'-'+kind+'-rescue',5)
   actual=invoke(query+['--filter','label=com.docker.compose.project='+owned],owned+'-'+kind+'-after',3)
   count=len(actual.stdout.split()) if actual is not None and actual.returncode==0 else None
   remaining_resources[owned+'-'+kind]=count
   if count is None or count!=0:failures.append(owned+' '+kind+' residue or unavailable verification')
 invoke(['docker','network','rm',net],'network-remove',10,check=False)
 actual=invoke(['docker','network','inspect',net],'network-after',3,check=False)
 absent=actual is not None and actual.returncode!=0 and 'not found' in actual.stderr.lower() and net in actual.stderr
 remaining_resources['network_present']=False if absent else True if actual is not None and actual.returncode==0 else None
 if not absent:failures.append('network residue or unavailable verification')
 # Keep private provider configuration when cleanup is uncertain; never copy its
 # credential-bearing command output into public evaluation evidence.
 if fi and not failures:shutil.rmtree(fixture_root,ignore_errors=True)
 receipt={'status':'FAIL' if failures else 'PASS','elapsed_seconds':time.monotonic()-started,'budget_seconds':85,'steps':steps,'remaining_resources':remaining_resources}
 cleanup_receipts.append(receipt)
 if failures:raise RuntimeError('; '.join(failures))
evaluate.cleanup=cleanup
# The legacy helpers catch Exception for readiness retries. A dedicated
# BaseException interrupt escapes them; register partial resources before their
# launch returns so that interruption during provider/app readiness still cleans.
import runtime_fixture
partial_launch=None
original_start_services=runtime_fixture.start_services
def tracked_start_services(episode,network,env,project,port_picker):
 global partial_launch
 if not project.startswith('sys-pilot-') or network!='sys-pilot-net-'+project[len('sys-pilot-'):]:raise RuntimeError('owned launch identity mismatch')
 co=['docker','compose','--project-name',project,'--env-file',str(episode/'runtime/compose.env'),'-f',str(candidate/'docker-compose.yml')]
 partial_launch={'compose':co,'network':network,'env':env,'fixture':None}
 original_run=subprocess.run
 def tracked_run(argv,*positional,**kwargs):
  if isinstance(argv,list) and '--project-name' in argv and argv[argv.index('--project-name')+1]==project+'-city' and '-f' in argv and 'up' in argv:
   configuration=Path(argv[argv.index('-f')+1]).resolve()
   if not configuration.parent.name.startswith('sys-city-runtime-'):raise RuntimeError('owned fixture directory identity mismatch')
   partial_launch['fixture']={'services_compose':argv[:argv.index('up')],'fixture_root':configuration.parent}
  return original_run(argv,*positional,**kwargs)
 subprocess.run=tracked_run
 try:
  fixture=original_start_services(episode,network,env,project,port_picker)
  partial_launch['fixture']=fixture
  return fixture
 finally:subprocess.run=original_run
runtime_fixture.start_services=tracked_start_services
client=compose=network=env=fixture=None
ready_wall=None
issue_bounds=None
last_activity=None
results={'method':'real supplied Keycloak Code+PKCE; actual retained PostgreSQL app recreation and public API responses','cases':[],'candidate_source_sha256':source_sha256,'boundary':args.boundary}
def utc(s):
 # Docker StartedAt has RFC3339 nanoseconds; Python 3.9 fromisoformat only
 # accepts microseconds. Floor the launch anchor via the shared strict parser:
 # subtracting a floored anchor makes the elapsed upper bound conservative.
 # Driver-generated BENCHMARK_NOW has at most six digits, so its base is exact.
 return parse_rfc3339(s).astimezone(UTC)
def ready():
 global ready_wall
 deadline=time.monotonic()+60
 while time.monotonic()<deadline:
  try:
   if client.request('GET','/readyz')[0]==200:
    ready_wall=datetime.datetime.now(UTC);return
  except Exception:pass
  time.sleep(.2)
 raise RuntimeError('owned application readiness timeout')
def container():return evaluate.command(compose+['ps','-q','application'],env=env,timeout=10).strip()
def observed():
 started=utc(evaluate.command(['docker','inspect','--format','{{.State.StartedAt}}',container()],timeout=10).strip())
 return utc(env['BENCHMARK_NOW'])+(datetime.datetime.now(UTC)-started)
def bounds():
 upper=observed();lower=utc(env['BENCHMARK_NOW'])+(datetime.datetime.now(UTC)-ready_wall)
 return lower,upper
def advance_to(target):
 assert target>observed(),'clock advancement must be positive'
 env['BENCHMARK_NOW']=target.isoformat().replace('+00:00','Z')
 evaluate.command(compose+['up','-d','--no-deps','--force-recreate','application'],env=env,timeout=60)
 ready()
def check_session(c,expected,label):
 global last_activity
 lower=bounds()[0]
 status,body,_=c.request('GET','/api/v1/account/profile')
 upper=bounds()[1]
 if expected==200:
  assert (upper-last_activity[0]).total_seconds()<1800,'activity interval upper bound exceeds idle threshold'
  assert (upper-issue_bounds[0]).total_seconds()<28800,'positive absolute upper bound exceeds 8h'
 elif label.startswith('idle'):
  assert (lower-last_activity[1]).total_seconds()>=1800,'negative idle lower bound below 30m'
 else:
  assert (lower-issue_bounds[1]).total_seconds()>=28800,'negative absolute lower bound below 8h'
 assert status==expected,(label,status)
 results['cases'].append({'label':label,'status':status,'expected':expected,'clock_lower':lower.isoformat(),'clock_upper':upper.isoformat(),'since_issue_seconds_range':[(lower-issue_bounds[1]).total_seconds(),(upper-issue_bounds[0]).total_seconds()],'since_last_activity_seconds_range':[(lower-last_activity[1]).total_seconds(),(upper-last_activity[0]).total_seconds()]})
 if expected==200:last_activity=(lower,upper)
def signed():
 global issue_bounds,last_activity
 before=bounds()[0];c,r=identity_driver.login(client.url,path);after=bounds()[1]
 assert r[0]==200 and any(x.name=='city311_session' for x in c.jar),'real signed session missing'
 issue_bounds=(before,after);last_activity=issue_bounds
 results.setdefault('signed_login_clock_bounds',[]).append([before.isoformat(),after.isoformat()])
 return c,before,after
try:
 client,compose,network,env,fixture=evaluate.launch(candidate)
 results['owned_project']=compose[3];results['owned_network']=network
 assert env['BENCHMARK_NOW']==os.environ['BENCHMARK_NOW']
 ready_wall=datetime.datetime.now(UTC)
 context={**fixture,'fixture_root':str(fixture['fixture_root']),'env':env,'network':network,'network_project':compose[3],'ownership_kind':'sys-pilot'}
 private_context=tempfile.TemporaryDirectory(prefix='fed-session-context-')
 path=Path(private_context.name)/'context.json';path.write_text(json.dumps(context));os.chmod(path,0o600)
 pg_before=evaluate.command(compose+['ps','-q','postgresql'],env=env,timeout=10).strip()
 print(json.dumps({'deployment':'ready','base':client.url}),flush=True)
 if args.boundary in ('idle','all'):
  c,lo,hi=signed();advance_to(lo+datetime.timedelta(seconds=1790));check_session(c,200,'idle below 30m with 10s observation margin')
  c,lo,hi=signed();advance_to(hi+datetime.timedelta(seconds=1805));check_session(c,401,'idle above 30m with 5s observation margin')
 if args.boundary in ('absolute','all'):
  c,lo,hi=signed()
  for i  in range(1,32):
   advance_to(lo+datetime.timedelta(seconds=900*i));check_session(c,200,'active 15m interval '+str(i))
  advance_to(lo+datetime.timedelta(seconds=28700));check_session(c,200,'absolute below 8h with 100s margin and continuing activity')
  advance_to(hi+datetime.timedelta(seconds=28900));check_session(c,401,'absolute above 8h with 100s margin despite continuing activity')
 assert evaluate.command(compose+['ps','-q','postgresql'],env=env,timeout=10).strip()==pg_before,'PostgreSQL replaced'
 results['status']='PASS';results['postgresql_retained']=True
except (Exception,OwnedSessionInterrupted) as e:
 results['status']='FAIL';results['reason']=str(e)
finally:
 signal.signal(signal.SIGTERM,signal.SIG_IGN)
 if compose is None and partial_launch is not None:
  compose=partial_launch['compose'];network=partial_launch['network'];env=partial_launch['env'];fixture=partial_launch['fixture']
 if compose:
  try:cleanup(compose,network,env,fixture)
  except Exception as e:results['status']='FAIL';results['cleanup_failure']=str(e)
 if 'private_context' in globals():private_context.cleanup()
 results['cleanup']='owned isolated launch cleanup verified' if cleanup_receipts and all(r['status']=='PASS' for r in cleanup_receipts) else 'owned isolated launch cleanup failed or unavailable'
 results['cleanup_evidence']=cleanup_receipts
 if any(r['status']!='PASS' for r in cleanup_receipts):results['status']='FAIL'
 args.output.write_text(json.dumps(results,indent=2))
 print(json.dumps(results),flush=True)

raise SystemExit(0 if results['status']=='PASS' else 1)
