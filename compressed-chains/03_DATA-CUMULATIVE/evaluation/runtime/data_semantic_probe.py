"""Short HTTP cohorts for DATA audit, session and export-snapshot semantics.

No private relation names, source-shaped SQL, candidate commands or test-only
product routes are used. Unrecognized audit encodings remain observation gaps.
"""
from datetime import datetime, timezone
import re
import time
import urllib.parse

ENVELOPE_LABELS = ('envelope.model', 'envelope.missing-model', 'envelope.extra')
IMPORT_LABELS = ('first', 'repeat', 'update', 'duplicate', 'invalid', 'existing',
                 'schema.missing-email', 'schema.missing-login_identifier',
                 'schema.missing-display_name', 'schema.missing-contact_category',
                 'schema.language', 'schema.opt-out', 'schema.extra', 'limit', 'over-limit') + ENVELOPE_LABELS


def checks(group):
    if group == 'gateway':
        result = {'semantic.csrf.session-setup': ['CONTROL'],
                  'semantic.csrf.independent-session': ['CONTROL'],
                  'semantic.csrf.restore': ['CONTROL']}
        for side in ('first', 'second'):
            result['semantic.csrf.' + side + '.denied'] = ['data-csrf-lifecycle.9-17-a', 'data-csrf-enforcement.9-2']
            result['semantic.csrf.' + side + '.unchanged'] = ['data-protected-outcomes.2-19']
            result['semantic.csrf.' + side + '.own-token'] = ['CONTROL']
        return result
    if group == 'integration':
        result = {'semantic.client.registered-instant': ['data-client-register.12-11'],
                  'semantic.client.registration-stable': ['data-client-register.12-11'],
                  'semantic.export.snapshot-cohort': ['CONTROL'],
                  'semantic.export.snapshot-setup': ['CONTROL'],
                  'semantic.export.snapshot-audits-exist': ['CONTROL'],
                  'semantic.export.snapshot-before-audit': ['data-export-snapshot.13-16-a'],
                  'semantic.export.snapshot-later-audits': ['data-export-snapshot.13-16-c'],
                  'semantic.export.filter-setup': ['CONTROL'],
                  'semantic.export.filter-normal-page': ['CONTROL'],
                  'semantic.export.filter-binding': ['data-export-snapshot.13-16-b']}
        for action in ('revoke', 'reinstate'):
            result['semantic.client.' + action + '.operation'] = ['CONTROL']
            result['semantic.client.' + action + '.audit'] = ['data-client-administration.12-15']
        return result
    if group == 'import':
        result = {'semantic.import.audit.' + label: ['data-import-auditing.14-8'] for label in IMPORT_LABELS}
        for label in ENVELOPE_LABELS:
            result[label + '.accepted'] = ['data-operation-acceptance.7-1']
            result[label + '.representation'] = ['data-operation-representation.7-4', 'data-operation-representation.7-5', 'data-operation-representation.7-6']
            result[label + '.terminal'] = ['data-operation-representation.7-8']
            result['audit.' + label] = ['data-import-auditing.14-8']
            result['semantic.import.' + label + '.pointer'] = ['data-import-document.108-3' if label == 'envelope.model' else 'data-import-document.108-2']
        result['semantic.import.envelope.atomic-state'] = ['data-import-atomicity.14-4']
        return result
    return {}


def member(value, *aliases):
    from data_probe import ProbeGap
    if not isinstance(value, dict):
        raise ProbeGap('semantic record is outside the reviewed object representation')
    for name in aliases:
        if name in value:
            return value[name]
    raise ProbeGap('semantic field is outside the reviewed aliases: ' + '/'.join(aliases))


def time_in_window(value, started, finished):
    from data_probe import instant
    parsed = instant(value)
    # RFC3339 without fractions is permitted; allow its one-second truncation.
    return parsed is not None and started - 1 <= parsed <= finished + 1


def import_audit_matches(row, actor, count, outcome, started, finished, models=('resident_account',)):
    payload = member(row, 'after_values', 'after')
    model = member(payload, 'model', 'model_key', 'data_model')
    rows = member(payload, 'row_count', 'record_count', 'submitted_rows')
    terminal = member(payload, 'outcome', 'terminal_status', 'status')
    if isinstance(rows, str) and re.fullmatch(r'0|[1-9]\d*', rows):
        rows = int(rows)
    return (row.get('actor_id') == actor and model in models
            and type(rows) is int and rows == count and terminal == outcome
            and time_in_window(row.get('occurred_at'), started, finished))


