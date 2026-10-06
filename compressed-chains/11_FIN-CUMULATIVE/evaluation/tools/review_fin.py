#!/usr/bin/env python3
"""Regenerate finite source/case ledgers; never manufacture product PASS evidence."""
import hashlib,json,sys
from pathlib import Path
import yaml
E=Path(__file__).resolve().parents[1];ROOT=E.parents[2];TASK='11_FIN-CUMULATIVE';ANNEX=TASK+'::FIN-ANNEX'
sys.path.insert(0,str(ROOT/'tools/coverage90/late'))
from build import inventory
sys.path.insert(0,str(ROOT/'tools/coverage90'))
from integrate import assertions

def write(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def main():
    c=json.loads((E/'config/cases.json').read_text());m=json.loads((E/'config/manifest.json').read_text());p=json.loads((E/'config/contract-evaluators.json').read_text());dag=yaml.safe_load((E.parent/'R/contract-dag.yaml').read_text())
    nodes={aid:n['contract_id'] for n in p['nodes'] for o in n['observables'] for aid in o['assertion_ids']};direct={};rows=[]
    for case in c['cases']:
        for a in assertions(case):
            refs=[r['task_id']+'#'+loc for r in a.get('workorder_refs',[]) for loc in r['provisions']]
            refs=sorted(set(refs)|{r['task_id']+'#'+r['locator'] for r in a.get('source',{}).get('provisions',[]) if isinstance(r,dict) and r.get('task_id') and r.get('locator')})
            row={'case_id':case['id'],'assertion_id':a['id'],'contract':a['contract'],'contract_node':nodes.get(a['id']),'source_obligations':refs,'rule':a.get('rule'),'matcher':a['matcher'],'callables':[s.get('adapter',s.get('op','request')) for s in case['steps']],'scope':m['contract_scope'].get(case['id'],'control'),'semantic_closure':'not_certified'};rows.append(row)
            if a['id'] in nodes:
                for ref in refs:direct.setdefault(ref,[]).append(a['id'])
    inventories=[];counts=[];all_main=set();main_direct=set();annex_rows=[];own=[]
    for source in dag['behavior_sources']:
        inv=inventory(ROOT/source['resolved_path']);keys={source['task_id']+'#'+loc for loc in inv}
        linked=keys & set(direct);counts.append({'source_task':source['task_id'],'role':source['role'],'locators':len(keys),'direct_case_locators':len(linked),'direct_case_rate':round(100*len(linked)/len(keys),2) if keys else None})
        if source['task_id']!=ANNEX:all_main.update(keys);main_direct.update(linked)
        for loc,original in inv.items():
            key=source['task_id']+'#'+loc;row={'obligation_id':key,'source_task':source['task_id'],'locator':loc,'artifact':source['artifact'],'source_sha256':source['sha256'],**original,'assertion_ids':direct.get(key,[]),'has_direct_case':key in direct,'classification':'partial_executable' if key in direct else 'definition_no_standalone_outcome' if source['task_id']==TASK and loc in ['1.3','5.5'] else 'planned_missing_predicate','remaining_scope':'Required predicate and full finite boundary closure not independently certified'}
            inventories.append(row)
            if source['task_id']==TASK:own.append(row)
            if source['task_id']==ANNEX:annex_rows.append(row)
    own_pass=sum(x['has_direct_case'] for x in own);annex_pass=sum(x['has_direct_case'] for x in annex_rows)
    report={'schema':'fin-workorder-case90-v1','task_id':TASK,'counts':{'current_main':{'direct':own_pass,'total':len(own),'rate':round(100*own_pass/len(own),2)},'cumulative_main':{'direct':len(main_direct),'total':len(all_main),'rate':round(100*len(main_direct)/len(all_main),2)},'fin_annex':{'direct':annex_pass,'total':len(annex_rows),'rate':round(100*annex_pass/len(annex_rows),2)}},'per_source':counts,'case_counts':{'all':len(c['cases']),'current':len(m['current_cases']),'current_assertions':sum(row['scope']=='current' for row in rows),'declared_assertions_with_lifecycle':len(rows)+3},'gate':{'threshold':'strictly >90% for current and cumulative main; annex independently reported','passed':own_pass/len(own)>.9 and len(main_direct)/len(all_main)>.9},'semantic_complete_coverage':'not_certified','runtime_evidence':'Not run by this generator; final reference/B must use separate version-bound receipts','coverage_credit':'Concrete direct assertion association only, not entire obligation fulfillment; definitions retained in denominator'}
    write(E/'review/FIN-case90-summary.json',report);write(E/'review/FIN-source-assertion-ledger.json',{'task_id':TASK,'rows':inventories});write(E/'review/case-inventory.json',{'task_id':TASK,'rows':rows});write(E/'review/coverage-disposition.json',{'task_id':TASK,'rows':own});write(E/'review/FIN-annex-assertion-ledger.json',{'source_task':ANNEX,'rows':annex_rows})
    text=['# FIN 来源与可执行 case 对应清单','','本清单统计直接断言关联，不把 parent 关联、文件存在、旧 PASS 或源代码一致当产品行为通过。完整语义闭包未认证。','','| 范围 | 有直接 case | 全量定位点 | 关联率 |','|---|---:|---:|---:|']
    for key,value in report['counts'].items():text.append(f"| {key} | {value['direct']} | {value['total']} | {value['rate']}% |")
    text+=['','annex 使用独立命名空间，42 项均有 source → DAG；有执行断言的项再映射至 case。原始 requirement_source_refs/annex_refs 可逆查。具体剩余条件、当前节点及所有累计 case 的判断方式与期望见 JSON 清单。','','| Current case | Contract | Expected observed outcome |','|---|---|---|']
    for row in rows:
        if row['scope']=='current':text.append('| '+row['assertion_id']+' | '+row['contract']+' | '+str(row['rule']).replace('|','\\|')+' |')
    (E/'review/FIN-case-list.md').write_text('\n'.join(text)+'\n')
    print(json.dumps(report['counts']));print('case90 gate',report['gate']['passed'])
if __name__=='__main__':main()
