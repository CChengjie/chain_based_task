#!/usr/bin/env python3
"""Regression checks for real startup observation and diagnostic omissions."""
import copy,importlib.util,json,pathlib,re,subprocess,tempfile,unittest
from startup_variant_patch import patch_startup_variants
from diagnostic_selection_patch import patch_diagnostic_selection
from prepare_compose import prepare
from runtime_observation_patch import patch_runtime_observation
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]

class StartupTests(unittest.TestCase):
    def setUp(self):
        self.source=(ROOT/'compressed-chains/04_CMP-CUMULATIVE/evaluation/run.sh').read_text()
        self.patched=patch_diagnostic_selection(patch_startup_variants(self.source))
    def test_owned_networks_match_across_resolved_variants(self):
        original={'networks':{'default':{'name':'test-owned_default'},'city':{'external':True,'name':'city311-city'}},'services':{'application':{'build':'.','networks':{'default':{},'city':{}}}}}
        initial=prepare(copy.deepcopy(original),'test-owned')
        alternate=prepare(copy.deepcopy(original),'test-owned')
        self.assertEqual(initial['networks'],alternate['networks'])
        self.assertFalse(any(n.get('external') for n in alternate['networks'].values()))
        self.assertEqual(initial['networks']['default']['name'],'test-owned-default')
        self.assertEqual(initial['networks']['city']['name'],'test-owned-city')
    def test_fixture_collision_and_idempotence(self):
        config={'networks':{'default':{}},'services':{'application':{'build':'.'}}}
        once=prepare(copy.deepcopy(config),'owned',str(BASE/'workflow_target.py'))
        self.assertEqual(once,prepare(copy.deepcopy(once),'owned',str(BASE/'workflow_target.py')))
        collision=copy.deepcopy(config);collision['services']['cov90-workflow-target']={'image':'candidate'}
        with self.assertRaises(ValueError):prepare(collision,'owned',str(BASE/'workflow_target.py'))
        with self.assertRaises(ValueError):prepare(copy.deepcopy(once),'different-run',str(BASE/'workflow_target.py'))
    def test_runtime_sources_dispatch_and_owned_fixture_only(self):
        source=(ROOT/'compressed-chains/03_DATA-CUMULATIVE/evaluation/run.sh').read_text()
        patched=patch_runtime_observation(self.source,source)
        self.assertIn('|| "$assertion_source_kind" == runtime_services_json',patched)
        self.assertIn('last_static_target="$work_dir/compose-config.raw"',patched)
        query=re.search(r"jq -s --arg project.*?\n      ' \"\$work_dir/runtime-services",patched,re.S).group().split("'",3)[3].rsplit("'",1)[0]
        records=[{'Service':'application'},{'Service':'candidate-extra'},{'Service':'cov90-workflow-target','Labels':{}},{'Service':'cov90-workflow-target','Labels':{'io.srs-bench.evaluator-fixture':'workflow-observer','io.srs-bench.evaluator-project':'owned'}}]
        out=subprocess.check_output(['jq','-s','--arg','project','owned','--argjson','fixture_owned','true',query],input=json.dumps(records),text=True)
        self.assertEqual([r['Service'] for r in json.loads(out)],['application','candidate-extra','cov90-workflow-target'])
    def test_service_control_progress_is_not_transport_error(self):
        source=(ROOT/'compressed-chains/01_FND-CUMULATIVE/evaluation/run.sh').read_text()
        function=re.search(r'^  run_service_control\(\) \{\n.*?^  \}',source,re.M|re.S).group()
        function=function.replace('      last_error=\n    fi\n    last_status="$rc"', '      [[ "$signal_sent" != true ]] || last_error=\n    elif [[ "$rc" -eq 0 ]]; then\n      last_error=\n    fi\n    last_status="$rc"',1)
        with tempfile.TemporaryDirectory() as folder:
            (pathlib.Path(folder)/'requests').mkdir()
            for code in [0,7]:
                script=f"work_dir='{folder}';requests_dir='{folder}/requests';sequence=1;app_service=application;redact(){{ cat; }};compose_run(){{ echo 'Container Stopping Stopped';return {code}; }};"+function+'\nrun_service_control \'{"action":"stop"}\' || :;printf \'%s\' "$last_error"'
                out=subprocess.check_output(['bash','-c',script],text=True)
                self.assertEqual(out,'Container Stopping Stopped' if code else '')
    def test_real_listener_observation_required(self):
        function=re.search(r'^  assert_process\(\) \{\n.*?^  \}',self.patched,re.M|re.S).group()
        prologue='''current_matcher='{}'; record(){ echo "$2"; }; note_failure(){ :; }; last_process_elapsed=1;
'''
        for state,exitcode,listener,expected in [('running',0,'false','FAIL'),('running',0,'true','PASS'),('launch_failed',1,'false','FAIL')]:
            invocation=f'''last_process_state={state};last_process_exit_code={exitcode};last_process_listener_open={listener};assert_process test foundation '{{"matcher":{{"exit":"zero","listener":"open"}}}}' false'''
            out=subprocess.check_output(['bash','-c',prologue+function+'\n'+invocation],text=True).strip()
            self.assertEqual(out,expected)
    def test_all_runners_patch_syntax_and_idempotence(self):
        for task in ['03_DATA-CUMULATIVE','04_CMP-CUMULATIVE','05_AUT-CUMULATIVE']:
            source=(ROOT/'compressed-chains'/task/'evaluation/run.sh').read_text()
            source=patch_runtime_observation(source,(ROOT/'compressed-chains/03_DATA-CUMULATIVE/evaluation/run.sh').read_text())
            text=patch_diagnostic_selection(patch_startup_variants(source,fixture=task.startswith('05')))
            self.assertEqual(text,patch_diagnostic_selection(patch_startup_variants(text,fixture=task.startswith('05'))))
            p=subprocess.run(['bash','-n'],input=text,text=True,capture_output=True)
            self.assertEqual(p.returncode,0,p.stderr)
    def test_omitted_assertions_are_non_applicable_not_evaluated(self):
        query=re.search(r"jq -c --argjson selected.*?\n    ' \"\$CASES_FILE\"",self.patched,re.S).group().split("'",1)[1].rsplit("'",1)[0]
        cases={'cases':[{'id':'chosen','scope':'current','steps':[{'assertions':[{'id':'a'}]}]},{'id':'omitted','scope':'inherited','steps':[{'assertions':[{'id':'b'}]},{'op':'sequence','requests':[{'assertions':[{'id':'c'}]}]}]}]}
        out=subprocess.check_output(['jq','-c','--argjson','selected','["chosen"]',query],input=json.dumps(cases),text=True)
        records=[json.loads(l) for l in out.splitlines()]
        self.assertEqual(len(records),2)
        self.assertEqual({r['assertion_id'] for r in records},{'b','c'})
        self.assertEqual(records[0]['assertion_id'],'b')
        self.assertEqual(records[0]['status'],'NOT_EVALUATED')
        self.assertFalse(records[0]['applicable'])
    def test_unknown_selection_and_release_rejected(self):
        section=self.patched.split("DIAGNOSTIC_CASE_SELECTION=false",1)[1].split('if [[ "$MODE" == validate ]]',1)[0]
        with tempfile.TemporaryDirectory() as folder:
            cases=pathlib.Path(folder)/'cases.json';cases.write_text('{"cases":[{"id":"known"}]}')
            for ids,expected in [('known',0),('unknown',30),('known,known',30),('known,',30)]:
                script=f'''EVAL_CASE_IDS='{ids}';CASES_FILE='{cases}';write_config_error(){{ exit 30; }};DIAGNOSTIC_CASE_SELECTION=false\n'''+section
                p=subprocess.run(['bash','-c',script],capture_output=True)
                self.assertEqual(p.returncode,expected)
        release='MODE=release;EVAL_CASE_IDS=known;early_config_error(){ exit 30; };'+self.patched.split('# coverage90 diagnostic selection',1)[1].split('for command',1)[0].split('\n',1)[1]
        self.assertEqual(subprocess.run(['bash','-c',release],capture_output=True).returncode,30)

if __name__=='__main__':unittest.main()
