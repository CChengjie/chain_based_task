#!/usr/bin/env python3
"""Regenerate compressed-chain source/case correspondence reports, never run scores."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from evaluation_layout import path as evaluation_path, relative as evaluation_relative
ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tasks', nargs='+', default=['03_DATA-CUMULATIVE','04_CMP-CUMULATIVE','05_AUT-CUMULATIVE'])
    parser.add_argument('--output-dir', type=Path, default=ROOT/'docs/evaluation-results')
    args = parser.parse_args()
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    reports = []
    for task_id in args.tasks:
        stage = task_id.split('_',1)[1].split('-',1)[0]
        task = ROOT/'compressed-chains'/task_id
        trace_path = output/f'{stage}-workorder-trace.json'
        cmd = ['ruby',str(ROOT/'tools/trace-evaluator.rb'),'--task',str(task),'--json',str(trace_path),'--markdown',str(output/f'{stage}-workorder-trace.md')]
        completed = subprocess.run(cmd, capture_output=True, text=True)
        if not trace_path.exists(): raise RuntimeError(completed.stderr or completed.stdout)
        trace = json.loads(trace_path.read_text())
        summary = trace['summary']
        sources = summary['per_source_locator_metrics']
        inputs = [task/'R/contract-dag.yaml', *(evaluation_path(task/'evaluation', f) for f in ['run.sh','manifest.json','cases.json','contract-evaluators.json','policy.json'])]
        inputs += [p for p in (task/'evaluation/runtime').rglob('*') if p.is_file() and p.suffix in {'.py','.rb','.sh'}]
        hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
        reports.append({'task_id':task_id,'gate':trace['status'],'errors':trace['errors'],
            'cases':summary['cases'],'assertions':summary['assertions'],
            'current_workorder':sources[task_id],
            'cumulative_workorders':summary['source_locator_metrics'],
            'normative_workorders':summary['normative_locator_metrics'],
            'semantic_complete_coverage':'not_verified', 'semantic_95_percent_target_met':False,
            'definition_sha256':hashes,'trace':str(trace_path.relative_to(ROOT)) if trace_path.is_relative_to(ROOT) else str(trace_path)})
        print(completed.stdout.strip())
    execution = []
    names = {'DATA': ('reference-full','baseline-full'), 'CMP': ('reference-final','baseline-final'), 'AUT': ('reference-current','baseline-current')}
    for row in reports:
        stage = row['task_id'].split('_',1)[1].split('-',1)[0]
        task = ROOT/'compressed-chains'/row['task_id']
        manifest = json.loads((evaluation_path(task/'evaluation', 'manifest.json')).read_text())
        for role, suffix in zip(('reference','B'), names.get(stage, ())):
            path = output/f'{stage}-{suffix}.json'
            if not path.exists(): continue
            evidence = json.loads(path.read_text())
            from collections import Counter
            records = Counter(a.get('status') for a in evidence.get('cases', []))
            execution.append({'task_id':row['task_id'], 'candidate_role':role, 'report':path.name,
                'status':evidence.get('status'), 'run_id':evidence.get('run_id'),
                'case_definition_matches_current':evidence.get('case_fingerprint')==manifest.get('case_fingerprint'),
                'assertion_record_counts':dict(records), 'cleanup_status':evidence.get('cleanup_status'),
                'candidate_content_verified':False})
    result = {'schema':'cumulative-workorder-coverage-report-v1','scope':'numbered workorders including independently addressable rows; annex and B requirements are not separately enumerated',
        'target_percent':95,'target_kind':'complete requirement assertion coverage',
        'target_met':False, 'execution_reports':execution, 'runtime_status':'see separately version-bound candidate reports', 'tasks':reports,
        'limitations':['All ratios below describe static traceability, not complete semantic coverage or product pass rates.',
                       'Direct source assertions describe a tested slice, not necessarily all predicates of that source requirement.',
                       'Parent Contract Node association does not transfer execution proof.',
                       'Do not treat an active-subset score of 95 or 100 as 95% workorder coverage.']}
    (output/'DATA-CMP-AUT-coverage-summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    lines=['# DATA / CMP / AUT workorder 核查与拓展汇总','',
        '**完整 workorder 断言覆盖达到 95%：尚未证明，不能宣称达标。**', '',
        '以下比例从当前来源和 case 定义重新计算。入图、关联、完整声明与实际执行是不同指标；关联一条断言不代表该条款所有条件均已验证。', '',
        '| 节点 | case / 断言 | 当前来源定位点 | 当前入图率 | 当前有 case 关联 | 累计来源定位点 | 累计入图率 | 累计有 case 关联 | 对应检查 |',
        '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for r in reports:
        c,a=r['current_workorder'],r['cumulative_workorders']
        lines.append(f"| {r['task_id']} | {r['cases']} / {r['assertions']} | {c['total']} | {c['source_inclusion_percent']}% | {c['with_linked_assertions']}/{c['total']} ({c['executable_link_percent']}%) | {a['total']} | {a['source_inclusion_percent']}% | {a['with_linked_assertions']}/{a['total']} ({a['executable_link_percent']}%) | {r['gate']} |")
    lines += ['', '## 最后运行记录', '', '| 节点 | 候选 | 状态 | PASS | FAIL | BLOCKED / SKIPPED | 定义一致 |', '| --- | --- | --- | --- | --- | --- | --- |']
    for run in execution:
        counts = run['assertion_record_counts']
        lines.append(f"| {run['task_id']} | {run['candidate_role']} | {run['status']} | {counts.get('PASS',0)} | {counts.get('FAIL',0)} | {counts.get('BLOCKED',0)+counts.get('SKIPPED',0)} | {run['case_definition_matches_current']} |")
    lines += ['', '运行行含生命周期记录。定义一致仅核对case/配置指纹，尚未独立认证候选源码和实际部署身份；实际通过率不能替代覆盖率。', '', '## 分母与限制','',
        '- 当前分母是该节点主 workorder 的编号条款、字母子条款和独立表行；累计分母包含明示继承的 workorder。',
        '- 全量分母保留定义、结构、撤回条款及作者约束；适用规范项分母另见 JSON，不暗中移除难测要求。',
        '- Annex、B/current-system 和运行文档仍有独立盘点缺口，不能把主 workorder 入图率称为整个规范包覆盖率。',
        '- `active` 是注册表完整声明；本轮未独立核实所有必需断言闭包。',
        '- 95% 验收仍需完成逐条必需断言审核、可执行实现、夹具与运行证据；真实失败和阻塞必须保留。','',
        '## 节点详细结果','']
    for r in reports:
        stage=r['task_id'].split('_',1)[1].split('-',1)[0]
        lines.append(f'- [{stage} 拓展说明](../{stage}-evaluator-expansion-results.md)；[全量对应表]({stage}-workorder-trace.md)。')
    (output/'DATA-CMP-AUT-coverage-summary.md').write_text('\n'.join(lines)+'\n')
    # This is an explicit acceptance gate, independent of registry linking rates.
    return 10


if __name__=='__main__': raise SystemExit(main())
