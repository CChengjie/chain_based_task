#!/usr/bin/env python3
"""Bind FIN to current sources without changing predecessors or products."""
import copy, hashlib, json, re, subprocess, sys
from collections import defaultdict
from pathlib import Path
import yaml

E = Path(__file__).resolve().parents[1]
ROOT = E.parents[2]
P = ROOT / 'compressed-chains/10_OPS-CUMULATIVE'
TASK = '11_FIN-CUMULATIVE'
ANNEX_TASK = TASK + '::FIN-ANNEX'
sys.path.insert(0, str(ROOT / 'tools/coverage90/late'))
from build import inventory
sys.path.insert(0, str(ROOT / 'tools/coverage90'))
from integrate import assertions

def read(path): return json.loads(path.read_text())
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')

def main():
    source = ROOT / 'specification-first/episodes/C311-REF-FIN/R/work-order.md'
    annex = source.parent.parent / 'annexes/final-delivery-contract.md'
    inv, annex_inv = inventory(source), inventory(annex)
    assert len(inv) == 31 and len(annex_inv) == 42
    (E.parent / 'R').mkdir(exist_ok=True)
    (E.parent / 'R/work-order.md').write_bytes(source.read_bytes())
    c = read(P / 'evaluation/config/cases.json')
    m = read(P / 'evaluation/config/manifest.json')
    proj = read(P / 'evaluation/config/contract-evaluators.json')
    baseline = read(P / 'evaluation/config/baseline.json')
    dag = yaml.safe_load((P / 'R/contract-dag.yaml').read_text())
    for obj in [c, m, proj, baseline, dag]: obj['task_id'] = TASK
    m['predecessor'] = P.name
    m['inherited_cases'] += m['current_cases']
    m['current_cases'] = []
    for cid in m['inherited_cases']: m['contract_scope'][cid] = 'inherited'
    for n in proj['nodes'] + dag['nodes']: n['scope'] = 'inherited'
    for s in dag['behavior_sources']: s['role'] = 'inherited'
    for g in proj.get('reference_gaps', []): g['scope'] = 'inherited'
    dag['behavior_file'] = 'R/work-order.md'
    dag['behavior_sha256'] = sha(source)
    dag['behavior_sources'].append({'task_id':TASK, 'artifact':'R/work-order.md', 'sha256':sha(source), 'role':'delta', 'resolved_path':str(source.relative_to(ROOT))})
    dag['behavior_sources'].append({'task_id':ANNEX_TASK,'artifact':'annexes/final-delivery-contract.md','sha256':sha(annex),'role':'annex','resolved_path':str(annex.relative_to(ROOT))})
    dag['snapshot']['predecessor'] = {'task_id':P.name, 'contract_dag_sha256':sha(P/'R/contract-dag.yaml')}
    dag['snapshot']['candidate_lineage'] = 'Separate candidate-tree audit required; no parent PASS receipts reused.'
    dag['generation']['pipeline_version'] = 'fin-workorder-case90-v1'
    additions = read(E / 'config/fin-cases.json')['cases']
    assert not {x['id'] for x in additions} & {x['id'] for x in c['cases']}
    c['cases'] += additions
    for x in additions:
        m['current_cases'].append(x['id']); m['contract_scope'][x['id']] = 'current'
    amap = {a['id']:(case,a) for case in c['cases'] for a in assertions(case)}
    binding_config = read(E / 'config/fin-bindings.json')
    links = binding_config['links']
    for row in binding_config.get('inherited_annex_links',[]):
        case,a=amap[row['assertion_id']]
        assert case['id']==row['case_id']
        a['annex_refs']=row['annex_refs']
    migration=read(E/'config/inherited-source-link-review.json')
    source_index={s['task_id']:s for s in dag['behavior_sources']}
    for row in migration['approved']:
        assert row['source_sha256']==source_index[row['source_task']]['sha256']
        assert row['locator'] in inventory(ROOT/source_index[row['source_task']]['resolved_path'])
        for anchor in row['assertions']:
            case,a=amap[anchor['assertion_id']]
            assert case['id']==anchor['case_id'] and anchor['same_rule_contract_matcher'] is True
            ref=next((r for r in a.setdefault('workorder_refs',[]) if r['task_id']==row['source_task']),None)
            if ref is None:ref={'task_id':row['source_task'],'provisions':[]};a['workorder_refs'].append(ref)
            if row['locator'] not in ref['provisions']:ref['provisions'].append(row['locator'])
            a['scope_claim']='specific_observed_scenario_only; recovered precise source link, no semantic closure or old PASS reuse'
    # Reuse only identical sentences and precisely matching observed predicates.
    oldtexts = defaultdict(set)
    for s in dag['behavior_sources']:
        if s['task_id'] in [TASK,ANNEX_TASK]:continue
        for loc, row in inventory(ROOT / s['resolved_path']).items():
            oldtexts[re.sub(r'^\*\*[^*]+\*\*\s*','',row['text']).strip()].add((s['task_id'],loc))
    for loc, row in inv.items():
        aliases = oldtexts[re.sub(r'^\*\*[^*]+\*\*\s*','',row['text']).strip()]
        for aid, (case,a) in amap.items():
            if any((r['task_id'],l) in aliases for r in a.get('workorder_refs',[]) for l in r['provisions']):
                links.append({'source_task':TASK, 'locator':loc, 'case_id':case['id'], 'assertion_id':aid, 'reuse_reason':'identical requirement; existing bounded predicate only'})
    for link in links:
        case, a = amap[link['assertion_id']]
        assert case['id'] == link['case_id'] and link['locator'] in inv
        ref = next((r for r in a.setdefault('workorder_refs',[]) if r['task_id']==TASK),None)
        if ref is None: ref={'task_id':TASK,'provisions':[]};a['workorder_refs'].append(ref)
        if link['locator'] not in ref['provisions']:ref['provisions'].append(link['locator'])
    for case in additions:
        cid = 'FIN-'+case['id'].upper()
        refs = defaultdict(set)
        for a in assertions(case):
            for r in a.get('workorder_refs',[]): refs[r['task_id']].update(r['provisions'])
        sr=[{'task_id':t,'artifact':'R/work-order.md','provisions':sorted(ls)} for t,ls in sorted(refs.items())]
        obs=[{'observable_id':a['id']+'.observable','statement':a['rule'],'evaluator_kind':'integration','assertion_ids':[a['id']]} for a in assertions(case)]
        proj['nodes'].append({'contract_id':cid,'title':case['id'],'scope':'delta','weight':1,'prerequisites':[],'coverage':'partial','aggregation':'all_observables','requirement_source_refs':sr,'validation_expectations':{'ref':'PASS','B':'PASS'},'observables':obs,'evidence_classes':['integration'],'evidence_strength':'medium','limitations':['Bounded, source-linked executable observations; complete MUST closure not certified.'],'unverified_observable_ids':[x['observable_id'] for x in obs],'coverage_reason':'bounded runnable observations; see reviewed annex/assertion scope'})
        dag['nodes'].append({'contract_id':cid,'title':case['id'],'scope':'delta','weight':1,'behavior_refs':sr,'observables':[{'id':o['observable_id'],'statement':o['statement']} for o in obs]})
        proj['topological_order'].append(cid)
    anodes={aid:n for n in proj['nodes'] for o in n['observables'] for aid in o['assertion_ids']}
    dnodes={n['contract_id']:n for n in dag['nodes']}
    for row in migration['approved']:
        targets=set()
        for anchor in row['assertions']:
            n=anodes.get(anchor['assertion_id'])
            if n is None:continue
            targets.add(n['contract_id'])
            for node,key in [(n,'requirement_source_refs'),(dnodes[n['contract_id']],'behavior_refs')]:
                ref=next((r for r in node[key] if r['task_id']==row['source_task']),None)
                if ref is None:node[key].append({'task_id':row['source_task'],'artifact':'R/work-order.md','provisions':[row['locator']]})
                elif row['locator'] not in ref['provisions']:ref['provisions'].append(row['locator'])
        obligation=next(o for o in dag['source_obligations'] if o['source']['task_id']==row['source_task'] and o['source']['locator']==row['locator'])
        obligation['target_ids']=sorted(set(obligation['target_ids'])|targets)
    for loc,row in inv.items():
        ids=[aid for aid,(_,a) in amap.items() if any(r['task_id']==TASK and loc in r['provisions'] for r in a.get('workorder_refs',[]))]
        targets=sorted({anodes[aid]['contract_id'] for aid in ids if aid in anodes})
        if not targets:
            cid='FIN-SOURCE-'+loc.replace('.','-');oid=cid+'.definition';sr=[{'task_id':TASK,'artifact':'R/work-order.md','provisions':[loc]}]
            dag['nodes'].append({'contract_id':cid,'title':'FIN source '+loc,'scope':'delta','weight':1,'behavior_refs':sr,'observables':[{'id':oid,'statement':row['text'].strip()}]})
            definition=loc in ['1.3','5.5']
            proj['nodes'].append({'contract_id':cid,'title':'FIN source '+loc,'scope':'delta','weight':1,'prerequisites':[],'coverage':'not_applicable' if definition else 'planned','aggregation':'all_observables','requirement_source_refs':sr,'validation_expectations':{'ref':'PASS','B':'PASS'},'observables':[{'observable_id':oid,'statement':row['text'].strip(),'evaluator_kind':'integration','assertion_ids':[]}],'unverified_observable_ids':[oid],'coverage_reason':'normative interpretation/implementation-choice rule; retained in source denominator' if definition else 'No direct executable predicate; external-receiver success does not prove absence of undeclared egress','limitations':['No artificial independent behavior point.' if definition else 'Needed capability: observed/blocked network egress against isolated declared services.'],'evidence_classes':[],'evidence_strength':'none'})
            proj['topological_order'].append(cid);targets=[cid]
        for cid in targets:
            if cid not in dnodes:continue
            for node,key in [(next(n for n in proj['nodes'] if n['contract_id']==cid),'requirement_source_refs'),(dnodes[cid],'behavior_refs')]:
                ref=next((r for r in node[key] if r['task_id']==TASK),None)
                if ref is None:node[key].append({'task_id':TASK,'artifact':'R/work-order.md','provisions':[loc]})
                elif loc not in ref['provisions']:ref['provisions'].append(loc)
        dag['source_obligations'].append({'obligation_id':TASK+'#'+loc,'source':{'task_id':TASK,'artifact':'R/work-order.md','locator':loc,**{k:row[k] for k in ['line','end_line','text_sha256']}},'normative':'MUST' in row['text'],'disposition':'supported_contract','target_ids':targets})
    # Independent annex namespace; preserve originating contract IDs and scores.
    for loc,row in annex_inv.items():
        ids=[aid for aid,(_,a) in amap.items() if any(r['artifact']==str(annex.relative_to(ROOT)) and r['locator']==loc for r in a.get('annex_refs',[]))]
        targets=sorted({anodes[aid]['contract_id'] for aid in ids if aid in anodes})
        for aid in ids:
            case,a=amap[aid]
            ref=next((r for r in a.setdefault('workorder_refs',[]) if r['task_id']==ANNEX_TASK),None)
            if ref is None:ref={'task_id':ANNEX_TASK,'provisions':[]};a['workorder_refs'].append(ref)
            ref['provisions'].append(loc)
        for cid in targets:
            for node,key in [(next(n for n in proj['nodes'] if n['contract_id']==cid),'requirement_source_refs'),(next(n for n in dag['nodes'] if n['contract_id']==cid),'behavior_refs')]:
                ref=next((r for r in node[key] if r['task_id']==ANNEX_TASK),None)
                if ref is None:node[key].append({'task_id':ANNEX_TASK,'artifact':'annexes/final-delivery-contract.md','provisions':[loc]})
                elif loc not in ref['provisions']:ref['provisions'].append(loc)
        if not targets:
            cid='FIN-ANNEX-SOURCE-'+loc.replace('.','-');oid=cid+'.predicate';sr=[{'task_id':ANNEX_TASK,'artifact':'annexes/final-delivery-contract.md','provisions':[loc]}]
            dag['nodes'].append({'contract_id':cid,'title':'FIN annex '+loc,'scope':'delta','weight':1,'behavior_refs':sr,'observables':[{'id':oid,'statement':row['text'].strip()}]})
            proj['nodes'].append({'contract_id':cid,'title':'FIN annex '+loc,'scope':'delta','weight':1,'prerequisites':[],'coverage':'planned','aggregation':'all_observables','requirement_source_refs':sr,'validation_expectations':{'ref':'PASS','B':'PASS'},'observables':[{'observable_id':oid,'statement':row['text'].strip(),'evaluator_kind':'integration','assertion_ids':[]}],'unverified_observable_ids':[oid],'coverage_reason':'Specific executable predicate/fixture not yet implemented; not a PASS','limitations':['Annex obligation retained separately from 31 main requirements.'],'evidence_classes':[],'evidence_strength':'none'})
            proj['topological_order'].append(cid);targets=[cid]
        dag['source_obligations'].append({'obligation_id':ANNEX_TASK+'#'+loc,'source':{'task_id':ANNEX_TASK,'artifact':'annexes/final-delivery-contract.md','locator':loc,**{k:row[k] for k in ['line','end_line','text_sha256']}},'normative':True,'disposition':'supported_contract','target_ids':targets})
    proj['sources']['behavior']={'path':'R/work-order.md','sha256':sha(source)}
    m['case_order']=[x['id'] for x in c['cases']]
    # The predecessor manifest may name runtime artifacts that were
    # superseded or moved in this node's local layout. Keep only files that
    # are actually present; the rebuilt manifest below repins the complete
    # FIN runtime inventory.
    preserved={relative:sha(E/relative) for relative in m['evaluator_artifacts_sha256'] if (E/relative).is_file()}
    preserved.update({str(f.relative_to(E)):sha(f) for f in sorted((E/'runtime').rglob('*')) if f.is_file() and '__pycache__' not in f.parts and f.suffix!='.pyc'})
    m['evaluator_artifacts_sha256']=preserved
    (E.parent/'R/contract-dag.yaml').write_text(yaml.safe_dump(dag,sort_keys=False,allow_unicode=True))
    for name,obj in [('cases.json',c),('manifest.json',m),('contract-evaluators.json',proj),('baseline.json',baseline)]:write(E/'config'/name,obj)
    write(E/'review/current-inventory.json',{'task_id':TASK,'source':str(source.relative_to(ROOT)),'sha256':sha(source),'rows':[dict(locator=l,**r) for l,r in inv.items()],'annex_scope':'separate 42-locator denominator'})
    write(E/'review/annex-inventory.json',{'source':str(annex.relative_to(ROOT)),'sha256':sha(annex),'rows':[dict(locator=l,**r) for l,r in annex_inv.items()]})
    previous=read(P/'evaluation/review/annex-manifest.json')
    write(E/'review/annex-manifest.json',previous+[{'path':str(annex.relative_to(ROOT)),'sha256':sha(annex),'coverage':'see FIN annex assertion ledger; semantic closure not certified'}])
    write(E/'review/precise-bindings.json',links)
    write(E/'review/FIN-inherited-source-link-migration.json',migration)
    subprocess.run([sys.executable,str(E/'tools/refresh_expectations.py')],check=True)
    print('FIN bound',len(inv),'main locators;',len(annex_inv),'annex locators;',len(additions),'current cases')

if __name__=='__main__':main()
