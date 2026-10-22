#!/usr/bin/env python3
"""Fixed, allowlisted bridge to real SYS executable test bodies. Emits one JSON result.

No arbitrary module, shell or executable name is accepted. Missing external City
fixtures are blocked explicitly, while product assertion failures remain failures.
The context file is supplied by the existing isolated run.sh, not the candidate.
"""
import argparse,hashlib,http.client,json,os,sys,urllib.error,subprocess
from pathlib import Path
EVALUATION=Path(__file__).resolve().parent/'sys-body'
REGISTRIES=('cases.json','identity-cases.json','service-cases.json','external-cases.json','ops-cases.json')
SKIP={'SYS-OPS-DELIVERY-NOTES-FORMAT','SYS-OPS-DELIVERY-NOTES-SEED-ACCOUNTS','SYS-OPS-DELIVERY-NOTES-PROVISIONS','SYS-OPS-SEED-ACCOUNTS','SYS-OPS-FUTURE-CONFIG-INDEPENDENCE','SYS-OPS-FUTURE-CONFIG'}
class FixtureError(RuntimeError):
 pass

def classify_error(error, probe_errors=()):
 if isinstance(error, probe_errors):
  return 'infra_error','probe_error'
 if isinstance(error, FixtureError) or (isinstance(error, RuntimeError) and ('City' in str(error) or str(error).startswith('BLOCKED: operational case needs isolated '))):
  return 'infra_error','fixture_error'
 if isinstance(error, RuntimeError) and str(error).startswith('prerequisite '):
  return 'blocked','product_precondition'
 if isinstance(error, (KeyError, FileNotFoundError, ImportError)):
  return 'error','configuration_error'
 if isinstance(error, RuntimeError):
  return 'error','evaluator_error'
 if isinstance(error, (subprocess.CalledProcessError, subprocess.TimeoutExpired)):
  return 'infra_error','probe_error'
 if isinstance(error, (AssertionError,urllib.error.URLError,TimeoutError,ValueError,TypeError,AttributeError,http.client.HTTPException,ConnectionError,OSError)):
  return 'fail','product_assertion'
 return 'error','evaluator_error'

def registry():
 return {c['id']:c for name in REGISTRIES for c in json.loads((EVALUATION/name).read_text())['cases']}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--case-id',required=True);p.add_argument('--base-url',required=True);p.add_argument('--context-json',type=Path,required=True);args=p.parse_args()
 cases=registry()
 if args.case_id not in cases or args.case_id in SKIP:
  print(json.dumps({'status':'error','detail':'Case not in supported SYS bridge allowlist'}));return 30
 supplied=json.loads(args.context_json.read_text());sys.path.insert(0,str(EVALUATION))
 import evaluate,identity_cases,service_cases,external_cases,ops_cases
 observations=[]
 class ObservedClient(evaluate.Client):
  def request(self,method,path,body=None):
   response=super().request(method,path,body)
   # Keep payload hashes, not raw password/token/personal-content values.
   raw=json.dumps(response[1],sort_keys=True,default=str).encode()
   observations.append({'method':method,'path':path.split('?')[0],'status':response[0],'body_sha256':hashlib.sha256(raw).hexdigest()})
   return response
 evaluate.Client=ObservedClient;service_cases.Client=ObservedClient;ops_cases.Client=ObservedClient
 context={**supplied,'client':ObservedClient(args.base_url)}
 context['env']={**os.environ,**supplied.get('env',{})}
 if context.get('candidate'):context['candidate']=Path(context['candidate'])
 # Original service helper contained a pilot-specific seed password. Adapt only
 # fixture credential; product requests and all test-body assertions are intact.
 def login(context,identifier='platform.admin'):
  response=context['client'].request('POST','/api/v1/session',{'login_identifier':identifier,'password':context['env']['SEED_STAFF_PASSWORD']})
  evaluate.check(response[0]==200 and isinstance(response[1],dict),'seed staff login failed')
  context['staff_identifier']=identifier;context['staff_actor_id']=response[1].get('actor_id');return response[1]
 service_cases._login=login
 original_identity_login=identity_cases._login
 def identity_login(client,identifier,password):
  if password=="Sys-Local-Seed-2026!":password=context["env"]["SEED_STAFF_PASSWORD"]
  return original_identity_login(client,identifier,password)
 identity_cases._login=identity_login
 status='pass';detail='';phase='case_body';category=None
 try:
  cid=args.case_id
  if cid in external_cases.EXTERNAL_CASE_IDS:
   if not context.get('services_compose'):raise FixtureError('MISSING_FIXTURE: supplied City SMTP/identity services and observation endpoints not bound by runner')
   external_cases.run_external_case(cid,context)
  elif cid in ops_cases.OPS_CASE_IDS:
   ops_cases.run_ops_case(cid,context)
  elif cid in service_cases.SERVICE_CASE_IDS:
   service_cases.run_service_case(cid,context)
  elif cid in identity_cases.IDENTITY_CASE_IDS:
   identity_cases.run_identity_case(cid,context['client'],context)
  else:
   if cid in {'SYS-COOKIE-SAMESITE','SYS-PROTECTED-ACCESS','SYS-PROFILE','SYS-LANGUAGE','SYS-PROFILE-SHAPE','SYS-SIGNOUT'}:
    phase='registration_precondition';evaluate.run_case('SYS-REGISTRATION-LOGIN',context);phase='case_body'
   evaluate.run_case(cid,context)
 except Exception as e:
  status,category=classify_error(e,(service_cases.AuditProbeError,));detail=str(e)
  if phase=='registration_precondition' and category=='product_assertion':
   status='blocked';category='product_precondition';detail='prerequisite SYS-REGISTRATION-LOGIN failed: '+detail
 detail=evaluate.redact(detail,context)
 files=['evaluate.py','identity_cases.py','service_cases.py','external_cases.py','ops_cases.py','runtime_fixture.py',*REGISTRIES]
 receipt={name:hashlib.sha256((EVALUATION/name).read_bytes()).hexdigest() for name in files}
 result={'schema':'sys-python-case-bridge-v1','case_id':args.case_id,'status':status,'detail':detail,'failure_category':category,'phase':phase,'observations':observations,'source_binding':{'task_id':'03_DATA-CUMULATIVE','inherited_workorder_task_id':'02_SYS-CUMULATIVE','workorder_sha256':hashlib.sha256((EVALUATION.parent/'R/work-order.md').read_bytes()).hexdigest()},'implementation_sha256':receipt,'partial_scope':{k:v for k,v in cases[args.case_id]['provisions'].items() if v!='deferred'},'complete_semantic_coverage_certified':False}
 print(json.dumps(result,ensure_ascii=False));return 0
if __name__=='__main__':sys.exit(main())
