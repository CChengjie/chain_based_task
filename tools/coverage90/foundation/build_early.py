#!/usr/bin/env python3
"""Migrate early evaluators to current authoritative inventories and real cases.

The DATA package supplies shared mechanics and source-reviewed foundation cases,
never execution results. Original early-stage matchers win over later superseding
matchers. Only original FND cases and explicit FND source-boundary cases enter FND.
"""
import copy, hashlib, json, shutil, subprocess
from pathlib import Path
import yaml

ROOT=Path(__file__).resolve().parents[3]
PARENT=ROOT/'compressed-chains/03_DATA-CUMULATIVE'
def read(p):return json.loads(p.read_text())
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2)+'\n')
def assertions(v):
 if isinstance(v,dict):
  yield from v.get('assertions',[])
  for k,x in v.items():
   if k!='assertions':yield from assertions(x)
 elif isinstance(v,list):
  for x in v:yield from assertions(x)
def build(task):
 e=ROOT/'compressed-chains'/task/'evaluation';p=e.parent
 archive=e/'history/before-current-workorder-migration'
 if not archive.exists():
  archive.mkdir(parents=True)
  shutil.copytree(e/'config',archive/'config')
  shutil.copy2(e/'run.sh',archive/'run.sh')
  shutil.copy2(p/'R/contract-dag.yaml',archive/'contract-dag.yaml')
 old=read(archive/'config/cases.json'); original={c['id']:c for c in old['cases']}
 oldmanifest=read(archive/'config/manifest.json')
 sources={'01_FND-CUMULATIVE'}|({'02_SYS-CUMULATIVE'} if task.startswith('02') else set())
 shared=read(PARENT/'evaluation/config/cases.json')
 sharedrefs={a['id']:a.get('workorder_refs',[]) for a in assertions(shared)}
 cases=copy.deepcopy(old['cases'])
 # SYS bodies and foundation scenarios are already native executable adapters.
 for c in shared['cases']:
  if c['id'] in original:continue
  if task.startswith('01'):
   eligible=c['id']=='cov90-fnd-source-boundary-01'
  else:
   eligible=c['id'].startswith(('cov90-sys-','cov90-fnd-source-boundary-'))
  if eligible:cases.append(copy.deepcopy(c))
 if task.startswith('01'):
  fallback=copy.deepcopy(next(c for c in shared['cases'] if c['id']=='cov90-sys-catalogue-fallback'))
  fallback['id']='current-fnd-catalogue-fallback'
  for st in fallback['steps']:st['assertions']=[a for a in st.get('assertions',[]) if a['id'].startswith('cov90.fnd.')]
  cases.append(fallback)
 for a in assertions(cases):
  a['workorder_refs']=[r for r in sharedrefs.get(a['id'],a.get('workorder_refs',[])) if r['task_id'] in sources]
  if not a['workorder_refs']:a.pop('workorder_refs',None)
 # Correct missing exact refs on predicates already present in the original
 # stage. Health polling is a bounded availability observation, not migration
 # completion proof. The latter remains explicit in the startup outage case.
 for a in assertions(cases):
  ls=[]
  if a['id'].startswith('prod.help.') and a['id'].endswith('.endpoint'):ls=['12.1']
  if a['id'].startswith('prod.help.') and 'content-type' in a['id']:ls=['12.6']
  if a['id']=='base.health-status':ls=['5.5']
  if ls:a.setdefault('workorder_refs',[]).append({'task_id':'01_FND-CUMULATIVE','provisions':ls})
 if task.startswith('01'):
  def atom(id,locs,pred,source=None,type='json',matcher=None):
   return {'id':id,'type':type,'contract':'invariant','hard':False,'source':source or {'kind':'json_response'},'matcher':matcher or {'predicate':pred},'rule':pred,'workorder_refs':[{'task_id':task,'provisions':locs}]}
  # Exact annex content in the delivered tree is a real static product check.
  annex=json.loads((ROOT/'specification-first/episodes/C311-REF-FND/annexes/translation-catalogue.json').read_text())
  cases.insert(0,{'id':'current-fnd-delivered-annex','stage':'foundation','applies_to':['candidate','B','ref'],'steps':[{'op':'static','assertions':[atom('current.fnd.annex',['1.8'],'.=='+json.dumps(annex),{'kind':'candidate_file_json','path':'annexes/translation-catalogue.json'})]}]})
  labels=json.dumps(annex['service_request_status'])
  cases.append({'id':'current-fnd-status-catalogue-labels','stage':'foundation','applies_to':['candidate','B','ref'],'steps':[{'op':'request','request':{'method':'GET','path':'/api/v1/public/vocabularies?language='+lang},'assertions':[atom('current.fnd.status-labels.'+lang,['12.13'],'('+labels+') as $catalogue | .vocabularies.service_request_status | (type=="array" and length==8) and all(.[]; . as $item | ($item.value|type)=="string" and ($item.label|type)=="string" and ($item.label_language|IN("EN","ES","VI")) and $item.label==$catalogue[$item.value][$item.label_language])')]} for lang in ['EN','ES','VI']]})
  # A declared Docker ARG default is only partial build-default evidence.
  cases.insert(0,{'id':'current-fnd-default-build-declaration','stage':'foundation','applies_to':['candidate','B','ref'],'steps':[{'op':'static','assertions':[atom('current.fnd.default-build',['2.3'],'Docker build default declaration',{'kind':'candidate_file_text','path':'Dockerfile'},'text',{'pattern':'(?m)^ARG[ \\t]+BUILD_VERSION=city311-development[ \\t]*$','pattern_mode':'regex','expect':'contains'})]}]})
  # Exercise database unavailability during a fresh application startup, then
  # recover immediately. This distinguishes migration/startup gating from a
  # database outage observed only after an already healthy launch.
  cases.insert(0,{'id':'current-fnd-startup-database-gate','stage':'foundation','applies_to':['candidate','B','ref'],'supplement':'docs/evaluation-supplements/EARLY-TRACE-20261006-001.md','steps':[
   {'op':'service_control','service':'postgresql','action':'stop','assertions':[]},
   {'op':'service_control','service':'application','action':'restart','assertions':[]},
   {'op':'request','request':{'method':'GET','path':'/healthz'},'poll_until':{'status':503,'predicate':'true','max_seconds':20},'assertions':[{'id':'current.fnd.startup-gate.status','type':'status','contract':'exact','hard':False,'source':{'kind':'http_status'},'matcher':{'status':503},'rule':'Startup without PostgreSQL must not claim completed migrations/provisioning.','workorder_refs':[{'task_id':task,'provisions':['11.8','11.9']}]}]},
   {'op':'service_control','service':'postgresql','action':'start','assertions':[]},
   {'op':'request','request':{'method':'GET','path':'/healthz'},'poll_until':{'status':200,'predicate':'.status=="ok" and .database=="ok"','max_seconds':120},'assertions':[atom('current.fnd.startup-gate.recovery',['5.5'],'.status=="ok" and .database=="ok"')]}
  ]})
 # Exact declaration predicates exist in early packages, but later declarations
 # supersede these fields. Restore only their genuine early source references.
 links={'prod.notes.configuration-field':('13.6','20.6'),'prod.notes.valid-provisions':('13.9','20.10')}
 for a in assertions(cases):
  if a['id'] in links:
   a.setdefault('workorder_refs',[]).append({'task_id':task,'provisions':[links[a['id']][int(task.startswith('02'))]]})
 # SYS clean provisioning and delivery declaration bodies were deliberately
 # excluded in DATA, where later workorders change their results. They remain
 # applicable to SYS and must execute before any administration mutation.
 if task.startswith('02'):
  ops=read(ROOT/'tools/coverage90/foundation/sys-body/ops-cases.json')['cases']
  for body in ops:
   if body['id'] not in {'SYS-OPS-CLEAN-DRAFTS','SYS-OPS-DELIVERY-NOTES'}:continue
   cid='current-sys-'+body['id'].lower()
   a={'id':cid+'.outcome','type':'json','contract':'invariant','hard':False,'source':{'kind':'json_response'},'matcher':{'predicate':'.status=="pass"'},'rule':body['expect'],'workorder_refs':[{'task_id':task,'provisions':[l for l,state in body['provisions'].items() if state!='deferred']}],'scope_claims':body['provisions']}
   cases.insert(0,{'id':cid,'stage':'current-sys','applies_to':['candidate','B','ref'],'steps':[{'op':'python_case','case_id':body['id'],'assertions':[a]}],'supplement':'docs/evaluation-supplements/EARLY-TRACE-20261006-001.md'})
 # Source snapshots and inventories are literal current authority, not a hash-only migration.
 dag=yaml.safe_load((PARENT/'R/contract-dag.yaml').read_text())
 dag['task_id']=task;dag['behavior_sources']=[s for s in dag['behavior_sources'] if s['task_id'] in sources]
 for s in dag['behavior_sources']:s['role']='delta' if s['task_id']==task else 'inherited'
 authority=next(s for s in dag['behavior_sources'] if s['task_id']==task)
 shutil.copy2(ROOT/authority['resolved_path'],p/'R/work-order.md')
 dag['behavior_sha256']=authority['sha256'];dag['source_obligations']=[o for o in dag['source_obligations'] if o['source']['task_id'] in sources]
 dag['generation']={'pipeline':'early-current-source-migration','pipeline_version':'1.0.0','mode':'normative','generator':'tools/coverage90/foundation/build_early.py','execution_evidence':'not_generated'}
 predecessor='01_FND-CUMULATIVE' if task.startswith('02') else None
 dag['snapshot']={'mode':'cumulative','predecessor':None if predecessor is None else {'task_id':predecessor},'inherited_contract_policy':'reviewed_current_source_slices_without_execution_results'}
 dag['source_resolution']['unresolved_source_refs']=[r for r in dag['source_resolution'].get('unresolved_source_refs',[]) if r['task_id'] in sources]
 dag['reference_validation']={'mode':'normative','scope':'current_and_inherited','status':'not_assessed','reason':'New definitions require current candidate execution.'}
 dag['nodes']=[];dag['edges']=[];dag['reference_gaps']=[]
 # Reuse current projection source slices for untagged historic assertions, but
 # do not count them as precise workorder_refs in direct-coverage reporting.
 sharedproj=read(PARENT/'evaluation/config/contract-evaluators.json')
 parentrefs={a:n['requirement_source_refs'] for n in sharedproj['nodes'] for o in n['observables'] for a in o['assertion_ids']}
 proj=copy.deepcopy(sharedproj);proj.update(task_id=task,nodes=[],topological_order=[],reference_gaps=[])
 allcontrols=set(proj['controls']['assertion_ids']); present={a['id'] for a in assertions(cases)}
 proj['controls']['assertions']=[a for a in proj['controls']['assertions'] if a['assertion_id'] in present or a['assertion_id'].startswith('lifecycle.')]
 proj['controls']['assertion_ids']=[a['assertion_id'] for a in proj['controls']['assertions']]
 m=copy.deepcopy(oldmanifest)
 for k in ['schema','evaluator_version','runner_version','runtime','evidence']:m[k]=copy.deepcopy(read(PARENT/'evaluation/config/manifest.json')[k])
 m.update(behavior=None,contract_dag='R/contract-dag.yaml',contract_evaluators='config/contract-evaluators.json',reference_hash={'strategy':'excluded'})
 m['current_cases']=[];m['inherited_cases']=[];m['control_cases']=[];m['contract_scope']={}
 for c in cases:
  aas=[a for a in assertions(c) if a['id'] not in allcontrols]
  rs=[r for a in aas for r in a.get('workorder_refs',parentrefs.get(a['id'],[])) if r['task_id'] in sources]
  scope='current' if any(r['task_id']==task for r in rs) else 'inherited'
  if c['id']=='control-evaluation-package':scope='control'
  m[scope+'_cases'].append(c['id']);m['contract_scope'][c['id']]=scope
  if not aas:continue
  if not rs:raise ValueError('No reviewed source reference for '+c['id'])
  cid='CURRENT-'+c['id'].upper();obs=[{'observable_id':a['id']+'.observable','statement':a.get('rule',a['id']),'evaluator_kind':'integration','assertion_ids':[a['id']]} for a in aas]
  pn={'contract_id':cid,'title':c['id'],'scope':'delta' if scope=='current' else 'inherited','weight':1,'prerequisites':[],'coverage':'partial','aggregation':'all_observables','requirement_source_refs':rs,'validation_expectations':{'ref':'PASS','B':'PASS'},'observables':obs,'evidence_classes':['integration'],'evidence_strength':'medium','limitations':['Source-linked observed slice; full semantic closure is not claimed.'],'unverified_observable_ids':[o['observable_id'] for o in obs],'coverage_reason':'Current-source migration; execution calibration required.'}
  proj['nodes'].append(pn);proj['topological_order'].append(cid)
  dag['nodes'].append({'contract_id':cid,'title':c['id'],'outcome':'Current-source executable observations','scope':pn['scope'],'introduced_in_stage':task.split('_')[1].split('-')[0].lower(),'weight':1,'weight_tier':'supporting','weight_rationale':'Partial executable observation','behavior_refs':rs,'observables':[{'id':o['observable_id'],'statement':o['statement']} for o in obs]})
 for o in dag['source_obligations']:
  o['target_ids']=[n['contract_id'] for n in dag['nodes'] if any(r['task_id']==o['source']['task_id'] and o['source']['locator'] in r.get('provisions',[]) for r in n['behavior_refs'])]
  if not o['target_ids']:
   # Retain untested inventory in DAG; never invent a direct case association.
   cid='UNTESTED-'+o['obligation_id'].replace('#','-')
   o['target_ids']=[cid]
   rs=[{'task_id':o['source']['task_id'],'artifact':'R/work-order.md','provisions':[o['source']['locator']]}]
   n={'contract_id':cid,'title':o['obligation_id'],'scope':'delta' if o['source']['task_id']==task else 'inherited','weight':1,'prerequisites':[],'coverage':'deferred','aggregation':'all_observables','requirement_source_refs':rs,'validation_expectations':{'ref':'PASS','B':'PASS'},'observables':[{'observable_id':cid+'.unverified','statement':'Missing executable observation','evaluator_kind':'integration','assertion_ids':[]}],'evidence_classes':['integration'],'evidence_strength':'weak','limitations':['No reviewed executable assertion yet.'],'unverified_observable_ids':[cid+'.unverified'],'coverage_reason':'Missing executable observation.'}
   proj['nodes'].append(n);proj['topological_order'].append(cid)
   dag['nodes'].append({'contract_id':cid,'title':o['obligation_id'],'outcome':'Unresolved observation','scope':n['scope'],'introduced_in_stage':'fnd','weight':1,'weight_tier':'supporting','weight_rationale':'Inventory preservation','behavior_refs':rs,'observables':[{'id':cid+'.unverified','statement':'Missing executable observation'}]})
 # Copy mechanics only. No historical baseline results or evidence are imported.
 shutil.copytree(PARENT/'evaluation/runtime',e/'runtime',dirs_exist_ok=True)
 shutil.copytree(PARENT/'evaluation/fixtures',e/'fixtures',dirs_exist_ok=True)
 shutil.copy2(PARENT/'evaluation/run.sh',e/'run.sh')
 for name in ['policy.json','layout.json']:shutil.copy2(PARENT/'evaluation/config'/name,e/'config'/name)
 (e/'tools').mkdir(exist_ok=True)
 shutil.copy2(PARENT/'evaluation/tools/refresh-bindings.py',e/'tools/refresh-bindings.py')
 if task.startswith('02'):
  adapter=e/'runtime/foundation/sys_case_adapter.py'
  adapter.write_text(adapter.read_text().replace("'SYS-OPS-CLEAN-DRAFTS',",'').replace("'SYS-OPS-DELIVERY-NOTES',",''))
 m['case_order']=[c['id'] for c in cases]
 m['evaluator_artifacts_sha256']={str(f.relative_to(e)):hashlib.sha256(f.read_bytes()).hexdigest() for f in (e/'runtime').rglob('*') if f.is_file() and '__pycache__' not in str(f)}
 (p/'R/contract-dag.yaml').write_text(yaml.safe_dump(dag,sort_keys=False))
 proj['sources']={'behavior':None,'dag':{'path':'R/contract-dag.yaml','sha256':hashlib.sha256((p/'R/contract-dag.yaml').read_bytes()).hexdigest()}}
 write(e/'config/cases.json',{'schema':shared['schema'],'task_id':task,'cases':cases});write(e/'config/manifest.json',m);write(e/'config/contract-evaluators.json',proj)
 baseline=read(PARENT/'evaluation/config/baseline.json');baseline.update(task_id=task,binding_note='Definition-only migration; historical results are not carried over.')
 write(e/'config/baseline.json',baseline)
 subprocess.run(['python3',str(e/'tools/refresh-bindings.py')],check=True)
 print(task,len(cases),'cases')
if __name__=='__main__':
 for task in ['01_FND-CUMULATIVE','02_SYS-CUMULATIVE']:build(task)
