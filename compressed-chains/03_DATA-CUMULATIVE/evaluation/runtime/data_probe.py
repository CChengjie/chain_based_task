#!/usr/bin/env python3
"""Controlled DATA observations against the published work order and annex.

Only evaluator-owned HTTP requests and fixed Compose commands are executed.
No candidate SQL, shell declaration, private table name or test endpoint is used.
Receipts contain response digests and semantic facts, never raw credentials.
"""
import argparse
import base64
import copy
from datetime import datetime, timezone
import hashlib
import hmac
import http.cookiejar
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = Path(__file__).resolve().parent
TASK = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'foundation/sys-body'))
# Helpers import the public module name lazily. Script execution must share
# this same exception/inventory identity rather than loading a second module.
sys.modules.setdefault('data_probe', sys.modules[__name__])
from evaluate import AliasHTTPHandler
from secret_registry import install_http_observer
from long_horizon import fixed_compose, reset_token_from_message
from external_cases import wait_messages, full_message
import data_list_matrix
import data_extra_probe
import data_bearer_probe
import data_cli_matrix
import data_bulk_import_probe
import data_discovery_probe
import data_semantic_probe

install_http_observer()
GROUPS = ('gateway', 'lists', 'events', 'sink', 'integration', 'import', 'cli')
ERRORS = set('UNAUTHENTICATED FORBIDDEN NOT_FOUND VALIDATION_ERROR INVALID_STATUS_TRANSITION IDEMPOTENCY_CONFLICT VERSION_CONFLICT EXPECTED_VERSION_REQUIRED INVALID_FILTER INVALID_PAGE_TOKEN RATE_LIMITED INSUFFICIENT_SCOPE INVALID_CLIENT INVALID_TOKEN INVALID_SIGNATURE INVALID_RESET_TOKEN EXPIRED_RESET_TOKEN TEMPORARILY_UNAVAILABLE OPERATION_FAILED'.split())
VALIDATION = set('REQUIRED INVALID_FORMAT TOO_SHORT TOO_LONG OUT_OF_RANGE INVALID_VALUE INACTIVE_VALUE TOO_MANY_ITEMS DUPLICATE CONFLICT'.split())
MODEL_KEYS = set('account audit_event publication integration integration_client mail_delivery attachment operation sink_message domain_event'.split())
FIELD_TYPES = set('TEXT INTEGER DECIMAL BOOLEAN DATE DATETIME REFERENCE JSON'.split())
LISTS = {
    'audit': ('/api/v1/staff/audit-events', 'entity_type', 'occurred_at', '-occurred_at'),
    'clients': ('/api/v1/admin/integration-clients', 'client_id', 'client_id', 'client_id'),
    'imports': ('/api/v1/admin/imports', 'model', 'created_at', '-created_at'),
    'receipts': ('/api/gateway/sink/records-office/messages', 'message_id', 'received_at', '-received_at'),
    'events': ('/api/gateway/events', 'resource_type', None, None),
}
ACCOUNT_FIELDS = {'account_id', 'actor_type', 'login_identifier', 'email', 'display_name', 'preferred_language', 'active', 'roles', 'department_codes', 'district_codes', 'contact_category', 'email_opt_out', 'created_at', 'updated_at'}
AUDIT_FIELDS = {'event_id', 'entity_type', 'entity_id', 'event_type', 'actor_type', 'actor_id', 'occurred_at', 'source_channel', 'correlation_id', 'before_values', 'after_values'}


class ProbeGap(RuntimeError):
    """Observation adapter or evaluator context cannot establish the outcome."""


class ProductBlocked(RuntimeError):
    """An already recorded product failure blocks dependent observations."""


def digest(value):
    if not isinstance(value, bytes):
        value = json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
    return hashlib.sha256(value).hexdigest()


def export_order_comparison(first, second, key):
    """Compare observed record identities across complete independent exports.

    A later snapshot may add records anywhere in identifier order. This proves
    no omission of the first observed set, not completeness against storage.
    """
    before = [row.get(key) if isinstance(row, dict) else None for row in first]
    after = [row.get(key) if isinstance(row, dict) else None for row in second]
    before_valid = all(isinstance(value, str) and value for value in before)
    after_valid = all(isinstance(value, str) and value for value in after)
    before_ordered = bool(before) and before_valid and before == sorted(set(before))
    after_ordered = bool(after) and after_valid and after == sorted(set(after))
    originals = set(before) if before_valid else set()
    missing = len(originals - set(after)) if before_valid and after_valid else None
    common_order = bool(before) and before_valid and after_valid and [value for value in after if value in originals] == before
    return {'stable_identifier_order':before_ordered and after_ordered and missing == 0 and common_order,
            'first_count':len(before), 'second_count':len(after), 'first_sorted_unique':before_ordered,
            'second_sorted_unique':after_ordered, 'missing_original_count':missing,
            'common_order_stable':common_order, 'first_identifiers_sha256':digest(before),
            'second_identifiers_sha256':digest(after)}


def instant(value, utc=False):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})', value):
        return None
    if utc and not value.endswith('Z'):
        return None
    try:
        return datetime.fromisoformat(re.sub(r'\.(\d+)', lambda m: '.' + (m[1] + '000000')[:6], value.upper()).replace('Z', '+00:00')).timestamp()
    except ValueError:
        return None


def event_history_prefix(before, after, allow_empty=False):
    """Compare immutable event meanings, allowing later appended events."""
    def records(rows):
        result = []
        for row in rows:
            if not isinstance(row, dict):
                return None
            identifier = object_field(row, 'event_id', 'id')
            try:
                occurred = data_list_matrix.instant(row.get('occurred_at'))
            except (TypeError, ValueError):
                return None
            if (not isinstance(identifier, str) or not identifier or occurred is None
                    or not isinstance(row.get('resource_type'), str)
                    or not isinstance(row.get('resource_id'), str)
                    or row.get('change_kind') not in ('CREATED', 'UPDATED', 'DELETED')
                    or not ('actor' in row or 'actor_id' in row)):
                return None
            result.append((identifier, row['resource_type'], row['resource_id'],
                           row['change_kind'], row.get('actor', row.get('actor_id')), occurred))
        if len({row[0] for row in result}) != len(result):
            return None
        return result
    first, second = records(before), records(after)
    return (first is not None and second is not None and (bool(first) or allow_empty)
            and second[:len(first)] == first)


def typed_error(status, body, error=None):
    if not isinstance(body, dict):
        return False
    if status in (500, 502, 504):
        return body.get('error') not in ERRORS
    return (status >= 400 and body.get('error') in ERRORS and (error is None or body['error'] == error)
            and isinstance(body.get('message'), str) and type(body.get('retryable')) is bool)


def validation_error(body, field, code):
    return (typed_error(422, body, 'VALIDATION_ERROR') and isinstance(body.get('errors'), list)
            and any(isinstance(row, dict) and row.get('field') == field and row.get('code') == code for row in body['errors']))


def collection(body, names=('items',)):
    if isinstance(body, list):
        return body
    if isinstance(body, dict):
        for name in names:
            if isinstance(body.get(name), list):
                return body[name]
    raise ProbeGap('response collection needs an explicit supported representation adapter')


def object_field(body, *names):
    if not isinstance(body, dict):
        return None
    values = [body[name] for name in names if name in body]
    if values and any(value != values[0] for value in values):
        raise ProbeGap('ambiguous aliases in public representation')
    return values[0] if values else None


def model_fields(row):
    """The specification fixes metadata meanings, not JSON member spellings."""
    fields = object_field(row, 'fields', 'attributes')
    if isinstance(fields, dict):
        if any(not isinstance(value, dict) for value in fields.values()):
            return False
        fields = [dict(value, name=name) for name, value in fields.items()]
    if not isinstance(fields, list) or not fields:
        return False
    for field in fields:
        if not isinstance(field, dict):
            return False
        aliases = (('name', 'field_name', 'key'), ('type', 'field_type'),
                   ('required', 'is_required'), ('unique', 'is_unique'))
        values = [object_field(field, *names) for names in aliases]
        if any(value is None for value in values):
            raise ProbeGap('model field metadata requires an explicit representation adapter')
        name, kind, required, unique = values
        if not isinstance(name, str) or not name or kind not in FIELD_TYPES or type(required) is not bool or type(unique) is not bool:
            return False
    return True


def account_item(row):
    if not isinstance(row, dict) or set(row) != ACCOUNT_FIELDS:
        return False
    text = ('account_id', 'email')
    return (all(isinstance(row[k], str) and bool(row[k]) for k in text)
            and isinstance(row['display_name'], str)
            and row['actor_type'] in ('staff', 'constituent')
            and (row['login_identifier'] is None or isinstance(row['login_identifier'], str))
            and row['preferred_language'] in ('EN', 'ES', 'VI') and type(row['active']) is bool
            and all(isinstance(row[k], list) and all(isinstance(v, str) for v in row[k]) for k in ('roles', 'department_codes', 'district_codes'))
            and instant(row['created_at'], True) is not None and instant(row['updated_at'], True) is not None
            and (row['contact_category'] is None or isinstance(row['contact_category'], str))
            and (row['email_opt_out'] is None or type(row['email_opt_out']) is bool)
            and (row['actor_type'] != 'staff' or row['contact_category'] is None and row['email_opt_out'] is None)
            and (row['actor_type'] != 'constituent' or row['department_codes'] == [] and row['district_codes'] == []))


def audit_item(row):
    return (isinstance(row, dict) and set(row) == AUDIT_FIELDS
            and all(isinstance(row[k], str) for k in ('event_id', 'entity_type', 'entity_id', 'event_type', 'source_channel', 'correlation_id'))
            and bool(row['event_id']) and row['actor_type'] in ('constituent', 'staff', 'integration_client', 'system')
            and (row['actor_id'] is None or isinstance(row['actor_id'], str))
            and instant(row['occurred_at'], True) is not None
            and isinstance(row['before_values'], dict) and isinstance(row['after_values'], dict))


def sink_signature(secret, timestamp, raw):
    return hmac.new(secret.encode(), str(timestamp).encode() + b'.' + raw, hashlib.sha256).hexdigest()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


class Client:
    """Raw client: negative requests are never silently repaired."""
    def __init__(self, base, timeout=10):
        self.base = base.rstrip('/')
        self.timeout = timeout
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), AliasHTTPHandler(), NoRedirect(), urllib.request.HTTPCookieProcessor(self.jar))

    def request(self, path, method='GET', body=None, headers=None, raw=None):
        if not path.startswith('/') or path.startswith('//'):
            raise ProbeGap('only fixed same-origin product paths are allowed')
        if raw is None and body is not None:
            raw = json.dumps(body, separators=(',', ':'), ensure_ascii=False).encode()
        request = urllib.request.Request(self.base + path, data=raw, method=method,
                                         headers={'Content-Type': 'application/json', **(headers or {})})
        try:
            response = self.opener.open(request, timeout=self.timeout)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            raw = response.read(8 * 1024 * 1024 + 1)
            if len(raw) > 8 * 1024 * 1024:
                raise ProbeGap('response exceeds bounded observation size')
            try:
                body = json.loads(raw)
            except (ValueError, UnicodeDecodeError):
                body = None
            return {'status': response.status, 'body': body, 'headers': response.headers, 'raw': raw}


