#!/usr/bin/env python3
"""Build a version-bound SYS locator ledger and reciprocal executable contract DAG.

Structural child edges express document composition, never proof of coverage.
"""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
EPISODE = HERE.parent
WORK_ORDER = EPISODE / 'R/work-order.md'
REGISTRIES = ('cases.json', 'identity-cases.json', 'service-cases.json', 'ops-cases.json', 'external-cases.json')
CONTRACTS = {'exact', 'invariant', 'normalized', 'alternative', 'relational'}


def locators(text):
    result, current = {}, None
    tables = {'4.1', '7.1', '13.6', '19.4', '19.5'}
    ignored = {'Input', 'Role key', 'Family', 'Vocabulary key', 'District code'}
    for line_no, line in enumerate(text.splitlines(), 1):
        match = re.match(r'^\*\*(\d+\.\d+)\*\*', line)
        if match:
            current = match.group(1)
            result[current] = line_no
            continue
        match = re.match(r'^\*\*\(([a-z])\)\*\*', line)
        if match and current:
            result[f'{current}({match.group(1)})'] = line_no
        if current in tables and line.startswith('| '):
            first = line.split('|', 2)[1].strip().strip('`')
            if first and not first.startswith('---') and first not in ignored:
                result[f'{current}[{first}]'] = line_no
    return result


def node_id(locator):
    base = locator.split('(')[0].split('[')[0].replace('.', '-')
    suffix = locator[len(base.replace('-', '.')):]
    if suffix:
        base += '-' + re.sub(r'[^A-Za-z0-9_-]+', '-', suffix).strip('-').upper()
    return 'SYS-WO-' + base


# These are measurement limitations, not new product obligations.
BLOCKERS = {
    '2.4': 'No controlled migration/provisioning pause to sample health before readiness.',
    '5.1': 'No application-container egress capture or deny/observe network fixture.',
    '5.1(a)': 'No egress observation proving PostgreSQL is an allowed connection while excluding others.',
    '5.1(b)': 'No egress observation proving mail is an allowed connection while excluding others.',
    '5.1(c)': 'No egress observation proving identity is an allowed connection while excluding others.',
    '7.11': 'No specified account-administration mutation interface/fixture for changing role, department, district or active state.',
    '7.12': 'No controlled fixture that deactivates an account and attempts new sign-in.',
    '7.13': 'No controlled fixture that deactivates an account with an existing session.',
    '9.9': 'No clock fixture for 30-minute inactivity boundary and sliding renewal.',
    '9.10': 'No clock fixture for absolute eight-hour expiry with continuing activity.',
    '10.15': 'No clock fixture advancing a recognised reset token to its 15-minute boundary.',
    '10.19': 'No fixture producing a recognised but expired reset token.',
    '11.9': 'City signed assertion and unsigned tamper are covered; alternate metadata trust/issuer/audience/expiry rejection matrix remains absent.',
    '11.10': 'No SAML attribute/NameID omission and malformed attribute matrix.',
    '11.27': 'No clock fixture advancing an account-link token to its 15-minute boundary.',
    '16.23': 'No instrumented SMTP attempt timeline proving immediate/one-second/five-second retries.',
    '16.24': 'Supplied mail sink does not inject SMTP 421/451 responses.',
    '16.25': 'Supplied mail sink does not inject SMTP 550/553 responses.',
    '17.20': 'No account-authority mutation fixture proving old download URL loses authority.',
}
BLOCKERS.update({
    '6.2(g)': 'No public account read exposes active state; implementation-independent account-state observation adapter is missing.',
    '6.2(h)': 'Profile/session omit creation instant; no agreed account creation-time observation adapter.',
    '10.4': 'No implementation-independent credential-storage observation and stored-form replay fixture.',
    '7.2': 'Supplied directory has no controlled multi-role combination fixture; no specified role-mutation API.',
    '7.7': 'No controlled audit-record data fixture spanning departments with known actor/entity ownership.',
    '7.8': 'No controlled audit-record data fixture spanning council districts with known actor/entity ownership.',
    '7.9': 'Scope matrix needs known in-scope/out-of-scope records; current operation-permission cases do not provide that data fixture.',
    '7.10': 'No specified direct audit-record-by-ID read interface and corresponding out-of-scope record fixture.',
    '15.1(b)': 'No specified account role/department/district/active mutation interface or independent mutation fixture.',
    '15.9': 'No controlled cross-department/district event inventory to prove returned scope includes and excludes the correct records.',
    '15.10': 'No known cross-department audit event fixture to compare manager results against ground truth.',
    '15.11': 'No independently observed all-event inventory to prove administrator sees deployment-wide events.',
    '19.4': 'Public vocabularies only exposes inherited FND lists; SYS vocabulary inventory read/observation adapter is missing.',
    '19.5': 'No product district-directory read exposes display names; independent district inventory observation adapter is missing.',
})
for key in ('actor_role', 'application_role', 'department_code', 'district_code', 'contact_category', 'audit_actor_type', 'integration_kind', 'identity_provider'):
    BLOCKERS[f'19.4[{key}]'] = f'No SYS vocabulary inventory read surface for {key}; supplied annex/spec defines values but is not evidence of product state.'
