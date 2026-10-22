#!/usr/bin/env python3
"""Detailed SYS Section 13 observations through public administration interfaces.

Initial mode reads records and attempts only rollback operations that must fail.
Lifecycle mode uses live versions and may run after prior publication cases.
State adapters support flat or nested translations and common semantic brand
field spellings; unsupported layouts produce a probe gap, never product PASS.
"""
from data_http import version_rejection
import argparse
import copy
import json
from pathlib import Path
import re
import secrets
import sys

import time
from datetime import datetime
from email.utils import parsedate_to_datetime

from semantic_matrix import Client, load_spec, timestamp

TASK = Path(__file__).resolve().parents[2]
CONTENT_KEYS = ('HOME', 'SERVICE_CATALOGUE', 'HELP', 'FOOTER', 'TERMS')
BRAND_FIELDS = ('organisation_name', 'logo', 'favicon', 'public_wallpaper', 'login_header',
                'public_header', 'public_footer', 'primary_colour', 'accent_colour', 'font_family')
FONTS = ('System Sans', 'Inter', 'Source Sans 3')

# Only the calibration producer may select a named core fault. Normal runner
# entrypoints always retain every resource and authority category.
CALIBRATION_SCENARIOS = {
    'missing-help-record': ('initial', 'initial', 'HELP', 'staff_triage', ('initial.help.staff_triage.record',)),
    'missing-brand-field': ('initial', 'initial', 'BRANDING', None, ('initial.branding.brand.brand-fields',)),
    'duplicate-content-key': ('initial', 'initial', 'CONTENT', 'TERMS', ('initial.content.exact-keys',)),
    'invalid-record-version': ('initial', 'initial', 'HELP', 'staff_triage', ('initial.help.staff_triage.state',)),
    'rollback-without-history-succeeds': ('initial', 'initial', 'HELP', 'staff_triage', ('initial.help.staff_triage.rollback-no-previous',)),
}
for _variant, _suffixes in {
    'publish-keeps-updated-time': ('cycle1.published-updated-time',),
    'rollback-keeps-updated-time': ('rollback-updated-time',),
    'history-discards-older-payload': ('retains-superseded',),
    'history-drops-older-only': ('history-keeps-existing',),
    'history-rewrites-older-actor': ('history-keeps-metadata',),
    'history-rewrites-older-time': ('history-keeps-metadata',),
    'stale-updated-time': ('cycle1.updated-time',),
    'unchanged-updated-time': ('cycle2.updated-time-progress',),
    'stale-publication-time': ('history-publication-time1',),
    'patch-publishes-draft': ('cycle1.draft-only',),
    'publish-keeps-version': ('cycle1.commit-version',),
    'rollback-keeps-latest': ('rollback-state',),
    'publish-ignores-draft': ('cycle1.commit-state',),
    'preview-invalid-representation': ('cycle1.preview-shape', 'cycle1.preview-state', 'cycle1.preview-state-shape', 'cycle1.preview-version', 'cycle1.preview-time'),
    'publication-discards-history': ('retains-superseded', 'history-keeps-existing'),
    'history-wrong-publisher': ('history',),
    'rollback-keeps-version': ('rollback-version',),
    'preview-publishes-draft': ('cycle1.preview-unchanged',),
}.items():
    CALIBRATION_SCENARIOS[_variant] = ('lifecycle', 'lifecycle', 'HELP', 'staff_triage',
                                     tuple('lifecycle.help.staff_triage.' + item for item in _suffixes))
for _variant, _suffixes in {
    'accepts-stale-version': ('patch.stale.error', 'patch.stale.unchanged'),
    'accepts-missing-version': ('patch.missing.error', 'patch.missing.required'),
    'accepts-malformed-version': ('patch.unquoted.quoted-decimal',),
    'conflict-patch-applies-body': ('patch.missing.unchanged',),
}.items():
    CALIBRATION_SCENARIOS[_variant] = ('lifecycle', 'lifecycle', 'CONTENT', 'TERMS',
                                     tuple('concurrency.content.TERMS.' + item for item in _suffixes))
for _variant, _method in {
    'publication-allows-nonadmin': 'GET', 'denied-patch-applies-body': 'PATCH',
    'forbidden-missing-message': 'GET', 'forbidden-missing-retryable': 'GET',
}.items():
    CALIBRATION_SCENARIOS[_variant] = ('lifecycle', 'authority', 'CONTENT', 'TERMS',
                                     ('authority.streets.agent.content.TERMS.' + _method + '.record',))