class Probe:
    def __init__(self, base, context, output=None):
        self.base, self.context, self.output = base.rstrip('/'), context, output
        self.origin = context.get('env', {}).get('APP_BASE_URL', base).rstrip('/')
        self.checks, self.gaps, self.groups = [], [], {}
        self.started = time.monotonic()
        self.group = None
        self.counter = 0
        self.admin = None
        self.actor = None
        self.csrf = None
        self.prefix = 'dataprobe.' + secrets.token_hex(6)
        self.diagnostics = []
        self.requested_group = 'all'
        self.export_times = []

    def check(self, name, observable, condition, expected, actual=None):
        identifier = self.group + '.' + name
        definition = CHECKS.get(identifier)
        if definition is None:
            # Conditional prerequisite diagnostics do not alter the declared
            # assertion inventory. The group completion check still fails.
            if condition:
                raise RuntimeError('undeclared probe check: ' + identifier)
            self.diagnostics.append({'id': identifier, 'status': 'PASS' if condition else 'FAIL', 'expected': expected, 'actual': actual})
        else:
            for index, oid in enumerate(definition, 1):
                check_id = identifier if len(definition) == 1 else identifier + '.' + str(index)
                if any(c['id'] == check_id for c in self.checks):
                    raise RuntimeError('duplicate probe check: ' + check_id)
                self.checks.append({'id': check_id, 'observable_id': oid, 'group': self.group, 'status': 'PASS' if condition else 'FAIL',
                                    'expected': expected, 'actual': actual})
        self.save()
        return condition

    def gap(self, observables, reason):
        if isinstance(observables, str):
            observables = [observables]
        self.gaps.append({'group': self.group, 'observable_ids': observables, 'reason': reason})
        self.save()

    def save(self):
        if self.output:
            self.output.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.output.with_suffix('.tmp')
            temporary.write_text(json.dumps(self.receipt(running=True), indent=2) + '\n')
            temporary.replace(self.output)

    def request(self, client, path, method='GET', body=None, headers=None, raw=None):
        self.counter += 1
        if path.startswith('/api/v1/export/'):
            self.export_times.append(time.time())
        return client.request(path, method, body, headers, raw)

    def error(self, name, response, status, error, observable):
        body = response['body']
        return self.check(name, observable, response['status'] == status and typed_error(status, body, error),
                          {'status': status, 'error': error, 'typed': True},
                          {'status': response['status'], 'error': body.get('error') if isinstance(body, dict) else None, 'body_sha256': digest(response['raw'])})

    def login(self, identifier='platform.admin'):
        password = self.context.get('env', {}).get('SEED_STAFF_PASSWORD')
        if not password:
            raise ProbeGap('evaluator seed credential is missing')
        client = Client(self.base)
        response = self.request(client, '/api/v1/session', 'POST', {'login_identifier': identifier, 'password': password}, {'Origin': self.origin})
        valid = response['status'] == 200 and any(c.name == 'city311_session' and c.value for c in client.jar)
        self.check('login.' + identifier, 'CONTROL', valid, 'existing seed account establishes a session with valid Origin', {'status': response['status']})
        if not valid:
            raise ProductBlocked('required existing account login failed: ' + identifier)
        response = self.request(client, '/api/v1/session')
        body = response['body'] if isinstance(response['body'], dict) else {}
        if not self.check('session.' + identifier, 'data-csrf-lifecycle.9-15', response['status'] == 200 and isinstance(body.get('csrf_token'), str) and bool(body['csrf_token']), 'valid session projects a nonempty CSRF token', {'status': response['status'], 'csrf_present': bool(body.get('csrf_token'))}):
            raise ProductBlocked('required session CSRF projection failed')
        return client, body

    def authenticate(self):
        self.admin, projection = self.login()
        self.actor, self.csrf = projection.get('actor_id'), projection['csrf_token']

    def headers(self, version=None, csrf=None):
        value = {'Origin': self.origin, 'X-CSRF-Token': self.csrf if csrf is None else csrf}
        if version is not None:
            value['If-Match'] = '"' + str(version) + '"'
        return value

    def profile(self, client=None):
        response = self.request(client or self.admin, '/api/v1/account/profile')
        body = response['body']
        if response['status'] != 200 or not isinstance(body, dict):
            self.check('profile-prerequisite', 'CONTROL', False, 'readable account profile', {'status': response['status']})
            raise ProductBlocked('account profile prerequisite failed')
        if type(body.get('version')) is not int or body['version'] <= 0:
            self.check('profile-version-prerequisite', 'data-resource-concurrency.6-1', False, 'positive integer version on a concurrently mutable profile')
            raise ProductBlocked('account profile version missing')
        return body

    def update_profile(self, name, client=None, csrf=None):
        client = client or self.admin
        before = self.profile(client)
        response = self.request(client, '/api/v1/account/profile', 'PATCH', {'display_name': name}, self.headers(before['version'], csrf))
        if response['status'] not in (200, 204):
            self.check('mutation-prerequisite-' + str(self.counter), 'CONTROL', False, 'valid versioned profile update', {'status': response['status']})
            raise ProductBlocked('valid profile mutation failed')
        return before, self.profile(client)

    def restart(self):
        try:
            prefix = fixed_compose(self.context)
        except Exception as error:
            raise ProbeGap('owned Compose context unavailable for restart') from error
        completed = subprocess.run(prefix + ['restart', 'application'], env={**os.environ, **self.context.get('env', {})}, capture_output=True, timeout=45)
        if completed.returncode:
            raise ProbeGap('controlled application restart failed')
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            try:
                if Client(self.base).request('/healthz')['status'] == 200:
                    return
            except (OSError, urllib.error.URLError):
                pass
            time.sleep(1)
        self.check('restart-health', 'CONTROL', False, 'healthy within 120 seconds after controlled restart')
        raise ProductBlocked('candidate did not recover after restart')

    def gateway(self):
        anonymous = Client(self.base)
        for key in ('system', 'compose', 'automation', 'federation', 'discovery'):
            response = self.request(anonymous, '/api/' + key)
            self.error('unserved.' + key, response, 404, 'NOT_FOUND', 'data-served-roots.8-4')
        for path in ('/api/gateway/models', '/api/gateway/routes', '/api/gateway/events', '/api/v1/admin/imports', '/api/v1/admin/integration-clients'):
            self.error('anonymous.' + path.rsplit('/', 1)[-1], self.request(anonymous, path), 401, 'UNAUTHENTICATED', 'data-protected-outcomes.2-17')
        password = self.context.get('env', {}).get('SEED_STAFF_PASSWORD')
        for label, headers in (('missing', {}), ('foreign', {'Origin': 'https://foreign.example'})):
            response = self.request(Client(self.base), '/api/v1/session', 'POST', {'login_identifier': 'platform.admin', 'password': password}, headers)
            self.error('origin.' + label, response, 403, 'FORBIDDEN', 'data-public-auth-origin.9-19-b')
        for label, origin in (('allowed', self.origin), ('foreign', 'https://foreign.example')):
            response = self.request(anonymous, '/api/v1/session', 'OPTIONS', headers={'Origin': origin, 'Access-Control-Request-Method': 'POST'})
            allow = response['headers'].get('Access-Control-Allow-Origin')
            self.check('cors.' + label, 'data-cors.9-4' if label == 'allowed' else 'data-cors.9-5',
                       response['status'] in (200, 204) and allow == self.origin if label == 'allowed' else allow in (None, ''),
                       'only configured origin receives a permissive cross-origin response', {'status': response['status'], 'allow_origin': allow})
        self.authenticate()
        profile = self.profile()
        for label, headers in (('missing', {'Origin': self.origin, 'If-Match': json.dumps(str(profile['version']))}),
                               ('invalid', self.headers(profile['version'], 'invalid-csrf-probe'))):
            self.error('csrf.' + label, self.request(self.admin, '/api/v1/account/profile', 'PATCH', {'display_name': 'denied'}, headers), 401, 'UNAUTHENTICATED', 'data-csrf-enforcement.9-2')
        other, projection = self.login('rosa.alvarez')
        self.error('csrf.cross-session', self.request(self.admin, '/api/v1/account/profile', 'PATCH', {'display_name': 'denied'}, self.headers(profile['version'], projection['csrf_token'])), 401, 'UNAUTHENTICATED', 'data-csrf-lifecycle.9-17-a')
        self.check('csrf.denied-unchanged', 'data-protected-outcomes.2-19', self.profile() == profile, 'denied mutations preserve profile')
        for label, header in (('missing', None), ('unquoted', str(profile['version'])), ('nonnumeric', '"abc"')):
            headers = self.headers()
            if header is not None:
                headers['If-Match'] = header
            self.error('version.' + label, self.request(self.admin, '/api/v1/account/profile', 'PATCH', {'display_name': 'denied'}, headers), 428, 'EXPECTED_VERSION_REQUIRED', 'data-resource-concurrency.6-29' if label != 'missing' else 'data-resource-concurrency.6-3')
        before, after = self.update_profile(self.prefix)
        self.check('version.advances', 'data-resource-concurrency.6-6', after['version'] > before['version'], 'committed mutation advances positive resource version')
        conflict = self.request(self.admin, '/api/v1/account/profile', 'PATCH', {'display_name': 'denied'}, self.headers(before['version']))
        self.error('version.stale', conflict, 409, 'VERSION_CONFLICT', 'data-resource-concurrency.6-4')
        self.check('version.current-value', 'data-resource-concurrency.6-4', isinstance(conflict['body'], dict) and conflict['body'].get('current_version') == after['version'], 'conflict reports current version')
        self.check('version.stale-unchanged', 'data-resource-concurrency.6-5', self.profile() == after, 'stale mutation preserves stored state')
        self.update_profile(before['display_name'])
        for path in ('/api/gateway/models', '/api/gateway/routes', '/api/v1/admin/integration-clients'):
            self.error('authority.' + path.rsplit('/', 1)[-1], self.request(other, path), 403, 'FORBIDDEN', 'data-protected-outcomes.2-18')
        models = self.request(self.admin, '/api/gateway/models')
        self.check('models.endpoint', 'data-model-discovery.4-17', models['status'] == 200, 'administrator reads model inventory', {'status': models['status']})
        if models['status'] == 200:
            rows = collection(models['body'], ('models', 'items'))
            keys = [object_field(row, 'model_key', 'key', 'name') for row in rows]
            self.check('models.required', 'data-model-registry.4-3-exact-inventory', MODEL_KEYS <= set(keys) and len(keys) == len(set(keys)), 'each required model exists once', {'keys': keys})
            for key in sorted(MODEL_KEYS):
                row = next((row for row, found in zip(rows, keys) if found == key), {})
                self.check('models.fields.' + str(key), ['data-model-registry.4-4', 'data-model-registry.4-5'],
                           model_fields(row),
                           'declared field names, allowed types and Boolean required/unique flags')
        routes = self.request(self.admin, '/api/gateway/routes')
        self.check('routes.endpoint', 'data-route-discovery.9-10', routes['status'] == 200, 'administrator reads registered routes')
        docs = self.request(anonymous, '/api/docs')
        self.check('documentation.served', 'data-api-documentation.16-1', docs['status'] == 200 and bool(docs['raw']), 'public documentation response is served')
        data_extra_probe.run_gateway(self)
        data_semantic_probe.run_gateway(self)
        data_discovery_probe.run(self)
        self.gap(['data-data-access-layer.4-1', 'data-gateway-request-path.8-1'], 'HTTP observations do not prove a single internal DAL/request path; independent source/build evidence is required.')

    def lists(self):
        self.authenticate()
        for label, (path, field, sort_field, default_sort) in LISTS.items():
            print('[data] lists ' + label + '; HTTP timeout 10s', file=sys.stderr, flush=True)
            response = self.request(self.admin, path)
            body = response['body']
            envelope = response['status'] == 200 and isinstance(body, dict) and {'items', 'next_page_token', 'total_count', 'applied_filters', 'sort'} <= body.keys() and isinstance(body['items'], list) and type(body['total_count']) is int
            self.check(label + '.envelope', 'data-list-representation.6-7', envelope, 'prescribed list envelope', {'status': response['status']})
            if not envelope:
                continue
            again = self.request(self.admin, path)
            self.check(label + '.deterministic', ['data-list-order.6-8', 'data-list-order.6-9'], isinstance(again['body'], dict) and again['body'].get('items') == body['items'], 'unchanged data yields identical ordered items')
            for value, code in (('0', 'OUT_OF_RANGE'), ('101', 'OUT_OF_RANGE'), ('abc', 'INVALID_FORMAT'), ('1.5', 'INVALID_FORMAT')):
                invalid = self.request(self.admin, path + '?page_size=' + value)
                self.check(label + '.page-size.' + value, 'data-list-page-size.6-12' if code == 'OUT_OF_RANGE' else 'data-list-page-size.6-25', invalid['status'] == 422 and validation_error(invalid['body'], '?page_size', code), 'precise invalid page_size error', {'status': invalid['status']})
            invalid = self.request(self.admin, path + '?page_token=' + self.prefix)
            self.error(label + '.unknown-token', invalid, 400, 'INVALID_PAGE_TOKEN', 'data-list-cursors.6-15')
            bad_filters = ('unknown:eq:x', field + ':unknown:x', field + ':present:maybe', field + ':eq:bad\\q')
            for index, value in enumerate(bad_filters):
                invalid = self.request(self.admin, path + '?' + urllib.parse.urlencode({'filter': value}))
                self.error(label + '.filter.' + str(index), invalid, 422, 'INVALID_FILTER', 'data-list-filter-validation.107-8')
                self.check(label + '.filter-position.' + str(index), 'data-list-filter-validation.107-9', isinstance(invalid['body'], dict) and type(invalid['body'].get('failing_filter')) is int and invalid['body']['failing_filter'] == 0, 'zero-based first failing filter position')
            filters = [field + ':eq:' + self.prefix, field + ':present:true']
            empty = self.request(self.admin, path + '?' + urllib.parse.urlencode([('filter', v) for v in filters]))
            value = empty['body']
            self.check(label + '.empty-filter', 'data-list-filter-validation.6-18' if label != 'events' else 'data-domain-event-cursor.10-9-a',
                       empty['status'] == 200 and isinstance(value, dict) and value.get('items') == [] and value.get('total_count') == 0 and (value.get('next_page_token') is not None if label == 'events' else value.get('next_page_token') is None), 'valid unmatched filters return an empty successful result with boundary-appropriate cursor')
            expected = [{'field': field, 'op': 'eq', 'value': self.prefix}, {'field': field, 'op': 'present', 'value': True}]
            self.check(label + '.filter-echo', ['data-list-representation.107-10', 'data-list-representation.107-11'], isinstance(value, dict) and value.get('applied_filters') == expected, 'typed applied_filters preserve parameter order')
            invalid = self.request(self.admin, path + '?' + urllib.parse.urlencode([('filter', filters[0]), ('filter', 'bad-filter')]))
            self.check(label + '.second-invalid', 'data-list-filter-validation.107-9', invalid['status'] == 422 and isinstance(invalid['body'], dict) and invalid['body'].get('failing_filter') == 1, 'first invalid filter at position one')
            invalid = self.request(self.admin, path + '?sort=not_a_sortable_field')
            self.error(label + '.invalid-sort', invalid, 422, 'INVALID_FILTER', 'data-list-order.6-27')
            if sort_field:
                invalid = self.request(self.admin, path + '?sort=' + ','.join([sort_field] * 4))
                self.check(label + '.too-many-sort', 'data-list-order.6-27', invalid['status'] == 422 and isinstance(invalid['body'], dict) and any(row.get('field') == '?sort' and row.get('code') == 'TOO_MANY_ITEMS' for row in invalid['body'].get('errors', []) if isinstance(row, dict)), 'more than three sort fields has the prescribed validation entry')
            else:
                invalid = self.request(self.admin, path + '?sort=')
                self.error(label + '.no-sort', invalid, 422, 'INVALID_FILTER', 'data-list-order.107-14')
        data_list_matrix.run(self)
        data_extra_probe.run_lists(self)
        self.gap('data-list-scope.6-21', 'Full independent role, department and district cohorts remain necessary to establish effective-scope filtering for all prescribed lists.')

    def event_history(self, client, token=None, page_size=100):
        rows, cursors = [], set()
        for page in range(3200 // page_size + 2):
            path = '/api/gateway/events?page_size=' + str(page_size)
            if token is not None:
                path += '&page_token=' + urllib.parse.quote(str(token), safe='')
            response = self.request(client, path)
            body = response['body']
            if response['status'] != 200 or not isinstance(body, dict) or not isinstance(body.get('items'), list):
                raise ProductBlocked('required event-log read failed')
            next_token = body.get('next_page_token')
            if not isinstance(next_token, str) or not next_token:
                self.check('tail-nonnull-' + str(self.counter), 'data-domain-event-cursor.10-9-a', False, 'event cursor is never null')
                raise ProductBlocked('event-log tail cursor is missing or invalid')
            if not body['items']:
                return {'items': rows, 'tail': next_token, 'pages': page}
            if next_token == token or next_token in cursors:
                raise ProductBlocked('event cursor did not progress')
            cursors.add(next_token)
            rows.extend(body['items'])
            if len(rows) > 3200:
                break
            token = next_token
        raise ProbeGap('existing event history exceeds bounded 3200-event traversal')

    def event_tail(self, client, token=None):
        return self.event_history(client, token)['tail']

    def events(self):
        self.authenticate()
        token = self.event_tail(self.admin)
        before, after = self.update_profile(self.prefix + '.events')
        path = '/api/gateway/events?page_size=100&page_token=' + urllib.parse.quote(str(token), safe='')
        response = self.request(self.admin, path)
        body = response['body'] if isinstance(response['body'], dict) else {}
        items = body.get('items', [])
        self.check('committed-change', 'data-domain-event-atomicity.10-1', response['status'] == 200 and bool(items), 'a committed model change appears after the previous tail')
        ids = [object_field(row, 'event_id', 'id') for row in items]
        self.check('stable-logical-ids', 'data-domain-event-representation.10-6', bool(items) and all(isinstance(value, str) and value for value in ids) and len(ids) == len(set(ids)), 'each returned event has a unique nonempty logical ID')
        self.check('event-fields', ['data-domain-event-representation.10-3', 'data-domain-event-representation.10-4'], bool(items) and all(isinstance(row, dict) and isinstance(row.get('resource_type'), str) and isinstance(row.get('resource_id'), str) and row.get('change_kind') in ('CREATED', 'UPDATED', 'DELETED') and instant(row.get('occurred_at')) is not None and ('actor' in row or 'actor_id' in row) for row in items), 'event resource, kind, actor and instant are observable')
        repeated = self.request(self.admin, path)
        self.check('repeat-read', 'data-domain-event-representation.10-6', isinstance(repeated['body'], dict) and repeated['body'].get('items') == items, 'repeating a cursor returns the same logical events')
        last = self.event_tail(self.admin, token)
        self.request(self.admin, '/api/v1/account/profile', 'PATCH', {'display_name': 'stale'}, self.headers(before['version']))
        denied = self.request(self.admin, '/api/gateway/events?page_size=100&page_token=' + urllib.parse.quote(str(last), safe=''))
        self.check('failed-write-no-event', 'data-domain-event-atomicity.10-5', isinstance(denied['body'], dict) and denied['body'].get('items') == [], 'a rejected stale write publishes no domain event')
        # Eight independent commits ensure the pre-restart capture crosses a
        # page boundary even when the deployment has no older event history.
        for number in range(7):
            self.update_profile(self.prefix + '.history.' + str(number))
        recent_before = self.event_history(self.admin, token)
        history = self.event_history(self.admin, page_size=7)
        self.restart()
        retained, resumed, read_error = None, None, None
        try:
            retained = self.event_history(self.admin, page_size=7)
            complete = history['pages'] > 1 and event_history_prefix(history['items'], retained['items'])
            if complete:
                resumed = self.event_history(self.admin, history['tail'], page_size=7)
                recent = self.event_history(self.admin, token)
                complete = (event_history_prefix(recent_before['items'], recent['items'])
                            and event_history_prefix(retained['items'][len(history['items']):], resumed['items'], allow_empty=True)
                            and not ({object_field(row, 'event_id', 'id') for row in history['items']}
                                     & {object_field(row, 'event_id', 'id') for row in resumed['items']}))
        except ProductBlocked as error:
            complete, read_error = False, str(error)
        self.check('restart-retains-log', 'data-domain-event-persistence.10-10', complete,
                   'all observed pre-restart events retain their identity, content and log order; old cursors resume without loss or repetition',
                   {'before_records': len(history['items']), 'after_records': len(retained['items']) if retained else None,
                    'before_pages': history['pages'], 'after_pages': retained['pages'] if retained else None,
                    'resumed_records': len(resumed['items']) if resumed else None,
                    'before_sha256': digest(history['items']), 'after_sha256': digest(retained['items']) if retained else None,
                    'resumed_sha256': digest(resumed['items']) if resumed else None, 'read_error': read_error})
        self.update_profile(before['display_name'])
        self.gap(['data-domain-event-atomicity.10-2-a', 'data-domain-event-atomicity.10-2-b'], 'A database failure/crash at commit is not injected by this HTTP matrix; same-transaction append and precommit invisibility require the transaction probe/source evidence.')

    def sink_request(self, body, timestamp=None, signature=None, raw=None, key='records-office'):
        secret = self.context.get('env', {}).get('GATEWAY_SINK_SECRET')
        if not secret:
            raise ProbeGap('evaluator sink secret is missing')
        raw = json.dumps(body, separators=(',', ':')).encode() if raw is None else raw
        timestamp = str(int(time.time())) if timestamp is None else str(timestamp)
        signature = sink_signature(secret, timestamp, raw) if signature is None else signature
        return self.request(Client(self.base), '/api/gateway/sink/' + key, 'POST', headers={'X-Sink-Timestamp': timestamp, 'X-Sink-Signature': signature}, raw=raw)

    def sink(self):
        self.authenticate()
        message = {'message_id': self.prefix + '.sink', 'export_entity': 'accounts', 'generated_at': datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'), 'row_count': 1}
        accepted = self.sink_request(message)
        self.check('accepted', 'data-sink-endpoint.11-12', accepted['status'] == 202 and isinstance(accepted['body'], dict) and accepted['body'].get('message_id') == message['message_id'], 'valid anonymous signed sink request is accepted with its message ID')
        replay = self.sink_request(message)
        self.check('replay-original', 'data-sink-replay.11-10', replay['status'] == accepted['status'] and replay['body'] == accepted['body'], 'same sink/message ID returns its original outcome')
        invalid_ids = []
        for label, delta, sig in (('wrong-signature', 0, '0' * 64), ('expired', -600, None), ('future', 600, None)):
            body = {**message, 'message_id': self.prefix + '.' + label}
            invalid_ids.append(body['message_id'])
            self.error(label, self.sink_request(body, int(time.time()) + delta, sig), 401, 'INVALID_SIGNATURE', 'data-sink-auth-atomicity.11-5' if delta == 0 else 'data-sink-auth-atomicity.11-6')
        raw = json.dumps({**message, 'message_id': self.prefix + '.raw'}, indent=2).encode()
        stamp = str(int(time.time()))
        signature = sink_signature(self.context['env']['GATEWAY_SINK_SECRET'], stamp, raw)
        self.error('body-tamper', self.sink_request({}, stamp, signature, raw + b' '), 401, 'INVALID_SIGNATURE', 'data-sink-signature.11-4')
        valid_raw = self.sink_request({}, stamp, signature, raw)
        self.check('raw-body-hmac', 'data-sink-signature.11-3', valid_raw['status'] == 202, 'HMAC over exact whitespace-bearing bytes is accepted')
        self.error('unknown-key', self.sink_request(message, key='unknown-probe-sink'), 404, 'NOT_FOUND', 'data-sink-endpoint.11-13')
        invalid = {**message, 'message_id': self.prefix + '.missing-fields'}
        invalid.pop('row_count')
        rejected = self.sink_request(invalid)
        self.check('business-rejection', 'data-sink-retention.104-3', rejected['status'] == 422, 'signed message missing a required business member is rejected after authentication', {'status': rejected['status']})
        response = self.request(self.admin, '/api/gateway/sink/records-office/messages?page_size=100')
        rows = collection(response['body'])
        found = [r for r in rows if isinstance(r, dict) and r.get('message_id') == invalid['message_id']]
        self.check('failed-receipt-retained', ['data-sink-retention.11-14', 'data-sink-retention.104-4'], len(found) == 1 and isinstance(found[0].get('receipt_id'), str) and bool(found[0]['receipt_id']), 'signature-accepted business failure retains exactly one stable receipt')
        good = [r for r in rows if isinstance(r, dict) and r.get('message_id') == message['message_id']]
        self.check('replay-no-duplicate', 'data-sink-replay.11-11', len(good) == 1, 'replay produces one retained receipt')
        self.check('auth-failure-no-receipt', 'data-sink-auth-atomicity.11-8', all(r.get('message_id') not in invalid_ids for r in rows if isinstance(r, dict)), 'unauthenticated sink requests create no listed receipt')
        self.check('receipts-no-body', 'data-sink-receipt-read.11-16-b', all('body' not in r and 'message_body' not in r for r in rows if isinstance(r, dict)), 'receipt listing excludes message bodies')
        self.restart()
        replayed = self.sink_request(message)
        self.check('replay-after-restart', 'data-sink-replay.11-10', replayed['status'] == accepted['status'] and replayed['body'] == accepted['body'], 'replay identity and original outcome survive application restart')
        self.gap('data-sink-signature.105-3', 'Correct and incorrect HMAC results do not establish constant-time comparison; hash-bound source review is required.')

    def token(self):
        required = ('token_endpoint', 'integration_client_id', 'integration_client_secret')
        if any(not self.context.get(key) for key in required):
            raise ProbeGap('real City client-credentials context is missing')
        endpoint = self.context['token_endpoint']
        parsed = urllib.parse.urlsplit(endpoint)
        issuer = urllib.parse.urlsplit(self.context.get('issuer', ''))
        if parsed.scheme not in ('http', 'https') or (parsed.scheme, parsed.netloc) != (issuer.scheme, issuer.netloc):
            raise ProbeGap('token endpoint does not belong to the controlled City issuer')
        form = urllib.parse.urlencode({'grant_type': 'client_credentials', 'client_id': self.context['integration_client_id'], 'client_secret': self.context['integration_client_secret'], 'scope': 'crm.export'}).encode()
        request = urllib.request.Request(endpoint, data=form, headers={'Content-Type': 'application/x-www-form-urlencoded'})
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), AliasHTTPHandler(), NoRedirect())
        try:
            with opener.open(request, timeout=20) as response:
                value = json.loads(response.read())
        except (OSError, ValueError, urllib.error.URLError) as error:
            raise ProbeGap('real City token issuance failed') from error
        token = value.get('access_token')
        if not isinstance(token, str) or len(token.split('.')) != 3:
            raise ProbeGap('City token response is not a signed JWT')
        payload = token.split('.')[1]
        claims = json.loads(base64.urlsafe_b64decode(payload + '=' * (-len(payload) % 4)))
        return token, claims

    def export_request(self, client, path, bearer):
        """Keep functional checks below the separate, deliberately measured rate test."""
        now = time.time()
        self.export_times = [stamp for stamp in self.export_times if stamp > now - 61]
        if len(self.export_times) >= 45:
            self.wait_until(self.export_times[0] + 61, 'functional export pacing before separate rate measurement')
            self.export_times = [stamp for stamp in self.export_times if stamp > time.time() - 61]
        value = bearer.get('Authorization', '').removeprefix('Bearer ')
        try:
            encoded = value.split('.')[1]
            expiry = json.loads(base64.urlsafe_b64decode(encoded + '=' * (-len(encoded) % 4)))['exp']
        except (ValueError, KeyError, IndexError):
            raise ProbeGap('controlled export token lacks readable expiry')
        if expiry < time.time() + 20:
            fresh, _ = self.token()
            bearer['Authorization'] = 'Bearer ' + fresh
        return self.request(client, path, headers=bearer)

    def export_pages(self, client, entity, bearer, first=None, page_size=100):
        self.groups[self.group]['current_operation'] = 'export '+entity+'; requesting page 1 of at most 200'
        self.save()
        response = first or self.export_request(client, '/api/v1/export/' + entity + '?page_size=' + str(page_size), bearer)
        rows, tokens, pages = [], set(), 0
        while True:
            body = response['body']
            if response['status'] != 200 or not isinstance(body, dict) or not isinstance(body.get('items'), list) or 'next_page_token' not in body:
                self.groups[self.group]['invalid_export_response'] = {
                    'status': response['status'] if type(response['status']) is int else None,
                    'body_is_object': isinstance(body, dict),
                    'items_is_list': isinstance(body, dict) and isinstance(body.get('items'), list),
                    'next_page_token_present': isinstance(body, dict) and 'next_page_token' in body}
                self.save()
                raise ProductBlocked('export pagination returned an invalid response')
            rows.extend(body['items']); pages += 1
            token = body['next_page_token']
            operation='export '+entity+'; completed '+str(pages)+' pages, '+str(len(rows))+' rows'
            self.groups[self.group]['current_operation'] = operation
            self.save()
            if pages==1 or pages%10==0 or token is None:
                print('[data] '+operation, file=sys.stderr, flush=True)
            if token is None:
                return rows, pages
            if not isinstance(token, str) or not token or token in tokens:
                raise ProductBlocked('export cursor is empty, unreadable or repeats without completion')
            if pages >= 200:
                raise ProbeGap('export exceeds bounded 200-page observation; full enumeration remains unverified')
            tokens.add(token)
            response = self.export_request(client, '/api/v1/export/' + entity + '?page_size=' + str(page_size) + '&page_token=' + urllib.parse.quote(token, safe=''), bearer)

    def wait_until(self, deadline, operation):
        while time.time() < deadline:
            remaining = deadline - time.time()
            self.groups[self.group]['current_operation'] = operation
            self.groups[self.group]['wait_remaining_seconds'] = round(remaining, 1)
            self.save()
            print('[data] ' + operation + '; real wait remaining ' + str(round(remaining, 1)) + 's', file=sys.stderr, flush=True)
            time.sleep(min(15, max(0, remaining)))
        self.groups[self.group].pop('wait_remaining_seconds', None)

    def client_state(self, action, label):
        rows = collection(self.request(self.admin, '/api/v1/admin/integration-clients')['body'])
        record = next((row for row in rows if isinstance(row, dict) and row.get('client_id') == self.context['integration_client_id']), None)
        if record is None or type(record.get('version')) is not int:
            raise ProbeGap('public integration-client version representation is unavailable')
        encoded = urllib.parse.quote(self.context['integration_client_id'], safe='')
        response = self.request(self.admin, '/api/v1/admin/integration-clients/' + encoded + '/' + action, 'POST', headers=self.headers(record['version']))
        self.check(label, 'data-client-administration.12-14', response['status'] in (200, 204), 'administrator ' + action + ' operation succeeds', {'status': response['status']})
        if response['status'] not in (200, 204):
            raise ProductBlocked('controlled integration-client state change failed')

    def integration(self):
        self.authenticate()
        token, claims = self.token()
        bearer = {'Authorization': 'Bearer ' + token}
        original_bearer = dict(bearer)
        if type(claims.get('exp')) is not int or type(claims.get('iat')) is not int or claims['exp'] - claims['iat'] != 300:
            raise ProbeGap('controlled City token lifetime must be the real configured 300 seconds')
        client = Client(self.base)
        all_exports = {}
        for entity, expected_fields, validator in (('accounts', ACCOUNT_FIELDS, account_item), ('audit-events', AUDIT_FIELDS, audit_item)):
            path = '/api/v1/export/' + entity
            response = self.export_request(client, path + '?page_size=1', bearer)
            body = response['body'] if isinstance(response['body'], dict) else {}
            rows = body.get('items', [])
            self.check(entity + '.bearer-export', 'data-export-endpoint.13-1', response['status'] == 200 and isinstance(body.get('items'), list), 'real records-office signed token can export', {'status': response['status']})
            self.check(entity + '.envelope', 'data-export-pagination.13-7', {'items', 'next_page_token', 'generated_at'} <= body.keys() and instant(body.get('generated_at')) is not None, 'prescribed export envelope')
            self.check(entity + '.schema', 'data-export-account-schema.103-1-exact-inventory' if entity == 'accounts' else 'data-export-audit-schema.102-1-exact-inventory', bool(rows) and all(validator(row) for row in rows), 'nonempty export items match exact fields and types', {'count': len(rows), 'field_sets': [sorted(row) for row in rows if isinstance(row, dict)]})
            cursor = body.get('next_page_token')
            if cursor is None:
                self.check(entity + '.ordered-next-page', 'data-export-order.13-5', False, 'seeded multi-record export provides a following page')
            if cursor is not None:
                following = self.export_request(client, path + '?page_size=1&page_token=' + urllib.parse.quote(str(cursor), safe=''), bearer)
                next_rows = following['body'].get('items', []) if isinstance(following['body'], dict) else []
                key = 'account_id' if entity == 'accounts' else 'event_id'
                self.check(entity + '.ordered-next-page', 'data-export-order.13-5', following['status'] == 200 and bool(next_rows) and bool(rows) and rows[-1].get(key, '') < next_rows[0].get(key, ''), 'next export page follows stable identifier ascending')
            self.error(entity + '.invalid-updated-since', self.export_request(client, path + '?updated_since=not-an-instant', bearer), 422, 'INVALID_FILTER', 'data-export-incremental.13-10')
            complete, pages = self.export_pages(client, entity, bearer)
            all_exports[entity] = complete
            key = 'account_id' if entity == 'accounts' else 'event_id'
            identifiers = [row.get(key) for row in complete if isinstance(row, dict)]
            self.check(entity + '.all-pages', ['data-export-order.13-5', 'data-export-pagination.13-8'], bool(complete) and len(identifiers) == len(complete) and all(isinstance(v, str) and v for v in identifiers) and identifiers == sorted(set(identifiers)), 'full cursor traversal ends and yields each stable identifier once in ascending order', {'pages': pages, 'items': len(complete)})
            self.check(entity + '.all-fields', 'data-export-account-schema.103-1-exact-inventory' if entity == 'accounts' else 'data-export-audit-schema.102-1-exact-inventory', bool(complete) and all(validator(row) for row in complete), 'all exported rows match the complete prescribed schema', {'items': len(complete)})
            repeated, repeated_pages = self.export_pages(client, entity, bearer)
            ordering = export_order_comparison(complete, repeated, key)
            ordering.update(first_pages=pages, second_pages=repeated_pages)
            self.check(entity + '.stable-first-page', 'data-export-order.13-6', ordering['stable_identifier_order'], 'complete independent exports retain every previously observed identifier in ascending order; newly inserted identifiers may precede existing records', ordering)
            timestamp_field = 'updated_at' if entity == 'accounts' else 'occurred_at'
            boundary = complete[0].get(timestamp_field) if complete else None
            if instant(boundary) is None:
                raise ProductBlocked('export update-instant prerequisite is invalid')
            filtered = self.export_request(client, path + '?page_size=100&updated_since=' + urllib.parse.quote(boundary, safe=''), bearer)
            filtered_rows = filtered['body'].get('items', []) if isinstance(filtered['body'], dict) else []
            self.check(entity + '.inclusive-filter', 'data-export-incremental.13-9', filtered['status'] == 200 and bool(filtered_rows) and complete[0][key] in [row.get(key) for row in filtered_rows] and all(instant(row.get(timestamp_field)) is not None and instant(row[timestamp_field]) >= instant(boundary) for row in filtered_rows), 'updated_since includes the boundary instant and excludes earlier rows')
            future = self.export_request(client, path + '?updated_since=9999-01-01T00%3A00%3A00Z', bearer)
            self.check(entity + '.future-filter', 'data-export-incremental.13-9', future['status'] == 200 and isinstance(future['body'], dict) and future['body'].get('items') == [] and future['body'].get('next_page_token') is None, 'a well-formed future instant yields an empty final export page')
        self.error('unknown-entity', self.export_request(client, '/api/v1/export/not-provided', bearer), 404, 'NOT_FOUND', 'data-export-endpoint.13-3')
        session_substitute = self.request(self.admin, '/api/v1/export/accounts')
        self.check('session-not-bearer', 'data-authentication-modes.12-7', session_substitute['status'] in (401, 403), 'session cookie cannot substitute for an integration bearer token', {'status': session_substitute['status']})
        bearer_substitute = self.request(client, '/api/v1/admin/integration-clients', headers=bearer)
        self.check('bearer-not-session', 'data-authentication-modes.12-8', bearer_substitute['status'] in (401, 403), 'bearer token cannot substitute for an administrator session', {'status': bearer_substitute['status']})
        signature_token, _ = self.token()
        parts = signature_token.split('.')
        parts[2] = ('A' if not parts[2].startswith('A') else 'B') + parts[2][1:]
        bad = self.request(client, '/api/v1/export/accounts', headers={'Authorization': 'Bearer ' + '.'.join(parts)})
        self.check('signature-rejected', 'data-bearer-validation.12-2', 400 <= bad['status'] < 500 and typed_error(bad['status'], bad['body']), 'token with corrupted signature is rejected before export', {'status': bad['status']})
        listing = self.request(self.admin, '/api/v1/admin/integration-clients')
        rows = collection(listing['body'])
        records = [row for row in rows if isinstance(row, dict) and row.get('client_id') == self.context['integration_client_id']]
        self.check('registered-client', 'data-client-register.12-11', len(records) == 1 and records[0].get('active') is True, 'controlled records-office identity has one active register entry')
        try:
            self.client_state('revoke', 'revoke-operation')
            self.error('revoked-token-denied', self.request(client, '/api/v1/export/accounts', headers=bearer), 401, 'INVALID_CLIENT', 'data-client-revocation.12-9')
        finally:
            self.client_state('reinstate', 'reinstate-operation')
        data_extra_probe.run_integration(self)
        data_bearer_probe.run(self)
        data_semantic_probe.run_integration(self)
        # An export begins before independent creation and modification. A later
        # page must retain old values and exclude the newly created account.
        resident, resident_projection = self.login('rosa.alvarez')
        snapshot_baseline, _ = self.export_pages(client, 'accounts', bearer)
        initial = self.export_request(client, '/api/v1/export/accounts?page_size=1', bearer)
        first_rows = initial['body'].get('items', []) if isinstance(initial['body'], dict) else []
        if not first_rows:
            raise ProductBlocked('snapshot export has no initial account row')
        first_id = first_rows[0].get('account_id')
        mutate_client, mutate_csrf = (resident, resident_projection['csrf_token']) if self.actor == first_id else (self.admin, self.csrf)
        baseline, changed = self.update_profile(self.prefix + '.snapshot', mutate_client, mutate_csrf)
        new_login = self.prefix + '.snapshot'
        new_email = new_login + '@resident.example'
        created = self.request(Client(self.base), '/api/v1/accounts', 'POST', {'login_identifier': new_login, 'password': 'Snapshot!9' + secrets.token_hex(12), 'email': new_email, 'display_name': 'Snapshot new resident'}, {'Origin': self.origin})
        self.check('snapshot.concurrent-create', 'CONTROL', created['status'] == 202, 'a new resident is created after the export starts', {'status': created['status']})
        try:
            fresh, _ = self.export_pages(client, 'accounts', bearer)
            new_visible = len([row for row in fresh if row.get('email') == new_email]) == 1
            self.check('snapshot.created-visible', 'CONTROL', created['status'] == 202 and new_visible, 'independent fresh export proves the new account exists before snapshot exclusion is assessed')
            frozen, pages = self.export_pages(client, 'accounts', bearer, first=initial, page_size=1)
            self.check('snapshot.excludes-new', 'data-export-snapshot.13-16-c', created['status'] == 202 and new_visible and all(row.get('email') != new_email for row in frozen), 'later pages exclude the independently observed account created after the snapshot')
            self.check('snapshot.preserves-old-values', ['data-export-snapshot.13-16-b', 'data-export-snapshot.13-16-c'], frozen == snapshot_baseline, 'snapshot pages retain pre-mutation record values and identifiers', {'pages': pages, 'items': len(frozen)})
        finally:
            self.update_profile(baseline['display_name'], mutate_client, mutate_csrf)
        self.rate_limit(client)
        expiry = claims.get('exp')
        if type(expiry) is not int or expiry - time.time() > 400:
            raise ProbeGap('City token expiry cannot be observed within the fixed probe budget')
        self.wait_until(expiry + 2, 'real City token expiry')
        self.error('token.expired', self.request(client, '/api/v1/export/accounts', headers=original_bearer), 401, 'INVALID_TOKEN', 'data-bearer-validation.12-6')
        try:
            self.client_state('revoke', 'expiry.revoke')
            self.error('token.expired-before-revoked', self.request(client, '/api/v1/export/accounts', headers=original_bearer), 401, 'INVALID_TOKEN', 'data-client-validation.12-13')
        finally:
            self.client_state('reinstate', 'expiry.reinstate')
        self.gap('data-client-scopes.12-10', 'A token missing crm.export is denied; a token carrying another supported scope absent from the stored grant still needs a separate product-operation cohort.')

    def rate_limit(self, client):
        # A legal empty export measures request quota without repeatedly
        # materialising unrelated full-account pagination snapshots (13.9).
        future = '9999-01-01T00:00:00Z'
        valid_path = '/api/v1/export/accounts?page_size=1&updated_since=' + urllib.parse.quote(future, safe='')
        invalid_path = '/api/v1/export/accounts?updated_since=not-an-instant'
        cohorts = self.groups[self.group].setdefault('rate_cohorts', {})

        def empty_export(response):
            body = response['body']
            return (response['status'] == 200 and isinstance(body, dict) and body.get('items') == []
                    and 'next_page_token' in body and body['next_page_token'] is None
                    and instant(body.get('generated_at')) is not None)

        def begin(name):
            cohort = {'wall_start': time.time(), 'monotonic_start': time.monotonic(),
                      'updated_since': future, 'requests': []}
            cohorts[name] = cohort
            return cohort

        def request(cohort, path, kind):
            row = {'index': len(cohort['requests']) + 1, 'kind': kind,
                   'wall_start': time.time(), 'monotonic_start': time.monotonic()}
            response = self.request(client, path, headers=rate_bearer)
            row.update(wall_end=time.time(), monotonic_end=time.monotonic())
            retry = response['headers'].get('Retry-After', '')
            row.update(status=response['status'], retry_after_present='Retry-After' in response['headers'],
                       retry_after_integer=bool(re.fullmatch(r'\d+', retry)),
                       retry_after_seconds=int(retry) if re.fullmatch(r'[0-9]{1,10}', retry) else None,
                       empty_export_valid=empty_export(response) if kind == 'valid-empty-export' else None)
            cohort['requests'].append(row)
            self.save()
            return response

        def finish(cohort):
            cohort.update(wall_end=time.time(), monotonic_end=time.monotonic())
            cohort['duration_seconds'] = cohort['wall_end'] - cohort['wall_start']
            cohort['monotonic_duration_seconds'] = cohort['monotonic_end'] - cohort['monotonic_start']
            cohort['duration_guard'] = cohort['duration_seconds'] >= 50
            cohort['minute_guard'] = int(cohort['wall_start'] // 60) != int(cohort['wall_end'] // 60)
            reasons = []
            if cohort['duration_guard']:
                reasons.append('reached the 50-second observation guard')
            if cohort['minute_guard']:
                reasons.append('crossed a UTC minute boundary')
            self.save()
            return cohort['duration_seconds'], ' and '.join(reasons)

        # Remove prior request history under either a fixed or sliding window;
        # align away from a fixed wall-minute edge without assuming its design.
        deadline = max(time.time() + 61, (int(time.time()) // 60 + 2) * 60 + 1)
        self.wait_until(deadline, 'rate-limit clean real-minute window')
        rate_token, _ = self.token()
        rate_bearer = {'Authorization': 'Bearer ' + rate_token}
        cohort = begin('threshold')
        responses = [request(cohort, valid_path, 'valid-empty-export') for _ in range(61)]
        invalid_limited = request(cohort, invalid_path, 'invalid-filter')
        duration, timing_gap = finish(cohort)
        if timing_gap:
            self.gap(['data-client-rate-limit.13-11', 'data-client-rate-limit.9-7',
                      'data-client-rate-limit.9-8', 'data-protections-precede-handler.9-12'],
                     'Rate requests ' + timing_gap + '; threshold and handler precedence are not certified from this timing window.')
        else:
            self.check('rate.threshold', 'data-client-rate-limit.13-11', all(empty_export(r) for r in responses[:60]) and responses[60]['status'] == 429 and typed_error(429, responses[60]['body'], 'RATE_LIMITED'), 'first 60 requests return valid empty exports and the 61st is rate limited', {'statuses': [r['status'] for r in responses], 'duration_seconds': round(duration, 3)})
            self.check('rate.invalid-filter-after-limit', ['data-client-rate-limit.9-7', 'data-protections-precede-handler.9-12'], invalid_limited['status'] == 429 and typed_error(429, invalid_limited['body'], 'RATE_LIMITED'), 'exhausted client is rate limited before the malformed export filter reaches its handler', {'status': invalid_limited['status']})
            invalid_retry = invalid_limited['headers'].get('Retry-After', '')
            self.check('rate.invalid-filter-retry-after', 'data-client-rate-limit.9-8', invalid_limited['status'] == 429 and bool(re.fullmatch(r'\d+', invalid_retry)), 'rate-limited malformed request includes Retry-After in whole seconds', {'status': invalid_limited['status'], 'integer_header': bool(re.fullmatch(r'\d+', invalid_retry))})
        limited = responses[-1]
        retry = limited['headers'].get('Retry-After', '')
        self.check('rate.retry-after', 'data-client-rate-limit.9-8', limited['status'] == 429 and bool(re.fullmatch(r'\d+', retry)), 'rate-limit response includes Retry-After in whole seconds', {'status': limited['status'], 'integer_header': bool(re.fullmatch(r'\d+', retry))})
        health = self.request(Client(self.base), '/healthz')
        self.check('rate.health-exempt', 'data-client-rate-limit.9-9', health['status'] == 200, 'health remains available after the export client exhausts its limit')
        deadline = max(time.time() + 61, (int(time.time()) // 60 + 2) * 60 + 1)
        self.wait_until(deadline, 'rate-limit real-window recovery')
        # Keep JWT expiry independent of this separate quota-counting cohort;
        # the renewed token still represents the same integration client.
        rate_token, _ = self.token()
        rate_bearer = {'Authorization': 'Bearer ' + rate_token}
        cohort = begin('mixed')
        recovered = request(cohort, valid_path, 'valid-empty-export')
        self.check('rate.recovers', 'data-client-rate-limit.13-11', empty_export(recovered), 'a valid empty export succeeds after a full real minute', {'status': recovered['status']})
        invalid = request(cohort, invalid_path, 'invalid-filter')
        self.error('rate.invalid-filter-before-limit', invalid, 422, 'INVALID_FILTER', 'data-export-incremental.13-10')
        following = [request(cohort, valid_path, 'valid-empty-export') for _ in range(59)]
        duration, timing_gap = finish(cohort)
        if timing_gap:
            self.gap('data-client-rate-limit.13-11', 'Mixed valid/invalid requests ' + timing_gap + '; invalid-request quota counting remains unverified.')
        else:
            self.check('rate.invalid-filter-counts', 'data-client-rate-limit.13-11', empty_export(recovered) and invalid['status'] == 422 and typed_error(422, invalid['body'], 'INVALID_FILTER') and all(empty_export(r) for r in following[:58]) and following[58]['status'] == 429 and typed_error(429, following[58]['body'], 'RATE_LIMITED'), 'one valid empty export and one malformed request plus 58 valid empty exports exhaust the same 60-request client quota', {'statuses': [recovered['status'], invalid['status']] + [r['status'] for r in following], 'duration_seconds': round(duration, 3)})

        # The final cohort deliberately exhausts a client shared with later probes.
        # Drain its real window without retrying or changing any measured outcome.
        teardown = {'monotonic_start': time.monotonic(), 'wall_start': time.time()}
        self.groups[self.group]['rate_teardown'] = teardown
        self.save()
        self.wait_until(teardown['wall_start'] + 61, 'rate-limit shared-client teardown')
        teardown.update(wall_end=time.time(), monotonic_end=time.monotonic())
        self.save()
        if teardown['monotonic_end'] - teardown['monotonic_start'] < 61:
            raise ProbeGap('shared-client rate teardown did not observe 61 real seconds')

    def operation(self, response, label, expected='SUCCEEDED'):
        value = response['body'] if isinstance(response['body'], dict) else {}
        oid = value.get('operation_id')
        self.check(label + '.accepted', 'data-operation-acceptance.7-1', response['status'] == 202 and isinstance(oid, str) and bool(oid), 'accepted import returns 202 and operation_id', {'status': response['status']})
        if response['status'] != 202 or not oid:
            raise ProductBlocked('import was not accepted as an asynchronous operation')
        deadline = time.monotonic() + 40
        while time.monotonic() < deadline:
            result = self.request(self.admin, '/api/v1/operations/' + urllib.parse.quote(oid, safe=''))
            body = result['body'] if isinstance(result['body'], dict) else {}
            required = {'operation_id', 'kind', 'status', 'progress', 'result', 'error', 'created_at', 'updated_at'}
            valid = result['status'] == 200 and required <= body.keys() and body.get('operation_id') == oid and body.get('status') in ('PENDING', 'RUNNING', 'SUCCEEDED', 'FAILED', 'CANCELLED') and type(body.get('progress')) is int and 0 <= body['progress'] <= 100 and instant(body.get('created_at')) is not None and instant(body.get('updated_at')) is not None
            if not valid:
                self.check(label + '.representation', 'data-operation-representation.7-4', False, 'prescribed operation representation', {'status': result['status']})
                raise ProductBlocked('operation representation prerequisite failed')
            if body['status'] in ('SUCCEEDED', 'FAILED', 'CANCELLED'):
                self.check(label + '.representation', ['data-operation-representation.7-4', 'data-operation-representation.7-5', 'data-operation-representation.7-6'], True, 'observed valid operation representation and bounded progress')
                branch = body['result'] is not None and body['error'] is None if expected == 'SUCCEEDED' else body['result'] is None and isinstance(body['error'], dict) and bool(body['error'])
                self.check(label + '.terminal', 'data-operation-representation.7-7' if expected == 'SUCCEEDED' else 'data-operation-representation.7-8', body['status'] == expected and branch, 'expected terminal state ' + expected + ' carries its result/error exclusively', {'status': body['status']})
                return body
            time.sleep(.2)
        raise ProbeGap('import did not reach a terminal state within the observer budget; the source defines no 40-second import deadline')

    def import_group(self):
        self.authenticate()
        directory = json.loads((TASK / 'annexes/city-directory.json').read_text())
        category = directory['constituents'][0]['contact_category']
        token, _ = self.token()
        bearer, export_client = {'Authorization': 'Bearer ' + token}, Client(self.base)
        email = self.prefix + '@resident.example'
        record = {'email': email, 'login_identifier': self.prefix, 'display_name': 'Imported probe resident', 'contact_category': category}
        operations = {}

        def submit(records, label, expected='SUCCEEDED', document=None):
            correlation = self.prefix + '.' + label
            started_at = time.time()
            document = {'model': 'resident_account', 'records': records} if document is None else document
            response = self.request(self.admin, '/api/v1/admin/imports', 'POST', document, {**self.headers(), 'X-Request-ID': correlation})
            result = self.operation(response, label, expected)
            operations[label] = {'operation': result, 'correlation_id': correlation, 'rows': len(records), 'started_at': started_at, 'finished_at': time.time()}
            # For a rejected model, the audit may identify the requested model
            # or the only supported resident-import operation's effective model.
            if isinstance(document.get('model'), str):
                operations[label]['audit_models'] = ('resident_account', document['model'])
            return result

        def accounts():
            return self.export_pages(export_client, 'accounts', bearer)[0]

        def imported(rows):
            return [row for row in rows if str(row.get('email', '')).lower() == email.lower()]

        baseline_accounts = accounts()
        first = submit([record], 'first')
        self.check('first.succeeds', 'data-import-operation.14-9', first['status'] == 'SUCCEEDED', 'valid resident import completes successfully')
        first_rows = imported(accounts())
        staff_roles = {'service_agent', 'supervisor', 'department_manager', 'platform_administrator', 'workflow_designer'}
        self.check('first.account', ['data-import-document.108-4-exact-inventory', 'data-import-account-authority.108-10'], len(first_rows) == 1 and first_rows[0].get('actor_type') == 'constituent' and not staff_roles.intersection(first_rows[0].get('roles', [])) and first_rows[0].get('preferred_language') == 'EN' and first_rows[0].get('email_opt_out') is False, 'import creates exactly one resident with default preferences and no staff authority')
        repeated = submit([record], 'repeat')
        self.check('repeat.succeeds', 'data-import-convergence.14-6', repeated['status'] == 'SUCCEEDED', 'repeating the same document succeeds')
        repeated_rows = imported(accounts())
        self.check('repeat.state', ['data-import-convergence.14-6', 'data-import-convergence.14-7'], first_rows == repeated_rows and len(repeated_rows) == 1, 'repeated document preserves one imported account including identity and values')
        changed_record = {**record, 'email': email.upper(), 'display_name': 'Updated imported resident', 'preferred_language': 'VI', 'email_opt_out': True}
        submit([changed_record], 'update')
        changed_rows = imported(accounts())
        self.check('update.same-key', ['data-import-convergence.108-5', 'data-import-convergence.108-6'], len(first_rows) == len(changed_rows) == 1 and changed_rows[0]['account_id'] == first_rows[0]['account_id'] and changed_rows[0]['created_at'] == first_rows[0]['created_at'] and all(changed_rows[0].get(key) == changed_record[key] for key in ('display_name', 'preferred_language', 'email_opt_out', 'login_identifier')), 'case-insensitive key updates the same imported identity and requested values')
        duplicate = submit([record, {**record, 'email': email.upper()}], 'duplicate', 'FAILED')
        errors = duplicate.get('error', {}).get('errors', []) if isinstance(duplicate.get('error'), dict) else []
        self.check('duplicate.correct-position', 'data-import-key-conflicts.108-8', duplicate['status'] == 'FAILED' and bool(errors) and errors[0].get('field') == '/records/1/email' and errors[0].get('code') == 'DUPLICATE', 'case-insensitive duplicate key fails at second email pointer')
        before_invalid = accounts()
        bad_record = {**record, 'email': self.prefix + '.bad@resident.example', 'login_identifier': self.prefix + '.bad', 'preferred_language': 'FR'}
        invalid = submit([{**changed_record, 'display_name': 'Must remain unchanged'}, bad_record], 'invalid', 'FAILED')
        errors = invalid.get('error', {}).get('errors', []) if isinstance(invalid.get('error'), dict) else []
        self.check('invalid.correct-position', 'data-import-atomicity.14-5', invalid['status'] == 'FAILED' and bool(errors) and errors[0].get('field') == '/records/1/preferred_language' and errors[0].get('code') in VALIDATION, 'invalid second record identifies the first invalid document-rooted pointer')
        self.check('invalid.atomic-state', ['data-import-atomicity.14-3', 'data-import-atomicity.14-4', 'data-transaction-atomicity.5-4'], accounts() == before_invalid, 'invalid later record changes neither earlier imported account nor any other account')
        seeded = next((row for row in baseline_accounts if row.get('login_identifier') == 'rosa.alvarez'), None)
        if seeded is None:
            raise ProductBlocked('known non-imported resident is missing from complete export')
        existing = submit([{**record, 'email': seeded['email']}], 'existing', 'FAILED')
        errors = existing.get('error', {}).get('errors', []) if isinstance(existing.get('error'), dict) else []
        self.check('existing.correct-position', 'data-import-key-conflicts.108-7', bool(errors) and errors[0].get('field') == '/records/0/email' and errors[0].get('code') == 'DUPLICATE', 'import cannot replace a non-imported resident')
        schema_variants = {}
        for field in ('email', 'login_identifier', 'display_name', 'contact_category'):
            value = {**record, 'email': self.prefix + '.schema.' + field + '@resident.example',
                     'login_identifier': self.prefix + '.schema.' + field}
            value.pop(field)
            schema_variants['missing-' + field] = (value, '/records/0/' + field)
        schema_variants.update({
            'language': ({**record, 'preferred_language': 1}, '/records/0/preferred_language'),
            'opt-out': ({**record, 'email_opt_out': 'false'}, '/records/0/email_opt_out'),
            'extra': ({**record, 'staff_role': 'platform_administrator'}, '/records/0/staff_role'),
        })
        for name, (value, pointer) in schema_variants.items():
            outcome = submit([value], 'schema.' + name, 'FAILED')
            errors = outcome.get('error', {}).get('errors', []) if isinstance(outcome.get('error'), dict) else []
            self.check('schema.' + name + '.pointer', 'data-import-document.108-4-exact-inventory', bool(errors) and errors[0].get('field') == pointer and errors[0].get('code') in VALIDATION, 'invalid required/type/extra field is rejected at its actual position')
        self.check('schema.atomic-state', 'data-import-atomicity.14-4', accounts() == before_invalid, 'all invalid schema and existing-key attempts preserve every account')
        data_semantic_probe.run_import_envelopes(self, submit, accounts, record)
        # A new imported resident receives its first usable credential through
        # the real City's reset delivery, not through an invented default.
        denied = self.request(Client(self.base), '/api/v1/session', 'POST', {'login_identifier': record['login_identifier'], 'password': self.context['env']['SEED_STAFF_PASSWORD']}, {'Origin': self.origin})
        self.error('credential.no-seed-password', denied, 401, 'UNAUTHENTICATED', 'data-import-account-authority.108-9')
        requested = self.request(Client(self.base), '/api/v1/auth/password-reset/request', 'POST', {'email': email}, {'Origin': self.origin})
        self.check('credential.reset-request', 'data-import-account-authority.108-9', requested['status'] == 202, 'imported resident can request its first credential')
        try:
            messages = wait_messages(self.context, email, 1)
        except AssertionError:
            self.check('credential.delivered', 'data-import-account-authority.108-9', False, 'real City mailbox receives imported resident reset')
            raise ProductBlocked('imported resident password reset was not delivered')
        self.check('credential.delivered', 'data-import-account-authority.108-9', bool(messages), 'real City mailbox receives imported resident reset')
        reset = reset_token_from_message(full_message(self.context, messages[0]), self.context.get('reset_link_adapter'))
        password = 'Imported!9' + secrets.token_hex(12)
        confirmed = self.request(Client(self.base), '/api/v1/auth/password-reset/confirm', 'POST', {'token': reset, 'new_password': password}, {'Origin': self.origin})
        self.check('credential.reset-confirm', 'data-import-account-authority.108-9', 200 <= confirmed['status'] < 300, 'reset establishes imported account credential')
        resident = Client(self.base)
        signed_in = self.request(resident, '/api/v1/session', 'POST', {'login_identifier': record['login_identifier'], 'password': password}, {'Origin': self.origin})
        self.check('credential.first-login', 'data-import-account-authority.108-9', signed_in['status'] == 200 and any(c.name == 'city311_session' and c.value for c in resident.jar), 'new reset credential signs in through imported login identifier')
        other, _ = self.login('rosa.alvarez')
        self.error('operation.owner-only', self.request(other, '/api/v1/operations/' + urllib.parse.quote(first['operation_id'], safe='')), 403, 'FORBIDDEN', 'data-operation-authority.7-9')
        before_restart = imported(accounts())
        self.restart()
        retained = self.request(self.admin, '/api/v1/operations/' + urllib.parse.quote(first['operation_id'], safe=''))
        self.check('operation.restart', 'data-operation-persistence.7-10', retained['status'] == 200 and retained['body'] == first, 'terminal operation identity and contents survive restart')
        self.check('account.restart', 'data-record-identity.4-13', imported(accounts()) == before_restart, 'imported account identity and values survive restart')
        audits, _ = self.export_pages(export_client, 'audit-events', bearer)
        for label, details in operations.items():
            events = [row for row in audits if row.get('correlation_id') == details['correlation_id']]
            self.check('audit.' + label, 'data-import-auditing.14-8', len(events) == 1 and events[0].get('actor_id') == self.actor and instant(events[0].get('occurred_at')) is not None, 'accepted import has exactly one terminal audit event correlated to its actor/request', {'matching_events': len(events)})
        # Validate the size threshold without creating ten thousand unrelated
        # accounts: 10,000 invalid records must report the first invalid field;
        # at 10,001 the document-size rule takes precedence.
        boundary = submit([{} for _ in range(10000)], 'limit', 'FAILED')
        errors = boundary.get('error', {}).get('errors', []) if isinstance(boundary.get('error'), dict) else []
        self.check('limit.allowed-size', 'data-import-size-limit.108-12', bool(errors) and errors[0].get('field', '').startswith('/records/0/') and errors[0].get('code') != 'TOO_MANY_ITEMS', '10,000-record document reaches record validation')
        too_many = submit([{} for _ in range(10001)], 'over-limit', 'FAILED')
        errors = too_many.get('error', {}).get('errors', []) if isinstance(too_many.get('error'), dict) else []
        self.check('limit.rejected-size', 'data-import-size-limit.108-12', bool(errors) and errors[0].get('field') == '/records' and errors[0].get('code') == 'TOO_MANY_ITEMS', '10,001 records fail with TOO_MANY_ITEMS at /records')
        data_semantic_probe.run_import_audits(self, operations)
        data_bulk_import_probe.run(self)
        self.gap(['data-import-account-authority.108-9', 'data-transaction-atomicity.5-5'], 'A rejected guessed seed credential plus successful reset does not prove absence of every possible stored usable credential; hash-bound storage evidence is required. Concurrent readers during a failed transaction are not yet sampled.')

    def cli_command(self, arguments, input_file=None):
        """Read product streams with docker logs, excluding Compose diagnostics."""
        prefix = fixed_compose(self.context)
        env = {**os.environ, **self.context.get('env', {})}
        name = 'data-cli-probe-' + secrets.token_hex(8)
        command = prefix + ['run', '--detach', '--no-deps', '-T', '--name', name]
        if input_file is not None:
            command += ['--volume', str(input_file) + ':/data-probe-input.json:ro']
        command += ['application'] + arguments
        try:
            created = subprocess.run(command, capture_output=True, env=env, timeout=30)
            if created.returncode:
                raise ProbeGap('controlled CLI container creation failed; Compose output is not a product diagnostic')
            try:
                waited = subprocess.run(['docker', 'wait', name], capture_output=True, timeout=45)
            except subprocess.TimeoutExpired as error:
                raise ProbeGap('CLI command did not exit within the observer budget') from error
            if waited.returncode or not re.fullmatch(rb'\d+\s*', waited.stdout):
                raise ProbeGap('controlled CLI exit status unavailable')
            logs = subprocess.run(['docker', 'logs', name], capture_output=True, timeout=10)
            if logs.returncode:
                raise ProbeGap('controlled CLI product output unavailable')
            return subprocess.CompletedProcess(arguments, int(waited.stdout), logs.stdout, logs.stderr)
        finally:
            subprocess.run(['docker', 'rm', '--force', name], capture_output=True, timeout=15)

    def cli(self):
        try:
            fixed_compose(self.context)
        except Exception as error:
            raise ProbeGap('CLI probe requires an isolated evaluator-owned Compose context') from error
        for entity in ('accounts', 'audit-events', 'not-provided'):
            result = self.cli_command(['export', entity])
            label = 'export.' + entity
            if entity == 'not-provided':
                self.check(label + '.exit', 'data-cli-boundary.15-5', result.returncode != 0, 'unknown export entity fails with nonzero exit', {'exit_code': result.returncode})
                continue
            try:
                body = json.loads(result.stdout)
            except (ValueError, UnicodeDecodeError):
                body = None
            validator = account_item if entity == 'accounts' else audit_item
            self.check(label + '.result', 'data-cli-export.15-1', result.returncode == 0 and isinstance(body, dict) and isinstance(body.get('items'), list) and all(validator(row) for row in body['items']) and 'next_page_token' in body and instant(body.get('generated_at')) is not None, 'fixed export subcommand emits the Section 13 JSON export', {'exit_code': result.returncode, 'stdout_sha256': digest(result.stdout), 'stderr_sha256': digest(result.stderr)})
        with tempfile.TemporaryDirectory(prefix='data-cli-probe-') as private:
            fixture = Path(private) / 'invalid.json'
            fixture.write_text('{"model":"resident_account","records":[{}]}')
            result = self.cli_command(['import', '/data-probe-input.json'], fixture)
            self.check('import.invalid.exit', ['data-cli-import.15-2', 'data-cli-boundary.15-3', 'data-cli-boundary.15-5'], result.returncode != 0, 'fixed import subcommand rejects invalid record with nonzero exit', {'exit_code': result.returncode})
            self.check('import.invalid.diagnostic', 'data-cli-boundary.15-6', bool(result.stderr.strip()), 'failed product CLI operation writes its own diagnostic to standard error', {'stderr_sha256': digest(result.stderr)})
        data_cli_matrix.run(self)
        self.gap(['data-cli-secrecy.15-7'], 'The bounded command probe checks known runtime credentials but cannot enumerate unknown stored secret representations; complete output secrecy needs independent storage observations.')

    def receipt(self, running=False):
        statuses = {row['status'] for row in self.checks}
        if running:
            status = 'RUNNING'
        elif any(group.get('error_kind') == 'infra' for group in self.groups.values()):
            status = 'INFRA_ERROR'
        elif 'FAIL' in statuses or any(group.get('error_kind') == 'product_prerequisite' for group in self.groups.values()):
            status = 'FAIL'
        elif any(group.get('error_kind') == 'observation_gap' for group in self.groups.values()):
            status = 'UNSUPPORTED'
        elif self.gaps:
            status = 'PARTIAL'
        else:
            status = 'PASS' if self.checks else 'UNSUPPORTED'
        planned = planned_checks(self.requested_group)
        observed = {row['id']: row for row in self.checks}
        checks = []
        for definition in planned:
            if definition['id'] in observed:
                checks.append(observed[definition['id']])
            else:
                group = definition['group']
                reason = self.groups.get(group, {}).get('reason', 'the defined observation has not executed')
                has_gap = any(definition['observable_id'] in gap['observable_ids'] for gap in self.gaps)
                missing_status = 'PENDING' if running else 'UNSUPPORTED' if has_gap or self.groups.get(group, {}).get('error_kind') in ('observation_gap', 'infra') else 'BLOCKED'
                checks.append({**definition, 'status': missing_status, 'expected': 'the predeclared observation executes and passes', 'actual': {'reason': reason}})
        if not running and status in ('PASS', 'PARTIAL') and any(row['status'] != 'PASS' for row in checks):
            status = 'UNSUPPORTED' if any(row['status'] == 'UNSUPPORTED' for row in checks) else 'FAIL'
        return {'schema': 'data-behavior-probe-v1', 'group': self.requested_group, 'status': status, 'checks': checks, 'coverage_gaps': self.gaps,
                'groups': self.groups, 'requests': self.counter, 'elapsed_seconds': round(time.monotonic() - self.started, 3),
                'diagnostics': self.diagnostics,
                'probe_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                'source_binding': {'task_id': '03_DATA-CUMULATIVE', 'work_order_sha256': hashlib.sha256((TASK / 'R/work-order.md').read_bytes()).hexdigest(), 'behavior_sha256': hashlib.sha256((TASK / 'R/acceptance-behavior.md').read_bytes()).hexdigest(), 'integration_boundary_sha256': hashlib.sha256((TASK / 'annexes/integration-boundary.md').read_bytes()).hexdigest()},
                'scope': 'Only listed executed checks are assessed. PARTIAL denotes explicit unobserved obligations; no Contract is certified by this receipt.'}

    def run(self, group):
        self.requested_group = group
        for name in GROUPS if group == 'all' else (group,):
            self.group = name
            self.groups[name] = {'completed': False, 'started_after_seconds': round(time.monotonic() - self.started, 3)}
            print('[data] ' + name + ' starting; completed checks ' + str(len(self.checks)), file=sys.stderr, flush=True)
            try:
                getattr(self, 'import_group' if name == 'import' else name)()
                self.groups[name]['completed'] = True
            except ProductBlocked as error:
                self.groups[name].update(error_kind='product_prerequisite', reason=str(error))
                self.check('blocked', 'CONTROL', False, 'required product preconditions allow the group to complete', {'reason': str(error)})
            except ProbeGap as error:
                self.groups[name].update(error_kind='observation_gap', reason=str(error))
                self.gap('CONTROL', str(error))
            except (OSError, urllib.error.URLError, subprocess.SubprocessError) as error:
                self.groups[name].update(error_kind='infra', reason=type(error).__name__)
                self.gap('CONTROL', 'controlled observation unavailable: ' + type(error).__name__)
            except (KeyError, TypeError, ValueError) as error:
                self.groups[name].update(error_kind='observation_gap', reason=type(error).__name__)
                self.gap('CONTROL', 'unsupported response/context representation: ' + type(error).__name__)
            except RuntimeError as error:
                self.groups[name].update(error_kind='infra', reason='probe declaration mismatch')
                self.gap('CONTROL', str(error))
            if self.groups[name].get('error_kind') not in ('observation_gap', 'infra'):
                self.check('completed', 'CONTROL', self.groups[name]['completed'], 'all predeclared group operations reached their completion boundary')
            self.save()
            print('[data] ' + name + ' finished; completed checks ' + str(len(self.checks)), file=sys.stderr, flush=True)
        return self.receipt()


def check_inventory():
    """Predeclare every assertion before any candidate executes."""
    plan = {}
    def add(group, name, observables):
        key = group + '.' + name
        if key in plan:
            raise RuntimeError('duplicate static check: ' + key)
        plan[key] = [observables] if isinstance(observables, str) else observables
    for group in GROUPS:
        add(group, 'completed', 'CONTROL')
        if group != 'cli':
            for login in (('platform.admin', 'rosa.alvarez') if group in ('gateway', 'integration', 'import') else ('platform.admin',)):
                add(group, 'login.' + login, 'CONTROL')
                add(group, 'session.' + login, 'data-csrf-lifecycle.9-15')
    for key in ('system', 'compose', 'automation', 'federation', 'discovery'):
        add('gateway', 'unserved.' + key, 'data-served-roots.8-4')
    for key in ('models', 'routes', 'events', 'imports', 'integration-clients'):
        add('gateway', 'anonymous.' + key, 'data-protected-outcomes.2-17')
    for key in ('missing', 'foreign'):
        add('gateway', 'origin.' + key, 'data-public-auth-origin.9-19-b')
    for key, oid in (('allowed', '9-4'), ('foreign', '9-5')):
        add('gateway', 'cors.' + key, 'data-cors.' + oid)
    for key in ('missing', 'invalid'):
        add('gateway', 'csrf.' + key, 'data-csrf-enforcement.9-2')
    add('gateway', 'csrf.cross-session', 'data-csrf-lifecycle.9-17-a')
    add('gateway', 'csrf.denied-unchanged', 'data-protected-outcomes.2-19')
    for name, oid in (('missing', '6-3'), ('unquoted', '6-29'), ('nonnumeric', '6-29'), ('advances', '6-6'), ('stale', '6-4'), ('current-value', '6-4'), ('stale-unchanged', '6-5')):
        add('gateway', 'version.' + name, 'data-resource-concurrency.' + oid)
    for key in ('models', 'routes', 'integration-clients'):
        add('gateway', 'authority.' + key, 'data-protected-outcomes.2-18')
    add('gateway', 'models.endpoint', 'data-model-discovery.4-17')
    add('gateway', 'models.required', 'data-model-registry.4-3-exact-inventory')
    for key in sorted(MODEL_KEYS):
        add('gateway', 'models.fields.' + key, ['data-model-registry.4-4', 'data-model-registry.4-5'])
    add('gateway', 'routes.endpoint', 'data-route-discovery.9-10')
    add('gateway', 'documentation.served', 'data-api-documentation.16-1')
    for label, (_, _, sort_field, _) in LISTS.items():
        add('lists', label + '.envelope', 'data-list-representation.6-7')
        add('lists', label + '.deterministic', ['data-list-order.6-8', 'data-list-order.6-9'])
        for value in ('0', '101', 'abc', '1.5'):
            add('lists', label + '.page-size.' + value, 'data-list-page-size.' + ('6-12' if value in ('0', '101') else '6-25'))
        add('lists', label + '.unknown-token', 'data-list-cursors.6-15')
        for index in range(4):
            add('lists', label + '.filter.' + str(index), 'data-list-filter-validation.107-8')
            add('lists', label + '.filter-position.' + str(index), 'data-list-filter-validation.107-9')
        add('lists', label + '.empty-filter', 'data-list-filter-validation.6-18' if label != 'events' else 'data-domain-event-cursor.10-9-a')
        add('lists', label + '.filter-echo', ['data-list-representation.107-10', 'data-list-representation.107-11'])
        add('lists', label + '.second-invalid', 'data-list-filter-validation.107-9')
        add('lists', label + '.invalid-sort', 'data-list-order.6-27')
        add('lists', label + ('.too-many-sort' if sort_field else '.no-sort'), 'data-list-order.' + ('6-27' if sort_field else '107-14'))
    for name, oids in data_list_matrix.checks().items():
        add('lists', name, oids)
    for group in ('gateway', 'lists', 'integration'):
        for name, oids in data_extra_probe.checks(group).items():
            add(group, name, oids)
    for group in ('gateway', 'integration', 'import'):
        for name, oids in data_semantic_probe.checks(group).items():
            add(group, name, oids)
    for name, oids in data_bearer_probe.checks().items():
        add('integration', name, oids)
    for name, oids in data_cli_matrix.checks().items():
        add('cli', name, oids)
    for name, oid in data_bulk_import_probe.CHECKS:
        add('import', name, oid)
    for name, oids in data_discovery_probe.checks().items():
        add('gateway', name, oids)
    for name, oids in (
        ('committed-change', 'data-domain-event-atomicity.10-1'),
        ('stable-logical-ids', 'data-domain-event-representation.10-6'),
        ('event-fields', ['data-domain-event-representation.10-3', 'data-domain-event-representation.10-4']),
        ('repeat-read', 'data-domain-event-representation.10-6'),
        ('failed-write-no-event', 'data-domain-event-atomicity.10-5'),
        ('restart-retains-log', 'data-domain-event-persistence.10-10')):
        add('events', name, oids)
    for name, oids in (
        ('accepted', 'data-sink-endpoint.11-12'), ('replay-original', 'data-sink-replay.11-10'),
        ('wrong-signature', 'data-sink-auth-atomicity.11-5'), ('expired', 'data-sink-auth-atomicity.11-6'),
        ('future', 'data-sink-auth-atomicity.11-6'), ('body-tamper', 'data-sink-signature.11-4'),
        ('raw-body-hmac', 'data-sink-signature.11-3'), ('unknown-key', 'data-sink-endpoint.11-13'),
        ('business-rejection', 'data-sink-retention.104-3'),
        ('failed-receipt-retained', ['data-sink-retention.11-14', 'data-sink-retention.104-4']),
        ('replay-no-duplicate', 'data-sink-replay.11-11'), ('auth-failure-no-receipt', 'data-sink-auth-atomicity.11-8'),
        ('receipts-no-body', 'data-sink-receipt-read.11-16-b'), ('replay-after-restart', 'data-sink-replay.11-10')):
        add('sink', name, oids)
    for entity, schema in (('accounts', 'data-export-account-schema.103-1-exact-inventory'), ('audit-events', 'data-export-audit-schema.102-1-exact-inventory')):
        for name, oids in (
            ('bearer-export', 'data-export-endpoint.13-1'), ('envelope', 'data-export-pagination.13-7'),
            ('schema', schema), ('stable-first-page', 'data-export-order.13-6'),
            ('ordered-next-page', 'data-export-order.13-5'), ('invalid-updated-since', 'data-export-incremental.13-10'),
            ('all-pages', ['data-export-order.13-5', 'data-export-pagination.13-8']), ('all-fields', schema),
            ('inclusive-filter', 'data-export-incremental.13-9'), ('future-filter', 'data-export-incremental.13-9')):
            add('integration', entity + '.' + name, oids)
    for name, oids in (
        ('unknown-entity', 'data-export-endpoint.13-3'), ('session-not-bearer', 'data-authentication-modes.12-7'),
        ('bearer-not-session', 'data-authentication-modes.12-8'), ('signature-rejected', 'data-bearer-validation.12-2'),
        ('registered-client', 'data-client-register.12-11'), ('revoke-operation', 'data-client-administration.12-14'),
        ('revoked-token-denied', 'data-client-revocation.12-9'), ('reinstate-operation', 'data-client-administration.12-14'),
        ('snapshot.concurrent-create', 'CONTROL'), ('snapshot.created-visible', 'CONTROL'), ('snapshot.excludes-new', 'data-export-snapshot.13-16-c'),
        ('snapshot.preserves-old-values', ['data-export-snapshot.13-16-b', 'data-export-snapshot.13-16-c']),
        ('rate.threshold', 'data-client-rate-limit.13-11'), ('rate.retry-after', 'data-client-rate-limit.9-8'),
        ('rate.health-exempt', 'data-client-rate-limit.9-9'), ('rate.recovers', 'data-client-rate-limit.13-11'),
        ('rate.invalid-filter-after-limit', ['data-client-rate-limit.9-7', 'data-protections-precede-handler.9-12']),
        ('rate.invalid-filter-retry-after', 'data-client-rate-limit.9-8'),
        ('rate.invalid-filter-before-limit', 'data-export-incremental.13-10'),
        ('rate.invalid-filter-counts', 'data-client-rate-limit.13-11'),
        ('token.expired', 'data-bearer-validation.12-6'), ('expiry.revoke', 'data-client-administration.12-14'),
        ('token.expired-before-revoked', 'data-client-validation.12-13'), ('expiry.reinstate', 'data-client-administration.12-14')):
        add('integration', name, oids)
    import_success = ('first', 'repeat', 'update')
    import_failure = ('duplicate', 'invalid', 'existing', 'schema.missing-email', 'schema.missing-login_identifier', 'schema.missing-display_name', 'schema.missing-contact_category', 'schema.language', 'schema.opt-out', 'schema.extra', 'limit', 'over-limit')
    for label in import_success + import_failure:
        add('import', label + '.accepted', 'data-operation-acceptance.7-1')
        add('import', label + '.representation', ['data-operation-representation.7-4', 'data-operation-representation.7-5', 'data-operation-representation.7-6'])
        add('import', label + '.terminal', 'data-operation-representation.' + ('7-7' if label in import_success else '7-8'))
    for name, oids in (
        ('first.succeeds', 'data-import-operation.14-9'), ('repeat.succeeds', 'data-import-convergence.14-6'),
        ('duplicate.correct-position', 'data-import-key-conflicts.108-8'), ('invalid.correct-position', 'data-import-atomicity.14-5'),
        ('operation.owner-only', 'data-operation-authority.7-9'), ('operation.restart', 'data-operation-persistence.7-10')):
        add('import', name, oids)
    for name, oids in (
        ('first.account', ['data-import-document.108-4-exact-inventory', 'data-import-account-authority.108-10']),
        ('repeat.state', ['data-import-convergence.14-6', 'data-import-convergence.14-7']),
        ('update.same-key', ['data-import-convergence.108-5', 'data-import-convergence.108-6']),
        ('invalid.atomic-state', ['data-import-atomicity.14-3', 'data-import-atomicity.14-4', 'data-transaction-atomicity.5-4']),
        ('existing.correct-position', 'data-import-key-conflicts.108-7'),
        ('schema.atomic-state', 'data-import-atomicity.14-4'), ('account.restart', 'data-record-identity.4-13'),
        ('limit.allowed-size', 'data-import-size-limit.108-12'), ('limit.rejected-size', 'data-import-size-limit.108-12')):
        add('import', name, oids)
    for name in import_failure:
        if name.startswith('schema.'):
            add('import', name + '.pointer', 'data-import-document.108-4-exact-inventory')
    for name in ('no-seed-password', 'reset-request', 'delivered', 'reset-confirm', 'first-login'):
        add('import', 'credential.' + name, 'data-import-account-authority.108-9')
    for name in import_success + tuple(label for label in import_failure if label not in ('limit', 'over-limit')):
        add('import', 'audit.' + name, 'data-import-auditing.14-8')
    for entity in ('accounts', 'audit-events'):
        add('cli', 'export.' + entity + '.result', 'data-cli-export.15-1')
    add('cli', 'export.not-provided.exit', 'data-cli-boundary.15-5')
    add('cli', 'import.invalid.exit', ['data-cli-import.15-2', 'data-cli-boundary.15-3', 'data-cli-boundary.15-5'])
    add('cli', 'import.invalid.diagnostic', 'data-cli-boundary.15-6')
    return plan


CHECKS = check_inventory()


def planned_checks(group='all'):
    output = []
    for identifier, observables in CHECKS.items():
        owner = identifier.split('.', 1)[0]
        if group not in ('all', owner):
            continue
        for index, oid in enumerate(observables, 1):
            output.append({'id': identifier if len(observables) == 1 else identifier + '.' + str(index),
                           'observable_id': oid, 'group': owner})
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--context-json', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--group', choices=('all',) + GROUPS, default='all')
    args = parser.parse_args()
    try:
        result = Probe(args.base_url, json.loads(args.context_json.read_text()), args.output).run(args.group)
    except (OSError, ValueError) as error:
        result = {'schema': 'data-behavior-probe-v1', 'status': 'INFRA_ERROR', 'checks': [], 'coverage_gaps': [{'reason': 'controlled context setup failed: ' + type(error).__name__}]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    return 20 if result['status'] == 'INFRA_ERROR' else 1 if result['status'] == 'FAIL' else 0


if __name__ == '__main__':
    raise SystemExit(main())
