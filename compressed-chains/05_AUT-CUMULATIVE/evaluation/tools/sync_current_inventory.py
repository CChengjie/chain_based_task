"""Add independently enumerated AUT source spans; keep uncovered rows explicitly deferred."""
import json,subprocess,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent.parent;dagpath=p.parent/'R/contract-dag.yaml'
dag=json.loads(subprocess.check_output(['ruby','-ryaml','-rjson','-e','puts JSON.generate(YAML.load_file(ARGV[0]))',str(dagpath)]));proj=json.loads((p / 'config/contract-evaluators.json').read_text());review=json.loads((p / 'review/locator-assertion-review.json').read_text());inv=json.loads((p / 'review/expanded-case-inventory.json').read_text());task=dag['task_id'];existing={o['source']['locator']:o for o in dag['source_obligations'] if o['source']['task_id']==task};nodes={n['contract_id']:n for n in dag['nodes']};pnodes={n['contract_id']:n for n in proj['nodes']};direct={}
for item in inv:direct.setdefault(item['source_locator'],[]).append(item)
new=[]
for row in review['rows']:
 loc=row['locator'];source={k:v for k,v in row['source'].items() if k in ['line','end_line','text_sha256']};source.update(task_id=task,artifact='R/work-order.md',locator=loc)
 if loc in existing:existing[loc]['source'].update(source);continue
 if direct.get(loc):targets=sorted(set(x['contract_id'] for x in direct[loc]))
 else:
  cid='AUT-SOURCE-'+hashlib.sha256(loc.encode()).hexdigest()[:12].upper();targets=[cid];oid=cid.lower()+'.source-predicate';title='AUT source '+loc
  nodes[cid]={'contract_id':cid,'title':title,'outcome':row['source']['text'].strip(),'scope':'delta','introduced_in_stage':'automation','weight':1,'weight_tier':'core','weight_rationale':'Independent atomic source obligation; no inherited parent coverage promotion.','behavior_refs':[{'task_id':task,'artifact':'R/work-order.md','provisions':[loc]}],'observables':[{'id':oid,'statement':row['source']['text'].strip()}]};dag['nodes'].append(nodes[cid])
  n={'contract_id':cid,'title':title,'scope':'delta','weight':1,'prerequisites':[],'coverage':'deferred','aggregation':'all_observables','requirement_source_refs':nodes[cid]['behavior_refs'],'validation_expectations':{'ref':'PASS','B':'NON_PASS'},'observables':[{'observable_id':oid,'statement':row['source']['text'].strip(),'evaluator_kind':'integration','assertion_ids':[]}],'evidence_classes':[],'evidence_strength':'none','limitations':['This independently enumerated atomic source row has no certified executable assertion set; no parent coverage is inherited.'],'unverified_observable_ids':[oid],'coverage_reason':'missing executable assertion/fixture review'};proj['nodes'].append(n);proj['topological_order'].append(cid);pnodes[cid]=n
 for cid in targets:
  refs=nodes[cid]['behavior_refs'];entry=next((x for x in refs if x['task_id']==task),None)
  if entry is None:entry={'task_id':task,'artifact':'R/work-order.md','provisions':[]};refs.append(entry)
  if loc not in entry['provisions']:entry['provisions'].append(loc)
  pnodes[cid]['requirement_source_refs']=refs
 o={'obligation_id':task+'#'+loc,'source':source,'normative':True,'disposition':'supported_contract','target_ids':targets};dag['source_obligations'].append(o);new.append(loc)
for s in dag['behavior_sources']:
 if s['task_id']==task:s['resolved_path']='compressed-chains/'+task+'/R/work-order.md'
subprocess.run(['ruby','-ryaml','-rjson','-e','File.write(ARGV[0], YAML.dump(JSON.parse(STDIN.read)))',str(dagpath)],input=json.dumps(dag),text=True,check=True)
(p / 'config/contract-evaluators.json').write_text(json.dumps(proj,indent=2,ensure_ascii=False)+'\n');(p / 'review/current-source-inventory-migration.json').write_text(json.dumps({'source_sha256':review['rows'][0]['source']['sha256'],'locators_added':new,'locator_count':review['source_locator_count'],'policy':'new rows with no direct reviewed probe remain deferred; no semantic closure claim'},indent=2)+'\n');print('added locators',len(new))