for key in ('NORTH', 'CENTRAL', 'SOUTH'):
    BLOCKERS[f'19.5[{key}]'] = f'No product district display-name read surface for {key}; fixture source is not evidence of provisioned state.'

CONTEXT = {
    '1.3': 'Specification precedence rule: current work order overrides B; evaluated through concrete overridden obligations, not a standalone product pass.',
    '5.4': 'Definition of stored-secret categories; feeds redaction assertion inventory, not an independent product assertion.',
    '9.2': 'Structural sign-in introduction; requirements live in 9.2(a) and 9.2(b). No parent pass is inferred.',
    '11.25': 'Structural account-link callback introduction; requirements live in 11.25(a) and 11.25(b). No parent pass is inferred.',
    '13.28': 'Structural public-read localisation introduction; requirements live in 13.28(a-c). No parent pass is inferred.',
    '13.35': 'Structural administrative-representation introduction; requirements live in 13.35(a-b). No parent pass is inferred.',
    '15.14': 'Structural pagination introduction; requirements live in 15.14(a-b). No parent pass is inferred.',
    '16.31': 'Structural mail-outage introduction; requirements live in 16.31(a-b). No parent pass is inferred.',
    '16.35': 'Structural preview-HTML introduction; requirements live in 16.35(a-b). No parent pass is inferred.',
}

