#!/usr/bin/env python3
"""Migrate reviewed parent source inventory into a cumulative child.

This copies source bindings and obligations, never assertions or runtime results.
New parent contracts without child test implementations remain deferred. Requires
PyYAML, as does the existing compressed-chain authoring pipeline.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import yaml


import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from evaluation_layout import path as evaluation_path, relative as evaluation_relative
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def migrate(parent, child):
    pp, cp = parent / 'R/contract-dag.yaml', child / 'R/contract-dag.yaml'
    parent_bytes, child_bytes = pp.read_bytes(), cp.read_bytes()
    parent_hash = hashlib.sha256(parent_bytes).hexdigest()
    child_hash = hashlib.sha256(child_bytes).hexdigest()
    pd, cd = yaml.safe_load(parent_bytes), yaml.safe_load(child_bytes)
    inherited = {s['task_id'] for s in pd['behavior_sources']}
    if cd['task_id'] in inherited:
        raise ValueError('parent contains child source; inheritance would be cyclic')
    before = copy.deepcopy(cd['behavior_sources'])
    old_obligations = [o for o in cd['source_obligations'] if o['source']['task_id'] in inherited]
    cd['behavior_sources'] = [dict(s, role='inherited') for s in pd['behavior_sources']] + [s for s in cd['behavior_sources'] if s['task_id'] not in inherited]
    cd['source_obligations'] = copy.deepcopy(pd['source_obligations']) + [o for o in cd['source_obligations'] if o['source']['task_id'] not in inherited]
    node_by_id = {n['contract_id']: n for n in cd['nodes']}
    additions = []
    for pn in pd['nodes']:
        key = pn['contract_id']
        if key not in node_by_id:
            n = copy.deepcopy(pn)
            n['scope'] = 'inherited'
            cd['nodes'].append(n)
            node_by_id[key] = n
            additions.append(key)
        else:
            cn = node_by_id[key]
            own_refs = [r for r in cn.get('behavior_refs', []) if r['task_id'] not in inherited]
            cn['behavior_refs'] = copy.deepcopy(pn.get('behavior_refs', [])) + own_refs
    edges = {(e['from'], e['to'], e.get('relation')) for e in cd['edges']}
    for edge in pd['edges']:
        key = edge['from'], edge['to'], edge.get('relation')
        if key not in edges:
            cd['edges'].append(copy.deepcopy(edge)); edges.add(key)
    cd['snapshot']['predecessor'] = {'task_id': pd['task_id'], 'contract_dag_sha256': parent_hash}
    cd['generation']['inherited_inventory_migration'] = 'evaluation/' + evaluation_relative(child / 'evaluation', 'inherited-source-migration.json')
    projection_path = evaluation_path(child / 'evaluation', 'contract-evaluators.json')
    projection = json.loads(projection_path.read_text())
    projected = {n['contract_id']: n for n in projection['nodes']}
    for node in cd['nodes']:
        key = node['contract_id']
        if key in projected:
            projected[key]['requirement_source_refs'] = copy.deepcopy(node.get('behavior_refs', []))
        else:
            projection['nodes'].append({
                'contract_id': key, 'title': node['title'], 'scope': 'inherited', 'weight': node['weight'],
                'prerequisites': [], 'coverage': 'deferred', 'aggregation': 'all_observables',
                'requirement_source_refs': copy.deepcopy(node.get('behavior_refs', [])),
                'validation_expectations': {'ref': 'PASS', 'B': 'PASS'},
                'observables': [{'observable_id': o['id'], 'statement': o['statement'],
                                 'evaluator_kind': 'integration', 'assertion_ids': []} for o in node.get('observables', [])],
                'evidence_classes': [], 'evidence_strength': 'none',
                'limitations': ['Inherited inventory is current, but the parent executable case has not been ported to this child.'],
                'unverified_observable_ids': [o['id'] for o in node.get('observables', [])],
                'coverage_reason': 'missing_child_executable_adapter'
            })
    # Preserve existing execution order. New inventory-only nodes add no runnable
    # prerequisites and are explicitly untested, rather than inheriting proof.
    projection['topological_order'] += additions
    report = {'schema': 'cumulative-inventory-migration-v1', 'parent_task': pd['task_id'],
        'child_task': cd['task_id'], 'parent_dag_sha256': parent_hash, 'old_child_dag_sha256': child_hash,
        'old_inherited_sources': before, 'new_inherited_sources': cd['behavior_sources'],
        'old_inherited_obligation_count': len(old_obligations), 'new_inherited_obligation_count': len(pd['source_obligations']),
        'new_contracts_without_child_cases': additions,
        'runtime_results_transferred': False,
        'note': 'Source migration only. Review assertions and execution separately; no inherited pass or complete coverage is claimed.'}
    if digest(pp) != parent_hash or digest(cp) != child_hash:
        raise ValueError('source DAG changed during inventory migration; retry with frozen inputs')
    return cd, projection, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--child', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    dag, projection, report = migrate(args.parent.resolve(), args.child.resolve())
    if args.apply:
        parent_bytes = (args.parent / 'R/contract-dag.yaml').read_bytes()
        if hashlib.sha256(parent_bytes).hexdigest() != report['parent_dag_sha256'] or digest(args.child / 'R/contract-dag.yaml') != report['old_child_dag_sha256']:
            raise ValueError('source DAG changed before apply; retry with frozen inputs')
        evaluation = args.child / 'evaluation'
        archive = evaluation_path(evaluation, 'historical-pre-inheritance')
        archive.mkdir(exist_ok=True)
        for path in (args.child / 'R/contract-dag.yaml', evaluation_path(evaluation, 'contract-evaluators.json')):
            dest = archive / path.name
            if not dest.exists(): dest.write_bytes(path.read_bytes())
        dag_path = args.child / 'R/contract-dag.yaml'
        dag_path.write_text(yaml.safe_dump(dag, sort_keys=False, allow_unicode=True, width=1000))
        projection['sources']['dag']['sha256'] = digest(dag_path)
        (evaluation_path(evaluation, 'contract-evaluators.json')).write_text(json.dumps(projection, indent=2, ensure_ascii=False) + '\n')
        snapshot_root = evaluation / 'history' if (evaluation / 'config/layout.json').is_file() else evaluation
        snapshot_root.mkdir(exist_ok=True)
        parent_snapshot = snapshot_root / ('inherited-parent-' + report['parent_dag_sha256'] + '.yaml')
        if not parent_snapshot.exists(): parent_snapshot.write_bytes(parent_bytes)
        report['parent_snapshot_file'] = str(parent_snapshot.relative_to(evaluation))
        (evaluation_path(evaluation, 'inherited-source-migration.json')).write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'applied': args.apply, **report}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
