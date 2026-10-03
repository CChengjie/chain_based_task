#!/usr/bin/env python3
"""Gate precise source-to-case association, independently of product pass or semantic closure."""
import argparse, hashlib, json, subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from integrate import ROOT, TASKS, assertions

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from evaluation_layout import path as evaluation_path, relative as evaluation_relative
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--threshold',type=float,default=90);ap.add_argument('--skip-native-validation',action='store_true');ap.add_argument('--tasks',nargs='+',default=TASKS);ap.add_argument('--output-dir',type=Path,default=ROOT/'docs/evaluation-results/coverage90');args=ap.parse_args();tasks=args.tasks
    out=args.output_dir.resolve();out.mkdir(parents=True,exist_ok=True)
    result={'schema':'precise-workorder-case-rate-v1','threshold_exclusive':args.threshold,'metric':'unique source locators with directly cited executable case assertions / all source locators','semantic_complete_coverage':'not_certified','runtime_pass_rate':'separate_evidence','tasks':[]}
    # Independent node configuration checks are read-only and can run together.
    validations={}
    if not args.skip_native_validation:
        def validate(task):
            return subprocess.run(['bash',str(ROOT/'compressed-chains'/task/'evaluation/run.sh'),'--validate-only'],capture_output=True,text=True)
        with ThreadPoolExecutor(max_workers=len(tasks)) as pool:
            jobs={task:pool.submit(validate,task) for task in tasks}
            validations={task:job.result() for task,job in jobs.items()}
    for task in tasks:
        p=ROOT/'compressed-chains'/task;e=p/'evaluation';trace=out/(task+'-trace.json')
        validation=validations.get(task)
        subprocess.run(['ruby',str(ROOT/'tools/trace-evaluator.rb'),'--task',str(p),'--json',str(trace),'--markdown',str(trace.with_suffix('.md'))],check=True,capture_output=True,text=True)
        tr=json.loads(trace.read_text());cases=json.loads((evaluation_path(e, 'cases.json')).read_text());direct=defaultdict(dict)
        for case in cases['cases']:
            for a in assertions(case):
                refs=a.get('workorder_refs',[])+(a.get('source',{}).get('provisions',[]) if isinstance(a.get('source',{}).get('provisions',[]),list) else [])
                for ref in refs:
                    for loc in ref.get('provisions',[ref.get('locator')]):
                        if loc is not None:direct[(ref['task_id'],str(loc))][a['id']]={'assertion_id':a['id'],'case_id':case['id'],'rule':a.get('rule'),'contract':a.get('contract'),'expected':a.get('matcher'),'scope_claim':a.get('scope_claims',{}).get(str(loc),'specific_scenarios_only')}
        rows=[];sources=defaultdict(list)
        for row in tr['locator_matrix']:
            key=(row['source_task'],row['locator']);linked=list(direct.get(key,{}).values())
            record={**row,'precise_assertions':linked,'has_precise_case':bool(linked),'full_semantic_closure':'not_certified'}
            rows.append(record);sources[key[0]].append(record)
        metric=lambda rs:{'total':len(rs),'with_precise_cases':sum(r['has_precise_case'] for r in rs),'percent':round(100*sum(r['has_precise_case'] for r in rs)/len(rs),2),'gate':sum(r['has_precise_case'] for r in rs)/len(rs)*100>args.threshold}
        entry={'task_id':task,'current':metric(sources[task]),'cumulative':metric(rows),'per_source':{t:metric(rs) for t,rs in sources.items()},'case_count':len(cases['cases']),'assertion_count':sum(len(list(assertions(c))) for c in cases['cases']),'native_validation':{'exit_code':validation.returncode,'output':validation.stdout.strip()+validation.stderr.strip()} if validation else 'not_run','definition_sha256':{f:hashlib.sha256((evaluation_path(e, f)).read_bytes()).hexdigest() for f in ['cases.json','manifest.json','contract-evaluators.json','run.sh']},'ledger':str((out/(task+'-ledger.json')).relative_to(ROOT))}
        result['tasks'].append(entry)
        (out/(task+'-ledger.json')).write_text(json.dumps({'task_id':task,'rows':rows},ensure_ascii=False,indent=2)+'\n')
    result['target_met']=all(r['current']['gate'] and r['cumulative']['gate'] and (not args.skip_native_validation and r['native_validation']['exit_code']==0) for r in result['tasks'])
    (out/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    lines=['# COV90-REPORT-001：workorder 直接测试 case 率','', '分母保留全部主 workorder 定位点，包括继承条款、定义和结构条款。分子只计具体断言直接引用的定位点；父合同推算关联不计。一个定位点有测试不代表其所有边界已经完整验证。','', '| 节点 | case / 断言 | 本节点直接 case 率 | 累计直接 case 率 | 配置验证 |','| --- | --- | --- | --- | --- |']
    for r in result['tasks']:
        c=r['current'];a=r['cumulative'];v=r['native_validation']
        lines.append(f"| {r['task_id']} | {r['case_count']} / {r['assertion_count']} | {c['with_precise_cases']}/{c['total']} ({c['percent']}%) | {a['with_precise_cases']}/{a['total']} ({a['percent']}%) | {v['exit_code'] if isinstance(v,dict) else v} |")
    lines+=['',f"**直接 case 率 > {args.threshold}% 门禁：{'通过' if result['target_met'] else '未通过'}。**",'', '这份统计是测试定义覆盖率，不能当作产品通过率；完整语义断言闭包仍逐项标记为未认证。缺夹具会在实际运行中单独报告 BLOCKED。旧版本运行报告不能作为当前新增 case 的通过证据。','', '## 尚未直接关联的定位点','']
    below={source:row['percent'] for task in result['tasks'] for source,row in task['per_source'].items() if not row['gate']}
    if below:
        lines.insert(lines.index('## 尚未直接关联的定位点'), '继承来源单独统计仍有未达门槛项：'+ '；'.join(source+' '+str(percent)+'%' for source,percent in sorted(below.items()))+'。当前门禁检查本节点与累计比例，不代表每个继承来源均超过门槛。')
    for r in result['tasks']:
        ledger=json.loads((ROOT/r['ledger']).read_text())
        missing=defaultdict(list)
        for row in ledger['rows']:
            if not row['has_precise_case']:missing[row['source_task']].append(row['locator'])
        lines+=['### '+r['task_id'],'']
        for t,locs in missing.items():lines.append('- '+t+'：'+', '.join(locs))
        lines.append('')
    if (out/'runtime-summary.md').exists():lines+=['', '[实际诊断与原始指纹限制](runtime-summary.md)。测试定义覆盖率与实际执行结果分开报告。', '']
    (out/'summary.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'target_met':result['target_met'],'tasks':[{k:r[k] for k in ['task_id','current','cumulative']} for r in result['tasks']]},ensure_ascii=False))
    return 0 if result['target_met'] else 10
if __name__=='__main__':raise SystemExit(main())
