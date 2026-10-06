"""Run a fault case on an independently owned build of the current candidate."""
import hashlib,importlib.util,json,os,shutil,signal,subprocess,sys,tempfile,threading,time,urllib.error
from pathlib import Path
HERE=Path(__file__).parent
sys.path.insert(0,str(HERE.parents[1]/'foundation/sys-body'))
import evaluate
import identity_driver as identity
from fault_provider import FaultProvider

def digest_tree(candidate):
 rows=[]
 for path in sorted(candidate.rglob('*')):
  if path.is_file() and '.git' not in path.parts and path.name!='.DS_Store':rows.append([str(path.relative_to(candidate)),hashlib.sha256(path.read_bytes()).hexdigest()])
 return hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest(),rows

def run(candidate,output,variants=('invalid-signature','invalid-issuer','expired')):
 output.mkdir(parents=True,exist_ok=True)
 # Build an immutable snapshot of the exact current source. Reject a concurrent
 # source edit during capture rather than attributing an image to a stale hash.
 captured_hash,_=digest_tree(candidate)
 snapshot=tempfile.TemporaryDirectory(prefix='owned-candidate-source-')
 original_candidate=candidate;candidate=Path(snapshot.name)/'candidate'
 shutil.copytree(original_candidate,candidate,symlinks=True,ignore=shutil.ignore_patterns('.git','.DS_Store'))
 source_hash,source_manifest=digest_tree(candidate)
 if source_hash!=captured_hash or digest_tree(original_candidate)[0]!=captured_hash:
  snapshot.cleanup();raise identity.IdentityBlocked('candidate source changed while capturing owned build snapshot')
 report={'schema':'real-owned-oidc-faults-v1','candidate_source_sha256':source_hash,'source_manifest':source_manifest,'variants':{},'http':[]}
 prior=dict(os.environ);client=compose=network=env=fixture=None;provider=None
 os.environ.update(WORKFLOW_OAUTH_TOKEN_URL='http://127.0.0.1:1/token',WORKFLOW_API_BASE_URL='http://127.0.0.1:1',WORKFLOW_CLIENT_ID='isolated039',WORKFLOW_CLIENT_SECRET='isolated039-secret',SCHEDULER_TICK_SECONDS='1',BENCHMARK_NOW='')
 original_browser=identity.external.browser_request
 original_request=evaluate.Client.request
 original_cleanup=evaluate.cleanup;original_command=evaluate.command
 import runtime_fixture
 original_services_run=runtime_fixture.subprocess
 previous_alarm=signal.getsignal(signal.SIGALRM);previous_terminate=signal.getsignal(signal.SIGTERM);previous_timer=signal.getitimer(signal.ITIMER_REAL)
 startup={};cleanup_failures=[];deadline=time.monotonic()+90
 class OwnedBudgetAbort(BaseException):pass
 def save_startup(phase):
  startup['phase']=phase
  (output/'startup-state.json').write_text(json.dumps({'phase':phase,'network':startup.get('network'),'project':startup.get('project'),'pid':os.getpid()}))
 def bounded_cleanup(compose,network,env,fixture=None):
  commands=[]
  if compose:commands.append(compose+['down','--volumes','--remove-orphans'])
  if fixture:commands.append(fixture['services_compose']+['down','--volumes','--remove-orphans'])
  for command in commands:
   try:
    completed=subprocess.run(command,env=env,capture_output=True,timeout=12)
    if completed.returncode:cleanup_failures.append('cleanup command exit '+str(completed.returncode))
   except subprocess.TimeoutExpired:cleanup_failures.append('cleanup command exceeded 12 seconds')
  if network:
   inspection=subprocess.run(['docker','network','inspect',network],capture_output=True,timeout=5)
   if inspection.returncode==0:
    try:
     result=subprocess.run(['docker','network','rm',network],capture_output=True,timeout=7)
     if result.returncode:cleanup_failures.append('network cleanup exit '+str(result.returncode))
    except subprocess.TimeoutExpired:cleanup_failures.append('network cleanup exceeded 7 seconds')
  if fixture:
   import shutil
   shutil.rmtree(fixture['fixture_root'],ignore_errors=True)
  if cleanup_failures:raise AssertionError('owned fixture bounded cleanup failed')
 def observe_command(args,env=None,timeout=300):
  if args[:3]==['docker','network','create']:
   startup['network']=args[3];save_startup('network-create')
  if args[:2]==['docker','compose'] and 'up' in args:
   startup['compose']=args[:args.index('up')];startup['env']=env
   save_startup('application-up')
  remaining=deadline-time.monotonic()
  if remaining<=0:raise OwnedBudgetAbort('owned OIDC fixture total observation budget exhausted')
  return original_command(args,env=env,timeout=min(timeout,remaining))
 def services_run(args,**kwargs):
  if isinstance(args,list) and args[:2]==['docker','compose'] and 'up' in args:
   prefix=args[:args.index('up')];project=prefix[prefix.index('--project-name')+1]
   configuration=Path(prefix[prefix.index('-f')+1])
   startup['project']=project.removesuffix('-city')
   startup['env']=kwargs.get('env');startup['fixture']={'services_compose':prefix,'fixture_root':configuration.parent}
   save_startup('provider-up')
  # stop_services cleanup gets its own small independent budget.
  cleanup=isinstance(args,list) and 'down' in args
  remaining=12 if cleanup else deadline-time.monotonic()
  if remaining<=0:raise OwnedBudgetAbort('owned provider startup observation budget exhausted')
  kwargs['timeout']=min(kwargs.get('timeout',remaining),remaining)
  result=subprocess.run(args,**kwargs)
  if isinstance(args,list) and 'up' in args:save_startup('provider-readiness')
  return result
 def observation_timeout(signum,frame):
  raise OwnedBudgetAbort('owned OIDC fixture interrupted or exceeded 90-second total observation budget')
 import types
 runtime_fixture.subprocess=types.SimpleNamespace(run=services_run)
 evaluate.cleanup=bounded_cleanup;evaluate.command=observe_command
 signal.signal(signal.SIGALRM,observation_timeout);signal.signal(signal.SIGTERM,observation_timeout);signal.setitimer(signal.ITIMER_REAL,90)
 def client_request(c,*args,**kwargs):
  try:result=original_request(c,*args,**kwargs)
  except OSError as error:raise urllib.error.URLError(error)
  report['http'].append({'surface':'product','method':args[0],'path':args[1].split('?')[0],'status':result[0],'response_sha256':hashlib.sha256(json.dumps(result[1],sort_keys=True).encode()).hexdigest()})
  return result
 def observed_browser(c,request):
  r=original_browser(c,request)
  report['http'].append({'surface':'browser','method':request.get_method(),'origin':request.host,'path':__import__('urllib.parse',fromlist=['urlsplit']).urlsplit(request.full_url).path,'status':r[0],'response_sha256':hashlib.sha256(r[1]).hexdigest()})
  return r
 identity.external.browser_request=observed_browser;evaluate.Client.request=client_request
 try:
  client,compose,network,env,fixture=evaluate.launch(candidate)
  realm=json.loads((fixture['fixture_root']/'realm/city311-realm.json').read_text())
  provider=FaultProvider(realm,client.url,output);threading.Thread(target=provider.serve_forever,daemon=True).start()
  client_secret=next(c['secret'] for c in realm['clients'] if c['clientId']==env['OIDC_CLIENT_ID'])
  override=output/'private-fault-compose.json'
  override.write_text(json.dumps({'services':{'application':{'environment':{'OIDC_ISSUER_URL':provider.issuer,'OIDC_CLIENT_SECRET':client_secret},'extra_hosts':['identity.city.example:host-gateway']}}}));os.chmod(override,0o600)
  active_compose=compose+['-f',str(override)]
  subprocess.run(active_compose+['up','-d','--force-recreate','application'],env=env,capture_output=True,check=True,timeout=90)
  deadline=time.monotonic()+30
  while True:
   try:
    if client.request('GET','/healthz')[0]==200:break
   except (OSError,urllib.error.URLError):pass
   if time.monotonic()>deadline:raise AssertionError('owned fault deployment health unavailable')
   time.sleep(.2)
  context={**fixture,'fixture_root':str(fixture['fixture_root']),'network':network,'network_project':compose[3],'identity_origin':provider.issuer.rsplit('/realms/',1)[0],'env':{**env,'OIDC_ISSUER_URL':provider.issuer,'OIDC_CLIENT_SECRET':client_secret}}
  context_path=output/'private-context.json';context_path.write_text(json.dumps(context));os.chmod(context_path,0o600)
  token_module=Path(evaluate.HERE).parents[1]/'provision_identity_tokens.py'
  spec=importlib.util.spec_from_file_location('fault_records_tokens',token_module);tokens=importlib.util.module_from_spec(spec);spec.loader.exec_module(tokens)
  import socket
  resolver=socket.getaddrinfo;socket.getaddrinfo=lambda host,*a,**kw:resolver('127.0.0.1' if host=='identity.city.example' else host,*a,**kw)
  try:issued=tokens.issue_tokens(provider.issuer,fixture['fixture_root']/'realm/city311-realm.json',output)
  finally:socket.getaddrinfo=resolver
  token_file=issued['valid']['file']
  identity.account_ids(client.url,token_file,page_size=1,observer=report['http'].append)
  positive,result=identity.login(client.url,context_path)
  assert result[0]==200 and result[1].get('actor_id'),'legal standard provider baseline failed'
  assert positive.request('GET','/api/v1/account/profile')[0]==200
  independent,second=identity.login(client.url,context_path)
  assert second[0]==200 and second[1]['actor_id']==result[1]['actor_id'],'legal provider repeat identity failed'
  report['baseline']={'callback_status':result[0],'profile_status':200,'actor_id':result[1]['actor_id'],'repeat_actor_id':second[1]['actor_id']}
  for variant in variants:
   if variant not in ('invalid-signature','invalid-issuer','expired'):raise ValueError('unsupported owned fault variant')
   before=identity.account_ids(client.url,token_file,observer=report['http'].append)
   provider.variant=variant
   negative,outcome=identity.login(client.url,context_path)
   assert outcome[0]==401,(variant,'authentication failure required',outcome[0])
   profile_status=negative.request('GET','/api/v1/account/profile')[0]
   assert profile_status==401,(variant,'negative browser authenticated')
   assert not any(c.name=='city311_session' and not c.is_expired() for c in negative.jar),(variant,'session cookie issued')
   after=identity.account_ids(client.url,token_file,observer=report['http'].append)
   assert before==after,(variant,'persisted account set changed')
   report['variants'][variant]={'callback_status':outcome[0],'profile_status':profile_status,'authentication_credential_issued':False,'account_ids_before':before,'account_ids_after':after,'asserted_account_set_unchanged':True}
  provider.variant='valid'
  final,outcome=identity.login(client.url,context_path)
  assert outcome[0]==200 and outcome[1]['actor_id']==result[1]['actor_id'],'baseline not usable after fault variants'
  report['positive_after_faults']=True;report['provider_http']=provider.observations;report['signed_jwt_proofs']=provider.id_tokens
  report['candidate_built_image']=subprocess.run(compose+['images','-q','application'],env=env,capture_output=True,text=True,check=True,timeout=10).stdout.strip()
  return report
 except OwnedBudgetAbort as error:
  report['observation_aborted']=str(error)
  raise identity.IdentityBlocked(str(error))
 finally:
  signal.setitimer(signal.ITIMER_REAL,0)
  identity.external.browser_request=original_browser;evaluate.Client.request=original_request
  if provider:provider.shutdown();provider.server_close()
  cleanup_error=None
  owned_compose=compose or startup.get('compose');owned_network=network or startup.get('network');owned_env=env or startup.get('env');owned_fixture=fixture or startup.get('fixture')
  if owned_compose or owned_network or owned_fixture:
   try:evaluate.cleanup(owned_compose,owned_network,owned_env,owned_fixture)
   except Exception as error:cleanup_error=type(error).__name__
  os.environ.clear();os.environ.update(prior)
  evaluate.cleanup=original_cleanup;evaluate.command=original_command;runtime_fixture.subprocess=original_services_run
  signal.signal(signal.SIGALRM,previous_alarm);signal.signal(signal.SIGTERM,previous_terminate);signal.setitimer(signal.ITIMER_REAL,*previous_timer)
  report['cleanup_completed']=cleanup_error is None and not cleanup_failures
  if cleanup_error or cleanup_failures:report['cleanup_error']=cleanup_error or '; '.join(cleanup_failures)
  (output/'result.json').write_text(json.dumps(report,indent=2))
  # Private launch/token capabilities must not remain in shareable evidence.
  for name in ('private-context.json','private-fault-compose.json','records-office-valid.token','records-office-missing_scope.token'):
   (output/name).unlink(missing_ok=True)
  snapshot.cleanup()
  if cleanup_error or cleanup_failures:raise AssertionError('owned fault fixture cleanup failed')

