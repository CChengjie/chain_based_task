#!/usr/bin/env python3
"""Run the actual projection validator, including adversarial binding mutations."""
import argparse,copy,json,pathlib,re,subprocess,sys,tempfile,time,unittest
p=argparse.ArgumentParser(add_help=False);p.add_argument('--evaluation');a,left=p.parse_known_args();sys.argv=[sys.argv[0]]+left;E=pathlib.Path(a.evaluation) if a.evaluation else pathlib.Path(__file__).resolve().parents[2]
s=(E/'run.sh').read_text();start=s.index('  jq -e --arg task "$TASK_ID" --arg profile "$PROFILE" --slurpfile cases "$CASES_FILE" --slurpfile manifest "$MANIFEST_FILE"',s.index('validate_config_v5() {'));end=s.index("  ' \"$CONTRACT_EVALUATORS_FILE\" >/dev/null || return 1",start);FILTER=s[start:end].split(" '\n",1)[1]
CASES=json.loads((E/'config/cases.json').read_text());MANIFEST=json.loads((E/'config/manifest.json').read_text());PROJ=json.loads((E/'config/contract-evaluators.json').read_text())
def assertions(case):
 for st in case['steps']:
  for step in st.get('requests',[st]):yield from step.get('assertions',[])
class ProjectionIndex(unittest.TestCase):
 def validate(self,cases=None,projection=None,manifest=None):
  with tempfile.TemporaryDirectory() as tmp:
   d=pathlib.Path(tmp)
   for name,value in [('cases',cases or CASES),('projection',projection or PROJ),('manifest',manifest or MANIFEST)]: (d/(name+'.json')).write_text(json.dumps(value))
   r=subprocess.run(['jq','-e','--arg','task',MANIFEST['task_id'],'--arg','profile',MANIFEST['profile'],'--slurpfile','cases',str(d/'cases.json'),'--slurpfile','manifest',str(d/'manifest.json'),FILTER,str(d/'projection.json')],capture_output=True,text=True,timeout=30)
   return r
 def test_actual_full_package_is_accepted(self):
  started=time.monotonic();r=self.validate();self.assertEqual(r.returncode,0,r.stderr);print('actual full projection validation elapsed %.3fs'%(time.monotonic()-started))
 def test_duplicate_assertion_rejected(self):
  c=copy.deepcopy(CASES);case=next(x for x in c['cases'] if list(assertions(x)));st=next(s for s in case['steps'] if list(assertions({'steps':[s]})));target=st.get('requests',[st])[0];target['assertions'].append(copy.deepcopy(target['assertions'][0]));self.assertNotEqual(self.validate(cases=c).returncode,0)
 def test_missing_assertion_rejected(self):
  p=copy.deepcopy(PROJ);node=next(n for n in p['nodes'] if any(o['assertion_ids'] for o in n['observables']));observable=next(o for o in node['observables'] if o['assertion_ids']);observable['assertion_ids'][0]='unbound-does-not-exist';self.assertNotEqual(self.validate(projection=p).returncode,0)
 def test_node_roles_mismatch_rejected(self):
  p=next(n for n in PROJ['nodes'] if any(o['assertion_ids'] for o in n['observables']));aid=next(o for o in p['observables'] if o['assertion_ids'])['assertion_ids'][0];c=copy.deepcopy(CASES);case=next(x for x in c['cases'] if any(v['id']==aid for v in assertions(x)));case['applies_to']=['candidate','ref'];self.assertNotEqual(self.validate(cases=c).returncode,0)
 def test_scope_mismatch_rejected(self):
  p=copy.deepcopy(PROJ);node=next(n for n in p['nodes'] if any(o['assertion_ids'] for o in n['observables']));node['scope']='delta' if node['scope']=='inherited' else 'inherited';self.assertNotEqual(self.validate(projection=p).returncode,0)
 def test_control_roles_mismatch_rejected(self):
  p=copy.deepcopy(PROJ);control=next(c for c in p['controls']['assertions'] if not c['assertion_id'].startswith('lifecycle.'));original=control['applies_to'];control['applies_to']=['ref'] if original!=['ref'] else ['B'];self.assertNotEqual(self.validate(projection=p).returncode,0)
if __name__=='__main__':unittest.main()
