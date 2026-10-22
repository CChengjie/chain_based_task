#!/usr/bin/env python3
"""Prepare reviewed DATA calibration proposals; never edit coverage or publish them.

Extra positive descriptors use build_projection's hash-bound probe-json format.
Only current executable/source snapshots and complete real receipts are accepted.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import build_projection as gate

EVALUATION = Path(__file__).resolve().parents[1]

REVIEWS = {
    'DATA-IMPORT-LIST': {
        'mutant': 'discovery.import-count',
        'rationale': 'The expectation is independently established by successful and failed import submissions and their operation reads, not inferred from the list under test. Paged enumeration requires each operation exactly once and compares model, terminal status, submitted count and the precise creation instant. Anonymous and resident access are independently rejected.',
        'scenarios': ['Fresh successful zero-row and failed one-row operation cohorts', 'Paged complete enumeration and exact per-operation semantics', 'Anonymous and resident administrative-list boundary', 'Mutated record count detected while the complete observer group and controls finish'],
    },
    'DATA-DOMAIN-EVENT-READ': {
        'mutant': 'discovery.event-order',
        'rationale': 'Three separately completed product commits establish independent append segments. Reading from their initial cursor must reproduce the exact concatenated identities without duplicates; neither lexical identifiers nor response timestamps define expected order. The prescribed administrative endpoint also denies anonymous and resident access.',
        'scenarios': ['Three independently completed commits and intervening tail reads', 'Exact event identity sequence from the initial cursor', 'Anonymous and resident access rejection', 'Reversed event response detected while the complete observer group and controls finish'],
    },
    'DATA-CLIENT-PROVISIONING': {
        'mutant': 'discovery.client-scope',
        'rationale': 'A fresh isolated PostgreSQL deployment is observed before client management mutations. The complete register has exactly the normative city311-records-office identity and the single effective crm.export grant, with representation aliases accepted. The integration group repeats the register observation after reinstatement; the City records-office identity comes from the supplied normative client inventory.',
        'scenarios': ['Clean deployment exact register identity and scopes', 'Read after integration-client management restoration', 'Accepted alternate identifier and scope representations', 'Additional unauthorized scope detected for every inventory observable'],
    },
    'DATA-IMPORT-OPERATION': {
        'mutant': 'discovery.import-synchronous',
        'rationale': 'The prescribed administrator endpoint accepts both successful and rejected import documents as HTTP 202 with operation_id. The starting administrator reads complete operation representations through their terminal result, and authenticated nonadministrators cannot submit. The full import group independently verifies a nonempty successful import, owner-only operation access and operation survival across restart. Annex policies are separately owned under the published 14.1 continuity review.',
        'scenarios': ['Valid and invalid administrator import documents return asynchronous identity', 'Operation representation and terminal result/error semantics', 'Anonymous and resident submission rejection', 'Nonempty import, different-actor operation denial, restart-retained operation', 'Synchronous HTTP 200 mutation detected with a usable unchanged operation control'],
    },
}


def read(path):
    return json.loads(Path(path).read_text())


def reference(path):
    path = Path(path).resolve()
    return {'path': str(path.relative_to(EVALUATION)), 'sha256': gate.sha256(path)}


def descriptors(directory):
    directory = directory.resolve()
    metadata = read(directory / 'execution-metadata.json')
    if not metadata.get('current_reference_unchanged') or not metadata.get('current_evaluator_unchanged'):
        raise ValueError('calibration changed during execution; final freeze must be rerun')
    if not metadata.get('cleanups') or any(row.get('cleanup_exit_code') != 0 for row in metadata['cleanups']):
        raise ValueError('calibration resource cleanup was not confirmed')
    files = read(directory / 'reference-source.json')['files']
    digest = hashlib.sha256(json.dumps(files, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    common = {'reference_source': {**reference(directory / 'reference-source.json'), 'tree_sha256': digest},
              'evaluator_source': reference(directory / 'evaluator-source.json'),
              'producer': reference(directory / 'producer.py'),
              'execution_metadata': [reference(directory / 'execution-metadata.json')], 'format': 'probe-json'}
    positives = [{**common, **reference(path), 'result': 'PASS'} for path in sorted(directory.glob('positive-*/receipt.json'))]
    negatives = {}
    for result in read(directory / 'summary.json')['results']:
        if result.get('detected'):
            case = directory / result['id']
            negatives[result['id']] = {**common, **reference(case / 'execution/receipt.json'), 'result': 'DETECTED',
                'execution_metadata': common['execution_metadata'] + [reference(case / 'mutation.json'), reference(case / 'execution/resources.json')],
                'target_checks': result['detected_checks']}
    return positives, negatives


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--calibration', required=True, type=Path)
    parser.add_argument('--positive', action='append', default=[], type=Path,
                        help='Additional already hash-bound probe-json descriptor (or a JSON list of them)')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    positives, negatives = descriptors(args.calibration)
    for path in args.positive:
        value = read(path)
        positives.extend(value if isinstance(value, list) else [value])
    for record in positives:
        receipt = read(gate.evidence_path(record))
        if record.get('format') != 'probe-json' or receipt.get('status') not in ('PASS', 'PARTIAL', 'FAIL'):
            raise ValueError('positive evidence is not a completed actual probe receipt')
        gate.checked_source_binding(record, True)
    import yaml
    nodes = {n['contract_id']: n for n in yaml.safe_load((EVALUATION.parent / 'R/contract-dag.yaml').read_text())['nodes']}
    bindings = read(EVALUATION / 'review/assertion-bindings.json')['bindings']
    assertion_map = {assertion['id']: (case, step, assertion)
                     for case, step, assertion in gate.case_assertions(read(EVALUATION / 'config/cases.json')['cases'])}
    contracts, gaps = {}, {}
    for cid, review in REVIEWS.items():
        node = nodes[cid]
        allowed = {b['assertion_id']: b for b in bindings if b['contract_id'] == cid}
        by_observable = defaultdict(list)
        for aid, binding in allowed.items():
            by_observable[binding['observable_id']].append(aid)
        collected_positive, collected_negative, passed, detected = [], [], set(), set()
        for record in positives:
            receipt = read(gate.evidence_path(record))
            matched = []
            for aid, binding in allowed.items():
                _, step, assertion = assertion_map[aid]
                try:
                    gate.check_probe_receipt(receipt, step, assertion, 'positive', binding['observable_id'])
                except ValueError:
                    continue
                matched.append(aid)
            if matched:
                collected_positive.append({**record, 'assertion_ids': sorted(matched)})
                passed.update(matched)
        negative = negatives.get(review['mutant'])
        if negative:
            gate.checked_source_binding(negative, True)
            receipt = read(gate.evidence_path(negative))
            matched = []
            for aid, binding in allowed.items():
                if aid.removeprefix('complete-data.') not in negative['target_checks']:
                    continue
                _, step, assertion = assertion_map[aid]
                try:
                    gate.check_probe_receipt(receipt, step, assertion, 'negative', binding['observable_id'])
                except ValueError:
                    continue
                matched.append(aid)
            if matched:
                collected_negative.append({key: value for key, value in {**negative, 'assertion_ids': sorted(matched)}.items() if key != 'target_checks'})
                detected.update(matched)
        missing_positive = sorted(set(allowed) - passed)
        missing_negative = [o['id'] for o in node['observables'] if not set(by_observable[o['id']]) & detected]
        extra_gaps = []
        if cid == 'DATA-IMPORT-OPERATION':
            needed = {'import.operation.owner-only', 'import.operation.restart'}
            seen = {row['id'] for record in positives for row in read(gate.evidence_path(record))['checks'] if row['status'] == 'PASS'}
            if not needed <= seen:
                extra_gaps.append('Full import operation ownership/restart controls are missing: ' + ', '.join(sorted(needed - seen)))
        if missing_positive or missing_negative or extra_gaps:
            gaps[cid] = {'missing_positive_assertions': missing_positive, 'missing_negative_observables': missing_negative, 'semantic_gaps': extra_gaps}
            continue
        calibration = {'verified_observable_ids': [o['id'] for o in node['observables']],
                       'positive_evidence': collected_positive, 'negative_evidence': collected_negative,
                       'semantic_reviews': {o['id']: {'statement_sha256': hashlib.sha256(o['statement'].encode()).hexdigest(),
                            'complete': True, 'assertion_ids': sorted(by_observable[o['id']]), 'rationale': review['rationale'],
                            'scenarios': review['scenarios'], 'limitations': []} for o in node['observables']}}
        gate.checked_semantic_review(node, calibration, set(calibration['verified_observable_ids']), by_observable)
        gate.checked_evidence(collected_positive, 'positive', allowed, assertion_map)
        gate.checked_evidence(collected_negative, 'negative', allowed, assertion_map)
        contracts[cid] = calibration
    gaps['DATA-MODEL-DISCOVERY'] = {'semantic_gaps': ['Independent evidence of every internally declared field is still required; validating only returned metadata cannot establish no omitted declared fields.']}
    output = {'schema': 'data-reviewed-calibration-proposal-v1', 'contracts': contracts, 'uncertified': gaps,
              'notice': 'Only the strict checked records above are proposals. This command never edits contract-calibration.json or marks active.'}
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'proposed_contracts': list(contracts), 'uncertified_contracts': list(gaps)}))


if __name__ == '__main__':
    main()
