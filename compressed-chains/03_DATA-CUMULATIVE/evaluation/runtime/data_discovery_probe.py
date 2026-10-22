"""Complete narrow discovery/list/read observations using public operations.

Expected import rows come from independent operation reads. Expected event
order comes from separately completed commits, not timestamps or lexical IDs.
"""
from collections import Counter
import json
import time
import urllib.parse


def checks():
    return {
        'discovery.client-register': ['data-client-provisioning.12-12-a', 'data-client-provisioning.109-1-exact-inventory', 'data-client-provisioning.109-1-city311-records-office'],
        'discovery.models': ['data-model-discovery.4-17'],
        'discovery.resident-setup': ['CONTROL'],
        'discovery.model-authority': ['data-model-discovery.4-17'],
        'discovery.import-setup': ['CONTROL'],
        'discovery.import-acceptance.success': ['data-import-operation.14-2', 'data-import-operation.14-9'],
        'discovery.import-acceptance.failure': ['data-import-operation.14-2', 'data-import-operation.14-9'],
        'discovery.import-read.success': ['data-import-operation.14-2', 'data-import-operation.14-9'],
        'discovery.import-read.failure': ['data-import-operation.14-2', 'data-import-operation.14-9'],
        'discovery.import-submit-authority': ['data-import-operation.14-9'],
        'discovery.imports': ['data-import-list.14-10'],
        'discovery.import-authority': ['data-import-list.14-10'],
        'discovery.event-setup': ['CONTROL'],
        'discovery.events': ['data-domain-event-read.10-7'],
        'discovery.event-authority': ['data-domain-event-read.10-7'],
    }


def exact_client_register(body):
    from data_probe import collection, object_field, ProbeGap
    rows = collection(body, ('items', 'clients'))
    if len(rows) != 1:
        return False
    identifier = object_field(rows[0], 'client_id', 'identifier')
    scopes = object_field(rows[0], 'granted_scopes', 'scopes')
    if identifier is None or scopes is None:
        raise ProbeGap('integration register identity or scope encoding needs an explicit semantic adapter')
    scopes = scopes.split() if isinstance(scopes, str) else scopes
    if not isinstance(scopes, list) or not all(isinstance(scope, str) for scope in scopes):
        raise ProbeGap('integration scope encoding needs an explicit semantic adapter')
    return identifier == 'city311-records-office' and set(scopes) == {'crm.export'}


def import_accepted(response):
    body = response['body'] if isinstance(response['body'], dict) else {}
    return response['status'] == 202 and isinstance(body.get('operation_id'), str) and bool(body['operation_id'])


def operation_read(response, identifier):
    from data_probe import instant
    body = response['body'] if isinstance(response['body'], dict) else {}
    required = {'operation_id', 'kind', 'status', 'progress', 'result', 'error', 'created_at', 'updated_at'}
    if not (response['status'] == 200 and required <= body.keys() and body['operation_id'] == identifier
            and body['status'] in ('PENDING', 'RUNNING', 'SUCCEEDED', 'FAILED', 'CANCELLED')
            and type(body['progress']) is int and 0 <= body['progress'] <= 100
            and instant(body['created_at']) is not None and instant(body['updated_at']) is not None):
        return False
    if body['status'] == 'SUCCEEDED':
        return body['result'] is not None and body['error'] is None
    if body['status'] == 'FAILED':
        return isinstance(body['error'], dict) and bool(body['error']) and body['result'] is None
    return True


def complete_models(body):
    from data_probe import collection, object_field, model_fields, MODEL_KEYS
    models = collection(body, ('models', 'items'))
    names = [object_field(row, 'model_key', 'key', 'name') for row in models]
    return (bool(models) and all(isinstance(name, str) and name for name in names)
            and len(set(names)) == len(names) and MODEL_KEYS <= set(names)
            and all(model_fields(row) for row in models))


def import_record_matches(row, operation, count):
    from data_probe import object_field, ProbeGap
    from data_list_matrix import instant
    values = [object_field(row, *names) for names in (
        ('operation_id', 'id'), ('model', 'model_key'), ('status', 'state'),
        ('record_count', 'row_count', 'submitted_rows'), ('created_at', 'creation_instant'))]
    if any(value is None for value in values):
        raise ProbeGap('import list record needs an explicit semantic-field adapter')
    identifier, model, status, records, created = values
    try:
        same_instant = instant(created) == instant(operation['created_at'])
    except (TypeError, ValueError):
        same_instant = False
    return (identifier == operation['operation_id'] and model == 'resident_account'
            and status == operation['status'] and type(records) is int and records == count and same_instant)


