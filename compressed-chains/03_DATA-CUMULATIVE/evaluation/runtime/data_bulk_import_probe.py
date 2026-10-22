"""Real maximum-size resident import and durable, complete public verification.
No product clock or schema assumptions. Export pacing/token refresh is delegated
to the controlled City-aware probe; all 10,000 records must be observed.
"""
import json
import sys
import socket
import urllib.error
import time
from pathlib import Path

CHECKS = (
    ('bulk.accepted', 'data-operation-acceptance.7-1'),
    ('bulk.terminal', 'data-import-size-limit.108-12'),
    ('bulk.contents', 'data-import-document.108-4-exact-inventory'),
    ('bulk.original-preserved', 'data-import-atomicity.14-3'),
    ('bulk.repeat-accepted', 'data-operation-acceptance.7-1'),
    ('bulk.repeat-terminal', 'data-import-convergence.14-6'),
    ('bulk.repeat-state', 'data-import-convergence.14-7'),
    ('bulk.restart-state', 'data-record-identity.4-13'),
)


def complete_contents(rows, documents):
    expected = {row['email'].lower(): row for row in documents}
    actual = [row for row in rows if isinstance(row, dict) and str(row.get('email', '')).lower() in expected]
    if len(actual) != len(expected) or len({row.get('account_id') for row in actual}) != len(expected):
        return False
    if {str(row.get('email', '')).lower() for row in actual} != set(expected):
        return False
    for row in actual:
        document = expected[row['email'].lower()]
        if any(row.get(key) != value for key, value in document.items()):
            return False
        if (row.get('actor_type') != 'constituent' or row.get('roles') != ['constituent']
                or row.get('department_codes') != [] or row.get('district_codes') != []
                or row.get('active') is not True):
            return False
    return True


def account_snapshot(body):
    """Reviewed complete admin collection adapter; no truncation is accepted.

    The first collection is cross-checked against the entire normative export.
    Subsequent snapshots retain all account fields plus the public revision.
    Other account representations need an explicit adapter, never a PASS.
    """
    fields = ('account_id', 'email', 'login_identifier', 'display_name', 'actor_type',
              'preferred_language', 'active', 'roles', 'department_codes', 'district_codes',
              'contact_category', 'email_opt_out', 'created_at', 'updated_at', 'version')
    rows = body if isinstance(body, list) else body.get('items') if isinstance(body, dict) else None
    if not isinstance(rows, list):
        raise ValueError('complete admin account collection representation is unsupported')
    if isinstance(body, dict):
        if any(body.get(key) for key in ('next_cursor', 'next_page_token', 'next', 'has_more')):
            raise ValueError('admin account collection is paginated; complete collection adapter required')
        if any(key in body and body[key] != len(rows) for key in ('total', 'total_count')):
            raise ValueError('admin account collection is incomplete')
    result = {}
    for original in rows:
        if not isinstance(original, dict):
            raise ValueError('admin account item representation is unsupported')
        row = dict(original)
        if row.get('actor_type') == 'staff':
            row.setdefault('contact_category', None)
            row.setdefault('email_opt_out', None)
        if row.get('login_identifier') == '':
            row['login_identifier'] = None
        if any(field not in row for field in fields):
            raise ValueError('admin account item omits identity, values, revision or timestamps')
        key = row['account_id']
        if (not isinstance(key, str) or not key or key in result
                or type(row['version']) is not int or row['version'] < 1):
            raise ValueError('admin account identities or revisions are unsupported or duplicated')
        result[key] = {field: row[field] for field in fields}
    return result


def snapshot_matches_export(snapshot, exported):
    if len(exported) != len(snapshot):
        return False
    seen = set()
    for row in exported:
        key = row.get('account_id')
        if key not in snapshot or key in seen:
            return False
        seen.add(key)
        projected = {field: value for field, value in snapshot[key].items() if field != 'version'}
        # Annex 3.1 exports no resident scopes, independently of the admin view.
        # Retain the original snapshot for exact repeat/restart comparisons.
        if projected.get('actor_type') == 'constituent':
            projected['department_codes'] = []
            projected['district_codes'] = []
        if projected != row:
            return False
    return True


