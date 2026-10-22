#!/usr/bin/env python3
"""Record Contract evidence and remaining gaps without certifying or changing coverage."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cell(value):
    return str(value).replace('|', '\\|').replace('\n', ' ')


def generate(evaluation, summary_path, calibration_path):
    task = evaluation.parent
    projection = load(evaluation / 'config/contract-evaluators.json')
    manifest = load(evaluation / 'config/manifest.json')
    cases = load(evaluation / 'config/cases.json')
    baseline = load(evaluation / 'config/baseline.json')
    dag = json.loads(subprocess.check_output([
        'ruby', '-rjson', '-ryaml', '-e',
        'puts JSON.generate(YAML.safe_load(File.read(ARGV[0]), aliases: false))',
        str(task / manifest['contract_dag'])], text=True))
    summary = load(summary_path)
    calibration = load(calibration_path) if calibration_path else {}
    results = {r['assertion_id']: r for r in summary.get('cases', [])}
    matcher_results = {r['assertion_id']: r for r in calibration.get('assertions', [])}
    assertions = {}
    for case in cases['cases']:
        for step in case['steps']:
            for assertion in step.get('assertions', []):
                assertions[assertion['id']] = dict(case_id=case['id'], operation=step['op'])
    semantic_match = all(
        projected['contract_id'] == node['contract_id'] and
        [(o['observable_id'], o['statement']) for o in projected['observables']] ==
        [(o['id'], o['statement']) for o in node['observables']]
        for projected, node in zip(projection['nodes'], dag['nodes']))
    semantic_match = semantic_match and len(projection['nodes']) == len(dag['nodes'])
    fingerprints_match = summary.get('case_fingerprint') == manifest.get('case_fingerprint')
    if summary.get('case_content_fingerprint') is not None:
        fingerprints_match = fingerprints_match and summary['case_content_fingerprint'] == manifest.get('case_content_fingerprint')
    fingerprints_match = fingerprints_match and summary.get('contract_fingerprint') == baseline.get('contract_fingerprint')
    fingerprints_match = fingerprints_match and summary.get('case_selection', {}).get('complete_inventory') is True
    calibration_matches = bool(calibration) and calibration.get('production_runner_sha256') == digest(evaluation / 'run.sh')
    calibration_matches = calibration_matches and calibration.get('cases_sha256') == digest(evaluation / 'config/cases.json')
    calibration_matches = calibration_matches and calibration.get('positive_run_case_fingerprint') == manifest.get('case_fingerprint')
    if calibration.get('positive_run_case_content_fingerprint') is not None:
        calibration_matches = calibration_matches and calibration['positive_run_case_content_fingerprint'] == manifest.get('case_content_fingerprint')
    calibration_positive_complete = calibration.get('positive_run_status') == 'PASS' and calibration.get('positive_run_full_evidence') is True
    mutants = calibration.get('source_mutants', [])
    records = []
    for node in projection['nodes']:
        observables = []
        all_ids = set()
        for observable in node['observables']:
            ids = observable['assertion_ids']
            all_ids.update(ids)
            rows = []
            for aid in ids:
                result = results.get(aid, {})
                rows.append(dict(assertion_id=aid, **assertions.get(aid, {}),
                                 status=result.get('status', 'NOT_EXECUTED'),
                                 evidence=result.get('evidence'),
                                 matcher_calibration=matcher_results.get(aid, {}).get('status', 'NOT_CALIBRATED')))
            observables.append(dict(observable_id=observable['observable_id'], statement=observable['statement'],
                                    assertions=rows, unverified=observable['observable_id'] in node['unverified_observable_ids'],
                                    all_mapped_assertions_pass=bool(rows) and all(r['status'] == 'PASS' for r in rows)))
        relevant_mutants = []
        for mutant in mutants:
            affected = all_ids.intersection(mutant.get('failed_assertion_ids', []))
            if affected:
                negative_summary_path = Path(mutant.get('evidence') or '') / 'summary.json'
                negative_summary = load(negative_summary_path) if negative_summary_path.is_file() else {}
                relevant_mutants.append(dict(mutant=mutant['mutant'], status=mutant['status'],
                                              failed_assertion_ids=sorted(affected), evidence=mutant.get('evidence'),
                                              mutation=mutant.get('mutation'), audit_source=mutant.get('audit_source'),
                                              source_runtime_fingerprint=negative_summary.get('case_fingerprint'),
                                              source_cases_fingerprint=negative_summary.get('case_content_fingerprint'),
                                              matches_final_runtime=negative_summary.get('case_fingerprint') == manifest.get('case_fingerprint'),
                                              freshness_boundary='Older negatives can support unchanged assertions; they do not certify the final complete acquisition runtime.'))
        records.append(dict(contract_id=node['contract_id'], provisions=[p for ref in node['requirement_source_refs'] for p in ref['provisions']],
                            coverage=node['coverage'], coverage_reason=node.get('coverage_reason'),
                            limitations=node['limitations'], observables=observables, behavior_mutants=relevant_mutants,
                            all_mapped_assertions_pass=bool(all_ids) and all(results.get(aid, {}).get('status') == 'PASS' for aid in all_ids),
                            complete_verification_claim=semantic_match and fingerprints_match and calibration_matches and calibration_positive_complete and summary.get('status') == 'PASS' and node['coverage'] == 'active' and not node['unverified_observable_ids'] and
                            all(results.get(aid, {}).get('status') == 'PASS' for aid in all_ids) and
                            all(bool(o['assertion_ids']) for o in node['observables'])))
    return dict(schema='fnd-work-order-verification-v1', summary_path=str(summary_path), calibration_path=str(calibration_path) if calibration_path else None,
                source_hashes=dict(dag=digest(task / manifest['contract_dag']), projection=digest(evaluation / 'config/contract-evaluators.json'),
                                   cases=digest(evaluation / 'config/cases.json'), summary=digest(summary_path)),
                dag_projection_semantics_match=semantic_match, evaluation_fingerprints_match=fingerprints_match,
                calibration_inputs_match=calibration_matches, calibration_positive_complete=calibration_positive_complete,
                calibration_positive_runtime_fingerprint=calibration.get('positive_run_case_fingerprint'),
                final_runtime_fingerprint=manifest.get('case_fingerprint'), status=summary.get('status'), score=summary.get('score'),
                assertion_score=summary.get('assertion_score'),
                assertion_counts=dict(case_inventory=len(assertions),
                                      passed=summary.get('passed_assertions'), applicable=summary.get('applicable_assertions'),
                                      current=summary.get('score_breakdown', {}).get('current', {})), contracts=records,
                non_normative_obligations=[o for o in dag['source_obligations'] if not o['normative']],
                interpretation='Active records inherit the configured certification boundary. Passing mapped assertions and matcher calibration alone do not establish complete Contract verification. Stale evidence is disclosed, never promoted.')


def markdown(record):
    lines = ['# 01 work-order 逐条验证记录', '',
             f"候选结果：{record['status']}；正式分数：{record['score']}；诊断分数：{record['assertion_score']}。", '',
             f"用例断言库存：{record['assertion_counts']['case_inventory']}；包含运行控制的通过/适用断言：{record['assertion_counts']['passed']}/{record['assertion_counts']['applicable']}。", '',
             f"DAG/投影语义一致：{record['dag_projection_semantics_match']}；评测输入指纹一致：{record['evaluation_fingerprints_match']}；校准输入一致：{record['calibration_inputs_match']}。", '',
             f"校准正例完整 PASS：{record['calibration_positive_complete']}；最终运行指纹：`{record['final_runtime_fingerprint']}`。", '',
             'partial/deferred 仍有验证缺口；已映射断言通过、matcher 校准成功或击杀一个反例，都不会自动证明整个 Contract 完整验证。', '',
             f"正例来源：[{record['summary_path']}]({record['summary_path']})", '',
             f"反例/校准来源：{record['calibration_path'] or '尚未提供'}", '']
    if not record['evaluation_fingerprints_match'] or not record['calibration_inputs_match'] or not record['calibration_positive_complete']:
        lines.extend(['**证据缺失或已过期：需重新运行对应验证后再用于验收。**', ''])
    for contract in record['contracts']:
        lines.extend([f"## {contract['contract_id']}", '',
                      f"条款：{', '.join(contract['provisions'])}；覆盖状态：**{contract['coverage']}**；已映射断言全部通过：{contract['all_mapped_assertions_pass']}。", '',
                      '| Observable 与规定行为 | 正例断言 / 结果 | Matcher 正反例 | 真实错误实现反例 | 证据 |',
                      '| --- | --- | --- | --- | --- |'])
        for observable in contract['observables']:
            rows = observable['assertions']
            aids = {r['assertion_id'] for r in rows}
            mutation_names = [m['mutant']+'='+m['status']+('（最终运行指纹）' if m['matches_final_runtime'] else '（旧运行指纹；仅支持未变断言）') for m in contract['behavior_mutants'] if aids.intersection(m['failed_assertion_ids'])]
            evidence = sorted({r['evidence'] for r in rows if r['evidence']})
            lines.append('| '+ ' | '.join(cell(v) for v in [observable['observable_id']+': '+observable['statement'],
                '; '.join(r['assertion_id']+'='+r['status'] for r in rows) or '无映射断言',
                '; '.join(r['assertion_id']+'='+r['matcher_calibration'] for r in rows) or '未校准',
                ', '.join(mutation_names) or '未取得相关击杀证据', '; '.join(evidence) or '无'])+' |')
        lines.extend(['', '未完整验证：'+('; '.join(contract['limitations']) or '配置未声明剩余缺口。'), ''])
    lines.extend(['## 非强制条款', '', '下列条款保留来源记录，不转换为评分节点：', ''])
    lines.extend(f"- {o['source']['locator']}：{o['disposition']}" for o in record['non_normative_obligations'])
    return '\n'.join(lines)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--summary', type=Path, required=True)
    parser.add_argument('--calibration', type=Path)
    parser.add_argument('--output', type=Path, required=True, help='Output .json path; a sibling .md is written.')
    args = parser.parse_args()
    evaluation = Path(__file__).resolve().parents[1]
    record = generate(evaluation, args.summary.resolve(), args.calibration.resolve() if args.calibration else None)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, ensure_ascii=False, indent=2)+'\n')
    args.output.with_suffix('.md').write_text(markdown(record))
    print(json.dumps(dict(output=str(args.output), contracts=len(record['contracts']), evaluation_fingerprints_match=record['evaluation_fingerprints_match'],
                          calibration_inputs_match=record['calibration_inputs_match']), ensure_ascii=False))


if __name__ == '__main__':
    main()