def client_audit_matches(row, actor, client, started, finished):
    if row.get('entity_id') == client:
        recorded_client = client
    else:
        payload = member(row, 'after_values', 'after')
        recorded_client = next((payload[key] for key in ('client_id', 'client_identifier', 'client') if key in payload), row.get('entity_id'))
    return (row.get('actor_id') == actor and recorded_client == client
            and time_in_window(row.get('occurred_at'), started, finished))


def snapshot_excludes_audits(frozen, audits, correlations):
    matches = [[row for row in audits if row.get('correlation_id') == correlation] for correlation in correlations]
    return (bool(correlations) and all(rows and all(row.get('event_id') for row in rows) for rows in matches)
            and not {row['event_id'] for rows in matches for row in rows}.intersection(row.get('event_id') for row in frozen))


def filter_binding_holds(normal, changed):
    from data_probe import typed_error
    if normal['status'] != 200 or not isinstance(normal['body'], dict) or not normal['body'].get('items'):
        return False
    if changed['status'] == 200:
        return isinstance(changed['body'], dict) and changed['body'].get('items') == normal['body']['items']
    # Section 13 does not prescribe a particular rejection status for a changed
    # filter. A compliant implementation may reject it or retain token filters.
    return (400 <= changed['status'] < 500 and changed['status'] not in (401, 429)
            and typed_error(changed['status'], changed['body']))


def audit_since(probe, started):
    from data_probe import ProductBlocked, ProbeGap
    since = datetime.fromtimestamp(started - 1, timezone.utc).isoformat().replace('+00:00', 'Z')
    query = [('filter', 'occurred_at:ge:' + since), ('page_size', '100')]
    rows, seen, token = [], set(), None
    for _ in range(50):
        pairs = query + ([] if token is None else [('page_token', token)])
        response = probe.request(probe.admin, '/api/v1/staff/audit-events?' + urllib.parse.urlencode(pairs))
        body = response['body']
        if response['status'] != 200 or not isinstance(body, dict) or not isinstance(body.get('items'), list):
            raise ProductBlocked('independent audit observation failed')
        rows.extend(body['items'])
        token = body.get('next_page_token')
        if token is None:
            return rows
        if not isinstance(token, str) or not token or token in seen:
            raise ProductBlocked('independent audit observation cursor is invalid')
        seen.add(token)
    raise ProbeGap('independent audit cohort exceeds 50 bounded pages')


def run_gateway(probe):
    from data_extra_probe import sign_in
    from data_probe import ProductBlocked, typed_error
    other, session = sign_in(probe, 'platform.admin', 'semantic.csrf.session-setup')
    first_cookies = {cookie.value for cookie in probe.admin.jar if cookie.name == 'city311_session'}
    other_cookies = {cookie.value for cookie in other.jar if cookie.name == 'city311_session'}
    independent = (session.get('actor_id') == probe.actor and bool(first_cookies) and bool(other_cookies)
                   and first_cookies.isdisjoint(other_cookies))
    probe.check('semantic.csrf.independent-session', [], independent, 'same account has two independently issued session cookies')
    if not independent:
        raise ProductBlocked('same-account CSRF isolation requires independent live sessions')
    original = probe.profile()
    try:
        for side, client, foreign in (('first', probe.admin, session['csrf_token']), ('second', other, probe.csrf)):
            before = probe.profile(client)
            response = probe.request(client, '/api/v1/account/profile', 'PATCH', {'display_name': probe.prefix + '.foreign.' + side}, probe.headers(before['version'], foreign))
            probe.check('semantic.csrf.' + side + '.denied', [], response['status'] == 401 and typed_error(401, response['body'], 'UNAUTHENTICATED'), 'a different session of the same account cannot supply this session CSRF token')
            probe.check('semantic.csrf.' + side + '.unchanged', [], probe.profile(client) == before, 'rejected same-account cross-session CSRF leaves the account unchanged')
        for side, client, own in (('first', probe.admin, probe.csrf), ('second', other, session['csrf_token'])):
            before = probe.profile(client)
            response = probe.request(client, '/api/v1/account/profile', 'PATCH', {'display_name': probe.prefix + '.own.' + side}, probe.headers(before['version'], own))
            probe.check('semantic.csrf.' + side + '.own-token', [], response['status'] in (200, 204) and probe.profile(client).get('display_name') == probe.prefix + '.own.' + side, 'each original session succeeds with its own token and current resource version')
    finally:
        current = probe.profile()
        restored = probe.request(probe.admin, '/api/v1/account/profile', 'PATCH', {'display_name': original['display_name']}, probe.headers(current['version']))
        probe.check('semantic.csrf.restore', [], restored['status'] in (200, 204) and probe.profile().get('display_name') == original['display_name'], 'controlled profile content restored')


