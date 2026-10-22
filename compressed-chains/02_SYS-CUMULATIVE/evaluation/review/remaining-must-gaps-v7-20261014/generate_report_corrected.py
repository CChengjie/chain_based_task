#!/usr/bin/env python3
"""Snapshot actual projection coverage; write only a new child of this directory."""
import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

OUT = Path(__file__).resolve().parent
E = OUT.parents[1]
sys.path.insert(0, str(E / 'runtime'))
sys.path.insert(0, str(E / 'tools'))
from candidate_source import snapshot
from evaluator_source import snapshot as evaluator_snapshot
from run_two_candidates import acceptance_checks, frozen_inputs


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def assertion_digest(path):
    # Match run.sh and tools/certify_configuration.py: evidence paths and JSONL
    # whitespace are not part of the canonical assertion outcome projection.
    rows = [json.loads(line) for line in path.read_text().splitlines() if line]
    if len({row['assertion_id'] for row in rows}) != len(rows):
        raise ValueError('duplicate assertion identities')
    outcomes = [{key: row.get(key) for key in ('assertion_id', 'scope', 'status', 'applicable')}
                for row in sorted(rows, key=lambda row: row['assertion_id'])]
    return hashlib.sha256((json.dumps(outcomes, separators=(',', ':'), ensure_ascii=False)+'\n').encode()).hexdigest()


