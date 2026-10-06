import json,hashlib,subprocess
from pathlib import Path
p=Path(__file__).resolve().parent.parent

LAYOUT=json.loads((p/'config/layout.json').read_text())['paths']
def layout_name(name): return LAYOUT.get(name,name)
def read(f):return json.loads((p/layout_name(f)).read_text())
def write(f,x):(p/layout_name(f)).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(f,expr='.'):return subprocess.check_output(['jq','-S','-c',expr,str(p/layout_name(f))])
proj=read('contract-evaluators.json');m=read('manifest.json');b=read('baseline.json');c=read('cases.json')
proj['sources']['dag']['sha256']=sha((p/'../R/contract-dag.yaml').read_bytes());write('contract-evaluators.json',proj)
m.setdefault('evaluator_artifacts_sha256',{})['runtime/parse_delivery_notes.rb']=sha((p / 'runtime/parse_delivery_notes.rb').read_bytes())

for artifact in m.get('evaluator_artifacts_sha256',{}):
 m['evaluator_artifacts_sha256'][artifact]=hashlib.sha256((p/artifact).read_bytes()).hexdigest()
m['contract_evaluators_sha256']=sha((p / 'config/contract-evaluators.json').read_bytes());m['runner_sha256']=sha((p/'run.sh').read_bytes());m['policy_sha256']=sha((p / 'config/policy.json').read_bytes());write('manifest.json',m)
content=canonical('cases.json');blob=content+canonical('manifest.json','{case_order,current_cases,inherited_cases,control_cases,contract_scope,runtime,health_path,readiness_path,evaluator_artifacts_sha256}')+canonical('policy.json')
paths=subprocess.check_output(['jq','-r','.. | objects | (.body_fixture?, .matcher.expected_fixture?) // empty',str(p / 'config/cases.json')]).decode().splitlines()
for f in sorted(set(paths)):blob+=('FILE:'+f+'\n').encode()+(p/layout_name(f)).read_bytes()
paths=subprocess.check_output(['jq','-r','.cases[].steps[]? | select(.op == "hash") | (.hash_file // "reference-slice.sha256")',str(p / 'config/cases.json')]).decode().splitlines()
for f in sorted(set(paths)):blob+=('FILE:'+f+'\n').encode()+(p/layout_name(f)).read_bytes()
m['case_fingerprint']=sha(blob);m['case_content_fingerprint']=sha(content);write('manifest.json',m)
b.update(case_fingerprint=sha(blob),case_content_fingerprint=sha(content),contract_fingerprint=sha(canonical('contract-evaluators.json')),reference_gap_fingerprint=sha(canonical('contract-evaluators.json','.reference_gaps // []')))
b['case_ids']=[x['id'] for x in c['cases']]; b['case_inventory']=[{k:x[k] for k in ['id','stage','applies_to']} for x in c['cases']]
b['contract_ids']=[n['contract_id'] for n in proj['nodes']];b['contract_count']=len(b['contract_ids']);b['observable_ids']=[o['observable_id'] for n in proj['nodes'] for o in n['observables']];b['observable_count']=len(b['observable_ids'])
b['control_assertion_ids']=[a['assertion_id'] for a in proj['controls']['assertions']]
b['reference_gap_count']=len(proj.get('reference_gaps',[]));b['reference_gap_ids']=[g['id'] for g in proj.get('reference_gaps',[])]
b['assertion_ids']=sorted(set([a for n in proj['nodes'] for o in n['observables'] for a in o['assertion_ids']]+[a['assertion_id'] for a in proj['controls']['assertions']]));b['atomic_assertion_count']=len(b['assertion_ids']);b['source_hashes']={k:v['sha256'] for k,v in proj['sources'].items()}
b['topological_order']=proj['topological_order']
b['contract_inventory']=[{'contract_id':n['contract_id'],'scope':n['scope'],'weight':n['weight'],'prerequisites':n['prerequisites'],'observable_ids':[o['observable_id'] for o in n['observables']],'ref_expectation':n['validation_expectations']['ref'],'b_expectation':n['validation_expectations']['B']} for n in proj['nodes']]
for key,role,expected in [('ref_pass_contract_ids','ref','PASS'),('b_pass_contract_ids','B','PASS'),('b_non_pass_contract_ids','B','NON_PASS'),('b_pass_already_present_contract_ids','B','PASS_ALREADY_PRESENT')]:b['validation_expectations'][key]=[n['contract_id'] for n in proj['nodes'] if n['validation_expectations'][role]==expected]
b['calibration_status']='pending_current_execution'
b['calibration_note']='Expected contract identities only, not execution evidence; historical-baseline.json preserves prior expectations.'
write('baseline.json',b)