CALIBRATION_SCENARIOS['accepts-unsupported-font'] = (
    'lifecycle', 'lifecycle', 'BRANDING', None, ('lifecycle.branding.brand.font.unsupported',))
CALIBRATION_SCENARIOS['publication-allows-nonadmin'] = (
    'lifecycle', 'authority', 'CONTENT', 'TERMS', ('authority.streets.agent.content.TERMS.POST.preview',))


def calibration_selection(variant):
    if not isinstance(variant, str) or variant not in CALIBRATION_SCENARIOS:
        raise ValueError('unknown controlled publication fault')
    mode, phase, kind, key, targets = CALIBRATION_SCENARIOS[variant]
    return {'variant': variant, 'mode': mode, 'phase': phase, 'records': [[kind, key]],
            'authority_accounts': ['streets.agent'] if phase == 'authority' else [],
            'target_checks': list(targets)}


def validate_calibration_selection(receipt, kind, assertion_checks=None):
    calibration = receipt.get('calibration')
    if calibration is None:
        return set()
    if kind != 'negative' or not isinstance(calibration, dict):
        raise ValueError('focused publication observation cannot certify a positive inventory')
    selection = calibration.get('selection')
    if not isinstance(selection, dict) or selection != calibration_selection(selection.get('variant')):
        raise ValueError('publication selection differs from its controlled fault')
    if (receipt.get('mode') != selection['mode'] or receipt.get('status') != 'FAIL' or
            receipt.get('coverage_gaps') or calibration.get('setup_status') != 'PASS' or
            calibration.get('termination') not in ('completed', 'product-failure')):
        raise ValueError('focused publication setup or observation did not complete')
    checks = receipt.get('checks')
    if not isinstance(checks, list) or any(not isinstance(row, dict) for row in checks):
        raise ValueError('focused publication check inventory malformed')
    by_id = {row.get('id'): row for row in checks}
    if len(by_id) != len(checks):
        raise ValueError('focused publication check identities duplicated')
    targets = selection['target_checks']
    if any(name not in by_id or by_id[name].get('status') not in ('PASS', 'FAIL') for name in targets):
        raise ValueError('focused publication target was not executed')
    failed = {name for name in targets if by_id[name]['status'] == 'FAIL'}
    if not failed or assertion_checks is not None and not failed.intersection(assertion_checks):
        raise ValueError('focused publication did not detect this assertion\'s named fault')
    return failed


class ProbeGap(RuntimeError):
    pass


def instant(value):
    if not timestamp(value):
        return None
    normalized = value.upper().replace('Z', '+00:00')
    normalized = re.sub(r'\.(\d+)', lambda m: '.' + (m[1] + '000000')[:6], normalized)
    return datetime.fromisoformat(normalized).timestamp()


def operation_window(start, end, date):
    # Date denotes the interval [D, D+1), not its midpoint. Derive the full
    # possible clock-offset interval from the request window. Timestamps can
    # themselves be truncated to seconds, so retain one second below it.
    offset_min = offset_max = 0.0
    if date:
        try:
            parsed = parsedate_to_datetime(date)
            if parsed.tzinfo is None:
                raise ValueError('Date has no offset')
            offset_min = parsed.timestamp() - end
            offset_max = parsed.timestamp() + 1.0 - start
        except (ValueError, TypeError, OverflowError) as error:
            raise ProbeGap('HTTP Date cannot establish the server clock') from error
        if offset_min > 300 or offset_max < -300:
            raise ProbeGap('server clock differs by over five minutes; timestamp observation needs clock diagnosis')
    return {'earliest': start + offset_min - 1.0, 'latest': end + offset_max,
            'host_start': start, 'host_end': end,
            'observed_clock_offset_interval_seconds': [offset_min, offset_max], 'server_date': date}


def in_window(value, window):
    parsed = instant(value)
    return parsed is not None and window['earliest'] <= parsed <= window['latest']


def forbidden(body):
    # SYS 8.3 specifies error=FORBIDDEN. The inherited FND 6.1 requires these
    # three keys, but does not fix every 403 message or retryable value.
    return isinstance(body, dict) and {'error', 'message', 'retryable'} <= body.keys() and body['error'] == 'FORBIDDEN'


def normal_key(key):
    return re.sub(r'[^a-z]', '', key.lower()).replace('organization', 'organisation').replace('color', 'colour')


def brand_keys(state):
    if not isinstance(state, dict):
        raise ProbeGap('brand draft is not an observable object')
    keys = {normal_key(key): key for key in state}
    return {field: keys.get(normal_key(field)) for field in BRAND_FIELDS}