GAPS = {
    '1.1': 'Add delivered-root/location validation without requiring evaluator candidate to be named B.',
    '1.3': 'Document precedence rule; reconcile inherited B behavior with current work-order overrides.',
    '2.1': 'Inspect complete build path for prebuilt-product acquisition; current Compose inspection does not prove source build provenance.',
    '2.3': 'Launch with malformed future-capability configuration and verify healthy startup.',
    '2.9': 'Parent has no direct assertion; child route-label checks do not automatically cover it.',
    '5.4': 'Definition of secret categories; use as redaction inventory, not standalone pass assertion.',
    '6.1': 'Check provisioned and newly registered account identity across sign-in and profile.',
    '6.2': 'Check complete account field model with immutable identity, actor type and creation time.',
    '6.2(a)': 'Read identity repeatedly through profile/session and after credential changes/restart.',
    '6.2(b)': 'Check both staff and constituent actor types against supplied directory.',
    '6.2(c)': 'Exercise local identifier 3/64 accepted and 2/65/malformed rejected boundaries.',
    '6.2(d)': 'Check verified-email representation against supplied verified accounts.',
    '6.2(e)': 'Check account display names against directory and registration input.',
    '6.2(f)': 'Check EN/ES/VI values for both provisioned and registered accounts.',
    '6.2(g)': 'Observe active state without assuming a reference-specific storage model.',
    '6.2(h)': 'Creation instant needs an agreed observable read surface; current profile/session omit it.',
    '7.1[public_visitor]': 'Exercise every public read and account-entry operation without a session.',
    '7.1[constituent]': 'Exercise own profile, credential, language and attachment operations plus other-account denials.',
    '7.2': 'Use multi-role staff fixture to test only allowed authority combinations.',
    '7.6': 'Assert registered constituent session has only constituent role.',
    '7.7': 'Generate same-department and cross-department audit records and compare scope.',
    '7.8': 'Generate same-district and cross-district audit records and compare scope.',
    '7.9': 'Assert out-of-scope records absent from list/search, not just operation permission.',
    '7.10': 'Pair scoped list omission with a direct out-of-scope read returning 403.',
    '8.10': 'Exercise server denials independently of returned capability labels.',
    '9.2': 'Parent lacks explicit assertion aggregating email/identifier and valid active-account sign-in.',
    '9.7': 'Launch with HTTPS APP_BASE_URL and inspect Secure session-cookie attribute.',
    '10.3(a)': 'Add explicit locator mapping for existing short-password assertion.',
    '10.4': 'Stored password format needs credential-storage inspection and replay-negative procedure.',
    '10.25': 'Observe security notification after login-identifier change via City mail sink.',
    '11.12': 'Add federated constituent fixture asserting no imported staff role.',
    '11.25': 'Parent lacks direct assertion; link_pending child assertions are structural evidence only.',
    '14.5': 'Parent lacks direct all-four-precedence assertion; exercise query/cookie/account/default sequence.',
    '14.6(a)': 'Explicitly map missing-language VALIDATION_ERROR assertion.',
    '14.6(b)': 'Assert missing-language message is non-empty.',
    '14.6(c)': 'Assert missing-language retryable is false.',
    '14.6(d)': 'Assert missing-language /language REQUIRED field error.',
    '15.1': 'Generate and verify every listed audit event family; parent cannot inherit child checks.',
    '15.1(b)': 'Needs account-role/scope/active mutation fixture and audit observation.',
    '15.3': 'Compare event before/after values against actual changed fields.',
    '15.4': 'Inject every secret category and scan resulting audit records.',
    '15.5': 'Send marked mail/file contents and prove bodies absent from audit records.',
    '15.7': 'Attempt mutation/deletion against audit-resource interfaces and reread stable records.',
    '15.9': 'Generate scoped audit fixture across departments/districts and compare role results.',
    '15.10': 'Verify department manager cannot read other departments audit events.',
    '15.11': 'Verify administrator sees all generated cross-department events.',
    '15.14': 'Parent lacks direct pagination assertion; child bounds/default checks are separately mapped.',
    '16.31': 'Parent lacks direct failure-cycle assertion; both children have individual case mappings.',
    '16.35': 'Parent lacks direct HTML/no-HTML assertion; children are separately mapped.',
    '18.10': 'Find export audit event and assert actor, kind, applied filters, row count and instant.',
    '19.4': 'Compare all vocabulary lists against exact work-order values.',
    '19.5': 'Compare all district display names against exact work-order table.',
    '19.10': 'Change a seeded password, reprovision/recreate and prove it is not reset.',
    '21.2': 'Validate external City-services startup order and shared-network reachability.',
}


