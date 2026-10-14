import json,hashlib,subprocess,yaml
from pathlib import Path
root=Path(__file__).resolve().parents[2];ev=root/'evaluation';cfg=ev/'config'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(n):return json.loads((cfg/n).read_text())
def write(n,v):(cfg/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def canon(v,filter='.'):
 return subprocess.check_output(['jq','-S','-c',filter],input=json.dumps(v,ensure_ascii=False).encode())
cases=read('cases.json');m=read('manifest.json');p=read('contract-evaluators.json');b=read('baseline.json');policy=read('policy.json');dag=yaml.safe_load((root/m['contract_dag']).read_text())
assert [n['contract_id'] for n in dag['nodes']]==[n['contract_id'] for n in p['nodes']], 'Contract inventory/order differs'
for n,d in zip(p['nodes'],dag['nodes']):
 assert n['requirement_source_refs']==d['behavior_refs'],n['contract_id']
 assert [(o['observable_id'],o['statement']) for o in n['observables']]==[(o['id'],o['statement']) for o in d['observables']],n['contract_id']
ids=[a['id'] for c in cases['cases'] for s in c['steps'] for a in s.get('assertions',[])]
assert len(ids)==len(set(ids)), 'Duplicate case assertions'
bindings=[aid for n in p['nodes'] for o in n['observables'] for aid in o['assertion_ids']]
assert len(bindings)==len(set(bindings)), 'Duplicate semantic bindings'
assert set(bindings)==set(ids),'Unmapped IDs: '+str(set(ids)-set(bindings))
assert all(n['coverage']!='active' or (not n['unverified_observable_ids'] and all(o['assertion_ids'] for o in n['observables'])) for n in p['nodes'])
p['sources']={'behavior':{'path':m['behavior'],'sha256':sha((root/m['behavior']).read_bytes())} if m['behavior'] else None,'dag':{'path':m['contract_dag'],'sha256':sha((root/m['contract_dag']).read_bytes())}}
write('contract-evaluators.json',p)
m['evaluator_artifacts_sha256']={path:sha((ev/path).read_bytes()) for path in m.get('evaluator_artifacts_sha256',{})}
# Include new direct runtime probes. A helper is an evaluator input, not a historical result.
for path in (ev/'runtime').glob('*'):
 if path.is_file() and path.suffix in ['.py','.rb','.sh']:m['evaluator_artifacts_sha256'][str(path.relative_to(ev))]=sha(path.read_bytes())
m['runner_sha256']=sha((ev/'run.sh').read_bytes());m['policy_sha256']=sha((cfg/'policy.json').read_bytes());m['contract_evaluators_sha256']=sha((cfg/'contract-evaluators.json').read_bytes())
fingerprint=canon(cases)+canon(m,'{case_order,current_cases,inherited_cases,control_cases,contract_scope,runtime,health_path,readiness_path,evaluator_artifacts_sha256}')+canon(policy)
fixtures=[];hashfiles=[]
def scan(v):
 if isinstance(v,dict):
  for key,value in v.items():
   if key in ['body_fixture','expected_fixture'] and isinstance(value,str):fixtures.append(value)
   scan(value)
 elif isinstance(v,list):
  for value in v:scan(value)
scan(cases)
for c in cases['cases']:
 for s in c['steps']:
  if s['op']=='hash':hashfiles.append(s.get('hash_file','reference-slice.sha256'))
for path in sorted(set(fixtures))+sorted(set(hashfiles)):
 assert not path.startswith('/') and '..' not in path
 fingerprint+=('FILE:'+path+'\n').encode()+(ev/path).read_bytes()
m['case_fingerprint']=sha(fingerprint);m['case_content_fingerprint']=sha(canon(cases));write('manifest.json',m)
nodes=p['nodes'];controls=p['controls']['assertion_ids'];allids=sorted(bindings+controls)
b.update({'case_fingerprint':m['case_fingerprint'],'case_content_fingerprint':m['case_content_fingerprint'],'contract_fingerprint':sha(canon(p)),'reference_gap_fingerprint':sha(canon(p['reference_gaps'])),'case_ids':[c['id'] for c in cases['cases']],'topological_order':p['topological_order'],'contract_count':len(nodes),'contract_ids':[n['contract_id'] for n in nodes],'observable_count':sum(len(n['observables']) for n in nodes),'observable_ids':[o['observable_id'] for n in nodes for o in n['observables']],'reference_gap_count':len(p['reference_gaps']),'reference_gap_ids':[g['id'] for g in p['reference_gaps']],'atomic_assertion_count':len(allids),'assertion_ids':allids,'control_assertion_ids':controls,'validation_expectations':{'ref_pass_contract_ids':[n['contract_id'] for n in nodes if n['validation_expectations']['ref']=='PASS'],'b_pass_contract_ids':[n['contract_id'] for n in nodes if n['validation_expectations']['B']=='PASS'],'b_non_pass_contract_ids':[n['contract_id'] for n in nodes if n['validation_expectations']['B']=='NON_PASS'],'b_pass_already_present_contract_ids':[n['contract_id'] for n in nodes if n['validation_expectations']['B']=='PASS_ALREADY_PRESENT']},'contract_inventory':[{**{k:n[k] for k in ['contract_id','scope','weight','coverage','prerequisites','evidence_classes','evidence_strength']},'observable_ids':[o['observable_id'] for o in n['observables']],'ref_expectation':n['validation_expectations']['ref'],'b_expectation':n['validation_expectations']['B']} for n in nodes],'case_inventory':[{k:c[k] for k in ['id','stage','applies_to'] if k in c} for c in cases['cases']],'source_hashes':{'behavior':p['sources']['behavior']['sha256'] if p['sources']['behavior'] else None,'dag':p['sources']['dag']['sha256']},'projection_schema':p['schema'],'evidence_policy':p['evidence_policy'],'generated_by':'reviewed-dag51-config-finalizer'})
write('baseline.json',b)
print('finalized:',len(nodes),'contracts,',b['observable_count'],'observables,',len(ids),'case assertions; fingerprint',m['case_fingerprint'])