def language_map(state):
    if not isinstance(state, dict):
        raise ProbeGap('localized state is not an observable object')
    for key in ('translations', 'languages'):
        if isinstance(state.get(key), dict):
            return state[key]
    return state


def text_value(value):
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        for key in ('content', 'text', 'body'):
            if isinstance(value.get(key), str):
                return value[key]
    raise ProbeGap('localized text uses unsupported shape')


def set_text(state, language, text):
    translations = language_map(state)
    value = translations.get(language)
    if isinstance(value, dict):
        for key in ('content', 'text', 'body'):
            if isinstance(value.get(key), str):
                value[key] = text
                return
        raise ProbeGap('localized text uses unsupported shape')
    translations[language] = text


def items(body):
    if isinstance(body, list):
        return body
    if isinstance(body, dict):
        for key in ('items', 'versions'):
            if isinstance(body.get(key), list):
                return body[key]
    raise ProbeGap('record/history collection requires an explicit adapter')


def history_time(row):
    for name in ('published_at', 'publishedAt', 'published_on', 'published_time', 'timestamp'):
        if name in row:
            return row[name]
    raise ProbeGap('SYS 13.13: publication timestamp field requires an explicit adapter')


def history_actor(row):
    for name in ('published_by', 'publishedBy', 'publisher', 'actor_id', 'account'):
        if name in row:
            actor = row[name]
            if isinstance(actor, dict):
                for key in ('actor_id', 'account_id', 'id', 'login_identifier', 'email'):
                    if key in actor:
                        return actor[key]
                raise ProbeGap('SYS 13.13: publication account representation requires an explicit adapter')
            return actor
    raise ProbeGap('SYS 13.13: publication account field requires an explicit adapter')


def history_state(row):
    for key in ('state', 'published_state', 'published'):
        if key in row:
            return row[key]
    raise ProbeGap('SYS 13.12: historical state observation requires an explicit adapter')


def history_instant(value):
    if not timestamp(value):
        return None
    fraction = re.search(r'\.(\d+)', value)
    seconds = re.sub(r'\.\d+', '', value.upper()).replace('Z', '+00:00')
    return int(datetime.fromisoformat(seconds).timestamp()), fraction[1].rstrip('0') if fraction else ''


def distinct_draft(kind, draft):
    changed = copy.deepcopy(draft)
    text = 'Publication rejected write ' + secrets.token_hex(8)
    if kind == 'BRANDING':
        field = brand_keys(changed)['public_header']
        if not field:
            raise ProbeGap('brand header cannot be mapped to publication adapter')
        changed[field] = text
    else:
        set_text(changed, 'EN', text)
    return changed


def successful(status):
    return 200 <= status < 300


def same_public(left, right):
    def value(response):
        status, body = response
        if isinstance(body, dict):
            body = dict(body)
            body.pop('updated_at', None)
            body.pop('version', None)
        return status, body
    return value(left) == value(right)


def has_state(body, state):
    if body == state:
        return True
    if isinstance(body, dict):
        if body.get('state') == state or body.get('published') == state:
            return True
        return isinstance(state, dict) and all(body.get(k) == v for k, v in state.items())
    return False