def client_record(probe):
    from data_probe import ProductBlocked, collection
    response = probe.request(probe.admin, '/api/v1/admin/integration-clients')
    rows = collection(response['body'], ('items', 'clients'))
    matching = [row for row in rows if member(row, 'client_id', 'identifier') == probe.context['integration_client_id']]
    if response['status'] != 200 or len(matching) != 1:
        raise ProductBlocked('independent client cohort requires exactly one known register entry')
    return matching[0]


def run_client_audits(probe):
    from data_probe import ProbeGap, instant
    original = client_record(probe)
    registered = member(original, 'registered_at', 'registration_instant')
    probe.check('semantic.client.registered-instant', [], instant(registered) is not None and instant(registered) <= time.time() + 1, 'registered client carries a readable nonfuture registration instant')
    started, actions = time.time(), {}
    try:
        for action in ('revoke', 'reinstate'):
            record = client_record(probe)
            version = member(record, 'version')
            if type(version) is not int:
                raise ProbeGap('client resource version requires an explicit adapter')
            correlation = probe.prefix + '.semantic.client.' + action
            begin = time.time()
            response = probe.request(probe.admin, '/api/v1/admin/integration-clients/' + urllib.parse.quote(probe.context['integration_client_id'], safe='') + '/' + action,
                                     'POST', headers={**probe.headers(version), 'X-Request-ID': correlation})
            actions[action] = (correlation, begin, time.time())
            probe.check('semantic.client.' + action + '.operation', [], response['status'] in (200, 204), 'controlled administrator client state operation completes')
    finally:
        # Restore even after an observer exception; use the latest public version.
        record = client_record(probe)
        if member(record, 'active', 'is_active') is not True:
            probe.request(probe.admin, '/api/v1/admin/integration-clients/' + urllib.parse.quote(probe.context['integration_client_id'], safe='') + '/reinstate', 'POST', headers=probe.headers(member(record, 'version')))
    audits = audit_since(probe, started)
    for action, (correlation, begin, end) in actions.items():
        matching = [row for row in audits if row.get('correlation_id') == correlation]
        good = any(client_audit_matches(row, probe.actor, probe.context['integration_client_id'], begin, end) for row in matching)
        probe.check('semantic.client.' + action + '.audit', [], good, 'client state change records its actual administrator, client identifier and request instant', {'matching_events': len(matching)})
    current = client_record(probe)
    from data_list_matrix import instant as exact_instant
    try:
        stable = exact_instant(member(current, 'registered_at', 'registration_instant')) == exact_instant(registered)
    except (ValueError, TypeError):
        stable = False
    probe.check('semantic.client.registration-stable', [], stable, 'revoking and reinstating preserves the original registration instant')


