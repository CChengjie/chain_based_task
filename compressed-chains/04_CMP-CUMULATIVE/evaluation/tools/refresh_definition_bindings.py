#!/usr/bin/env python3
"""Refresh definition-index fingerprints; this never writes execution/pass evidence."""
import json,hashlib,pathlib,subprocess
E=pathlib.Path(__file__).resolve().parent.parent

LAYOUT=json.loads((E/'config/layout.json').read_text())['paths']
def layout_name(name): return LAYOUT.get(name,name)
H=lambda b:hashlib.sha256(b).hexdigest()
def read(n):return json.loads((E/layout_name(n)).read_text())
def write(n,d):(E/layout_name(n)).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def jq(n,expr='.'):return subprocess.check_output(['jq','-S','-c',expr,str(E/layout_name(n))])
m=read('manifest.json');p=read('contract-evaluators.json');c=read('cases.json');b=read('baseline.json')

for artifact in m.get('evaluator_artifacts_sha256',{}):
 m['evaluator_artifacts_sha256'][artifact]=hashlib.sha256((E/artifact).read_bytes()).hexdigest()
m['runner_sha256']=H((E/'run.sh').read_bytes());m['policy_sha256']=H((E / 'config/policy.json').read_bytes());m['contract_evaluators_sha256']=H((E / 'config/contract-evaluators.json').read_bytes());write('manifest.json',m)
payload=jq('cases.json')+jq('manifest.json','{case_order,current_cases,inherited_cases,control_cases,contract_scope,runtime,health_path,readiness_path,evaluator_artifacts_sha256}')+jq('policy.json')+b'FILE:runtime/notes_schema.rb\n'+(E / 'runtime/notes_schema.rb').read_bytes()
fixtures=subprocess.check_output(['jq','-r','.. | objects | (.body_fixture?, .matcher.expected_fixture?) // empty',str(E / 'config/cases.json')]).decode().splitlines()
for f in sorted(set(fixtures)):payload+=('FILE:'+f+'\n').encode()+(E/layout_name(f)).read_bytes()
for f in sorted(set(subprocess.check_output(['jq','-r','.cases[].steps[]? | select(.op == "hash") | (.hash_file // "reference-slice.sha256")',str(E / 'config/cases.json')]).decode().splitlines())):payload+=('FILE:'+f+'\n').encode()+(E/layout_name(f)).read_bytes()
f=H(payload);cf=H(jq('cases.json'));pf=H(jq('contract-evaluators.json'));gf=H(jq('contract-evaluators.json','.reference_gaps // []'))
m.update(case_fingerprint=f,case_content_fingerprint=cf);write('manifest.json',m)
assertions=sorted({a for n in p['nodes'] for o in n['observables'] for a in o['assertion_ids']}|{a['assertion_id'] for a in p['controls']['assertions']})
b.update(case_fingerprint=f,case_content_fingerprint=cf,contract_fingerprint=pf,reference_gap_fingerprint=gf,case_ids=[x['id'] for x in c['cases']],assertion_ids=assertions,atomic_assertion_count=len(assertions),source_hashes={k:p['sources'][k]['sha256'] if p['sources'][k] else None for k in ['behavior','dag']},case_inventory=[{k:x[k] for k in ['id','stage','applies_to']} for x in c['cases']],calibration_status='required_after_definition_change',definition_index_only=True)
b.update(topological_order=p['topological_order'],contract_count=len(p['nodes']),contract_ids=[n['contract_id'] for n in p['nodes']],observable_count=sum(len(n['observables']) for n in p['nodes']),observable_ids=[o['observable_id'] for n in p['nodes'] for o in n['observables']],reference_gap_count=len(p['reference_gaps']),reference_gap_ids=[g['id'] for g in p['reference_gaps']],control_assertion_ids=[a['assertion_id'] for a in p['controls']['assertions']])
b['validation_expectations']={key:[n['contract_id'] for n in p['nodes'] if n['validation_expectations'][role]==expect] for key,role,expect in [('ref_pass_contract_ids','ref','PASS'),('b_pass_contract_ids','B','PASS'),('b_non_pass_contract_ids','B','NON_PASS'),('b_pass_already_present_contract_ids','B','PASS_ALREADY_PRESENT')]}
b['contract_inventory']=[{'contract_id':n['contract_id'],'scope':n['scope'],'weight':n['weight'],'prerequisites':n['prerequisites'],'coverage':n['coverage'],'evidence_classes':n.get('evidence_classes',[]),'evidence_strength':n.get('evidence_strength','medium'),'observable_ids':[o['observable_id'] for o in n['observables']],'ref_expectation':n['validation_expectations']['ref'],'b_expectation':n['validation_expectations']['B']} for n in p['nodes']]
write('baseline.json',b)
print('Definition bindings refreshed; no execution result generated.')
