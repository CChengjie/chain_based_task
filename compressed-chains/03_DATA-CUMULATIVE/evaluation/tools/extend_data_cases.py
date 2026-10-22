#!/usr/bin/env python3
"""Author fixed DATA checks from the static probe plan, never from run receipts."""
import hashlib
import json
from pathlib import Path
import re
import sys

EVALUATION = Path(__file__).resolve().parents[1]
TASK = EVALUATION.parent
sys.path.insert(0, str(EVALUATION / 'runtime'))
import data_probe

PRODUCER = 'extend_data_cases.py'


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def predicate(group, check, plan, source):
    inventory = json.dumps(sorted(row['id'] for row in plan))
    selected = json.dumps(check['id'])
    controls = json.dumps(sorted(row['id'] for row in plan if row['observable_id'] == 'CONTROL'))
    return (inventory + ' as $inventory | ' + selected + ' as $wanted | ' + controls + ' as $controls | '
            '(.schema == "data-behavior-probe-v1") and (.group == ' + json.dumps(group) + ') and '
            '(.source_binding == ' + json.dumps(source, sort_keys=True) + ') and '
            '(.groups[' + json.dumps(group) + '].completed == true) and '
            '(.status == "PASS" or .status == "PARTIAL" or .status == "FAIL") and '
            '((.checks | map(.id) | sort) == $inventory) and '
            '([.checks[] | select(.id as $id | $controls | index($id) != null)] | all(.[]; .status == "PASS")) and '
            '([.checks[] | select(.id == $wanted)] | length == 1 and all(.[]; .status == "PASS"))')


def authored_cases():
    index = read(EVALUATION / 'review/data-source-contract-index.json')
    owners = {observable['id']: node for node in index['nodes'] for observable in node['observables']}
    source = {'task_id': '03_DATA-CUMULATIVE', **{key: hashlib.sha256((TASK / path).read_bytes()).hexdigest()
              for key, path in [('work_order_sha256', 'R/work-order.md'), ('behavior_sha256', 'R/acceptance-behavior.md'),
                                ('integration_boundary_sha256', 'annexes/integration-boundary.md')]}}
    cases, bindings = [], []
    for group in data_probe.GROUPS:
        case_id = 'complete-data-' + group
        plan = data_probe.planned_checks(group)
        assertions = []
        for check in plan:
            oid = check['observable_id']
            if oid == 'CONTROL':
                continue
            node = owners[oid]
            aid = 'complete-data.' + check['id']
            assertions.append({'id': aid, 'type': 'json', 'contract': 'invariant', 'hard': False,
                               'source': {'kind': 'json_response'},
                               'matcher': {'predicate': predicate(group, check, plan, source)},
                               'rule': 'Fixed DATA observation ' + check['id'] + '; missing, blocked or unsupported checks do not pass.',
                               'workorder_refs': node['behavior_refs']})
            bindings.append({'assertion_id': aid, 'case_id': case_id, 'contract_id': node['contract_id'],
                             'observable_id': oid, 'scope': 'delta', 'producer': PRODUCER,
                             'basis': 'Fixed named-check receipt tied to the DATA source; a passing narrow check is not full Contract certification.',
                             'related_contract_ids': [], 'calibration': 'unverified'})
        cases.append({'id': case_id, 'stage': 'data-complete-observation', 'scope': 'current',
                      'applies_to': ['candidate', 'B', 'ref'], 'depends_on': [],
                      'coverage_scope': 'Fixed predeclared observations; explicit coverage gaps remain uncertified.',
                      'mutates': ['isolated candidate data through prescribed product APIs'],
                      'restores': ['integration client state restored; runner removes isolated application volumes'],
                      'steps': [{'op': 'data_probe', 'group': group, 'assertions': assertions}]})
    return cases, bindings