class Matrix:
    def __init__(self, base_url, context, mode, calibration_variant=None):
        self.base_url, self.context, self.mode = base_url, context, mode
        self.help, _, self.catalogue = load_spec()
        self.admin, self.public = Client(base_url), Client(base_url)
        self.checks, self.gaps = [], []
        self.records = [('BRANDING', None)] + [('CONTENT', k) for k in CONTENT_KEYS] + [('HELP', k) for k in self.help]
        self.calibration_variant = calibration_variant
        self.selection = calibration_selection(calibration_variant) if calibration_variant is not None else None
        if self.selection:
            if self.selection['mode'] != mode:
                raise ValueError('publication fault selected for the wrong phase')
            self.records = [tuple(record) for record in self.selection['records']]
        self.actor = None
        self.last_window = None

    def check(self, name, observable, condition, expected=None, actual=None):
        self.checks.append({'id': name, 'observable_id': observable, 'status': 'PASS' if condition else 'FAIL',
                            'expected': expected, 'actual': actual})

    def request(self, client, method, path, body=None, headers=None):
        start = time.time()
        status, value, response_headers, _ = client.request(path, method, body, headers)
        self.last_window = operation_window(start, time.time(), response_headers.get('Date'))
        return status, value

    def login(self, client, identifier):
        password = self.context.get('env', {}).get('SEED_STAFF_PASSWORD')
        if not password:
            raise ProbeGap('seed credential missing from evaluator context')
        status, body = self.request(client, 'POST', '/api/v1/session', {'login_identifier': identifier, 'password': password})
        if status != 200 or not isinstance(body, dict) or not body.get('actor_id'):
            raise AssertionError('required seed account login failed: ' + identifier)
        return body['actor_id']

    @staticmethod
    def paths(kind, key):
        suffix = '/' + key if key else ''
        return '/api/v1/admin/' + kind.lower() + suffix, '/api/v1/public/' + kind.lower() + suffix

    def read(self, kind, key, phase):
        path, _ = self.paths(kind, key)
        status, record = self.request(self.admin, 'GET', path)
        label = phase + '.' + kind.lower() + '.' + (key or 'brand')
        shape = isinstance(record, dict) and {'kind', 'key', 'draft', 'published', 'version', 'updated_at'} <= record.keys()
        self.check(label + '.read', 'sys-publication-admin-representation.13-33', status == 200 and shape)
        self.check(label + '.record', 'sys-publication-records.13-1', status == 200 and shape)
        if not shape:
            raise AssertionError('record representation incomplete: ' + path)
        self.check(label + '.kind', 'sys-publication-admin-representation.13-34', record['kind'] == kind)
        self.check(label + '.key', 'sys-publication-admin-representation.13-35-b' if kind == 'BRANDING' else 'sys-publication-admin-representation.13-35-a', record['key'] == key)
        self.check(label + '.state', 'sys-publication-records.13-5', isinstance(record['draft'], dict) and (record['published'] is None or isinstance(record['published'], dict)) and type(record['version']) is int and record['version'] > 0 and timestamp(record['updated_at']))
        if type(record['version']) is not int or record['version'] <= 0:
            raise AssertionError('record version must be a positive integer: ' + path)
        return record

    def public_error(self, path, label, observable):
        status, body = self.request(self.public, 'GET', path)
        self.check(label, observable, status == 404 and isinstance(body, dict) and body.get('error') == 'NOT_FOUND' and isinstance(body.get('message'), str) and bool(body['message']) and body.get('retryable') is False)

    def initial(self):
        status, collection = self.request(self.admin, 'GET', '/api/v1/admin/content')
        listed = items(collection)
        keys = [r.get('key') for r in listed if isinstance(r, dict)]
        self.check('initial.content.exact-keys', 'sys-publication-records.13-3', status == 200 and len(keys) == len(CONTENT_KEYS) and set(keys) == set(CONTENT_KEYS))
        for kind, key in self.records:
            path, public = self.paths(kind, key)
            label = 'initial.' + kind.lower() + '.' + (key or 'brand')
            record = self.read(kind, key, 'initial')
            if kind == 'BRANDING':
                self.check(label + '.brand-fields', 'sys-publication-records.13-2', all(brand_keys(record['draft']).values()))
            if kind != 'HELP':
                self.check(label + '.unpublished', 'sys-publication-admin-representation.13-36', record['published'] is None)
                self.public_error(public, label + '.unpublished-public', 'sys-public-published-reads.13-25')
            else:
                translations = self.catalogue['help'][self.help[key]]
                published = language_map(record['published'])
                self.check(label + '.seed', 'sys-help-published-source.initial', record['version'] == 1 and all(text_value(published.get(lang, '')) == text for lang, text in translations.items()))
            # Every initial record has zero or one published version. Neither
            # has a previous publication to which rollback may succeed.
            status, body = self.request(self.admin, 'POST', path + '/rollback', headers={'If-Match': json.dumps(str(record['version']))})
            after = self.read(kind, key, 'initial-after-rejected-rollback')
            self.check(label + '.rollback-no-previous', 'sys-publication-rollback.13-16', status == 422 and isinstance(body, dict) and body.get('error') == 'VALIDATION_ERROR' and after == record)
        self.public_error('/api/v1/public/content/UNKNOWN_MATRIX_KEY', 'initial.unknown-content', 'sys-public-published-reads.13-24')

    def errors(self, kind, key, record):
        path, _ = self.paths(kind, key)
        label = 'concurrency.' + kind.lower() + '.' + (key or 'brand')
        current = record['version']
        for operation, method in (('', 'PATCH'), ('/publish', 'POST'), ('/rollback', 'POST')):
            operation_id = operation.strip('/') or 'patch'
            for form, header in [('missing', None), ('stale', json.dumps(str(max(0, current - 1)))), ('future', json.dumps(str(current + 1))), ('unquoted', str(current)), ('wildcard', '*'), ('weak', 'W/' + json.dumps(str(current)))]:
                label2 = label + '.' + operation_id + '.' + form
                status, body = self.request(self.admin, method, path + operation, {'draft': distinct_draft(kind, record['draft'])} if method == 'PATCH' else None, {} if header is None else {'If-Match': header})
                expected, code = version_rejection(header)
                outcome = status == expected and isinstance(body, dict) and body.get('error') == code
                if expected == 409:
                    outcome = outcome and body.get('current_version') == current
                self.check(label2 + '.error', 'sys-publication-concurrency.13-19' if header is None else 'sys-publication-concurrency.13-20', outcome)
                self.check(label2 + '.required', 'sys-publication-concurrency.13-17', outcome)
                if form in ('unquoted', 'weak', 'wildcard'):
                    self.check(label2 + '.quoted-decimal', 'sys-publication-concurrency.13-18', outcome)
                _, after = self.request(self.admin, 'GET', path)
                self.check(label2 + '.unchanged', 'sys-publication-concurrency.13-21', after == record)

    def public_state(self, kind, key, record, label):
        _, path = self.paths(kind, key)
        if record['published'] is None:
            raise AssertionError('successful publication or rollback left no published state')
        if kind == 'BRANDING':
            status, body = self.request(self.public, 'GET', path)
            self.check(label + '.published', 'sys-public-published-reads.13-22', successful(status) and has_state(body, record['published']))
            self.check(label + '.no-draft', 'sys-public-published-reads.13-26', isinstance(body, dict) and 'draft' not in body)
            return
        translations = language_map(record['published'])
        for language in ('EN', 'ES', 'VI'):
            used = language if text_value(translations.get(language, '')) else 'EN'
            status, body = self.request(self.public, 'GET', path + '?language=' + language)
            shape = isinstance(body, dict)
            expected = text_value(translations[used])
            condition = successful(status) and shape and text_value(body) == expected
            self.check(label + '.' + language + '.published', 'sys-help-published-source.current' if kind == 'HELP' else 'sys-public-published-reads.13-23', condition)
            self.check(label + '.' + language + '.selection', 'sys-content-languages.13-28-a', condition and body.get('language') == language)
            self.check(label + '.' + language + '.fallback-content', 'sys-content-languages.13-28-b', condition)
            self.check(label + '.' + language + '.fallback-language', 'sys-content-languages.13-28-c', shape and body.get('content_language') == used)
            if kind == 'CONTENT':
                self.check(label + '.' + language + '.no-draft', 'sys-public-published-reads.13-26', shape and 'draft' not in body)

    def language_precedence(self, kind, key, record, label):
        _, path = self.paths(kind, key)
        translations = language_map(record['published'])
        _, profile = self.request(self.admin, 'GET', '/api/v1/account/profile')
        previous = profile['preferred_language']
        changed, _ = self.request(self.admin, 'PATCH', '/api/v1/account/profile', {'preferred_language': 'VI'})
        if not successful(changed):
            raise AssertionError('account language setup failed')
        session_cookies = '; '.join(cookie.name + '=' + cookie.value for cookie in self.admin.jar)
        cookie_header = {'Cookie': session_cookies + '; city311_language=ES'}
        scenarios = [('default', self.public, path, {}, 'EN'),
                     ('account', self.admin, path, {}, 'VI'),
                     ('cookie-over-account', self.admin, path, cookie_header, 'ES'),
                     ('query-over-cookie', self.admin, path + '?language=EN', cookie_header, 'EN'),
                     ('unsupported-query', self.admin, path + '?language=XX', cookie_header, 'ES'),
                     ('locale-ignored', self.public, path + '?locale=VI', {}, 'EN')]
        try:
            for name, client, target, headers, expected in scenarios:
                status, body = self.request(client, 'GET', target, headers=headers)
                self.check(label + '.precedence.' + name, 'sys-content-languages.13-28-a',
                           successful(status) and isinstance(body, dict) and body.get('language') == expected and text_value(body) == text_value(translations[expected]))
        finally:
            restored, _ = self.request(self.admin, 'PATCH', '/api/v1/account/profile', {'preferred_language': previous})
            if not successful(restored):
                raise AssertionError('account language restoration failed')

    def lifecycle(self):
        for index, (kind, key) in enumerate(self.records, 1):
            print(f'[publication] lifecycle resource {index}/{len(self.records)} {kind}/{key or "brand"}; '
                  f'completed checks {len(self.checks)}; HTTP timeout 10s', file=sys.stderr, flush=True)
            path, public = self.paths(kind, key)
            label = 'lifecycle.' + kind.lower() + '.' + (key or 'brand')
            original = self.read(kind, key, 'lifecycle-before')
            self.errors(kind, key, original)
            first = copy.deepcopy(original['draft'])
            second = copy.deepcopy(first)
            if kind == 'BRANDING':
                mapping = brand_keys(first)
                if not mapping['public_header'] or not mapping['font_family']:
                    raise ProbeGap('brand fields cannot be mapped to publication adapter')
                first[mapping['public_header']] = 'Publication first ' + secrets.token_hex(8)
                second[mapping['public_header']] = 'Publication second ' + secrets.token_hex(8)
                font_version = original['version']
                for font in FONTS:
                    changed = copy.deepcopy(first)
                    changed[mapping['font_family']] = font
                    status, _ = self.request(self.admin, 'PATCH', path, {'draft': changed}, {'If-Match': json.dumps(str(font_version))})
                    _, font_record = self.request(self.admin, 'GET', path)
                    font_version = font_record['version']
                    self.check(label + '.font.' + font, 'sys-branding-fonts.13-4', successful(status) and font_record['draft'].get(mapping['font_family']) == font)
                bad = copy.deepcopy(first);bad[mapping['font_family']] = 'Unsupported Font'
                _, before_bad = self.request(self.admin, 'GET', path)
                status, _ = self.request(self.admin, 'PATCH', path, {'draft': bad}, {'If-Match': json.dumps(str(font_version))})
                _, after_bad = self.request(self.admin, 'GET', path)
                self.check(label + '.font.unsupported', 'sys-branding-fonts.13-4', status >= 400 and after_bad == before_bad)
            else:
                for lang in ('EN', 'ES', 'VI'):
                    set_text(first, lang, label + ' first ' + lang)
                    set_text(second, lang, label + ' second ' + lang)
            prior = self.read(kind, key, label + '-ready') if kind == 'BRANDING' else original
            history_status, prior_history_body = self.request(self.admin, 'GET', path + '/versions')
            prior_history = items(prior_history_body)
            prior_versions = [row.get('version') for row in prior_history]
            publications = []
            publication_windows = []
            previous_patch_time = None
            previous_patch_finished = None
            for number, draft in enumerate((first, second), 1):
                phase = label + '.cycle' + str(number)
                if previous_patch_finished is not None:
                    delay = 1.1 - (time.monotonic() - previous_patch_finished)
                    if delay > 0:
                        time.sleep(delay)
                public_before = self.request(self.public, 'GET', public)
                status, _ = self.request(self.admin, 'PATCH', path, {'draft': draft}, {'If-Match': json.dumps(str(prior['version']))})
                patch_window = self.last_window
                previous_patch_finished = time.monotonic()
                patched = self.read(kind, key, phase + '-patched')
                self.check(phase + '.updated-time', 'sys-publication-records.13-5', in_window(patched['updated_at'], patch_window), patch_window, patched['updated_at'])
                if previous_patch_time is not None:
                    self.check(phase + '.updated-time-progress', 'sys-publication-records.13-5', instant(patched['updated_at']) is not None and instant(patched['updated_at']) > previous_patch_time)
                previous_patch_time = instant(patched['updated_at'])
                public_after = self.request(self.public, 'GET', public)
                self.check(phase + '.draft-only', 'sys-publication-draft.13-7', successful(status) and patched['draft'] == draft and patched['published'] == prior['published'] and same_public(public_after, public_before))
                self.check(phase + '.operation-patch', 'sys-publication-operations.' + kind.lower(), successful(status))
                status, preview = self.request(self.admin, 'POST', path + '/preview')
                shape = isinstance(preview, dict) and {'kind', 'key', 'preview_version', 'state', 'generated_at'} <= preview.keys()
                self.check(phase + '.preview-shape', 'sys-publication-preview.13-37', status == 200 and shape and preview.get('kind') == kind and preview.get('key') == key)
                self.check(phase + '.preview-state', 'sys-publication-preview.13-8', shape and preview['state'] == draft)
                self.check(phase + '.preview-state-shape', 'sys-publication-preview.13-39', shape and preview['state'] == patched['draft'])
                self.check(phase + '.preview-version', 'sys-publication-preview.13-38', shape and preview['preview_version'] == patched['version'] + 1)
                self.check(phase + '.preview-time', 'sys-publication-preview.13-40', shape and timestamp(preview['generated_at']))
                _, after_preview = self.request(self.admin, 'GET', path)
                self.check(phase + '.preview-unchanged', 'sys-publication-preview.13-9', after_preview == patched and self.request(self.public, 'GET', public) == public_after)
                self.check(phase + '.operation-preview', 'sys-publication-operations.' + kind.lower(), status == 200)
                delay = 1.1 - (time.monotonic() - previous_patch_finished)
                if delay > 0:
                    time.sleep(delay)
                status, _ = self.request(self.admin, 'POST', path + '/publish', headers={'If-Match': json.dumps(str(patched['version']))})
                publish_window = self.last_window
                last_publish_finished = time.monotonic()
                published = self.read(kind, key, phase + '-published')
                self.check(phase + '.published-updated-time', 'sys-publication-records.13-5', in_window(published['updated_at'], publish_window) and instant(published['updated_at']) > instant(patched['updated_at']), publish_window, published['updated_at'])
                self.check(phase + '.commit-state', 'sys-publication-commit.13-10', successful(status) and published['published'] == draft)
                self.check(phase + '.commit-version', 'sys-publication-commit.13-11', published['version'] == patched['version'] + 1)
                self.check(phase + '.operation-publish', 'sys-publication-operations.' + kind.lower(), successful(status))
                self.public_state(kind, key, published, phase)
                if kind != 'BRANDING' and number == 1:
                    self.language_precedence(kind, key, published, phase)
                publications.append(published)
                publication_windows.append(publish_window)
                prior = published
            status, history_body = self.request(self.admin, 'GET', path + '/versions')
            history = items(history_body)
            versions = [r.get('version') for r in history]
            expected_recent = [p['version'] for p in reversed(publications)]
            metadata = all(type(r.get('version')) is int and r['version'] > 0 and timestamp(history_time(r)) and bool(history_actor(r)) for r in history)
            self.check(label + '.history', 'sys-publication-history.13-13', successful(status) and versions == sorted(set(versions), reverse=True) and versions[:2] == expected_recent and metadata and all(history_actor(r) in {self.actor, 'platform.admin', 'platform.admin@city.example'} for r in history[:2]))
            self.check(label + '.history-keeps-existing', 'sys-publication-history.13-13', successful(history_status) and versions == expected_recent + prior_versions)
            old_metadata_unchanged = all(any(row.get('version') == old.get('version') and
                history_instant(history_time(row)) == history_instant(history_time(old)) and
                history_actor(row) == history_actor(old) for row in history) for old in prior_history)
            self.check(label + '.history-keeps-metadata', 'sys-publication-history.13-13', old_metadata_unchanged)
            for number, (published, window) in enumerate(zip(publications, publication_windows), 1):
                matching = [r for r in history if r.get('version') == published['version']]
                self.check(label + '.history-publication-time' + str(number), 'sys-publication-history.13-13', len(matching) == 1 and in_window(history_time(matching[0]), window), window, history_time(matching[0]) if matching else None)
            self.check(label + '.operation-versions', 'sys-publication-operations.' + kind.lower(), successful(status))
            # Historical payload fields are not prescribed by the work order.
            # This adapter requires them to inspect every retained version;
            # an unrecognized layout reports a probe gap rather than passing.
            expected_states = {row['version']: history_state(row) for row in prior_history}
            expected_states.update({row['version']: state for row, state in zip(publications, (first, second))})
            history_retained = all(any(row.get('version') == version and history_state(row) == state for row in history) for version, state in expected_states.items())
            delay = 1.1 - (time.monotonic() - last_publish_finished)
            if delay > 0:
                time.sleep(delay)
            status, _ = self.request(self.admin, 'POST', path + '/rollback', headers={'If-Match': json.dumps(str(prior['version']))})
            rollback_window = self.last_window
            rolled = self.read(kind, key, label + '-rolled')
            self.check(label + '.rollback-updated-time', 'sys-publication-records.13-5', in_window(rolled['updated_at'], rollback_window) and instant(rolled['updated_at']) > instant(prior['updated_at']), rollback_window, rolled['updated_at'])
            self.check(label + '.retains-superseded', 'sys-publication-commit.13-12', history_retained and rolled['published'] == first)
            self.check(label + '.rollback-state', 'sys-publication-rollback.13-14', successful(status) and rolled['published'] == first)
            self.check(label + '.rollback-version', 'sys-publication-rollback.13-15', rolled['version'] == prior['version'] + 1)
            self.check(label + '.operation-rollback', 'sys-publication-operations.' + kind.lower(), successful(status))
            self.public_state(kind, key, rolled, label + '.rollback')
            if kind != 'BRANDING':
                self.check(label + '.three-languages', 'sys-content-languages.13-27', set(('EN', 'ES', 'VI')) <= set(language_map(rolled['published'])))
                fallback = copy.deepcopy(first)
                set_text(fallback, 'ES', '');set_text(fallback, 'VI', '')
                patched_status, _ = self.request(self.admin, 'PATCH', path, {'draft': fallback}, {'If-Match': json.dumps(str(rolled['version']))})
                _, fallback_draft = self.request(self.admin, 'GET', path)
                published_status, _ = self.request(self.admin, 'POST', path + '/publish', headers={'If-Match': json.dumps(str(fallback_draft['version']))})
                fallback_record = self.read(kind, key, label + '-fallback')
                self.check(label + '.fallback-commit', 'sys-content-languages.13-28-b', successful(patched_status) and successful(published_status) and fallback_record['published'] == fallback)
                self.public_state(kind, key, fallback_record, label + '.fallback')
            # Restore the draft through the public API. Published histories are
            # append-only by contract, so the isolated evaluator deployment owns them.
            latest = self.read(kind, key, label + '-restore')
            self.request(self.admin, 'PATCH', path, {'draft': original['draft']}, {'If-Match': json.dumps(str(latest['version']))})

    def authority(self):
        accounts = self.selection['authority_accounts'] if self.selection else ('streets.agent', 'streets.supervisor', 'publicworks.manager', 'workflow.designer', 'rosa.alvarez')
        for login in accounts:
            print(f'[publication] authority account {login}; completed checks {len(self.checks)}; '
                  'HTTP timeout 10s', file=sys.stderr, flush=True)
            client = Client(self.base_url)
            self.login(client, login)
            for kind, key in self.records:
                path, _ = self.paths(kind, key)
                _, baseline = self.request(self.admin, 'GET', path)
                for method, suffix in (('GET', ''), ('PATCH', ''), ('POST', '/preview'), ('POST', '/publish'), ('POST', '/rollback'), ('GET', '/versions')):
                    status, body = self.request(client, method, path + suffix, {'draft': distinct_draft(kind, baseline['draft'])} if method == 'PATCH' else None, {'If-Match': json.dumps(str(baseline['version']))})
                    _, after = self.request(self.admin, 'GET', path)
                    label = 'authority.' + login + '.' + kind.lower() + '.' + (key or 'brand') + '.' + method + (suffix.replace('/', '.') or '.record')
                    self.check(label, 'sys-publication-admin-authority.13-32', status == 403 and forbidden(body) and after == baseline)
            status, body = self.request(client, 'GET', '/api/v1/admin/content')
            self.check('authority.' + login + '.content-list', 'sys-publication-admin-authority.13-32', status == 403 and forbidden(body))

    def run(self):
        setup, termination = 'FAIL', 'probe-error'
        try:
            self.actor = self.login(self.admin, 'platform.admin')
            setup = 'PASS'
            if self.mode == 'initial':
                self.initial()
            elif self.selection:
                getattr(self, self.selection['phase'])()
            else:
                self.lifecycle()
                self.authority()
            termination = 'completed'
        except ProbeGap as error:
            self.gaps.append(str(error))
        except (AssertionError, KeyError, TypeError, ValueError) as error:
            termination = 'product-failure'
            self.check('probe.product-prerequisite', 'control', False, 'complete required product representation', type(error).__name__ + ': ' + str(error))
        except OSError as error:
            self.gaps.append('HTTP observation interrupted: ' + type(error).__name__)
        status = 'INFRA_ERROR' if self.gaps else 'PASS' if self.checks and all(c['status'] == 'PASS' for c in self.checks) else 'FAIL'
        result = {'schema': 'sys-publication-matrix-v1', 'mode': self.mode, 'status': status, 'checks': self.checks, 'coverage_gaps': self.gaps,
                'adapter_boundary': 'Flat or translations/languages map with string or content/text/body values; semantic brand field aliases; items/versions history wrapper. Unsupported layouts require an explicit controlled adapter.'}
        if self.selection:
            result['calibration'] = {'selection': self.selection, 'setup_status': setup, 'termination': termination}
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--context', '--context-json', dest='context', required=True, type=Path)
    parser.add_argument('--mode', choices=('initial', 'lifecycle'), required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = Matrix(args.base_url, json.loads(args.context.read_text()), args.mode).run()
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    return 0 if result['status'] == 'PASS' else 20 if result['status'] == 'INFRA_ERROR' else 1


if __name__ == '__main__':
    raise SystemExit(main())
