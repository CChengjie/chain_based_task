"""Read frozen inputs; write only this new review directory, never certify."""
import ast
import collections
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
read = lambda name: json.loads((ROOT / name).read_text())
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
projection = read('config/contract-evaluators.json')
nodes = {n['contract_id']: n for n in projection['nodes']}
old = read('review/remaining-must-gaps-20261014.json')
audit = read('review/nonconfig-semantic-audit-20261014/target-audit.json')
freeze = read('review/runtime-freeze-v5-20261014/freeze.json')
configuration = []
for filename, prefix, hyphens in (
    ('extend_configuration_acceptance.py', 'SYS-CONFIG-', True),
    ('extend_inherited_configuration.py', 'CURRENT-BASE-INVALID-', False),
):
    tree = ast.parse((ROOT / 'tools' / filename).read_text())
    keys = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'KEYS' for t in n.targets))
    configuration.extend(prefix + (key.replace('_', '-') if hyphens else key) for key in keys)
nonconfiguration = [n['contract_id'] for n in audit['contracts'] if n['contract_id'] != 'SYS-OIDC-FLOW']
targets = set(configuration + nonconfiguration)
applicable = {cid for cid, node in nodes.items() if node['applicability'] == 'applicable'}
remaining = applicable - targets
assert len(configuration) == 19 and len(nonconfiguration) == 24
assert len(targets) == 43 and len(remaining) == 129
assert 'SYS-OIDC-FLOW' in remaining and 'SYS-ATTACHMENT-TOKEN-OWNERSHIP' in targets
assert sum(n.get('coverage') == 'active' for n in nodes.values()) == 0

