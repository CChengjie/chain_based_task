#!/usr/bin/env python3
"""Publish current definition inventory and candid main-workorder review gaps."""
import collections,json,pathlib
E=pathlib.Path(__file__).resolve().parent.parent;ROOT=E.parents[2]
cs=json.loads((E / 'config/cases.json').read_text())['cases'];proj=json.loads((E / 'config/contract-evaluators.json').read_text());trace=json.loads((ROOT/'docs/evaluation-results/CMP-workorder-trace.json').read_text())
by={a:(n,o) for n in proj['nodes'] for o in n['observables'] for a in o['assertion_ids']};direct=collections.defaultdict(list);linked_cases=collections.defaultdict(set);links=[]
lines=['# CMP expanded executable case inventory','','Definitions and expectations are listed below; this is not execution evidence or certified semantic closure. See CMP-EVAL-001 for boundary partitions and remaining gaps.','','| Case | Assertion | Locator | DAG observable | Contract | Expectation |','| --- | --- | --- | --- | --- | --- |']
for c in cs:
 for s in c['steps']:
  for r in (s.get('requests',[]) if s.get('op')=='sequence' else [s]):
   for a in r.get('assertions',[]):
    refs=[p for ref in a.get('workorder_refs',[]) if ref['task_id']=='04_CMP-CUMULATIVE' for p in ref['provisions']]
    for loc in refs:direct[loc].append(a['id']);linked_cases[loc].add(c['id'])
    if not c['id'].startswith('cmp-expanded-'):continue
    n,o=by[a['id']];expect=json.dumps(a['matcher'],ensure_ascii=False).replace('|','\\|')
    lines.append(f"| {c['id']} | {a['id']} | {', '.join(refs)} | {n['contract_id']} / {o['observable_id']} | {a['contract']} | `{expect}` |")
    links.append({'assertion_id':a['id'],'case_id':c['id'],'contract_id':n['contract_id'],'observable_id':o['observable_id'],'workorder_refs':a.get('workorder_refs',[]),'scope_review':'partial','implemented_partitions':c.get('coverage_scope','')})
(ROOT/'docs/CMP-evaluator-case-inventory.md').write_text('\n'.join(lines)+'\n')
(E / 'review/expansion-review.json').write_text(json.dumps({'task_id':'04_CMP-CUMULATIVE','new_cases':sum(c['id'].startswith('cmp-expanded-') for c in cs),'new_assertions':len(links),'assertion_links':links,'limitations':['All added executable partitions are explicitly listed. Complete semantic predicate closure is not certified; narrow schema predicates have targeted negative tests. No product modification or fabricated pass evidence.']},indent=2)+'\n')
entries=[];rows=['# CMP main-workorder coverage gap register','','Exact references below report executable partitions and required remaining review. Source inclusion, broad node links, complete assertion closure and actual execution are separate metrics.','','| Locator | Direct assertion count | Direct cases | Required remaining review |','| --- | --- | --- | --- |']
for row in trace['locator_matrix']:
 if row['source_task']!='04_CMP-CUMULATIVE':continue
 loc=row['locator'];ids=sorted(set(direct[loc]));missing=['No assertion with an independently reviewed exact source locator; broad Contract Node links may exist.'] if not ids else ['Full predicate set and every relevant boundary partition have not been independently certified; inspect case coverage_scope and CMP-EVAL-001.']
 entry={'locator':loc,'source':{'task_id':'04_CMP-CUMULATIVE','artifact':'R/work-order.md','line':row['line'],'end_line':row['end_line']},'source_in_dag':row['inventoried'],'linked_by_contract':row['linked'],'required_assertions_review':'not_semantically_closed','implemented_assertion_ids':ids,'cases':sorted(linked_cases[loc]),'missing_assertions':missing,'full_coverage_verified':False};entries.append(entry)
 rows.append('| '+loc+' | '+str(len(ids))+' | '+', '.join(sorted(linked_cases[loc]))+' | '+missing[0]+' |')
(E / 'review/coverage-review.json').write_text(json.dumps({'task_id':'04_CMP-CUMULATIVE','denominator':len(entries),'metric':'main workorder source locators','complete_semantic_coverage_certified':False,'locators':entries},indent=2)+'\n');(ROOT/'docs/CMP-workorder-gap-register.md').write_text('\n'.join(rows)+'\n')
print('Updated review documents; no declaration upgraded to full coverage.')
