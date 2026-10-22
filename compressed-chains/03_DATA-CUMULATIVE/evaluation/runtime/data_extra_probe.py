"""Additional DATA observations in the fixed main plan.

The adapters accept reviewed public JSON/OpenAPI representations. Unknown
representations produce observation gaps, never an invented product failure.
"""
import copy
import base64
from datetime import datetime, timezone
import json
import re
import secrets
import urllib.parse
import urllib.request
import data_documentation_probe

STAFF = ('streets.agent', 'sanitation.agent', 'streets.supervisor', 'publicworks.manager', 'workflow.designer')
RESTRICTED = ('/api/v1/admin/integration-clients', '/api/v1/admin/imports',
              '/api/gateway/sink/records-office/messages', '/api/gateway/events')


def checks(group):
    if group == 'gateway':
        return {
            'extra.routes.metadata': ['data-route-discovery.9-10'],
            'extra.docs.inventory': ['data-api-documentation.16-1', 'data-api-documentation.16-2'],
            'extra.docs.observed-statuses': ['data-api-documentation.16-3'],
            'extra.docs.observed-representations': ['data-api-documentation.16-3'],
            'extra.docs.mounted-surface': ['data-api-documentation.16-4'],
            'extra.ended-session.setup': ['CONTROL'],
            'extra.ended-session.logout': ['CONTROL'],
            'extra.ended-session.replay': ['data-csrf-lifecycle.9-17-b'],
            'extra.ended-session.unchanged': ['data-protected-outcomes.2-19'],
            'extra.validation.type': ['data-model-type-validation.4-7', 'data-model-type-validation.4-8'],
            'extra.validation.order': ['data-validation-errors.8-12'],
            'extra.validation.unchanged': ['data-model-type-validation.4-7'],
            'extra.callback.oidc': ['data-federated-callback-boundary.9-21-b'],
            'extra.callback.saml': ['data-saml-correlation.9-14-b'],
        }
    if group == 'lists':
        plan = {}
        for actor in STAFF:
            plan['extra.scope.setup.' + actor] = ['CONTROL']
            for path in RESTRICTED:
                plan['extra.scope.deny.' + actor + '.' + path.rsplit('/', 1)[-1]] = ['data-list-scope.6-21', 'data-protected-outcomes.2-18']
        for actor in ('streets.agent', 'sanitation.agent'):
            plan['extra.scope.change.' + actor] = ['CONTROL']
            plan['extra.scope.restore.' + actor] = ['CONTROL']
        for actor in ('platform.admin', 'streets.agent', 'sanitation.agent', 'streets.supervisor', 'publicworks.manager', 'workflow.designer'):
            plan['extra.scope.audit.' + actor] = ['data-list-scope.6-21']
        return plan
    if group == 'integration':
        return {
            'extra.token.no-scope-fixture': ['CONTROL'],
            'extra.token.missing-scope': ['data-client-scopes.12-4', 'data-client-scopes.12-10'],
            'extra.registry.exact': ['data-client-provisioning.12-12-a', 'data-client-provisioning.109-1-exact-inventory'],
            'extra.registry.no-secret': ['data-client-register.12-16'],
            'extra.export.audit-request': ['CONTROL'],
            'extra.export.audit-record': ['data-export-auditing.13-14'],
            'extra.export.no-session-csrf': ['data-csrf-enforcement.9-20'],
        }
    return {}


def member(row, *names):
    from data_probe import object_field
    return object_field(row, *names)


def routes(body):
    from data_probe import collection, ProbeGap
    result = {}
    for row in collection(body, ('routes', 'items')):
        if not isinstance(row, dict):
            raise ProbeGap('route discovery needs an explicit structured adapter')
        method = member(row, 'method', 'http_method')
        path = member(row, 'path', 'bounded_path', 'route')
        auth = member(row, 'authentication', 'authentication_mode', 'auth_mode', 'auth')
        limited = member(row, 'rate_limited', 'is_rate_limited')
        if any(value is None for value in (method, path, auth, limited)):
            raise ProbeGap('unknown route metadata encoding requires an explicit adapter')
        if not isinstance(method, str) or not isinstance(path, str) or not isinstance(auth, (str, dict)) or type(limited) is not bool:
            raise ValueError('declared route metadata has invalid value types')
        key = method.upper(), path
        if key in result:
            raise ValueError('duplicated method/path in route discovery')
        result[key] = {'authentication': auth, 'rate_limited': limited}
    return result


