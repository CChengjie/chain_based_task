#!/usr/bin/env python3
"""Refresh declarative config bindings, never runtime evidence or results."""
import hashlib,json,pathlib,subprocess
E=pathlib.Path(__file__).resolve().parent.parent

LAYOUT=json.loads((E/'config/layout.json').read_text())['paths']
def layout_name(name): return LAYOUT.get(name,name)
read=lambda name:json.loads((E/layout_name(name)).read_text())
write=lambda name,v:(E/layout_name(name)).write_text(json.dumps(v,indent=2)+'\n')
hashfile=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
def canonical(value):
 return subprocess.check_output(['jq','-S','-c','.'],input=(json.dumps(value)+'\n').encode())
c=read('cases.json');p=read('contract-evaluators.json');m=read('manifest.json');b=read('baseline.json')

artifacts=set(m.get('evaluator_artifacts_sha256',{}))
artifacts.update(str(path.relative_to(E)) for path in (E/'runtime').rglob('*') if path.is_file() and '__pycache__' not in path.parts)
artifacts.update(['tools/build_projection.py','review/assertion-bindings.json','review/data-supersession.json','review/data-source-manifest.json','review/data-certification-readiness.json','review/data-source-resolutions.json'])
m['evaluator_artifacts_sha256']={artifact:hashfile(E/artifact) for artifact in sorted(artifacts)}
m['behavior']='R/acceptance-behavior.md'
m['input_sources_sha256']=hashfile(E.parent/'input-sources.json')
m['runner_sha256']=hashfile(E/'run.sh');m['policy_sha256']=hashfile(E / 'config/policy.json');m['contract_evaluators_sha256']=hashfile(E / 'config/contract-evaluators.json')
content=hashlib.sha256(canonical(c)).hexdigest()
subset={k:m.get(k) for k in ['case_order','current_cases','inherited_cases','control_cases','contract_scope','runtime','health_path','readiness_path','evaluator_artifacts_sha256','input_sources_sha256']}
pieces=canonical(c)+canonical(subset)+canonical(read('policy.json'))
fixtures=set();hashfiles=set()
def walk(v):
 if isinstance(v,dict):
  for k in ['body_fixture','expected_fixture']:
   if isinstance(v.get(k),str):fixtures.add(v[k])
  if v.get('op')=='hash':hashfiles.add(v.get('hash_file','reference-slice.sha256'))
  for x in v.values():walk(x)
 elif isinstance(v,list):
  for x in v:walk(x)
walk(c)
for path in sorted(fixtures):pieces+=('FILE:'+path+'\n').encode()+(E/path).read_bytes()
for path in sorted(hashfiles):pieces+=('FILE:'+path+'\n').encode()+(E/path).read_bytes()
fingerprint=hashlib.sha256(pieces).hexdigest();contract=hashlib.sha256(canonical(p)).hexdigest();gaps=hashlib.sha256(canonical(p.get('reference_gaps',[]))).hexdigest()
for v in [m,b]:v.update(case_fingerprint=fingerprint,case_content_fingerprint=content)
b.update(contract_fingerprint=contract,reference_gap_fingerprint=gaps,case_ids=[x['id'] for x in c['cases']],contract_count=len(p['nodes']),contract_ids=[n['contract_id'] for n in p['nodes']],observable_count=sum(len(n['observables']) for n in p['nodes']),observable_ids=[o['observable_id'] for n in p['nodes'] for o in n['observables']],reference_gap_count=len(p['reference_gaps']),reference_gap_ids=[g['id'] for g in p['reference_gaps']])
assertions=sorted(set(a for n in p['nodes'] for o in n['observables'] for a in o['assertion_ids'])|set(x['assertion_id'] for x in p['controls']['assertions']))
b['assertion_ids']=assertions;b['atomic_assertion_count']=len(assertions);b['control_assertion_ids']=[a['assertion_id'] for a in p['controls']['assertions']]
b['validation_expectations']={k:[n['contract_id'] for n in p['nodes'] if n['validation_expectations'][role]==value] for k,role,value in [('ref_pass_contract_ids','ref','PASS'),('b_pass_contract_ids','B','PASS'),('b_non_pass_contract_ids','B','NON_PASS'),('b_pass_already_present_contract_ids','B','PASS_ALREADY_PRESENT')]}
b['contract_inventory']=[{k:n[k] for k in ['contract_id','scope','weight','prerequisites']} | {'observable_ids':[o['observable_id'] for o in n['observables']],'ref_expectation':n['validation_expectations']['ref'],'b_expectation':n['validation_expectations']['B']} for n in p['nodes']]
b['source_hashes']={'behavior':p['sources']['behavior']['sha256'] if p['sources'].get('behavior') else None,'dag':p['sources']['dag']['sha256']}
b['case_inventory']=[{k:x[k] for k in ['id','stage','applies_to']} for x in c['cases']]
b['binding_note']='Declarative expected inventory refreshed; no reference execution results are inferred.'
write('manifest.json',m);write('baseline.json',b)
