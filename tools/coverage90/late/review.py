#!/usr/bin/env python3
"""Materialize precise reverse indexes and supplementary observation scope."""
import json,hashlib,sys
from pathlib import Path
from build import ROOT,TASKS,inventory
sys.path.insert(0,str(ROOT/'tools/coverage90'));from integrate import assertions
lines=['# LATE-EVAL-CASE-001：06–10 case 清单','','每个定位点仅计具体断言直接引用；下面列出本轮各节点新增 case。全部当前与继承 case 的判断方式、期望、source obligation、DAG 节点在各节点 `evaluation/review/case-inventory.json` 中逐断言保存。完整语义闭包尚未认证。','','| 节点 | DAG 节点 | Case | 判断方式 | 期望/观察范围 |','|---|---|---|---|---|']
for task in TASKS:
 e=ROOT/'compressed-chains'/task/'evaluation';c=json.loads((e/'config/cases.json').read_text());m=json.loads((e/'config/manifest.json').read_text());p=json.loads((e/'config/contract-evaluators.json').read_text());anodes={a:n['contract_id'] for n in p['nodes'] for o in n['observables'] for a in o['assertion_ids']};rows=[]
 for case in c['cases']:
  for a in assertions(case):
   refs=a.get('workorder_refs',[])
   rows.append({'case_id':case['id'],'assertion_id':a['id'],'contract':a['contract'],'semantic_contract':a.get('semantic_contract',a['contract']),'contract_node':anodes.get(a['id']),'source_obligations':[r['task_id']+'#'+l for r in refs for l in r['provisions']],'rule':a.get('rule'),'matcher':a['matcher'],'callables':[s.get('adapter',s.get('op','request')) for s in case['steps']],'scope':'specific_observed_predicate_only; not semantic closure'})
  if case['id'] in m['current_cases']:
   names=sorted({a['contract'].title() for a in assertions(case)});expect='；'.join(a.get('rule',a['id']) for a in assertions(case)).replace('|','\\|').replace('\n',' ')
   cid=anodes.get(next(assertions(case))['id'],'control')
   lines.append('| '+task+' | '+cid+' | '+case['id']+' | '+', '.join(names)+' | '+expect+' |')
 (e/'review/case-inventory.json').write_text(json.dumps({'task_id':task,'rows':rows},ensure_ascii=False,indent=2)+'\n')
 inv=json.loads((e/'review/current-inventory.json').read_text());direct={l for r in rows for l in r['source_obligations'] if l.startswith(task+'#')}
 status=[]
 for row in inv['rows']:
  linked=task+'#'+row['locator'] in direct
  classification='partial_executable' if linked else 'planned_missing_assertion' if 'MUST' in row['text'] else 'definition_no_independent_product_outcome'
  status.append({'locator':row['locator'],'classification':classification,'has_direct_case':linked,'remaining_scope':'full required-predicate closure and annex applicability not certified' if linked else 'explicit browser/API shared-operation fixture needed' if task=='09_C311-CUMULATIVE' and row['locator']=='3.3' else 'definition kept in denominator; no artificial product case','assertion_ids':[r['assertion_id'] for r in rows if task+'#'+row['locator'] in r['source_obligations']]})
 (e/'review/coverage-disposition.json').write_text(json.dumps({'task_id':task,'rows':status},ensure_ascii=False,indent=2)+'\n')
 annex=[]
 for source in json.loads((e/'review/annex-manifest.json').read_text()):
  f=ROOT/source['path'];text=f.read_text();clauses=[{'line':i,'text':line.strip(),'classification':'not_independently_certified'} for i,line in enumerate(text.splitlines(),1) if any(w in line for w in ['MUST','SHALL'])]
  annex.append({**source,'normative_lines':clauses,'note':'line-level catalogue only, not reviewed atomic annex denominator or case coverage'})
 (e/'review/annex-inventory.json').write_text(json.dumps(annex,ensure_ascii=False,indent=2)+'\n')
(ROOT/'docs/evaluation-results/late-coverage90/case-inventory.md').write_text('\n'.join(lines)+'\n')