def migrate_legacy(cases, bindings):
    """Record related replacements without claiming semantic equivalence from clause overlap."""
    path = EVALUATION / 'review/data-case-migration.json'
    if not path.exists():
        return
    document = read(path)
    index = read(EVALUATION / 'review/data-source-contract-index.json')
    owner = {o['id']: n for n in index['nodes'] for o in n['observables']}
    by_clause = {}
    for binding in bindings:
        for ref in owner[binding['observable_id']]['behavior_refs']:
            for clause in ref['provisions']:
                by_clause.setdefault((ref['task_id'], clause), []).append(binding['assertion_id'])
    fixed = {'data-api-documentation': ['complete-data.gateway.documentation.served'],
             'data-provision-4-17-route-boundary': ['complete-data.gateway.models.endpoint'],
             'data-provision-9-10-route-boundary': ['complete-data.gateway.routes.endpoint'],
             'data-provision-14-9-route-boundary': ['complete-data.import.first.succeeds'],
             'data-provision-14-10-route-boundary': ['complete-data.lists.imports.envelope']}
    for entry in document['entries']:
        if entry['disposition'] not in ('replacement_pending', 'partially_replaced'):
            continue
        clauses = {(ref.get('task_id'), clause) for ref in entry.get('source_refs', []) for clause in ref.get('provisions', [])}
        related = sorted({aid for clause in clauses for aid in by_clause.get(clause, [])} | set(fixed.get(entry['case_id'], [])))
        entry.update(replacement_assertion_ids=related, disposition='partially_replaced' if related else 'replacement_pending',
                     producer=PRODUCER, certification='not_certified', coverage_gap=True,
                     unmatched_source_refs=[{'task_id': task, 'provision': clause} for task, clause in sorted(clauses) if (task, clause) not in by_clause],
                     reason='Named current observations are related by reviewed Contract/source ownership. Clause overlap is not proof that every legacy permutation or whole observable is covered; positive/negative execution and explicit remaining gaps govern certification.' if related else 'No equivalent fixed current observation exists yet; the former case remains an explicit verification gap.')
    write(path, document)


def main():
    new_cases, new_bindings = authored_cases()
    identities = {case['id'] for case in new_cases}
    cases_path, manifest_path = EVALUATION / 'config/cases.json', EVALUATION / 'config/manifest.json'
    cases, manifest = read(cases_path), read(manifest_path)
    retained = [case for case in cases['cases'] if case['id'] not in identities]
    position = next((i for i, case in enumerate(retained) if case['id'] in ('complete-real-time-lifetimes', 'complete-network-observation')), len(retained))
    cases['cases'] = retained[:position] + new_cases + retained[position:]
    order = [cid for cid in manifest['case_order'] if cid not in identities]
    position = next((i for i, cid in enumerate(order) if cid in ('complete-real-time-lifetimes', 'complete-network-observation')), len(order))
    manifest['case_order'] = order[:position] + [case['id'] for case in new_cases] + order[position:]
    manifest['current_cases'] = [cid for cid in manifest['current_cases'] if cid not in identities] + [case['id'] for case in new_cases]
    manifest['contract_scope'].update({case['id']: 'current' for case in new_cases})
    binding_path = EVALUATION / 'review/assertion-bindings.json'
    binding_document = read(binding_path)
    binding_document['bindings'] = [row for row in binding_document['bindings'] if row.get('producer') != PRODUCER] + new_bindings
    write(cases_path, cases); write(manifest_path, manifest); write(binding_path, binding_document)
    migrate_legacy(cases, new_bindings)
    write(EVALUATION / 'review/data-probe-inventory.json', {
        'schema': 'data-static-probe-inventory-v1', 'producer': PRODUCER,
        'checks': data_probe.planned_checks(), 'assertion_count': len(new_bindings),
        'certification': 'unverified', 'inventory_basis': 'Source-authored static CHECKS; no run receipt determines expected checks.'})
    print(json.dumps({'cases': len(new_cases), 'assertions': len(new_bindings), 'planned_checks': len(data_probe.planned_checks())}))


if __name__ == '__main__':
    main()
