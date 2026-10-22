#!/usr/bin/env python3
"""Record declared but unexecuted assertions after a fatal network observation gap."""
import argparse
import hashlib
import json
from pathlib import Path


def inventory(evaluation, assertions, role, selected, prefix, receipt, current_case, binding_phase="failure_capture"):
    cases=json.loads((evaluation/'config/cases.json').read_text())['cases']
    controls=json.loads((evaluation/'config/contract-evaluators.json').read_text())['controls']['assertions']
    chosen=[case for case in cases if role in case.get('applies_to',['candidate','B','ref'])
            and (selected is None or case['id'] in selected) and case['id'].startswith(prefix)]
    def identifiers(value):
        if isinstance(value,dict):
            for item in value.get('assertions',[]):yield item['id']
            for key,child in value.items():
                if key!='assertions':yield from identifiers(child)
        elif isinstance(value,list):
            for child in value:yield from identifiers(child)
    expected=[identifier for case in chosen for identifier in identifiers(case['steps'])]
    control_ids=[item['assertion_id'] for item in controls if role in item.get('applies_to',['candidate','B','ref'])]
    original=assertions.read_bytes();rows=[json.loads(line) for line in original.splitlines() if line]
    produced=[row['assertion_id'] for row in rows]
    selected_produced=sorted(set(produced)&set(expected))
    missing=sorted(set(expected)-set(produced))
    all_declared={identifier for case in cases for identifier in identifiers(case['steps'])}|set(control_ids)
    excluded={identifier for case in cases if case not in chosen for identifier in identifiers(case['steps'])}
    network=json.loads(receipt.read_text())
    return {'schema':'network-execution-interruption-v1','status':'INFRA_ERROR','reason':'Fatal passive network observation gap; remaining selected assertions were not executed.',
            'binding_phase':binding_phase,'current_case':current_case,'network_receipt':{'path':str(receipt),'sha256':hashlib.sha256(receipt.read_bytes()).hexdigest()},
            'completed_segment_forbidden_attempts':network.get('completed_segment_forbidden_attempts'),
            'selected_case_ids':[case['id'] for case in chosen],'excluded_case_ids':[case['id'] for case in cases if case not in chosen],
            'expected_selected_assertion_ids':sorted(expected),'produced_selected_assertion_ids':selected_produced,
            'expected_lifecycle_control_ids':sorted(control_ids),'produced_lifecycle_control_ids':sorted(set(produced)&set(control_ids)),
            'unexecuted_assertion_ids':missing,'excluded_assertion_ids':sorted(excluded),'produced_excluded_assertion_ids':sorted(set(produced)&excluded),
            'unknown_produced_assertion_ids':sorted(set(produced)-all_declared),
            'inventory_partition_valid':len(produced)==len(set(produced)) and len(expected)==len(set(expected)) and not(set(produced)-all_declared)
                and set(selected_produced).isdisjoint(missing) and set(expected)==set(selected_produced)|set(missing),
            'observed_inventory_complete':not missing,'recorded_assertions_sha256':hashlib.sha256(original).hexdigest(),
            'boundary':'This inventory does not append or alter assertion results, infer product failures, or provide scoring evidence for unexecuted declarations.'}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('evaluation','assertions','receipt','output'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--role',required=True);parser.add_argument('--selected-json',required=True)
    parser.add_argument('--case-prefix',default='');parser.add_argument('--current-case',required=True)
    parser.add_argument('--binding-phase',choices=('failure_capture','post_evidence_redaction'),default='failure_capture')
    args=parser.parse_args();result=inventory(args.evaluation,args.assertions,args.role,json.loads(args.selected_json),args.case_prefix,args.receipt,args.current_case,args.binding_phase)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    raise SystemExit(0 if result['inventory_partition_valid'] else 30)
