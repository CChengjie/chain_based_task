#!/usr/bin/env python3
"""Assemble three inherited API obligations from current PASS and core mutants."""
import argparse
import hashlib
import json
from pathlib import Path
import build_projection as gate
from certify_publication import runner_source_binding
from certify_public_api import validate_calibration

E = Path(__file__).resolve().parents[1]
OBSERVATIONS = {
    'current-prod-vocabularies.result-1': ('vocabulary-status', 'vocab.EN.status', 'The public endpoint returns 200 and decodable UTF-8 JSON with language/vocabularies for EN, ES and VI; a wrong HTTP status is rejected.'),
    'current-prod-vocabularies.result-2': ('vocabulary-order', 'vocab.EN.source_channel.values', 'All eight keys and each complete ordered value list are compared for EN, ES and VI; an ordering fault is rejected.'),
    'current-prod-vocabularies.result-3': ('vocabulary-missing-field', 'vocab.EN.service_request_status.fields', 'Every status has value, label and label_language and each other vocabulary item has value; a missing status field is rejected.'),
    'current-prod-language-preferences.result-1': ('preference-wrong-response', 'preference.anonymous.EN.body', 'Each EN/ES/VI PATCH succeeds with the selected language in UTF-8 JSON; an incorrect returned language is rejected.'),
    'current-prod-language-preferences.result-2': ('preference-persistent-cookie', 'preference.anonymous.EN.cookie', 'Each EN/ES/VI response sets the named session cookie with Path=/, HttpOnly and SameSite=Lax without Max-Age/Expires; a persistent-cookie fault is rejected.'),
    'current-ops-correlation.result-1': ('correlation-missing', 'correlation.0.absent.request-id', 'Success, unmatched-route and unauthenticated responses and all public matrix responses require a nonempty response ID; missing IDs are rejected.'),
    'current-ops-correlation.result-2': ('correlation-valid-replaced', 'correlation.0.valid.behavior', 'Valid caller identifiers with the allowed alphabet and maximum-length boundary are preserved across success and error responses; unconditional replacement is rejected.'),
    'current-ops-correlation.result-3': ('correlation-invalid-preserved', 'correlation.0.invalid.behavior', 'Absent, invalid-character and overlength caller identifiers receive new nonempty IDs on success and error paths; preserving invalid input is rejected.'),
    'sys-account-language.14-4': ('account-language-not-saved', 'language.account.accepted.ES.persisted', 'An independently authenticated account accepts every EN/ES/VI preference and returns that same persisted preference through its profile; ignoring account preference writes is rejected.'),
    'sys-invalid-language-atomic.14-8': ('invalid-language-writes-cookie', 'preference.invalid.REQUIRED.no-cookie-write', 'Missing and unsupported inputs leave the anonymous cookie and authenticated account preference unchanged; separate cookie-write and account-write faults are rejected.'),
}


def ref(path):
    path = path.resolve()
    return {'path': str(path.relative_to(E)), 'sha256': gate.sha256(path)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--positive-assertions', type=Path, required=True)
    parser.add_argument('--negative-root', type=Path, required=True)
    parser.add_argument('--language-negative-root', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source_binding = runner_source_binding(args.positive_assertions)
    nodes = gate.yaml.safe_load((E.parent / 'R/contract-dag.yaml').read_text())['nodes']
    cases = json.loads((E / 'config/cases.json').read_text())['cases']
    definitions = {a['id']: (c, s, a) for c in cases for s in c['steps'] for a in s.get('assertions', [])}
    bindings = json.loads((E / 'review/assertion-bindings.json').read_text())['bindings']
    by_id = {b['assertion_id']: b for b in bindings}
    rows = {r['assertion_id']: r for r in map(json.loads, args.positive_assertions.read_text().splitlines())}
    output = {'schema': 'sys-contract-calibration-v1', 'contracts': {}}
    for node in nodes:
        if not all(o['id'] in OBSERVATIONS for o in node['observables']):
            continue
        positive, negative, reviews = [], [], {}
        for observable in node['observables']:
            oid = observable['id']
            aids = [b['assertion_id'] for b in bindings if b['observable_id'] == oid]
            variant, core_check, rationale = OBSERVATIONS[oid]
            if not aids:
                raise ValueError('unbound observable: ' + oid)
            for aid in aids:
                row = rows.get(aid, {})
                if row.get('status') != 'PASS':
                    raise ValueError('current positive missing: ' + aid)
                record = {**ref(args.positive_assertions), **source_binding, 'producer':ref(E/'run.sh'), 'format': 'assertions-jsonl', 'result': 'PASS', 'assertion_ids': [aid], 'observations': {aid: ref(Path(row['evidence']))}}
                gate.checked_evidence([record], 'positive', {aid: by_id[aid]}, definitions)
                positive.append(record)
            faults = [(variant, core_check)]
            if oid == 'sys-invalid-language-atomic.14-8':
                faults.append(('invalid-language-writes-account', 'language.account.unchanged.REQUIRED.preference'))
                faults.append(('invalid-auth-language-writes-cookie', 'language.account.unchanged.REQUIRED.cookie'))
            negative_root = args.language_negative_root if oid.startswith('sys-') else args.negative_root
            if negative_root is None:
                raise ValueError('account language negative root is required')
            for variant, core_check in faults:
                path = negative_root / variant / 'semantic.json'
                receipt = json.loads(path.read_text())
                if not any(c['id'] == core_check and c['status'] == 'FAIL' for c in receipt['checks']):
                    raise ValueError('core defect did not fail: ' + core_check)
                detected = False
                for aid in aids:
                    if definitions[aid][1]['op'] != 'sys_probe':
                        continue
                    record = {**ref(path), **validate_calibration(path), 'format': 'probe-json', 'result': 'DETECTED', 'assertion_ids': [aid]}
                    try:
                        gate.checked_evidence([record], 'negative', {aid: by_id[aid]}, definitions)
                    except ValueError:
                        continue
                    negative.append(record)
                    detected = True
                    break
                if not detected:
                    raise ValueError('core defect lacks owned observation: ' + oid)
            reviews[oid] = {'statement_sha256': hashlib.sha256(observable['statement'].encode()).hexdigest(), 'complete': True, 'assertion_ids': aids, 'rationale': rationale, 'scenarios': [rationale], 'limitations': []}
        output['contracts'][node['contract_id']] = {'verified_observable_ids': [o['id'] for o in node['observables']], 'semantic_reviews': reviews, 'positive_evidence': positive, 'negative_evidence': negative}
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')
    print('Verified', len(output['contracts']), 'inherited API obligations; projection gate must still apply certification.')


if __name__ == '__main__':
    main()