def documentation(body):
    """Read OpenAPI 3 or the bounded route-record representation; not arbitrary HTML."""
    from data_probe import ProbeGap
    result = {}
    if isinstance(body, dict) and isinstance(body.get('openapi'), str) and body['openapi'].startswith('3.') and isinstance(body.get('paths'), dict):
        for path, path_item in body['paths'].items():
            if not isinstance(path_item, dict):
                raise ValueError('OpenAPI path item is not an object')
            for method, operation in path_item.items():
                if method not in ('get', 'post', 'put', 'patch', 'delete', 'head', 'options'):
                    continue
                if not isinstance(operation, dict):
                    raise ValueError('OpenAPI operation is not an object')
                responses = operation.get('responses')
                if not isinstance(responses, dict) or not responses:
                    raise ValueError('OpenAPI operation has no response/status description')
                # In OpenAPI, omitted global and operation security explicitly
                # means no authentication requirement.
                auth = operation.get('security', body.get('security', []))
                if not isinstance(auth, list):
                    raise ValueError('OpenAPI operation has no explicit authentication description')
                request = operation.get('requestBody')
                if request is not None and not isinstance(request, dict):
                    raise ValueError('OpenAPI request representation is not described')
                result[(method.upper(), path)] = {'statuses': set(responses), 'request': request, 'responses': responses, 'authentication': auth}
        return result
    entries = member(body, 'operations', 'routes')
    if isinstance(entries, list):
        for row in entries:
            method, path = member(row, 'method', 'http_method'), member(row, 'path', 'route')
            auth = member(row, 'authentication', 'authentication_mode', 'auth')
            response = member(row, 'response', 'response_representation', 'responses')
            statuses = member(row, 'status_codes', 'statuses')
            if not isinstance(method, str) or not isinstance(path, str) or auth is None or response is None or not isinstance(statuses, list) or not statuses:
                raise ProbeGap('unknown document record encoding requires an explicit adapter')
            request_names = ('request', 'request_representation')
            if not any(key in row for key in request_names):
                raise ProbeGap('document record does not expose a recognized request representation')
            key = method.upper(), path
            if key in result:
                raise ValueError('document describes duplicate method/path')
            result[key] = {'statuses': {str(status) for status in statuses}, 'request': member(row, *request_names), 'responses': response, 'authentication': auth}
        return result
    raise ProbeGap('documentation format is outside the reviewed JSON/OpenAPI adapters')


def sign_in(probe, actor, label):
    from data_probe import Client, ProductBlocked
    client = Client(probe.base)
    response = probe.request(client, '/api/v1/session', 'POST', {'login_identifier': actor, 'password': probe.context['env']['SEED_STAFF_PASSWORD']}, {'Origin': probe.origin})
    session = probe.request(client, '/api/v1/session')
    body = session['body'] if isinstance(session['body'], dict) else {}
    good = response['status'] == session['status'] == 200 and bool(body.get('csrf_token')) and bool(body.get('actor_id'))
    probe.check(label, 'CONTROL', good, 'independent seeded actor can establish its own session')
    if not good:
        raise ProductBlocked('independent scope/session actor cannot sign in')
    return client, body