def supplement_ids(locator):
    ids = []
    if locator in {'9.9', '9.10', '10.15', '10.19', '11.27', '17.9'}:
        ids.append('SYS-EVAL-001-TIME')
    if locator in {'4.5', '4.6', '11.22', '11.23', '11.24', '16.23', '16.24', '16.25', '16.26', '16.27', '16.30', '16.31', '16.31(a)', '16.31(b)', '16.32', '21.5', '21.6', '21.7'}:
        ids.append('SYS-EVAL-001-FAULT')
    if locator.startswith('5.1') or locator in {'21.1', '21.2'}:
        ids.append('SYS-EVAL-001-NET')
    if locator.startswith(('2.', '5.2', '5.3', '5.4')) or locator in {'15.4', '15.5', '15.6'}:
        ids.append('SYS-EVAL-001-REDACTION')
    if locator.startswith(('7.', '8.')):
        ids.append('SYS-EVAL-001-AUTHZ')
    if locator.startswith('13.'):
        ids.append('SYS-EVAL-001-PUBLISH')
    if locator.startswith('18.'):
        ids.append('SYS-EVAL-001-EXPORT')
    if locator in {'13.4', '6.7', '9.3', '10.11', '16.20', '16.22', '8.7', '12.2', '12.8', '15.14', '15.14(a)', '15.14(b)', '11.9'}:
        ids.append('SYS-EVAL-002')
    if locator in {'11.1', '11.3', '11.9', '11.10', '11.11', '11.13', '11.14', '11.15', '11.16', '11.21'}:
        ids.append('SYS-EVAL-003')
    return ids


