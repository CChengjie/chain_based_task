import json,os,pathlib,subprocess,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
CASES=json.loads((ROOT/'config/cases.json').read_text())['cases']
class Hook(unittest.TestCase):
 def run_case(self,case_id='late-web-shell',fail=False,override=False,web=True):
  case=next(c for c in CASES if c['id']==case_id)
  step=case['steps'][0].copy()
  if not web:step['adapter']='runtime/late/fed_rpt/probe.py'
  with tempfile.TemporaryDirectory() as directory:
   work=pathlib.Path(directory);requests=work/'requests';requests.mkdir();evalroot=work/'eval';(evalroot/'runtime').mkdir(parents=True)
   source=(ROOT/'run.sh').read_text();start=source.index('          # WEB adapters use short scenario names;');end=source.index('          if [[ ( "$late_fixture_scenario" == late-rpt-*',start);block=source[start:end]
   helper="import argparse,json,pathlib,sys\np=argparse.ArgumentParser();p.add_argument('--base-url');p.add_argument('--context-json');p.add_argument('--scenario');p.add_argument('--output');a=p.parse_args();ctx=json.loads(pathlib.Path(a.context_json).read_text());assert a.base_url=='http://127.0.0.1:12345';assert a.scenario=="+repr(case_id)+";assert ctx['scenario']==a.scenario;assert ctx['env']['EVAL_PLAYWRIGHT_MODULE']=='/actual/module/index.mjs';assert ctx['env']['PLAYWRIGHT_CHROMIUM_PATH']=='/actual/browser'\n"
   helper+=("print(json.dumps({'fixture_precondition_failure':'real owned precondition failed','coverage_credit':False}));sys.exit(4)" if fail else "pathlib.Path(a.output).write_text(json.dumps({'accounts':{'admin':{'password':'PRIVATE-PROFILE-CANARY'}}}));print(json.dumps({'schema':'web-real-fixture-provenance-v1','observations':[{'path':'/api/v1/session','status':200,'body_sha256':'abc'}],'coverage_credit':False}))")
   (evalroot/'runtime/provision_web_profile.py').write_text(helper)
   (work/'step.json').write_text(json.dumps(step))
   pre="work_dir=$1; requests_dir=$2; EVAL_ROOT=$3; current_case=$4; step=$(cat \"$work_dir/step.json\"); port=12345; sequence=8; candidate_physical=/actual/candidate; project=owned-project; compose_file=/actual/compose; app_service=app; redact_json() { cat; }; redact() { cat; }; clear_late_actual_observations() { :; }; PLAYWRIGHT_MODULE_PATH=/actual/module/index.mjs; PLAYWRIGHT_CHROMIUM_EXECUTABLE=/actual/browser; EVAL_WEB_UI_PROFILE="+('/user/profile' if override else '')+'\n'
   env={k:v for k,v in os.environ.items() if k not in ('EVAL_PLAYWRIGHT_MODULE','PLAYWRIGHT_CHROMIUM_PATH','EVAL_WEB_UI_PROFILE')}
   subprocess.run(['bash','-c',pre+'run_hook() {\n'+block+'\n}\nrun_hook\n','hook',str(work),str(requests),str(evalroot),case_id],check=True,env=env)
   context=json.loads((work/'late-context.json').read_text())
   self.assertEqual(json.loads((work/'step.json').read_text())['scenario'],case['steps'][0]['scenario'])
   if not web:self.assertNotIn('EVAL_PLAYWRIGHT_MODULE',context['env']);self.assertFalse(list(requests.iterdir()));return
   self.assertEqual(context['env']['EVAL_PLAYWRIGHT_MODULE'],'/actual/module/index.mjs')
   self.assertEqual(context['env']['PLAYWRIGHT_CHROMIUM_PATH'],'/actual/browser')
   if override:self.assertFalse(list(requests.iterdir()));self.assertNotIn('web_ui_profile',context)
   elif fail:self.assertEqual(context['fixture_precondition_failure'],'real owned precondition failed');self.assertNotIn('web_ui_profile',context)
   else:
    self.assertEqual(context['web_ui_profile']['accounts']['admin']['password'],'PRIVATE-PROFILE-CANARY')
    self.assertTrue((work/'web-profile-8.json').exists());self.assertNotIn('PRIVATE-PROFILE-CANARY',''.join(p.read_text() for p in requests.iterdir()))
 def test_real_shell_short_scenario_private_profile(self):self.run_case()
 def test_real_publication_full_case_id(self):self.run_case('late-web-brand-publication')
 def test_failure_real_reason_preserved(self):self.run_case(fail=True)
 def test_user_profile_respected(self):self.run_case(override=True)
 def test_non_web_adapter_does_not_prepare_web(self):self.run_case(web=False)
if __name__=='__main__':unittest.main()