def run(probe):
    # Imported lazily so the main runner can inventory this helper without cycles.
    from data_probe import Client, ProductBlocked, ProbeGap, TASK
    if probe.admin is None:
        probe.authenticate()
    directory = json.loads((TASK / 'annexes/city-directory.json').read_text())
    category = directory['constituents'][0]['contact_category']
    prefix = probe.prefix + '.bulk'
    documents = [{'email': prefix + str(i) + '@resident.example',
                  'login_identifier': prefix + str(i), 'display_name': 'Bulk resident ' + str(i),
                  'contact_category': category, 'preferred_language': ('EN', 'ES', 'VI')[i % 3],
                  'email_opt_out': i % 2 == 0} for i in range(10000)]
    token, _ = probe.token()
    bearer = {'Authorization': 'Bearer ' + token}
    client = Client(probe.base, timeout=180)

    def progress(message):
        probe.groups[probe.group]['current_operation'] = message
        probe.save()
        print('[data] ' + message, file=sys.stderr, flush=True)

    def export(label):
        progress(label + ': enumerating every account through paced public export')
        try:
            rows, pages = probe.export_pages(client, 'accounts', bearer)
        except (TimeoutError, socket.timeout) as error:
            raise ProbeGap('maximum-size export observation exceeded the fixed 180-second HTTP budget') from error
        except urllib.error.URLError as error:
            if isinstance(error.reason, (TimeoutError, socket.timeout)):
                raise ProbeGap('maximum-size export observation exceeded the fixed 180-second HTTP budget') from error
            raise
        progress(label + ': completed ' + str(pages) + ' pages / ' + str(len(rows)) + ' records')
        return rows

    def submit_blocking(label):
        progress(label + ': submit 10,000 valid records')
        response = probe.request(probe.admin, '/api/v1/admin/imports', 'POST',
                                 {'model': 'resident_account', 'records': documents}, probe.headers())
        body = response['body'] if isinstance(response['body'], dict) else {}
        oid = body.get('operation_id')
        accepted = response['status'] == 202 and isinstance(oid, str) and bool(oid)
        probe.check('bulk.' + ('accepted' if label == 'first' else 'repeat-accepted'),
                    'data-operation-acceptance.7-1', accepted,
                    '10,000 valid records accepted asynchronously', {'status': response['status']})
        if not accepted:
            raise ProductBlocked('valid maximum-size import was not accepted')
        deadline = time.monotonic() + 180
        while time.monotonic() < deadline:
            response = probe.request(probe.admin, '/api/v1/operations/' + oid)
            body = response['body'] if isinstance(response['body'], dict) else {}
            if response['status'] != 200:
                raise ProductBlocked('maximum-size operation cannot be observed')
            if body.get('status') in ('SUCCEEDED', 'FAILED', 'CANCELLED'):
                success = body['status'] == 'SUCCEEDED' and body.get('result') is not None and body.get('error') is None
                probe.check('bulk.' + ('terminal' if label == 'first' else 'repeat-terminal'),
                            'data-import-size-limit.108-12' if label == 'first' else 'data-import-convergence.14-6',
                            success, '10,000 valid records complete successfully', {'status': body['status']})
                if not success:
                    raise ProductBlocked('maximum-size import failed')
                return
            progress(label + ': waiting for real 10,000-record transaction, status=' + str(body.get('status')))
            time.sleep(.5)
        raise ProbeGap('10,000-record import exceeded 180-second observation budget; source defines no completion deadline')

    def submit(label):
        prior_timeout = probe.admin.timeout
        probe.admin.timeout = 180
        try:
            return submit_blocking(label)
        except (TimeoutError, socket.timeout) as error:
            raise ProbeGap('maximum-size import observation exceeded the fixed 180-second HTTP budget') from error
        except urllib.error.URLError as error:
            if isinstance(error.reason, (TimeoutError, socket.timeout)):
                raise ProbeGap('maximum-size import observation exceeded the fixed 180-second HTTP budget') from error
            raise
        finally:
            probe.admin.timeout = prior_timeout

    def snapshot(label):
        progress(label + ': observing complete public admin account collection including revisions')
        prior_timeout = probe.admin.timeout
        probe.admin.timeout = 180
        try:
            response = probe.request(probe.admin, '/api/v1/admin/accounts')
            if response['status'] in (404, 405):
                raise ProbeGap('complete admin account collection adapter is not supported by this candidate')
            if response['status'] != 200:
                raise ProductBlocked('public admin account collection failed: HTTP ' + str(response['status']))
            try:
                rows = account_snapshot(response['body'])
            except ValueError as error:
                raise ProbeGap(str(error)) from error
            progress(label + ': observed all ' + str(len(rows)) + ' account identities and revisions')
            return rows
        except (TimeoutError, socket.timeout) as error:
            raise ProbeGap('complete account observation exceeded the fixed 180-second HTTP budget') from error
        except urllib.error.URLError as error:
            if isinstance(error.reason, (TimeoutError, socket.timeout)):
                raise ProbeGap('complete account observation exceeded the fixed 180-second HTTP budget') from error
            raise
        finally:
            probe.admin.timeout = prior_timeout

    baseline = export('before import')
    submit('first')
    first = export('after first import')
    probe.check('bulk.contents', 'data-import-document.108-4-exact-inventory', complete_contents(first, documents),
                'all 10,000 distinct identities and every supplied/default authority value observed', {'expected': 10000, 'total_accounts': len(first)})
    original_ids = {row['account_id'] for row in baseline}
    preserved = [row for row in first if row['account_id'] in original_ids]
    probe.check('bulk.original-preserved', 'data-import-atomicity.14-3', preserved == baseline,
                'all pre-existing accounts remain unchanged')
    first_snapshot = snapshot('after first import')
    if not snapshot_matches_export(first_snapshot, first):
        raise ProbeGap('admin account adapter does not expose the complete identities and values from the full export')
    submit('repeat')
    repeated = snapshot('after repeated import')
    probe.check('bulk.repeat-state', 'data-import-convergence.14-7', repeated == first_snapshot,
                'repeating 10,000 records preserves all identifiers, values, versions and timestamps')
    probe.restart()
    retained = snapshot('after restart')
    probe.check('bulk.restart-state', 'data-record-identity.4-13', retained == first_snapshot,
                'all 10,000 records and pre-existing accounts survive restart with values, versions and timestamps unchanged')