def main():
    raw = WORK_ORDER.read_bytes()
    text = raw.decode()
    digest = hashlib.sha256(raw).hexdigest()
    found = locators(text)
    assert len(found) == 417, f'work-order atom count changed: {len(found)}; review parser'
    lines = text.splitlines()
    cases, mapped, registry_bindings = [], {}, {}
    for registry in REGISTRIES:
        manifest = json.loads((HERE / "config" / registry).read_text())
        assert manifest.get('work_order_sha256', digest) == digest, f'{registry}: stale work order'
        registry_bindings[registry] = {'sha256': hashlib.sha256((HERE / "config" / registry).read_bytes()).hexdigest(), 'work_order_sha256': manifest.get('work_order_sha256'), 'binding': 'pinned' if 'work_order_sha256' in manifest else 'unbound_registry_requires_review'}
        for case in manifest['cases']:
            assert case['contract'] in CONTRACTS and case['expect'], case['id']
            case = {**case, 'registry': registry}
            cases.append(case)
            for locator, claim in case['provisions'].items():
                assert locator in found, f'{case["id"]}: unknown {locator}'
                assert claim in {'tested', 'partial', 'deferred'}, f'{case["id"]}: unknown claim'
                mapped.setdefault(locator, []).append({'case_id': case['id'], 'claim': claim, 'expect': case['expect']})
    assert len({case['id'] for case in cases}) == len(cases), 'duplicate case IDs'
    entries = {}
    for locator, line in found.items():
        links = mapped.get(locator, [])
        claims = {link['claim'] for link in links}
        if links:
            # Never upgrade a partial/deferred locator by adding a weaker passing smoke case.
            status = ('partial' if claims & {'tested', 'partial'} else 'blocked_by_fixture') if 'deferred' in claims else ('partial' if 'partial' in claims else 'tested')
            if status == 'tested':
                gap = 'No gap declared by registry; registered coverage remains an unexecuted claim, not a pass.'
            else:
                scopes = '; '.join(f'{link["case_id"]}: {link["expect"]}' for link in links if link['claim'] != 'tested')
                gap = BLOCKERS.get(locator) or GAPS.get(locator) or ('Registered limited scope: ' + scopes + '. Full requirement and omitted branches remain unproved.')
        else:
            status = 'documented_context' if locator in CONTEXT else ('blocked_by_fixture' if locator in BLOCKERS else 'planned')
            gap = CONTEXT.get(locator) or BLOCKERS.get(locator) or GAPS.get(locator) or ('No registered assertion for this exact requirement: ' + lines[line - 1].strip())
        parent = re.split(r'[\[(]', locator)[0] if '[' in locator or '(' in locator else None
        entries[locator] = {
            'node_id': node_id(locator), 'source': 'R/work-order.md', 'source_sha256': digest,
            'line': line, 'text': lines[line - 1], 'status': status, 'rationale': gap,
            'case_ids': [link['case_id'] for link in links], 'case_claims': links,
            'blocker': (BLOCKERS.get(locator) or ('Registered deferred case needs instrumented control/observation for: ' + lines[line - 1].strip())) if status == 'blocked_by_fixture' or 'deferred' in claims or (status == 'partial' and locator in BLOCKERS) else None,
            'has_runnable_scoped_evidence': bool(claims & {'tested', 'partial'}),
            'parent_node_id': node_id(parent) if parent else None,
            'children_node_ids': [node_id(child) for child in found if child != locator and re.split(r'[\[(]', child)[0] == locator],
            'supplement_ids': supplement_ids(locator), 'execution': 'not_run',
        }
    assert len({entry['node_id'] for entry in entries.values()}) == len(entries), 'node ID collision'
    definitions = {
        'tested': 'Registered cases claim complete locator coverage; not an execution pass.',
        'partial': 'Registered limited-scope evidence or mixed runnable/deferred claims; fixture gap stays explicit, never upgraded to complete.',
                'planned': 'Specified independently executable obligation has no registered assertion yet.',
        'documented_context': 'Definition or structural introduction explicitly documented, never a product pass and never child-coverage inheritance.',
        'blocked_by_fixture': 'No registered assertion and a precise missing fixture is identified.',
    }
    plan = {'schema': 'c311-sys-coverage-plan-v2', 'work_order': 'R/work-order.md', 'work_order_sha256': digest,
            'registries': list(REGISTRIES), 'registry_bindings': registry_bindings, 'status_meaning': definitions, 'locators': entries}
    dag = {'schema': 'c311-sys-contract-dag-v1', 'work_order': 'R/work-order.md', 'work_order_sha256': digest,
           'structural_edges_are_not_coverage': True, 'registry_bindings': registry_bindings,
           'nodes': [{**entry, 'kind': 'work_order_obligation', 'locator': locator} for locator, entry in entries.items()],
           'executable_nodes': [{'node_id': 'SYS-CASE-' + case['id'], 'kind': 'executable_case',
                 'case_id': case['id'], 'registry': case['registry'], 'contract': case['contract'],
                 'expect': case['expect'], 'provisions': case['provisions'],
                 'requirement_node_ids': [entries[locator]['node_id'] for locator in case['provisions']],
                 'supplement_ids': sorted(set(case.get('supplement_ids', []) + [s for locator in case['provisions'] for s in supplement_ids(locator)])),
                 'execution': 'not_run'} for case in cases]}
    for case in dag['executable_nodes']:
        for locator in case['provisions']:
            assert case['case_id'] in entries[locator]['case_ids']
            assert entries[locator]['node_id'] in case['requirement_node_ids']
    for name, value in [('coverage-plan.json', plan), ('contract-dag.json', dag)]:
        (HERE / ("config/" if name == "contract-dag.json" else "review/") / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    counts = Counter(entry['status'] for entry in entries.values())
    md = ['# SYS work-order coverage ledger', '', f'Current work order SHA-256: `{digest}`.', '',
          f'{len(entries)} unique requirement nodes; {len(cases)} registered executable case nodes.', '',
          'Coverage is a declaration, execution is separate. Parent/child links describe document structure and never transfer child coverage to an untested parent.', '',
          'Counts: ' + ', '.join(f'{key}={value}' for key, value in sorted(counts.items())) + '.', '',
          '| Locator / node | Source line | Coverage | Cases | Concrete gap / scope | Supplements |',
          '| --- | ---: | --- | --- | --- | --- |']
    for locator, entry in entries.items():
        esc = lambda s: s.replace('|', '\\|').replace('\n', ' ')
        md.append('| ' + ' | '.join([f'{locator} / `{entry["node_id"]}`', str(entry['line']), entry['status'],
             ', '.join(entry['case_ids']) or '—', esc(entry['rationale']), ', '.join(entry['supplement_ids']) or '—']) + ' |')
    (HERE / 'review/coverage-plan.md').write_text('\n'.join(md) + '\n')
    print(json.dumps({'locators': len(entries), 'cases': len(cases), 'statuses': dict(counts), 'reciprocal_links': sum(len(c['provisions']) for c in cases)}, sort_keys=True))


if __name__ == '__main__':
    main()