def import_cohort(prefix, category):
    def account(index):
        identifier = prefix + '.list-' + str(index)
        return {'email':identifier + '@resident.example', 'login_identifier':identifier,
                'display_name':'Imported list resident', 'contact_category':category}
    return [([], 'SUCCEEDED', 'success'), ([{}], 'FAILED', 'failure'),
            ([account(1)], 'SUCCEEDED', None), ([{}, {}], 'FAILED', None),
            ([account(2), account(3)], 'SUCCEEDED', None), ([{}, {}, {}], 'FAILED', None),
            ([], 'SUCCEEDED', None), ([{}], 'FAILED', None)]


def import_inventory(rows, operations):
    """Compare all submitted identities against the list, never another list."""
    from data_probe import object_field, ProbeGap
    identifiers = [object_field(row, 'operation_id', 'id') for row in rows]
    if any(not isinstance(value, str) or not value for value in identifiers):
        raise ProbeGap('import list stable identifier needs an explicit semantic-field adapter')
    counts = Counter(identifiers)
    by_id = dict(zip(identifiers, rows))
    expected = [{'operation_id':operation['operation_id'], 'model':'resident_account',
                 'status':operation['status'], 'record_count':count, 'created_at':operation['created_at']}
                for operation, count in operations]
    expected_ids = [operation['operation_id'] for operation, _ in operations]
    missing = [identifier for identifier in expected_ids if identifier not in counts]
    duplicated = sorted(identifier for identifier, count in counts.items() if count != 1)
    mismatched = [operation['operation_id'] for operation, count in operations
                  if operation['operation_id'] in by_id
                  and not import_record_matches(by_id[operation['operation_id']], operation, count)]
    complete = bool(expected) and len(set(expected_ids)) == len(expected_ids) and not (missing or duplicated or mismatched)
    return {'complete':complete, 'expected_count':len(expected), 'observed_count':len(rows),
            'expected_operations':expected, 'observed_operation_ids':identifiers,
            'missing_operation_ids':missing, 'duplicate_operation_ids':duplicated,
            'mismatched_operation_ids':mismatched}


def same_log_sequence(rows, expected):
    from data_probe import object_field
    identities = [object_field(row, 'event_id', 'id') for row in rows]
    return bool(expected) and identities == expected and len(identities) == len(set(identities))