def run_case(context,condition):
 candidate=context.get('candidate') or context.get('candidate_dir')
 if not candidate:raise identity.IdentityBlocked('actual current candidate tree required for owned fault deployment')
 if not (context.get('evidence_dir') or context.get('work_dir')):raise identity.IdentityBlocked('owned observation output required')
 output=Path(context.get('evidence_dir') or context['work_dir'])/'identity-faults'/condition
 output.mkdir(parents=True,exist_ok=True)
 # Runtime capabilities stay private. Only the explicitly constructed safe
 # observation report is copied to shareable evidence, even on assertion failure.
 with tempfile.TemporaryDirectory(prefix='owned-oidc-private-') as private:
  location=Path(private)
  try:
   report=run(Path(candidate),location,(condition,))
   identity.check(isinstance(report,dict) and report.get('cleanup_completed') is True and not report.get('cleanup_error'),'owned fault fixture cleanup not confirmed')
   return report
  finally:
   result=location/'result.json'
   if result.is_file():
    data=json.loads(result.read_text())
    allowed={'schema','candidate_source_sha256','source_manifest','variants','http','baseline','positive_after_faults','provider_http','signed_jwt_proofs','candidate_built_image','cleanup_completed','cleanup_error','observation_aborted'}
    (output/'result.json').write_text(json.dumps({key:value for key,value in data.items() if key in allowed},indent=2))