def source_constants(path, names):
    # Read reviewed source without importing or executing the runtime probe.
    def integer(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return node.value
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
            return integer(node.left) * integer(node.right)
        raise ValueError('unsupported lifetime constant expression')
    values = {}
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in names:
                    values[target.id] = integer(node.value)
    if set(values) != set(names):
        raise ValueError('required lifetime constants are absent')
    return values


def lifetime_corroboration(data, evaluator_source):
    """Corroborate redacted public session TTLs, never infer them from PASS alone."""
    source = E / 'runtime/long_horizon.py'
    attachment = E / 'runtime/attachment_receipts.py'
    expected = {'RESET_TTL': 900, 'LINK_TTL': 900, 'IDLE_TTL': 1800,
                'ABSOLUTE_TTL': 28800, 'BEFORE_MARGIN': 10, 'AFTER_MARGIN': 5,
                'KEEPALIVE_INTERVAL': 1200}
    constants = source_constants(source, expected)
    attachment_constants = source_constants(attachment, {'TTL'})
    rows = data.get('checks', [])
    observed = {row['id']: row for row in rows}
    checks = {
        'frozen_probe_source_bound': all(evaluator_source['files'].get(str(path.relative_to(E))) == sha(path)
                                       for path in (source, attachment)),
        'fixed_source_lifetimes': constants == expected and attachment_constants == {'TTL': 3600},
        'public_lifetimes_match_redaction_schema': data.get('lifetimes_seconds') == {
            'reset': 900, 'link': 900, 'idle_session': '<REDACTED>',
            'absolute_session': '<REDACTED>', 'attachment_receipt': 3600},
        'real_elapsed_and_no_gaps': data.get('schema') == 'sys-long-horizon-v1'
            and data.get('status') == 'PASS' and data.get('elapsed_seconds', 0) >= 28800
            and data.get('clock') == 'real monotonic time; product clock unmodified'
            and data.get('coverage_gaps') == [],
        'all_recorded_checks_passed': bool(rows) and len(rows) == len(observed)
            and all(row.get('status') == 'PASS' for row in rows),
    }
    boundary_observations = {}
    for kind, ttl, before_field in (('idle', constants['IDLE_TTL'], 'expired'),
                                    ('absolute', constants['ABSOLUTE_TTL'], 'authenticated')):
        before = observed.get('session.'+kind+'.before', {})
        after = observed.get('session.'+kind+'.after', {})
        setup = observed.get('setup.'+kind+('.before' if kind == 'idle' else ''), {})
        before_actual, after_actual = before.get('actual', {}), after.get('actual', {})
        before_age = before_actual.get('age_lower_bound_seconds', -1)
        after_age = after_actual.get('age_lower_bound_seconds', -1)
        setup_seconds = setup.get('operation_seconds', -1)
        checks[kind+'_boundary_observed'] = (
            before.get('status') == after.get('status') == setup.get('status') == 'PASS'
            and setup_seconds >= 0
            and ttl - constants['BEFORE_MARGIN'] - setup_seconds - 1 <= before_age < ttl
            and after_age >= ttl + constants['AFTER_MARGIN']
            and before_actual.get(before_field) is (kind == 'absolute')
            and after_actual.get('expired') is True)
        boundary_observations[kind] = {'before_age_lower_bound_seconds': before_age,
                                      'after_age_lower_bound_seconds': after_age}
    checks['idle_sliding_observed'] = (
        observed.get('session.idle.sliding-before', {}).get('actual', {}).get('authenticated_after_original_idle_deadline') is True
        and observed.get('session.idle.sliding-after', {}).get('actual', {}).get('expired') is True)
    checks['absolute_keepalive_observed'] = all(
        observed.get('session.absolute.keepalive-'+str(offset), {}).get('actual', {}).get('authenticated') is True
        for offset in range(constants['KEEPALIVE_INTERVAL'], constants['ABSOLUTE_TTL']-constants['BEFORE_MARGIN'], constants['KEEPALIVE_INTERVAL']))
    checks['in_lifetime_restarts_observed'] = all(
        observed.get(key, {}).get('actual', {}).get('ready') is True
        and 0 < observed[key].get('elapsed_seconds', -1) < deadline
        for key, deadline in (('restart.during-token-lifetimes', constants['RESET_TTL']),
                              ('restart.during-absolute-session', constants['ABSOLUTE_TTL'])))
    return {'accepted': all(checks.values()), 'checks': checks,
            'source_constants': constants, 'attachment_constants': attachment_constants,
            'source_sha256': {str(path.relative_to(E)): sha(path) for path in (source, attachment)},
            'session_boundary_observations': boundary_observations,
            'interpretation': 'Public session duration fields remain redacted. Fixed durations are corroborated by hash-bound frozen probe source, real before/after ages, keepalive and restart observations. This adds no negative calibration and certifies no Contract.'}


def complete_runs(root, candidate_source, evaluator_source):
    """Do not turn quick, setup, old-source or in-progress receipts into success."""
    result = {'status': 'NOT_SUPPLIED', 'two_complete_current_runs': False,
              'root': str(root) if root else None, 'rounds': [], 'errors': []}
    if root is None:
        return result
    if not (root / 'results.json').is_file():
        result['status'] = 'NOT_COMPLETED'
        return result
    try:
        results = read(root / 'results.json')
        if not isinstance(results, list):
            raise ValueError('two-run results are not a list')
        result['results_sha256'] = sha(root / 'results.json')
        result['frozen_inputs_match_current'] = (
            read(root / 'frozen-inputs.json') == frozen_inputs(E.parent / 'ref-answer/customer-system'))
        stable = []
        for number in (1, 2):
            rows = [row for row in results if row.get('round') == number]
            summaries = list((root / ('round-' + str(number))).glob('*-candidate/summary.json'))
            if len(rows) != 1 or len(summaries) != 1:
                result['rounds'].append({'round': number, 'complete': False,
                                         'reason': 'exactly one result and candidate summary are required'})
                continue
            path = summaries[0]
            summary = read(path)
            receipts = [(p, read(p)) for p in sorted((path.parent / 'requests').glob('sys-probe-*.json'))]
            long = [(p, data) for p, data in receipts if data.get('schema') == 'sys-long-horizon-v1']
            lifetime = lifetime_corroboration(long[0][1], evaluator_source) if len(long) == 1 else None
            checks = {
                **acceptance_checks(summary),
                'wrapper_result_passed': rows[0].get('exit_code') == 0 and rows[0].get('status') == 'PASS'
                    and rows[0].get('real_lifetimes_complete') is True,
                'summary_passed': summary.get('status') == 'PASS' and summary.get('score') == 100
                    and summary.get('assertion_score') == 100,
                'candidate_receipt_matches_current': read(path.parent / 'candidate-source.json') == candidate_source,
                'evaluator_receipt_matches_current': read(path.parent / 'evaluator-source.json') == evaluator_source,
                'assertions_digest_matches': assertion_digest(path.parent / 'assertions.jsonl') == summary.get('assertions_sha256'),
                'real_lifetime_receipt': lifetime is not None and lifetime['accepted'],
            }
            stable.append([{key: node.get(key) for key in
                            ('contract_id', 'status', 'observed_status', 'score', 'applicability', 'coverage')}
                           for node in summary.get('contracts', [])])
            result['rounds'].append({'round': number, 'complete': all(checks.values()), 'checks': checks,
                                     'summary': str(path), 'summary_sha256': sha(path),
                                     'lifetime_corroboration': lifetime,
                                     'long_receipts': [{'path': str(p), 'sha256': sha(p), 'status': data.get('status'),
                                                        'elapsed_seconds': data.get('elapsed_seconds')} for p, data in long]})
        result['stable_contract_results'] = len(stable) == 2 and stable[0] == stable[1]
        result['two_complete_current_runs'] = (len(results) == 2 and result['frozen_inputs_match_current']
            and len(result['rounds']) == 2 and all(row['complete'] for row in result['rounds'])
            and result['stable_contract_results'])
        result['status'] = 'TWO_COMPLETE_CURRENT_RUNS' if result['two_complete_current_runs'] else 'INCOMPLETE_OR_NOT_ACCEPTED'
    except (OSError, ValueError, KeyError, TypeError) as error:
        result['status'] = 'UNVERIFIABLE'
        result['errors'].append(type(error).__name__ + ': ' + str(error))
    return result


def make_report(complete_root):
    paths = {'projection': E / 'config/contract-evaluators.json', 'dag': E.parent / 'R/contract-dag.yaml',
             'bindings': E / 'review/assertion-bindings.json', 'cases': E / 'config/cases.json',
             'v7_freeze': E / 'review/runtime-freeze-v7-20261014/freeze.json'}
    hashes = {key: sha(path) for key, path in paths.items()}
    projection = read(paths['projection'])
    inventory = projection['nodes']
    nodes = {node['contract_id']: node for node in inventory}
    if len(nodes) != len(inventory):
        raise ValueError('duplicate Contract identities')
    assertions = {}
    for case in read(paths['cases'])['cases']:
        for step in case['steps']:
            for assertion in step.get('assertions', []):
                if assertion['id'] in assertions:
                    raise ValueError('duplicate authored assertion identity')
                assertions[assertion['id']] = {'assertion_id': assertion['id'], 'case_id': case['id'],
                                                'step_operation': step['op'], 'type': assertion['type']}
    applicable = {cid: node for cid, node in nodes.items() if node['applicability'] == 'applicable'}
    superseded = sorted(cid for cid, node in nodes.items() if node['applicability'] == 'superseded')
    if len(applicable) + len(superseded) != len(nodes):
        raise ValueError('unknown applicability state')
    counts = Counter(node['coverage'] for node in applicable.values())
    if set(counts) - {'active', 'partial', 'deferred'}:
        raise ValueError('unknown coverage state')
    remaining, active = [], []
    for cid, node in sorted(applicable.items()):
        if node['coverage'] == 'active':
            active.append({'contract_id': cid, 'weight': node['weight'],
                           'source_refs': node['requirement_source_refs'],
                           'observable_ids': [o['observable_id'] for o in node['observables']]})
            continue
        unverified = set(node['unverified_observable_ids'])
        observables = []
        for observable in node['observables']:
            oid = observable['observable_id']
            aids = observable.get('assertion_ids', [])
            if set(aids) - set(assertions):
                raise ValueError('bound assertion absent from authored cases: ' + oid)
            gap = ('NO_BOUND_ASSERTION' if not aids else 'BOUND_BUT_UNCERTIFIED' if oid in unverified
                   else 'OBSERVABLE_CERTIFIED_CONTRACT_PENDING')
            observables.append({'observable_id': oid, 'statement': observable['statement'],
                                'verification_gap': gap, 'observable_certified': oid not in unverified,
                                'bound_assertion_ids': aids,
                                'existing_assertions': [assertions[aid] for aid in aids]})
        remaining.append({'contract_id': cid, 'coverage': node['coverage'], 'weight': node['weight'],
                          'source_refs': node['requirement_source_refs'], 'observables': observables,
                          'unverified_observable_ids': sorted(unverified),
                          'effective_prerequisites': node.get('effective_prerequisites', []),
                          'unmet_active_prerequisites': [dep for dep in node.get('effective_prerequisites', [])
                                                         if nodes[dep]['coverage'] != 'active'],
                          'coverage_reason': node.get('coverage_reason'), 'limitations': node.get('limitations', [])})
    product = snapshot(E.parent / 'ref-answer/customer-system')
    evaluator = evaluator_snapshot(E)
    freeze = read(paths['v7_freeze'])
    observations = [o for node in remaining for o in node['observables']]
    gap_counts = Counter(o['verification_gap'] for o in observations)
    result = {'schema': 'sys-remaining-must-gaps-v4', 'created_at': datetime.now(timezone.utc).isoformat(),
              'certifies_contracts': False,
              'snapshot': {'file_sha256': hashes, 'candidate_tree_sha256': product['tree_sha256'],
                           'evaluator_tree_sha256': evaluator['tree_sha256'],
                           'candidate_matches_v7': product['tree_sha256'] == freeze['candidate_tree_sha256'],
                           'evaluator_matches_v7': evaluator['tree_sha256'] == freeze['evaluator_tree_sha256']},
              'counts': {'historical': len(nodes), 'applicable': len(applicable), 'superseded': len(superseded),
                         'active': counts['active'], 'partial': counts['partial'], 'deferred': counts['deferred'],
                         'not_active_contracts': len(remaining), 'not_active_observables': len(observations),
                         'observable_gaps': dict(gap_counts)},
              'active_contracts': active, 'not_active_contracts': remaining,
              'superseded_contract_ids': superseded,
              'complete_evaluation': complete_runs(complete_root, product, evaluator),
              'known_product_boundary': {'contract_id': 'SYS-MAIL-RETRY', 'provision': '16.26',
                  'detail': 'Same-process SMTP acceptance followed by failed database commit was reproduced and repaired. A process crash between SMTP acceptance and durable result commit can still lose the in-memory result and permit resend after restart. The crash window has not been independently fault-injected; this report does not claim distributed exactly-once delivery.'},
              'known_observation_gap': {'contract_id': 'SYS-OIDC-FLOW', 'provision': '11.4',
                  'detail': 'Independent City authorization-code redemption with the verifier matching its S256 challenge is missing. Authorization parameters and a successful application callback do not alone prove this exchange.'},
              'interpretation': ['Coverage is copied from the actual projection, never inferred from an earlier target count.',
                  'Active means certified observable coverage, not proof that the current full candidate run passed.',
                  'NO_BOUND_ASSERTION and BOUND_BUT_UNCERTIFIED are evidence gaps, not findings that product functionality is absent.',
                  'An individually certified observable can belong to a partial Contract while another observable or prerequisite is uncertified.',
                  'Even two passing full runs do not fill unbound or uncertified obligations; no whole-work-order completion is inferred.']}
    validation = {'contract_partition_complete': len(active) + len(remaining) == len(applicable),
                  'all_nonactive_observables_listed': len(observations) == sum(len(n['observables']) for n in applicable.values() if n['coverage'] != 'active'),
                  'nonactive_contracts_exactly_once': len({n['contract_id'] for n in remaining}) == len(remaining),
                  'inputs_unchanged': all(sha(path) == hashes[key] for key, path in paths.items()),
                  'candidate_unchanged': snapshot(E.parent / 'ref-answer/customer-system') == product,
                  'evaluator_unchanged': evaluator_snapshot(E) == evaluator}
    if not all(validation.values()):
        raise ValueError('report inventory reconciliation or read-only source check failed')
    return result, validation


def markdown(result):
    c = result['counts']; lifetime = result['complete_evaluation']
    lines = ['# 02 当前需求验证覆盖', '',
             f"历史 {c['historical']} 个 Contract；适用 {c['applicable']}，superseded {c['superseded']}。",
             f"实际覆盖：**active {c['active']}、partial {c['partial']}、deferred {c['deferred']}**。数量直接读取当前 projection。", '',
             f"未 active 的 {c['not_active_contracts']} 个 Contract 共列出 {c['not_active_observables']} 个 observable。",
             '认证覆盖与本次产品运行结果分别报告；没有把历史候选清单当成已认证数量。', '',
             '## 真实时长与完整评测', '', f"两轮证据状态：`{lifetime['status']}`。"]
    lines += ['两轮当前版本完整评测、真实期限、分数、执行、清理和稳定性核对均满足。真实期限正例已完成；缺少反例校准的期限 Contract 仍保持 partial，本报告不增加 active。'] if lifetime['two_complete_current_runs'] else [
        '尚不能确认两轮当前版本完整评测已通过；不得声称已完成真实 8 小时验证。详见 JSON 中逐轮检查或缺失原因。']
    lines += ['', '## 已知产品边界与观察缺口', '', result['known_product_boundary']['detail'], '',
              result['known_observation_gap']['detail'], '',
              '## 实际 active 清单', '', '以下仅表示 projection 已认证，不替代当前完整运行成绩。', '']
    lines += ['- `' + row['contract_id'] + '`' for row in result['active_contracts']] or ['当前无 active。']
    lines += ['', '## 每项未 active Contract 的观察记录', '',
              '`NO_BOUND_ASSERTION`：无绑定断言。`BOUND_BUT_UNCERTIFIED`：已有断言但证据尚未完整认证。',
              '`OBSERVABLE_CERTIFIED_CONTRACT_PENDING`：该 observable 已认证，所在 Contract 仍有其他 observable 或前置缺口。']
    for node in result['not_active_contracts']:
        refs = '; '.join(r.get('task_id', '') + ' ' + ','.join(r.get('provisions', [])) for r in node['source_refs'])
        lines += ['', '### `' + node['contract_id'] + '`', '', f"覆盖：{node['coverage']}。条款：{refs}。",
                  '当前覆盖原因：' + str(node['coverage_reason'])]
        if node['unmet_active_prerequisites']:
            lines += ['未认证前置：' + ', '.join(node['unmet_active_prerequisites'])]
        for observable in node['observables']:
            lines += ['', '- `' + observable['observable_id'] + '` **' + observable['verification_gap'] + '**：'
                      + observable['statement'].replace('\n', ' ')]
            lines += ['  已有断言：' + ('；'.join('`' + a['assertion_id'] + '`（case `' + a['case_id'] + '`）'
                                               for a in observable['existing_assertions']) or '无')]
    lines += ['', '## 适用性及来源', '',
              'Superseded：' + ', '.join('`' + cid + '`' for cid in result['superseded_contract_ids']), '',
              '产品 tree：`' + result['snapshot']['candidate_tree_sha256'] + '`',
              'Evaluator tree：`' + result['snapshot']['evaluator_tree_sha256'] + '`', '',
              '本报告只读取当前 projection 和已有证据，不修改覆盖状态、产品或历史报告。未认证不等于产品失败；已认证子集满分不等于整个 work-order 已完整验证。']
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot-name', required=True, help='New immutable child directory name')
    parser.add_argument('--complete-run-root', type=Path, help='Explicit directory produced by run_two_candidates.py')
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,100}', args.snapshot_name):
        parser.error('snapshot name must be a simple child-directory name')
    destination = OUT / args.snapshot_name
    if destination.exists():
        parser.error('snapshot already exists; use a new name, never overwrite evidence')
    result, validation = make_report(args.complete_run_root.resolve() if args.complete_run_root else None)
    destination.mkdir()
    (destination / 'remaining-must-gaps.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    (destination / 'remaining-must-gaps.md').write_text(markdown(result))
    (destination / 'validation.json').write_text(json.dumps(validation, indent=2) + '\n')
    print(json.dumps({'snapshot': str(destination), 'counts': result['counts'],
                      'complete_evaluation': result['complete_evaluation']['status']}))


if __name__ == '__main__':
    main()