def run_export_snapshots(probe):
    from data_probe import Client, ProductBlocked, ProbeGap
    token, _ = probe.token()
    client, bearer = Client(probe.base), {'Authorization': 'Bearer ' + token}
    started = time.time()
    original, changed = probe.update_profile(probe.prefix + '.semantic.snapshot-cohort')
    probe.update_profile(original['display_name'])
    probe.check('semantic.export.snapshot-cohort', [], changed.get('display_name') == probe.prefix + '.semantic.snapshot-cohort' and probe.profile().get('display_name') == original['display_name'], 'two ordinary committed changes establish a bounded audit cohort and restore profile content')
    since = datetime.fromtimestamp(started - 1, timezone.utc).isoformat().replace('+00:00', 'Z')
    correlations = []
    frozen, seen, cursor = [], set(), None
    for page in range(200):
        correlation = probe.prefix + '.semantic.snapshot.' + str(page)
        query = {'page_size': 1, 'updated_since': since}
        if cursor is not None:
            query['page_token'] = cursor
        response = probe.export_request(client, '/api/v1/export/audit-events?' + urllib.parse.urlencode(query), {**bearer, 'X-Request-ID': correlation})
        body = response['body']
        valid = response['status'] == 200 and isinstance(body, dict) and isinstance(body.get('items'), list) and 'next_page_token' in body
        if page == 0:
            probe.check('semantic.export.snapshot-setup', [], valid and bool(body.get('items')) and body.get('next_page_token') is not None, 'audit export establishes a nonempty paged snapshot')
        if not valid:
            raise ProductBlocked('audit snapshot page cannot be observed')
        frozen.extend(body['items']); correlations.append(correlation)
        cursor = body['next_page_token']
        if cursor is None:
            break
        if not isinstance(cursor, str) or not cursor or cursor in seen:
            raise ProductBlocked('audit snapshot cursor does not terminate')
        seen.add(cursor)
    else:
        raise ProbeGap('audit snapshot exceeds 200 bounded pages')
    audits = audit_since(probe, started)
    counts = [sum(row.get('correlation_id') == correlation for row in audits) for correlation in correlations]
    exists = len(correlations) >= 2 and all(count >= 1 for count in counts)
    probe.check('semantic.export.snapshot-audits-exist', [], exists, 'independent audit API observes every page request audit before exclusion is assessed', {'pages': len(correlations), 'audit_counts': counts})
    probe.check('semantic.export.snapshot-before-audit', [], exists and snapshot_excludes_audits(frozen, audits, correlations[:1]), 'snapshot excludes the first successful export request own audit event')
    probe.check('semantic.export.snapshot-later-audits', [], exists and snapshot_excludes_audits(frozen, audits, correlations[1:]), 'all later pages exclude every audit event created by the current traversal')

    # A valid future filter would empty an independently re-evaluated query.
    # A bound token must reject this change or retain the original snapshot rows.
    query = {'page_size': 1, 'updated_since': '1970-01-01T00:00:00Z'}
    first = probe.export_request(client, '/api/v1/export/accounts?' + urllib.parse.urlencode(query), bearer)
    body = first['body'] if isinstance(first['body'], dict) else {}
    cursor = body.get('next_page_token')
    setup = first['status'] == 200 and bool(body.get('items')) and isinstance(cursor, str) and bool(cursor)
    probe.check('semantic.export.filter-setup', [], setup, 'filtered multi-record account export yields an opaque continuation token')
    if not setup:
        raise ProductBlocked('filter-binding cohort could not obtain a continuation')
    query['page_token'] = cursor
    normal = probe.export_request(client, '/api/v1/export/accounts?' + urllib.parse.urlencode(query), bearer)
    probe.check('semantic.export.filter-normal-page', [], normal['status'] == 200 and isinstance(normal['body'], dict) and bool(normal['body'].get('items')), 'unchanged filter can resume a nonempty original snapshot page')
    query['updated_since'] = '9999-01-01T00:00:00Z'
    changed = probe.export_request(client, '/api/v1/export/accounts?' + urllib.parse.urlencode(query), bearer)
    probe.check('semantic.export.filter-binding', [], filter_binding_holds(normal, changed), 'continuation cannot silently switch to the new filter snapshot', {'changed_status': changed['status']})


def run_integration(probe):
    run_client_audits(probe)
    run_export_snapshots(probe)


def run_import_envelopes(probe, submit, accounts, record):
    from data_probe import VALIDATION
    before, unchanged = accounts(), True
    for label in ENVELOPE_LABELS:
        rows = [{**record, 'email': probe.prefix + '.' + label + '.' + str(index) + '@resident.example',
                 'login_identifier': probe.prefix + '.' + label + '.' + str(index)} for index in range(2)]
        document = {'model': 'resident_account', 'records': rows}
        if label == 'envelope.model':
            document['model'] = 'unprovided_model'
        elif label == 'envelope.missing-model':
            document.pop('model')
        else:
            document['unexpected'] = True
        outcome = submit(rows, label, 'FAILED', document=document)
        errors = outcome.get('error', {}).get('errors', []) if isinstance(outcome.get('error'), dict) else []
        pointer = '/unexpected' if label == 'envelope.extra' else '/model'
        probe.check('semantic.import.' + label + '.pointer', [], outcome['status'] == 'FAILED' and bool(errors)
                    and errors[0].get('field') == pointer and errors[0].get('code') in VALIDATION,
                    'invalid import envelope is rejected at its actual document-rooted member')
        unchanged = (accounts() == before) and unchanged
    probe.check('semantic.import.envelope.atomic-state', [], unchanged,
                'failed import envelopes preserve every existing account and create no submitted account')


def run_import_audits(probe, operations):
    from data_probe import ProbeGap
    if not operations:
        return
    audits = audit_since(probe, min(row['started_at'] for row in operations.values()))
    for label in IMPORT_LABELS:
        details = operations.get(label)
        if details is None:
            raise ProbeGap('expected independently completed import audit cohort is absent')
        matching = [row for row in audits if row.get('correlation_id') == details['correlation_id']]
        try:
            good = len(matching) == 1 and import_audit_matches(matching[0], probe.actor, details['rows'], details['operation']['status'], details['started_at'], details['finished_at'], details.get('audit_models', ('resident_account',)))
        except ProbeGap as error:
            probe.gap('data-import-auditing.14-8', str(error))
        else:
            probe.check('semantic.import.audit.' + label, [], good, 'accepted import has exactly one terminal audit with actor, model, submitted count, actual outcome and instant', {'matching_events': len(matching), 'submitted_rows': details['rows'], 'outcome': details['operation']['status']})