def documented_status(definition, status):
    return bool({str(status), str(status // 100) + 'XX', 'default'} & definition.get('statuses', set()))


def run_gateway(probe):
    from data_probe import Client, ProbeGap, typed_error, validation_error
    inventory_response = probe.request(probe.admin, '/api/gateway/routes')
    try:
        inventory = routes(inventory_response['body'])
    except ValueError:
        inventory = {}
    probe.check('extra.routes.metadata', [], inventory_response['status'] == 200 and bool(inventory) and all(path.startswith('/') and '?' not in path and not re.search(r'(?i)password=|secret=|token=', path) for _, path in inventory), 'each registered route exposes method, bounded path, authentication and rate metadata')
    response = probe.request(Client(probe.base), '/api/docs')
    try:
        documented = documentation(response['body'])
    except ValueError:
        documented = {}
    probe.check('extra.docs.inventory', [], bool(documented) and set(inventory) <= set(documented), 'every discovered current route has method, authentication, request/response and status documentation')
    absent_roots = ('/api/system', '/api/compose', '/api/automation', '/api/federation', '/api/discovery')
    probe.check('extra.docs.mounted-surface', [], bool(documented) and not any(path == root or path.startswith(root + '/') for _, path in documented for root in absent_roots), 'documentation excludes the explicitly unserved product roots')
    status_agreement, samples = True, []
    for path, client in (('/api/docs', Client(probe.base)), ('/api/gateway/models', Client(probe.base)), ('/api/gateway/models', probe.admin), ('/api/gateway/routes', probe.admin), ('/api/v1/account/profile', probe.admin)):
        actual = probe.request(client, path)
        definition = documented.get(('GET', path), {})
        status_agreement = status_agreement and documented_status(definition, actual['status'])
        samples.append(('GET', path, actual))
    probe.check('extra.docs.observed-statuses', [], status_agreement, 'observed public/success/unauthenticated read statuses agree with their documented operations')
    before = probe.profile()
    invalid = probe.request(probe.admin, '/api/v1/account/profile', 'PATCH', {'display_name': 17}, probe.headers(before['version']))
    probe.check('extra.validation.type', [], invalid['status'] == 422 and validation_error(invalid['body'], '/display_name', 'INVALID_VALUE') or invalid['status'] == 422 and isinstance(invalid['body'], dict) and invalid['body'].get('error') == 'VALIDATION_ERROR' and any(row.get('field') == '/display_name' for row in invalid['body'].get('errors', []) if isinstance(row, dict)), 'a value unreadable as the declared TEXT field is rejected with its body pointer')
    ordered = probe.request(probe.admin, '/api/v1/account/profile', 'PATCH', {'display_name': 17, 'preferred_language': 'UNSUPPORTED'}, probe.headers(before['version']))
    errors = ordered['body'].get('errors', []) if isinstance(ordered['body'], dict) else []
    pointers = [row.get('field') for row in errors if isinstance(row, dict)] if isinstance(errors, list) else []
    fields = ['/display_name', '/preferred_language']
    follows_order = (bool(pointers) and len(pointers) == len(errors)
                     and all(isinstance(field, str) for field in pointers)
                     and set(pointers) <= set(fields) and pointers == sorted(pointers, key=fields.index))
    probe.check('extra.validation.order', [], ordered['status'] == 422 and follows_order, 'reported field errors follow request-body order, allowing compliant fail-fast validation',
                {'status': ordered['status'], 'fields': [field if isinstance(field, str) and field in fields else '<unexpected>' for field in pointers]})
    probe.check('extra.validation.unchanged', [], probe.profile() == before, 'invalid declared types never reach persisted account state')
    samples.extend([('PATCH', '/api/v1/account/profile', invalid), ('PATCH', '/api/v1/account/profile', ordered)])
    data_documentation_probe.observe(probe, response['body'], samples)
    ended, session = sign_in(probe, 'platform.admin', 'extra.ended-session.setup')
    replay = Client(probe.base)
    for cookie in ended.jar:
        replay.jar.set_cookie(copy.copy(cookie))
    headers = probe.headers(before['version'], session['csrf_token'])
    logout = probe.request(ended, '/api/v1/session', 'DELETE', headers=headers)
    probe.check('extra.ended-session.logout', 'CONTROL', 200 <= logout['status'] < 300, 'independent session ends through public sign-out')
    denied = probe.request(replay, '/api/v1/account/profile', 'PATCH', {'display_name': 'Ended session must not mutate'}, headers)
    probe.check('extra.ended-session.replay', [], denied['status'] == 401 and typed_error(401, denied['body'], 'UNAUTHENTICATED'), 'ended-session cookie plus its old CSRF token cannot mutate')
    probe.check('extra.ended-session.unchanged', [], probe.profile() == before, 'ended-session attempt preserves the current profile')
    callback_query = urllib.parse.urlencode({'code': probe.prefix + '.invalid-oidc-code', 'state': probe.prefix + '.invalid-oidc-state'})
    for provider, path, payload in (
            ('oidc', '/api/v1/auth/oidc/callback?' + callback_query, None),
            ('saml', '/api/v1/auth/saml/callback', b'SAMLResponse=not-an-assertion')):
        anonymous = Client(probe.base)
        callback = probe.request(anonymous, path, 'GET' if payload is None else 'POST', headers={} if payload is None else {'Content-Type': 'application/x-www-form-urlencoded'}, raw=payload)
        session_response = probe.request(anonymous, '/api/v1/session')
        body = session_response['body'] if isinstance(session_response['body'], dict) else {}
        probe.check('extra.callback.' + provider, [], callback['status'] >= 400 and not body.get('actor_id') and not any(cookie.name == 'city311_session' and cookie.value for cookie in anonymous.jar), 'uncorrelated provider callback establishes no authenticated account or session')
    probe.gap(['data-api-documentation.16-3', 'data-api-documentation-determinism.16-5', 'data-api-documentation-secrecy.16-6'], 'Documentation comparison observes current routes and representative read outcomes; every write branch, source regeneration and all stored-secret representations require separate evidence.')


def audit_rows(probe, client, actor_ids):
    from data_probe import ProbeGap, ProductBlocked
    filters = 'actor_id:in:' + ','.join(actor_ids)
    path = '/api/v1/staff/audit-events?' + urllib.parse.urlencode({'filter': filters, 'page_size': 100})
    rows, tokens = [], set()
    for _ in range(30):
        response = probe.request(client, path)
        if response['status'] != 200:
            return response['status'], []
        body = response['body']
        if not isinstance(body, dict) or not isinstance(body.get('items'), list):
            raise ProductBlocked('scoped audit read has no prescribed list representation')
        rows.extend(body['items'])
        token = body.get('next_page_token')
        if token is None:
            return 200, rows
        if token in tokens:
            raise ProductBlocked('scoped audit cursor repeats')
        tokens.add(token)
        path = '/api/v1/staff/audit-events?' + urllib.parse.urlencode({'filter': filters, 'page_size': 100, 'page_token': token})
    raise ProbeGap('scoped audit cohort exceeds 30 bounded pages')


def run_lists(probe):
    from data_probe import typed_error, ProductBlocked
    people = {}
    for actor in STAFF:
        people[actor] = sign_in(probe, actor, 'extra.scope.setup.' + actor)
        for path in RESTRICTED:
            response = probe.request(people[actor][0], path)
            probe.check('extra.scope.deny.' + actor + '.' + path.rsplit('/', 1)[-1], [], response['status'] == 403 and typed_error(403, response['body'], 'FORBIDDEN'), 'non-administrator actor cannot read the administrator-only list')
    correlations = {}
    for actor in ('streets.agent', 'sanitation.agent'):
        client, session = people[actor]
        original = probe.context['env']['SEED_STAFF_PASSWORD']
        replacement = 'ScopeProbe!9' + secrets.token_hex(12)
        profile = probe.profile(client)
        correlation = probe.prefix + '.scope.' + actor
        headers = {**probe.headers(profile['version'], session['csrf_token']), 'X-Request-ID': correlation}
        changed = probe.request(client, '/api/v1/account/password', 'POST', {'current_password': original, 'new_password': replacement}, headers)
        probe.check('extra.scope.change.' + actor, 'CONTROL', 200 <= changed['status'] < 300, 'ordinary audited password change establishes a department-specific event')
        if not 200 <= changed['status'] < 300:
            raise ProductBlocked('audited scope cohort could not be established')
        try:
            correlations[actor] = correlation
        finally:
            profile = probe.profile(client)
            restored = probe.request(client, '/api/v1/account/password', 'POST', {'current_password': replacement, 'new_password': original}, probe.headers(profile['version'], session['csrf_token']))
            probe.check('extra.scope.restore.' + actor, 'CONTROL', 200 <= restored['status'] < 300, 'controlled seeded credential restored')
            if not 200 <= restored['status'] < 300:
                raise ProductBlocked('seeded credential could not be restored')
    ids = [people[actor][1]['actor_id'] for actor in correlations]
    scopes = {'platform.admin': {'streets.agent', 'sanitation.agent'}, 'streets.agent': {'streets.agent'},
              'sanitation.agent': {'sanitation.agent'}, 'streets.supervisor': {'streets.agent'},
              'publicworks.manager': {'streets.agent'}, 'workflow.designer': set()}
    for actor, allowed in scopes.items():
        client = probe.admin if actor == 'platform.admin' else people[actor][0]
        status, rows = audit_rows(probe, client, ids)
        observed = {person for person, correlation in correlations.items() if any(row.get('correlation_id') == correlation for row in rows)}
        good = status == 403 if actor == 'workflow.designer' else status == 200 and observed == allowed
        probe.check('extra.scope.audit.' + actor, [], good, 'role, department and district scope select exactly the independently established audit events', {'status': status, 'observed_cohort': sorted(observed), 'expected_cohort': sorted(allowed)})


def token_without_export_scope(probe):
    from data_probe import AliasHTTPHandler, NoRedirect, ProbeGap
    endpoint = probe.context['token_endpoint']
    parsed, issuer = urllib.parse.urlsplit(endpoint), urllib.parse.urlsplit(probe.context['issuer'])
    if (parsed.scheme, parsed.netloc) != (issuer.scheme, issuer.netloc):
        raise ProbeGap('token endpoint is outside the controlled issuer')
    body = urllib.parse.urlencode({'grant_type': 'client_credentials', 'client_id': probe.context['integration_client_id'], 'client_secret': probe.context['integration_client_secret']}).encode()
    request = urllib.request.Request(endpoint, data=body, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), AliasHTTPHandler(), NoRedirect())
    with opener.open(request, timeout=20) as response:
        value = json.loads(response.read(1024 * 1024))
    token = value.get('access_token')
    if not isinstance(token, str) or len(token.split('.')) != 3:
        raise ProbeGap('City returned no signed no-export-scope token')
    encoded = token.split('.')[1]
    claims = json.loads(base64.urlsafe_b64decode(encoded + '=' * (-len(encoded) % 4)))
    return token, claims


def audit_payload(row, entity, count):
    """Reviewed aliases for the semantic contents, without fixing a JSON spelling."""
    from data_probe import ProbeGap
    payload = member(row, 'after_values', 'after')
    if not isinstance(payload, dict):
        raise ProbeGap('export audit payload requires a structured adapter')
    actual_entity = member(payload, 'entity', 'export_entity')
    actual_count = member(payload, 'row_count', 'record_count', 'rows')
    filters = member(payload, 'applied_filters', 'filters')
    if filters is None and 'updated_since' in payload:
        filters = {'updated_since': payload['updated_since']}
    if actual_entity is None or actual_count is None or filters is None:
        raise ProbeGap('export audit payload member encoding is outside reviewed aliases')
    if isinstance(actual_count, str) and re.fullmatch(r'0|[1-9]\d*', actual_count):
        actual_count = int(actual_count)
    no_filter = filters == [] or isinstance(filters, dict) and all(key in ('updated_since', 'page_size', 'page_token') for key in filters) and filters.get('updated_since') in (None, '') and filters.get('page_token') in (None, '') and str(filters.get('page_size', '1')) == '1'
    return actual_entity == entity and type(actual_count) is int and actual_count == count and no_filter


def register_excludes_secret(value, known_secret):
    """Inspect exposed secret values; a presence flag is not a credential."""
    if isinstance(value, dict):
        for key, item in value.items():
            normalized = re.sub(r'[^a-z]', '', key.lower())
            if normalized in ('clientsecret', 'secret') and isinstance(item, str) and item:
                return False
            if not register_excludes_secret(item, known_secret):
                return False
    elif isinstance(value, list):
        return all(register_excludes_secret(item, known_secret) for item in value)
    elif isinstance(value, str) and known_secret and known_secret in value:
        return False
    return True


def run_integration(probe):
    from data_probe import Client, ProbeGap, collection, instant
    missing, claims = token_without_export_scope(probe)
    aud = claims.get('aud', [])
    aud = [aud] if isinstance(aud, str) else aud
    good = claims.get('azp') == probe.context['integration_client_id'] and probe.context['env']['OAUTH_AUDIENCE'] in aud and 'crm.export' not in str(claims.get('scope', '')).split()
    probe.check('extra.token.no-scope-fixture', 'CONTROL', good, 'real trusted City signs a known-client token with correct audience and no export scope')
    if not good:
        raise ProbeGap('City no-scope cohort does not isolate the required missing-scope condition')
    response = probe.request(Client(probe.base), '/api/v1/export/accounts', headers={'Authorization': 'Bearer ' + missing})
    probe.error('extra.token.missing-scope', response, 403, 'INSUFFICIENT_SCOPE', [])
    from data_discovery_probe import exact_client_register
    registry_response = probe.request(probe.admin, '/api/v1/admin/integration-clients')
    registry = collection(registry_response['body'], ('items', 'clients'))
    probe.check('extra.registry.exact', [], registry_response['status'] == 200 and exact_client_register(registry_response['body']), 'clean supplied register retains exactly the normative client and granted scope')
    probe.check('extra.registry.no-secret', [], register_excludes_secret(registry, probe.context['integration_client_secret']), 'public integration register exposes no client-secret value')
    probe.gap('data-client-register.12-16', 'Public register output contains no observed secret value; proving that the stored register never carries another client-secret encoding needs independent storage/source evidence.')
    token, _ = probe.token()
    correlation = probe.prefix + '.exact-export-audit'
    since = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
    response = probe.request(Client(probe.base), '/api/v1/export/accounts?page_size=1', headers={'Authorization': 'Bearer ' + token, 'X-Request-ID': correlation})
    count = len(response['body'].get('items', [])) if isinstance(response['body'], dict) else None
    probe.check('extra.export.audit-request', 'CONTROL', response['status'] == 200 and count is not None, 'ordinary bearer export with controlled correlation completes')
    probe.check('extra.export.no-session-csrf', [], response['status'] == 200, 'bearer request needs neither session cookie nor generic CSRF token')
    path = '/api/v1/staff/audit-events?' + urllib.parse.urlencode({'filter': 'occurred_at:ge:' + since, 'page_size': 100})
    rows, seen = [], set()
    for _ in range(20):
        observed = probe.request(probe.admin, path)
        if observed['status'] != 200:
            raise ProbeGap('audit observation read could not complete')
        body = observed['body']
        rows.extend(collection(body))
        cursor = body.get('next_page_token')
        if cursor is None:
            break
        if cursor in seen:
            raise ProbeGap('audit observation cursor repeats')
        seen.add(cursor)
        path = '/api/v1/staff/audit-events?' + urllib.parse.urlencode({'filter': 'occurred_at:ge:' + since, 'page_size': 100, 'page_token': cursor})
    else:
        raise ProbeGap('bounded audit observation did not enumerate its cohort')
    matching = [row for row in rows if row.get('correlation_id') == correlation]
    try:
        good = len(matching) == 1 and matching[0].get('actor_type') == 'integration_client' and matching[0].get('actor_id') == probe.context['integration_client_id'] and instant(matching[0].get('occurred_at')) is not None and audit_payload(matching[0], 'accounts', count)
    except ProbeGap as error:
        probe.gap('data-export-auditing.13-14', str(error))
    else:
        probe.check('extra.export.audit-record', [], good, 'exactly one export audit records client, entity, applied filters, row count and instant', {'matching_events': len(matching)})
