#!/usr/bin/env python3
"""Bind retained observations to the reviewed DATA inventory without certification.

Only assertions actually present in the current cases are included. A binding
is an observation owner, never a claim that the complete observable passed.
"""
import copy
import hashlib
import json
from pathlib import Path

import yaml

E = Path(__file__).resolve().parents[1]
P = E.parent.parent / '02_SYS-CUMULATIVE/evaluation'


def assertions(case):
    for step in case['steps']:
        for request in step.get('requests', []) if step['op'] == 'sequence' else [step]:
            for assertion in request.get('assertions', []):
                yield assertion


def data_owner(case, assertion):
    aid = assertion['id']
    cid = case['id']
    if aid == 'delivery.served-roots-declared':
        return 'data-delivery-served-roots.17-8'
    if aid.startswith('data.config.'):
        variant = aid.split('.')[2]
        key = 'gateway-sink-secret' if variant.startswith('sink-') else 'oauth-audience' if variant.startswith('audience-') else 'export-page-size-default'
        suffix = 'diagnostic' if aid.endswith('.diagnostic') else 'rejection'
        if variant == 'restore-listener':
            key, suffix = 'export-page-size-default', 'syntax'
        return f'data-config-{key}.{suffix}'
    if cid.startswith('data-expanded-sink-'):
        return 'data-sink-auth-atomicity.11-6' if cid.endswith(('-expired', '-future')) else 'data-sink-auth-atomicity.11-5'
    if cid.startswith('cov90-data-local-origin-'):
        return 'data-public-auth-origin.9-19-b'
    if aid.startswith('data.unserved.'):
        return 'data-served-roots.8-3-' + aid.split('.')[2].split('-')[0]
    if cid.startswith('cov90-data-boundary-'):
        if 'envelope' in aid:
            return 'data-typed-errors.8-5'
        return 'data-served-roots.8-3-' + cid.removeprefix('cov90-data-boundary-')
    if aid.startswith('data.root.'):
        return 'data-served-roots.8-3-' + aid.split('.')[2]
    if aid.endswith(('error-envelope', '.envelope')):
        return 'data-typed-errors.8-5'
    if cid == 'data-served-roots' or cid.startswith('data-expanded-protected-'):
        return 'data-protected-outcomes.2-17'
    return None


def main():
    dag_path = E.parent / 'R/contract-dag.yaml'
    dag = yaml.safe_load(dag_path.read_text())
    nodes = {node['contract_id']: node for node in dag['nodes']}
    observables = {o['id']: node['contract_id'] for node in dag['nodes'] for o in node['observables']}
    prior = {b['assertion_id']: b for b in json.loads((P / 'review/assertion-bindings.json').read_text())['bindings']}
    rules = json.loads((E / 'review/data-supersession.json').read_text())['rules']
    replacements = {entry['observable_id']: entry['replacement_observable_ids'] for rule in rules for entry in rule['observable_replacements']}
    # For compound replacements, preserve the narrow meaning actually observed.
    selected = {
        'current-base-api-errors.result-1': 'data-typed-errors.8-5',
        'sys-publication-concurrency.13-17': 'data-resource-concurrency.retained-publication-scope',
        'sys-publication-concurrency.13-19': 'data-resource-concurrency.6-3',
        'sys-publication-concurrency.13-20': 'data-resource-concurrency.6-4',
        'sys-publication-concurrency.13-21': 'data-resource-concurrency.6-5',
    }
    # Preserve additions from extend_data_cases on subsequent deterministic runs.
    existing_path = E / 'review/assertion-bindings.json'
    additional = {}
    if existing_path.exists():
        additional = {b['assertion_id']: b for b in json.loads(existing_path.read_text())['bindings'] if b.get('producer') in {'extend_data_cases.py', 'extend_data_configuration.py'}}
    result, unbound, changes = [], [], []
    for case in json.loads((E / 'config/cases.json').read_text())['cases']:
        for assertion in assertions(case):
            aid = assertion['id']
            if aid in additional:
                result.append(additional[aid])
                continue
            before = prior.get(aid)
            oid = before['observable_id'] if before else data_owner(case, assertion)
            chain = []
            while oid in replacements:
                if oid in chain:
                    raise ValueError('cyclic observable replacement: ' + oid)
                chain.append(oid)
                candidates = replacements[oid]
                if not candidates:
                    oid = None
                    break
                oid = selected.get(oid, candidates[0] if len(candidates) == 1 else None)
                if oid is None:
                    break
            if oid not in observables:
                unbound.append({'assertion_id': aid, 'case_id': case['id'], 'previous_observable_id': before['observable_id'] if before else None, 'reason': 'Explicit semantic disposition required; no guessed owner.'})
                continue
            owner = observables[oid]
            binding = {'assertion_id': aid, 'case_id': case['id'], 'contract_id': owner, 'observable_id': oid,
                       'scope': nodes[owner]['scope'], 'basis': 'Retained narrow observation; complete observable semantics and current positive/negative calibration are required separately.',
                       'related_contract_ids': [], 'calibration': 'unverified'}
            if before:
                binding['predecessor_binding'] = {k: before[k] for k in ['contract_id', 'observable_id']}
            if chain:
                binding['replacement_chain'] = chain + [oid]
                changes.append({'assertion_id': aid, 'from': chain[0], 'to': oid, 'chain': chain + [oid]})
            result.append(binding)
    document = {'schema': 'data-observable-assertion-bindings-v1', 'dag_sha256': hashlib.sha256(dag_path.read_bytes()).hexdigest(),
                'note': 'One scoring owner per assertion. Bindings carry no inherited certification or inferred product result.',
                'bindings': result, 'unbound_assertions': unbound}
    existing_path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + '\n')
    (E / 'review/data-binding-migration.json').write_text(json.dumps({'schema': 'data-binding-migration-v1', 'changes': changes, 'unbound': unbound}, indent=2) + '\n')
    print(json.dumps({'bound': len(result), 'unbound': unbound}, indent=2))


if __name__ == '__main__':
    main()