FOLLOWUP = {
    'G01': 'Observe required account fields, canonical inventory, normalization, collision rejection and immutable identity for every account origin. Calibrate omitted fields, duplicate accounts, replaced IDs and case collisions; public projections alone do not establish complete persisted identity.',
    'G02': 'Exercise cross-department/district role combinations, exact list/search/direct-read sets and legacy routes. Change memberships/active status through a controlled semantic adapter while sessions remain alive; calibrate excessive authority, stale permissions and denied writes.',
    'G03': 'Identify the actual stored password form through a read-only adapter without fixing an algorithm/table name; attempt to use it as the password. Publish only redacted locations/digests, and calibrate replaceable/plaintext storage.',
    'G04': 'Bind signin, password/reset/identifier changes to their own valid/invalid/inactive/multiple-session/token-replay/notification and atomicity observations. Whole-case PASS is insufficient for unowned lettered requirements.',
    'G05': 'Individually break issuer, audience, signature, expiry, nonce, state and every required claim while other conditions stay valid. Pair each with its matching bypass mutant and canonical account/binding/session before-after observations.',
    'G06': 'Independently vary each required SAML attribute, persistent NameID and signature while preserving other validity conditions; observe metadata trust and unchanged canonical account/session state on rejection.',
    'G07': 'Cover valid/invalid staff roles, hostile staff claims for constituents, changed email with fixed subject, changed subject with fixed email, cross-provider subjects and restart. Calibrate email-based mislinking and account creation before validation.',
    'G08': 'Observe pending/confirm/decline account, binding and session inventories. Exercise every terminal state and replay outcome of single-use linkage tokens; profile rejection does not prove no account was created.',
    'G09': 'Observe effective identity settings and both integration kinds semantically, accepting permitted representations. Cover version conflicts, all nonadministrator roles, unchanged configuration on denial and one-time rotation response boundaries.',
    'G10': 'Causally bind every business-event family to stable event identity, actor, UTC time, source, correlation and required nonsecret before/after fields. Calibrate an omitted family, omitted change values and business commit without audit.',
    'G11': 'Compare scope/filter/page results with exact controlled source sets, including opaque cursor and page-size boundaries. Calibrate duplicate/missing pages and history mutation through actual available operations.',
    'G12': 'Known-secret scanning and JSON-stream fixes do not establish unknown stored-form coverage. Register actual stored forms through a controlled adapter; calibrate each response/log/metric/audit/error/notification channel and permitted one-time exceptions.',
    'G13': 'Compare audit/contact CSV against cross-scope source inventories. Exercise each forbidden role, required fields/escaping and export audit metadata; calibrate scope bypass, missing fields and missing events.',
    'G14': 'Independently observe immediate first attempt, later retry intervals, terminal state, idempotency and recovery. Inject a controlled fault after SMTP acceptance but before database/audit terminal commit. Newly authored mail checks still require owned calibration.',
    'G15': 'Cover mail preview/send/delivery roles, normative fields, HTML sanitization, all notification languages and actual missing-translation inputs. Bind single defects for TLS/AUTH, HTML escape, preview sending and incorrect delivery state.',
    'G16': 'Observe blob/metadata inventories around rejected uploads to prove prevalidation and no residue. Cover basename, size/media boundaries, named invalid fields and complete identity/body retention across restart and recreation.',
    'G17': 'Only dynamic download authority remains in this group: obtain a URL, deactivate/revoke the same account, then require the next request to reauthorize without returning content. Receipt ownership is now a potential target; one-hour expiry is separate.',
    'G18': 'Run real 15-minute reset/link, 30-minute idle, one-hour attachment and eight-hour absolute lifetimes, including before/after, sliding use, keepalive and restart. Two full runs and expiry-defect calibration are required; quick/setup-only receipts do not supply them.',
    'G19': 'Separately block first migration and first provisioning after schema exists; sample health continuously. Observe startup database unavailability, exact 503 response, recoverable process and readiness within 120 seconds of database availability.',
    'G20': 'Observe exact canonical seed inventory and annex semantics before user modification, distinguishing entities from audit/materialized copies. Calibrate missing/duplicate people, wrong memberships/passwords/translations and eager draft publication.',
    'G21': 'For each real business record family, combine public state with interpretable canonical storage; compare IDs, content, version and timestamps through migration, restart and recreation. Calibrate one-family loss/overwrite and local-only persistence.',
    'G22': 'Observe all eight additional SYS business vocabulary domains and three district names independently. FND vocabulary checks do not establish these obligations; allowed future enum values do not require future product functionality.',
    'G23': 'Establish delivered source/annex/build/entrypoint provenance and complete Compose service/input/volume/City-network semantics. Calibrate external source access, prebuilt-product substitution, missing annexes and wrong configuration forwarding.',
    'G24': 'Observe startup and running database/City failures separately, prescribed detection/recovery deadlines and process identity. Calibrate fault exit, nonrecovery, future variables blocking health and ignored HTTP_ADDR for the relevant owner.',
    'G25': 'Associate every response ID with exactly one completed-request log, counter delta and bounded route labels across success/error/denial/interruption/shutdown. Calibrate missing/duplicate logs, wrong correlation, wrong metrics and actual channel leakage.',
    'G26': 'Capture every complete-candidate startup/normal/recovery window with network-namespace identity and zero drops; recreation requires observing the new namespace. Probe self-calibration does not prove the complete candidate obeys every outbound boundary.',
    'G27': 'Bind the seven declaration keys to real launch/migration/provisioning/configuration/eight-account/test/evidence artifacts. Preserve isolated Go dependency/test logs; calibrate false tests, false launch, missing accounts and false evidence without host command execution.',
    'G28': 'Certify the version command itself: arguments, exact output/newline, no listener and independence from runtime configuration/database. Adjacent VERSION-B/default-build certification does not cover VERSION-A.',
    'G29': 'Bind the existing publication observations to these separate owners and core faults: unknown/unpublished/draft public reads, edited help source, language priority/fallback and kind/key/null-key/preview representations. Neighboring publication certificates cannot be extended implicitly.',
    'G30': 'Independently observe City redemption of this authorization code with the verifier corresponding to its S256 challenge. Authorization parameters and an authenticated application callback prove only partial flow. Correlated City token-exchange events or equivalent controlled evidence are missing; SYS-OIDC-FLOW remains partial.',
}


def contract_row(cid):
    node = nodes[cid]
    unverified = set(node.get('unverified_observable_ids', []))
    observations = []
    for observable in node['observables']:
        if observable['observable_id'] not in unverified:
            continue
        aids = observable.get('assertion_ids', [])
        observations.append({
            'observable_id': observable['observable_id'], 'statement': observable['statement'],
            'bound_assertion_ids': aids,
            'verification_gap': 'NO_BOUND_ASSERTION' if not aids else 'BOUND_BUT_UNCERTIFIED',
            'required_evidence': 'Executable observation, complete semantic review, current frozen positive and core-negative evidence'
                                 if not aids else 'Complete semantic review and current frozen positive/core-negative evidence; existing assertions or historical PASS do not establish certification',
        })
    return {'contract_id': cid, 'coverage_at_snapshot': node['coverage'],
            'source_refs': node['requirement_source_refs'],
            'effective_prerequisites': node.get('effective_prerequisites', []),
            'unverified_observables': observations,
            'unverified_observable_count': len(observations),
            'unbound_observable_count': sum(not o['bound_assertion_ids'] for o in observations),
            'projection_limitations': node.get('limitations', [])}