def run(probe):
    from data_probe import Client, ProbeGap, ProductBlocked, TASK, object_field, typed_error
    from data_extra_probe import sign_in
    register = probe.request(probe.admin, '/api/v1/admin/integration-clients')
    probe.check('discovery.client-register', [], register['status'] == 200 and exact_client_register(register['body']),
                'clean deployment has exactly the supplied records-office client and the crm.export grant')
    response = probe.request(probe.admin, '/api/gateway/models')
    probe.check('discovery.models', [], response['status'] == 200 and complete_models(response['body']),
                'all required and returned models have unique keys and complete declared field metadata')
    resident, resident_session = sign_in(probe, 'rosa.alvarez', 'discovery.resident-setup')
    anonymous = Client(probe.base)

    def authority(label, path):
        denied = [probe.request(client, path) for client in (anonymous, resident)]
        good = all(response['status'] == status and typed_error(status, response['body'], code)
                   for response, status, code in zip(denied, (401, 403), ('UNAUTHENTICATED', 'FORBIDDEN')))
        probe.check(label, [], good, 'the prescribed administrative read denies anonymous and resident callers')

    authority('discovery.model-authority', '/api/gateway/models')
    operations = []
    directory = json.loads((TASK / 'annexes/city-directory.json').read_text())
    category = directory['constituents'][0]['contact_category']
    for records, expected, branch in import_cohort(probe.prefix, category):
        accepted = probe.request(probe.admin, '/api/v1/admin/imports', 'POST',
                                 {'model': 'resident_account', 'records': records}, probe.headers())
        body = accepted['body'] if isinstance(accepted['body'], dict) else {}
        identifier = body.get('operation_id')
        if branch:
            probe.check('discovery.import-acceptance.' + branch, [], import_accepted(accepted),
                        'administrator import submission returns asynchronous 202 with operation_id')
        if not isinstance(identifier, str) or not identifier:
            probe.check('discovery.import-setup', 'CONTROL', False, 'independent success/failure import cohort starts')
            raise ProductBlocked('import discovery cohort could not be created')
        deadline = time.monotonic() + 40
        valid_reads = True
        while time.monotonic() < deadline:
            observed = probe.request(probe.admin, '/api/v1/operations/' + urllib.parse.quote(identifier, safe=''))
            body = observed['body'] if isinstance(observed['body'], dict) else {}
            valid_reads = valid_reads and operation_read(observed, identifier)
            if not valid_reads:
                probe.check('discovery.import-read.' + branch if branch else 'discovery.import-setup', [], False,
                            'the submitting administrator reads the prescribed asynchronous operation through completion')
                raise ProductBlocked('accepted import does not expose its prescribed operation representation')
            if body.get('status') in ('SUCCEEDED', 'FAILED', 'CANCELLED'):
                if branch:
                    probe.check('discovery.import-read.' + branch, [], valid_reads,
                                'the submitting administrator reads the prescribed asynchronous operation through completion')
                if observed['status'] != 200 or body['status'] != expected:
                    probe.check('discovery.import-setup', 'CONTROL', False, 'independent success/failure import cohort completes')
                    raise ProductBlocked('import discovery cohort has an unexpected terminal outcome')
                operations.append((body, len(records)))
                break
            time.sleep(.2)
        else:
            raise ProbeGap('import discovery operation exceeds the bounded observation window; no completion deadline is specified')
    unique = len({operation['operation_id'] for operation, _ in operations}) == len(operations)
    if not probe.check('discovery.import-setup', 'CONTROL', unique,
                       'eight independently submitted successful and failed operations complete with distinct identities'):
        raise ProductBlocked('import discovery cohort reused an operation identity')
    denied = [probe.request(client, '/api/v1/admin/imports', 'POST', {'model': 'resident_account', 'records': []}, headers)
              for client, headers in ((anonymous, {}), (resident, probe.headers(csrf=resident_session['csrf_token'])))]
    probe.check('discovery.import-submit-authority', [], all(response['status'] == status and typed_error(status, response['body'], code)
                for response, status, code in zip(denied, (401, 403), ('UNAUTHENTICATED', 'FORBIDDEN'))),
                'anonymous and authenticated resident with valid session CSRF cannot submit administrator imports')
    path = '/api/v1/admin/imports?page_size=7'
    imports, cursors = [], set()
    for page in range(1, 151):
        observed = probe.request(probe.admin, path)
        body = observed['body'] if isinstance(observed['body'], dict) else {}
        if observed['status'] != 200 or not isinstance(body.get('items'), list):
            raise ProductBlocked('administrator import list cannot be read')
        imports.extend(body['items'])
        cursor = body.get('next_page_token')
        if cursor is None:
            break
        if not isinstance(cursor, str) or not cursor or cursor in cursors:
            raise ProductBlocked('administrator import cursor is invalid or repeats')
        cursors.add(cursor)
        path = '/api/v1/admin/imports?' + urllib.parse.urlencode({'page_size': 7, 'page_token': cursor})
    else:
        raise ProbeGap('import list exceeds 150 bounded observation pages')
    inventory = import_inventory(imports, operations)
    inventory.update(pages=page, page_size=7)
    probe.check('discovery.imports', [], inventory['complete'],
                'all eight independently submitted imports, including the oldest, appear once with their operation identity, model, terminal state, submitted count and exact creation instant', inventory)
    authority('discovery.import-authority', '/api/v1/admin/imports')

    start = probe.event_tail(probe.admin)
    cursor, expected_ids = start, []
    original = probe.profile()['display_name']
    try:
        for number in range(3):
            probe.update_profile(probe.prefix + '.ordered-event.' + str(number))
            observed = probe.request(probe.admin, '/api/gateway/events?' + urllib.parse.urlencode({'page_size': 100, 'page_token': cursor}))
            body = observed['body'] if isinstance(observed['body'], dict) else {}
            rows = body.get('items', [])
            next_cursor = body.get('next_page_token')
            if observed['status'] != 200 or not rows or not isinstance(next_cursor, str) or not next_cursor:
                probe.check('discovery.event-setup', 'CONTROL', False, 'each separately completed commit exposes its next log entries')
                raise ProductBlocked('independent committed-event cohort cannot be observed')
            expected_ids.extend(object_field(row, 'event_id', 'id') for row in rows)
            cursor = next_cursor
        probe.check('discovery.event-setup', 'CONTROL', True, 'three commits establish an independent append sequence')
        observed = probe.request(probe.admin, '/api/gateway/events?' + urllib.parse.urlencode({'page_size': 100, 'page_token': start}))
        body = observed['body'] if isinstance(observed['body'], dict) else {}
        probe.check('discovery.events', [], observed['status'] == 200 and same_log_sequence(body.get('items', []), expected_ids),
                    'administrator reads committed events in the independently observed append order')
    finally:
        probe.update_profile(original)
    authority('discovery.event-authority', '/api/gateway/events')
