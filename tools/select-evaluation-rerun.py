#!/usr/bin/env python3
"""Select diagnostic FAIL/SKIPPED cases with declared/capture prerequisites.
Never changes scoring or runs a product. A selected subset is diagnostic evidence.
"""
import argparse
import json
import re
from pathlib import Path


def walk(value):
    yield value
    if isinstance(value, dict):
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def select(cases, order, assertions, wanted):
    by_id = {case['id']: case for case in cases}
    providers = {}
    for case in cases:
        for item in walk(case):
            if isinstance(item, dict):
                for capture in item.get('captures', []):
                    providers.setdefault(capture['key'], set()).add(case['id'])
    roots = {row['case_id'] for row in assertions
             if row.get('status') in wanted and row['case_id'] in by_id}
    selected = set(roots)
    unresolved = set()
    changed = True
    while changed:
        changed = False
        for cid in list(selected):
            case = by_id[cid]
            dependencies = set(case.get('depends_on', []))
            captures = set()
            for item in walk(case):
                if isinstance(item, dict):
                    captures.update(item.get('required_captures', []))
                elif isinstance(item, str):
                    captures.update(re.findall(r'\{\{saved\.([A-Za-z0-9_.-]+)\}\}', item))
            for key in captures:
                # Only prior cases can establish state for this case.
                prior = {p for p in providers.get(key, set())
                         if order.index(p) < order.index(cid)}
                if prior:
                    dependencies.update(prior)
                elif cid not in providers.get(key, set()):
                    unresolved.add(key)
            for dependency in dependencies:
                if dependency in by_id and dependency not in selected:
                    selected.add(dependency)
                    changed = True
    return {
        'status': 'DIAGNOSTIC_SELECTION_NOT_FULL_SCORE',
        'failed_or_skipped_cases': [cid for cid in order if cid in roots],
        'prerequisite_cases': [cid for cid in order if cid in selected - roots],
        'selected_case_ids': [cid for cid in order if cid in selected],
        'unresolved_captures': sorted(unresolved),
        'note': 'Capture dependencies cannot infer undeclared side effects. Review this selection; finish with a complete evaluation.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation', required=True, type=Path)
    parser.add_argument('--assertions', required=True, type=Path)
    parser.add_argument('--status', default='FAIL,SKIPPED')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    cases = json.loads((args.evaluation / 'config/cases.json').read_text())['cases']
    manifest = json.loads((args.evaluation / 'config/manifest.json').read_text())
    order = manifest.get('case_order') or [case['id'] for case in cases]
    if set(order) != {case['id'] for case in cases}:
        parser.error('manifest case order does not match registered cases')
    wanted = set(args.status.split(','))
    if not wanted <= {'FAIL', 'ERROR', 'SKIPPED'}:
        parser.error('only FAIL, ERROR and SKIPPED can be selected')
    rows = [json.loads(line) for line in args.assertions.read_text().splitlines() if line]
    report = select(cases, order, rows, wanted)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(','.join(report['selected_case_ids']))


if __name__ == '__main__':
    main()