groups, covered = [], []
for prior in old['groups']:
    cids = [c['contract_id'] for c in prior['contracts'] if c['contract_id'] in remaining]
    if cids:
        groups.append({'id': prior['id'],
                       'title': 'Dynamic attachment download authority' if prior['id'] == 'G17' else prior['title'],
                       'contracts': [contract_row(cid) for cid in cids],
                       'required_verification': FOLLOWUP[prior['id']]})
        covered += cids
groups.append({'id': 'G30', 'title': 'Actual City OIDC code redemption and matching PKCE verifier',
               'contracts': [contract_row('SYS-OIDC-FLOW')], 'required_verification': FOLLOWUP['G30']})
covered.append('SYS-OIDC-FLOW')
assert len(covered) == len(set(covered)) == 129 and set(covered) == remaining
observations = [o for g in groups for c in g['contracts'] for o in c['unverified_observables']]
all_observations = [o for n in nodes.values() if n['applicability'] == 'applicable' for o in n['observables']]
counts = collections.Counter(n['coverage'] for n in nodes.values() if n['applicability'] == 'applicable')
result = {
    'schema': 'sys-remaining-must-gaps-v2', 'created_at': datetime.now(timezone.utc).isoformat(),
    'scope': 'Read-only v5 inventory audit; only this new review directory written. No source/DAG/binding/product/history changes or Docker execution.',
    'snapshot': {
        'freeze_path': 'review/runtime-freeze-v5-20261014/freeze.json',
        'freeze_sha256': sha(ROOT / 'review/runtime-freeze-v5-20261014/freeze.json'),
        'candidate_tree_sha256': freeze['candidate_tree_sha256'],
        'evaluator_tree_sha256': freeze['evaluator_tree_sha256'],
        'projection_sha256': sha(ROOT / 'config/contract-evaluators.json'),
        'dag_sha256': sha(ROOT.parent / 'R/contract-dag.yaml'),
        'bindings_sha256': sha(ROOT / 'review/assertion-bindings.json'),
        'historical_contracts': len(nodes), 'applicable_contracts': len(applicable),
        'superseded_contracts': len(nodes) - len(applicable),
        'active': 0, 'partial': counts['partial'], 'deferred': counts['deferred'],
    },
    'summary': {
        'potential_certification_targets': 43, 'potential_configuration_targets': 19,
        'potential_nonconfiguration_targets': 24, 'other_applicable_contracts': 129,
        'specific_gap_groups': len(groups), 'other_unverified_observables': len(observations),
        'other_unbound_observables': sum(not o['bound_assertion_ids'] for o in observations),
        'all_applicable_observables': len(all_observations),
        'all_applicable_unbound_observables': sum(not o.get('assertion_ids') for o in all_observations),
        'certified_contracts': 0,
    },
    'interpretation': [
        '43 denotes potential certification targets, not active or passing Contracts. Current-source positive/negative evidence and prerequisite closure remain required.',
        'An uncertified observable is not proof of a product defect. NO_BOUND_ASSERTION describes missing ownership; BOUND_BUT_UNCERTIFIED describes existing observations without complete certification.',
        'SYS-OIDC-FLOW is excluded because independent City redemption/matching-verifier observation is missing.',
        'Quick excludes real lifetimes; it is not a complete candidate score or two full evaluation rounds.',
        'Previous reports remain intact. Attachment ownership replaces OIDC flow in the corrected potential-target set.',
    ],
    'classification_changes': [
        {'contract_id': 'SYS-OIDC-FLOW', 'previous': 'potential_target', 'current': 'other_verification_gap', 'reason': FOLLOWUP['G30']},
        {'contract_id': 'SYS-ATTACHMENT-TOKEN-OWNERSHIP', 'previous': 'other_verification_gap', 'current': 'potential_target',
         'reason': 'Dedicated anonymous/owner/other/no-session/restart observations and controlled adapter variants exist, but fresh complete calibration is pending. One-hour expiry is a separate obligation.'},
    ],
    'potential_targets': {'configuration': [contract_row(cid) for cid in sorted(configuration)],
                          'nonconfiguration': [contract_row(cid) for cid in sorted(nonconfiguration)]},
    'groups': groups,
    'superseded_contracts': [{'contract_id': cid, 'applicability': 'superseded'} for cid, n in nodes.items() if n['applicability'] == 'superseded'],
    'previous_reports_preserved': ['review/remaining-must-gaps-20261014.json', 'review/remaining-must-gaps-20261014.md',
                                  'review/nonconfig-semantic-audit-20261014/target-audit.json'],
    'certifies_contracts': False,
}
(OUT / 'remaining-must-gaps.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
lines = [
    '# 02 remaining MUST verification gaps at freeze v5', '',
    '**177 historical Contracts: 172 applicable and 5 superseded. Current coverage: 0 active, 163 partial, 9 deferred.**', '',
    '**43 potential certification targets = 19 configuration + 24 nonconfiguration. None is certified yet.**', '',
    f'The other **129 applicable Contracts** contain **{len(observations)} uncertified observables**, including '
    f'**{sum(not o["bound_assertion_ids"] for o in observations)} without bound assertions** in the current projection. '
    'Each current observable and ownership state is listed below; existing assertions still require complete semantic and positive/negative certification.', '',
    'The old set has been corrected: **SYS-OIDC-FLOW is excluded** because real City code redemption and matching PKCE verifier are not independently observed. '
    '**SYS-ATTACHMENT-TOKEN-OWNERSHIP is now a potential target.** Earlier reports are preserved.', '',
    'Quick excludes real lifetimes. It is neither two complete evaluations nor proof that the whole work-order is satisfied. '
    'This report records insufficient verification evidence; it does not equate uncertified requirements with product defects.', '',
    '## Frozen source binding', '',
    f'- Product: `{freeze["candidate_tree_sha256"]}`',
    f'- Evaluator: `{freeze["evaluator_tree_sha256"]}`',
    f'- Projection: `{result["snapshot"]["projection_sha256"]}`', '',
    '## 43 potential targets', '', '### Configuration: 19', '',
] + ['- `' + cid + '`' for cid in sorted(configuration)]
lines += ['', '### Nonconfiguration: 24', ''] + ['- `' + cid + '`' for cid in sorted(nonconfiguration)]
lines += ['', 'These targets also remain uncertified. Full current-source positives, owned core negatives and prerequisite closure are mandatory before a later projection can promote them.', '',
          '## Other 129 applicable Contracts', '',
          '**NO_BOUND_ASSERTION**: the current projection assigns no assertion to this observable. '
          '**BOUND_BUT_UNCERTIFIED**: observations exist, but complete semantic/current-source calibration has not certified them. '
          'The companion JSON includes every assertion ID.']
for group in groups:
    lines += ['', '### ' + group['id'] + ' ' + group['title'], '', group['required_verification']]
    for contract in group['contracts']:
        refs = '; '.join(r.get('task_id', '') + ' ' + ','.join(r.get('provisions', [])) for r in contract['source_refs'])
        lines += ['', '#### `' + contract['contract_id'] + '`', '',
                  f'Current coverage: {contract["coverage_at_snapshot"]}. Sources: {refs}.']
        for observable in contract['unverified_observables']:
            marker = observable['verification_gap']
            if observable['bound_assertion_ids']:
                marker += ' (' + str(len(observable['bound_assertion_ids'])) + ' assertions)'
            lines += ['', '- `' + observable['observable_id'] + '` - **' + marker + '**: ' + observable['statement'].replace('\n', ' ')]
lines += ['', '## Inventory validation', '',
          '43 and 129 are disjoint and their union equals all 172 applicable Contracts. Every uncertified observable of the 129 is listed. '
          'The 5 superseded Contracts remain in historical inventory and are outside both current applicable sets.', '',
          'No executable sources, DAG, cases, bindings, product or historical evidence were changed. '
          'See remaining-must-gaps.json for the complete machine-readable inventory and validation.json for reconciliation.']
(OUT / 'remaining-must-gaps.md').write_text('\n'.join(lines) + '\n')
validation = {
    'contract_partition_complete': targets.isdisjoint(remaining) and targets | remaining == applicable,
    'other_contracts_exactly_once': len(covered) == len(set(covered)) == 129,
    'projection_unchanged': result['snapshot']['projection_sha256'] == sha(ROOT / 'config/contract-evaluators.json'),
    'dag_unchanged': result['snapshot']['dag_sha256'] == sha(ROOT.parent / 'R/contract-dag.yaml'),
    'bindings_unchanged': result['snapshot']['bindings_sha256'] == sha(ROOT / 'review/assertion-bindings.json'),
    'current_active': 0, 'oidc_excluded': 'SYS-OIDC-FLOW' not in targets,
    'attachment_ownership_target': 'SYS-ATTACHMENT-TOKEN-OWNERSHIP' in targets,
    'counts': result['summary'],
}
(OUT / 'validation.json').write_text(json.dumps(validation, indent=2) + '\n')
print(json.dumps(validation))
