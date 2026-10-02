#!/usr/bin/env python3
import json,hashlib
from pathlib import Path
import yaml
R=Path(__file__).resolve().parents[3];D=Path(__file__).parent
map=json.loads((D/'locator-map.json').read_text())['assertions_by_source_locator'];dag=yaml.safe_load((R/'compressed-chains/03_DATA-CUMULATIVE/R/contract-dag.yaml').read_text());cases=[]
for name in ['cases.json','reuse-cases.json','bridge-cases.json']:cases+=json.loads((D/name).read_text())['cases']
a_to_c={a['id']:c['id'] for c in cases for st in c['steps'] for a in st.get('assertions',[])}
items=[]
for o in dag['source_obligations']:
 source=o['source'];task=source['task_id'];loc=source['locator']
 if task not in map:continue
 aids=map[task].get(loc,[]);items.append({'source_task':task,'locator':loc,'normative':o['normative'],'source':source,'contract_ids':o.get('target_ids',[]),'assertion_ids':aids,'case_ids':sorted({a_to_c[a] for a in aids}),'state':'case_defined_scope_partial_or_explicit' if aids else 'no_current_corresponding_case','semantic_complete':False,'runtime_executed_in_this_bundle':False})
(D/'source-ledger.json').write_text(json.dumps({'schema':'inherited-case90-review-v1','denominator':'all source locators, including context and structural parents','items':items},indent=2)+'\n')
lines=['# FND/SYS 继承要求的测试关联清单','', '本清单统计已有可执行测试定义与条款的关联。它不表示全部断言已经闭合，不表示产品通过，不表示所有外部夹具已接入。对原 SYS registry 的 partial 关联保持 partial；deferred 关联不转成测试。','', '| 来源 | 全量定位点 | 有对应测试定义 | 关联率 |','|---|---:|---:|---:|']
for t in map:
 subset=[i for i in items if i['source_task']==t];linked=sum(bool(i['assertion_ids']) for i in subset);lines.append(f'| {t} | {len(subset)} | {linked} | {linked/len(subset)*100:.2f}% |')
lines+=['','原生新 case：61；移植真实 SYS Python case：82；复用旧 case：71（由各目标节点按 ID 去重）。这些数量是本模块的定义数量，不是三个目标 evaluation 的最终总数。','', '## 剩余无测试定位点','']
for t in map:lines.append('- '+t+'：'+', '.join(i['locator'] for i in items if i['source_task']==t and not i['assertion_ids']))
lines+=['','## 逐项对应','', '| 来源定位点 | DAG 节点 | case | 断言 |','|---|---|---|---|']
for i in items:lines.append('| '+i['source_task']+'#'+i['locator']+' | '+', '.join(i['contract_ids'])+' | '+', '.join(i['case_ids'])+' | '+', '.join(i['assertion_ids'])+' |')
(R/'docs/FND-SYS-CASE90-inventory.md').write_text('\n'.join(lines)+'\n')
receipt={str(p.relative_to(D)):hashlib.sha256(p.read_bytes()).hexdigest() for p in D.rglob('*') if p.is_file() and '__pycache__' not in str(p) and p.name!='bundle-bindings.json'}
(D/'bundle-bindings.json').write_text(json.dumps({'schema':'self-contained-sys-body-bindings-v1','files':receipt,'runtime_results_transferred':False},indent=2)+'\n')
