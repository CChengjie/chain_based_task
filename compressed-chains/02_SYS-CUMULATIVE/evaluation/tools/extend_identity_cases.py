#!/usr/bin/env python3
"""Author provisional identity bindings from an existing receipt and new check IDs.

The input is an inventory source, never evidence that the new checks executed.
Fresh runtime receipts and negative calibration remain required for certification.
"""
import argparse
import json
from pathlib import Path

E = Path(__file__).resolve().parents[1]


def generate(path):
    receipt = json.loads(path.read_text())
    if receipt.get('schema') != 'sys-identity-matrix-v1' or receipt.get('status') != 'PASS' or receipt.get('coverage_gaps'):
        raise ValueError('complete successful identity receipt required')
    def read(path): return json.loads((E / path).read_text())
    cases = read('config/cases.json'); manifest = read('config/manifest.json'); bindings = read('review/assertion-bindings.json')
    owners = {o['observable_id']: node for node in read('config/contract-evaluators.json')['nodes'] for o in node['observables']}
    groups = {}; seen = set()
    for check in receipt['checks']:
        if check['id'] in seen or check.get('status') != 'PASS' or check.get('observable_id') not in owners:
            raise ValueError('unknown, repeated or failing identity observation')
        seen.add(check['id']); groups.setdefault(check['observable_id'], []).append(check['id'])
    signout=groups.get('sys-federated-signout.11-21',[])
    for provider in ('oidc','saml'):
        for suffix in ('old-cookie-visitor','old-cookie-protected-denied'):
            check=provider+'.'+suffix
            if check not in signout:signout.append(check)
    case_id = 'complete-identity-matrix'
    cases['cases'] = [c for c in cases['cases'] if c['id'] != case_id]
    bindings['bindings'] = [b for b in bindings['bindings'] if b['case_id'] != case_id]
    assertions = []
    for index, (oid, checks) in enumerate(sorted(groups.items()), 1):
        node = owners[oid]; aid = case_id + '.' + str(index)
        predicate = json.dumps(checks) + ' as $wanted | [.checks[]|select(.id as $id | $wanted|index($id))] as $actual | ($actual|map(.id)|sort)==($wanted|sort) and all($actual[]; .status=="PASS" or .pass==true)'
        assertions.append({'id': aid, 'type': 'json', 'contract': 'invariant', 'hard': False, 'source': {'kind': 'json_response'}, 'matcher': {'predicate': predicate}, 'rule': 'City identity and revoked-cookie replay observations: ' + ', '.join(checks), 'workorder_refs': node['requirement_source_refs']})
        bindings['bindings'].append({'assertion_id': aid, 'case_id': case_id, 'contract_id': node['contract_id'], 'observable_id': oid, 'scope': node['scope'], 'basis': 'Exact named protocol observations; complete semantic and positive/negative certification required separately', 'related_contract_ids': [], 'calibration': 'unverified'})
    cases['cases'].append({'id': case_id, 'stage': 'complete-observation', 'applies_to': ['candidate', 'B', 'ref'], 'steps': [{'op': 'sys_probe', 'probe': 'identity-matrix', 'assertions': assertions}]})
    for field in ('case_order', 'current_cases'):
        manifest[field] = [c for c in manifest[field] if c != case_id] + [case_id]
    manifest['contract_scope'][case_id] = 'current'
    for path, value in [('config/cases.json', cases), ('config/manifest.json', manifest), ('review/assertion-bindings.json', bindings)]:
        (E / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--positive-receipt', required=True, type=Path)
    generate(parser.parse_args().positive_receipt)
