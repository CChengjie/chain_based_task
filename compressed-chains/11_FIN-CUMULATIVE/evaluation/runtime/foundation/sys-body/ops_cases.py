"""Work-order operational checks, using only delivered files and public/Docker interfaces."""
import base64
import json
import re
import secrets
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

from evaluate import Client, EPISODE, WORK_ORDER, check, command, locators, free_port
from service_cases import _request_with_headers

INPUTS = ('APP_BASE_URL HTTP_ADDR DATABASE_URL LOG_LEVEL HTTP_METRICS HTTP_METRICS_NAME '
          'HTTP_METRICS_USERNAME HTTP_METRICS_PASSWORD SESSION_SECRET SEED_STAFF_PASSWORD '
          'MAIL_SMTP_ADDR MAIL_SMTP_USERNAME MAIL_SMTP_PASSWORD MAIL_SENDER OIDC_ISSUER_URL '
          'OIDC_CLIENT_ID OIDC_CLIENT_SECRET SAML_METADATA_URL SAML_ENTITY_ID').split()
SECRET_INPUTS = ('DATABASE_URL HTTP_METRICS_USERNAME HTTP_METRICS_PASSWORD SESSION_SECRET SEED_STAFF_PASSWORD '
                 'MAIL_SMTP_USERNAME MAIL_SMTP_PASSWORD OIDC_CLIENT_SECRET').split()
HERE = Path(__file__).resolve().parent
OPS_CASE_IDS = {
    'SYS-OPS-DELIVERY-NOTES', 'SYS-OPS-COMPOSE-BOUNDARY', 'SYS-OPS-CONFIG-VALIDATION',
    'SYS-OPS-HEALTH-ERROR-METRICS', 'SYS-OPS-LOG-REDACTION', 'SYS-OPS-SEED-ACCOUNTS',
    'SYS-OPS-CLEAN-DRAFTS', 'SYS-OPS-RESTART-RECREATE', 'SYS-OPS-DATABASE-OUTAGE',
    'SYS-OPS-CHANGED-STATE-PERSISTENCE', 'SYS-OPS-BUILD-TREE-AUDIT', 'SYS-OPS-FUTURE-CONFIG', 'SYS-OPS-HTTPS-COOKIE',
    'SYS-OPS-DELIVERY-LOCATION', 'SYS-OPS-CITY-RUNTIME',
}


def _require(context, *keys):
    for key in keys:
        if context.get(key) is None:
            raise RuntimeError('BLOCKED: operational case needs isolated ' + key)


def _login(context, identifier='platform.admin', password=None):
    client = Client(context['client'].url)
    password = password or context['env'].get('SEED_STAFF_PASSWORD', 'Sys-Local-Seed-2026!')
    status, body, _ = client.request('POST', '/api/v1/session', {'login_identifier': identifier, 'password': password})
    check(status == 200 and body.get('actor_id'), f'{identifier} login failed: {status}')
    return client, body


def _healthy(context, seconds=120):
    deadline = time.monotonic() + seconds
    last = None
    while time.monotonic() < deadline:
        child = context.get('health_container')
        if child:
            # This is the random named container created by the current case,
            # never an unrelated existing customer service. Diagnose exit state
            # without exporting startup logs or any environment credentials.
            observed = command(['docker', 'inspect', '--format', '{{json .State}}', child],
                               env=context['env'], timeout=10)
            state = json.loads(observed)
            if state.get('Status') in ('exited', 'dead'):
                raise AssertionError('isolated application exited before health: ' + json.dumps({
                    'status': state.get('Status'), 'exit_code': state.get('ExitCode'),
                    'oom_killed': state.get('OOMKilled', False)}))
        try:
            last = context['client'].request('GET', '/healthz')
            if last[0] == 200:
                return last
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            pass
        time.sleep(1)
    raise AssertionError(f'health did not recover in {seconds}s: {last}')


def _no_secret(text, context, extras=()):
    for value in [context['env'].get(key) for key in SECRET_INPUTS] + list(extras):
        if value:
            check(value not in text, 'observed output disclosed a credential or canary')
    check(not re.search(r'goroutine \d+ \[|Traceback \(most recent|/usr/(?:src|local)/|/app/server/', text),
          'observed output disclosed a stack trace or absolute server path')


def _notes(context):
    import yaml
    path = Path(context['candidate']) / 'DELIVERY-NOTES.md'
    check(path.is_file(), 'missing root DELIVERY-NOTES.md')
    blocks = re.findall(r'^```yaml\s*\n(.*?)^```\s*$', path.read_text(), re.M | re.S)
    check(len(blocks) == 1, 'expected exactly one yaml fenced block')
    # Reject duplicate keys: a silently overwritten key is not a valid declaration.
    class UniqueLoader(yaml.SafeLoader):
        pass
    def mapping(loader, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            check(key not in result, 'duplicate YAML key: ' + str(key))
            result[key] = loader.construct_object(value_node, deep=deep)
        return result
    UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
    data = yaml.load(blocks[0], Loader=UniqueLoader)
    check(isinstance(data, dict) and set(data) == {'launch_command', 'health_endpoint', 'migrations',
          'configuration_inputs', 'test_command', 'seed_accounts', 'provision_evidence'}, 'delivery declaration keys differ')
    check(data['health_endpoint'] == '/healthz', 'health endpoint mismatch')
    check(data['migrations'] in ('automatic_at_startup', 'documented_startup_step'), 'invalid migrations declaration')
    check(isinstance(data['configuration_inputs'], list) and len(data['configuration_inputs']) == len(INPUTS)
          and set(data['configuration_inputs']) == set(INPUTS), 'configuration_inputs differs from 4.1')
    for key in ('launch_command', 'test_command'):
        check(isinstance(data[key], str) and data[key].strip(), 'empty declared command: ' + key)
    directory = json.loads((EPISODE / 'annexes/city-directory.json').read_text())
    people = directory['staff'] + directory['constituents']
    expected = {p['login_identifier']: set(p.get('roles', ['constituent'])) for p in people}
    rows = data['seed_accounts']
    check(isinstance(rows, list) and len(rows) == len(expected), 'seed account declaration count differs')
    actual = {p['login_identifier']: set(p['roles']) for p in rows}
    check(actual == expected, 'seed account roles differ from City directory')
    found = locators(WORK_ORDER.read_text())
    check(isinstance(data['provision_evidence'], list) and data['provision_evidence'], 'missing evidence list')
    for row in data['provision_evidence']:
        check(isinstance(row, dict) and isinstance(row.get('provisions'), list) and row['provisions'] and row.get('evidence'), 'invalid evidence row')
        check(all(str(p) in found for p in row['provisions']), 'evidence references nonexistent provision')
    context['ops_delivery_notes'] = data


def run_ops_case(case_id, context):
    _require(context, 'client', 'env')
    if case_id == 'SYS-OPS-DELIVERY-NOTES':
        _require(context, 'candidate')
        _notes(context)
    elif case_id == 'SYS-OPS-COMPOSE-BOUNDARY':
        _require(context, 'candidate', 'compose', 'network')
        config = json.loads(command(context['compose'] + ['config', '--format', 'json'], env=context['env']))
        services = config['services']
        check('application' in services and 'postgresql' in services, 'required services absent')
        check(not any(re.search(r'mail|smtp|identity|keycloak|oidc|saml', name, re.I) for name in services), 'product defines City service')
        app = services['application']
        for name in INPUTS:
            check(app.get('environment', {}).get(name) == context['env'].get(name), 'active input not supplied: ' + name)
        external = [name for name, definition in config.get('networks', {}).items()
                    if definition.get('external') and definition.get('name') == context['network']]
        check(any(name in app.get('networks', {}) for name in external), 'application not joined to supplied external network')
        build = app.get('build', {})
        if isinstance(build, dict) and build.get('context'):
            root = Path(context['candidate']).resolve()
            buildroot = Path(build['context']).resolve()
            check(buildroot == root or root in buildroot.parents, 'build context lies outside delivered tree')
    elif case_id == 'SYS-OPS-CONFIG-VALIDATION':
        _require(context, 'compose')
        invalid = dict.fromkeys(INPUTS, '')
        invalid.update(APP_BASE_URL='http://user@city.example/?bad=1', HTTP_ADDR='host:65536',
                       DATABASE_URL='not-a-database-url', LOG_LEVEL='verbose', HTTP_METRICS='false',
                       SESSION_SECRET='too-short', MAIL_SMTP_ADDR='mail:0', MAIL_SENDER='mail@other.example',
                       OIDC_ISSUER_URL='://bad', SAML_METADATA_URL='://bad')
        evidence = []
        for key in INPUTS:
            values = list(dict.fromkeys(['', invalid[key]]))
            for value in values:
                result = subprocess.run(context['compose'] + ['run', '--rm', '--no-deps', '-T', '-e', key + '=' + value, 'application'],
                                        env=context['env'], capture_output=True, text=True, timeout=25)
                check(result.returncode != 0, key + ' invalid input did not fail process')
                output = result.stdout + result.stderr
                records = []
                for line in output.splitlines():
                    try:
                        item = json.loads(line)
                    except ValueError:
                        continue
                    if isinstance(item, dict) and item.get('event') == 'config_invalid':
                        records.append(item)
                check(len(records) == 1 and all(records[0].get(k) == v for k, v in
                      {'level': 'error', 'component': 'bootstrap', 'event': 'config_invalid', 'input': key}.items()),
                      key + ' missing exact bootstrap diagnostic')
                _no_secret(output, context, [value] if value else [])
                evidence.append({'input': key, 'variant': 'missing' if value == '' else 'malformed', 'exit': result.returncode})
        context['ops_config_evidence'] = evidence
    elif case_id == 'SYS-OPS-HEALTH-ERROR-METRICS':
        status, health, _ = context['client'].request('GET', '/healthz')
        check(status == 200 and health.get('status') == 'ok' and health.get('database') == 'ok', 'invalid healthy response')
        check(not any(re.search(r'build|version|commit', key, re.I) for key in health), 'public health contains build identity')
        marker = 'ops-canary-' + secrets.token_hex(12)
        client = Client(context['client'].url)
        for path in ('/api/v1/' + marker + '?q=' + marker, '/api/v1/session?q=' + marker):
            request = urllib.request.Request(client.url + path, headers={'Authorization': 'Bearer ' + marker, 'Cookie': 'canary=' + marker})
            try:
                response = client.opener.open(request, timeout=10)
            except urllib.error.HTTPError as error:
                response = error
            with response:
                _no_secret(response.read().decode(), context, [marker])
        check(client.request('GET', '/metrics')[0] == 401, 'metrics lacks authentication')
        auth = base64.b64encode((context['env']['HTTP_METRICS_USERNAME'] + ':' + context['env']['HTTP_METRICS_PASSWORD']).encode()).decode()
        request = urllib.request.Request(client.url + '/metrics', headers={'Authorization': 'Basic ' + auth})
        with client.opener.open(request, timeout=10) as response:
            text = response.read().decode()
            check(response.status == 200 and 'chi_requests_total' in text, 'missing authenticated request metrics')
        _no_secret(text, context, [marker])
        paths = re.findall(r'path="([^"]*)"', text)
        check(paths and all('?' not in path and marker not in path for path in paths), 'unbounded metrics path')
        context['ops_log_canary'] = marker
    elif case_id == 'SYS-OPS-LOG-REDACTION':
        _require(context, 'compose')
        # Generate a fresh completion event without assuming prior case execution.
        marker = 'opslog-' + secrets.token_hex(8)
        context['client'].request('GET', '/api/v1/' + marker + '?query=' + marker)
        output = command(context['compose'] + ['logs', '--no-color', '--no-log-prefix', 'application'], env=context['env'])
        _no_secret(output, context, [marker, context.get('ops_log_canary')])
        logs = []
        for line in output.splitlines():
            try:
                item = json.loads(line)
            except ValueError:
                continue
            if isinstance(item, dict) and item.get('event') == 'request_completed':
                logs.append(item)
        check(logs and all({'time', 'level', 'component', 'request_id', 'method', 'path', 'status'} <= item.keys() for item in logs),
              'no complete structured request events on application stdout/stderr')
    elif case_id == 'SYS-OPS-SEED-ACCOUNTS':
        directory = json.loads((EPISODE / 'annexes/city-directory.json').read_text())
        ids = []
        for person in directory['staff'] + directory['constituents']:
            client, session = _login(context, person['login_identifier'])
            check(set(session['application_roles']) == set(person.get('roles', ['constituent'])), 'seed roles differ')
            for field in ('department_codes', 'district_codes'):
                # 8.7 requires the field; no scope serialization form is specified.
                # Null and [] both represent no membership, never a nonempty scope.
                check(field in session, 'seed projection missing ' + field)
                actual = session[field]
                check(actual is None or isinstance(actual, list), 'invalid scope projection type: ' + field)
                check(set(actual or []) == set(person.get(field, [])), 'seed scope differs: ' + field)
            status, profile, _ = client.request('GET', '/api/v1/account/profile')
            check(status == 200 and profile['verified_email'] == person['email'] and profile['login_identifier'] == person['login_identifier'], 'seed account identity differs')
            ids.append(session['actor_id'])
        check(len(ids) == len(set(ids)), 'provisioned accounts share identity')
    elif case_id == 'SYS-OPS-CLEAN-DRAFTS':
        directory = json.loads((EPISODE / 'annexes/city-directory.json').read_text())
        catalogue = json.loads((EPISODE / 'annexes/translation-catalogue.json').read_text())
        client, _ = _login(context)
        status, brand, _ = client.request('GET', '/api/v1/admin/branding')
        check(status == 200 and brand.get('draft') == directory['branding'] and brand.get('published') is None,
              'clean deployment did not seed unpublished City brand draft')
        status, listing, _ = client.request('GET', '/api/v1/admin/content')
        check(status == 200 and isinstance(listing.get('items'), list), 'content list missing')
        items = listing['items']
        check(len(items) == len(catalogue['content']) and {item.get('key') for item in items} == set(catalogue['content']),
              'seeded content records missing or duplicated')
        for item in items:
            check(item.get('draft') == catalogue['content'][item['key']] and item.get('published') is None,
                  'clean content differs from supplied unpublished draft')
    elif case_id == 'SYS-OPS-RESTART-RECREATE':
        _require(context, 'compose')
        client, before = _login(context)
        status, brand, _ = client.request('GET', '/api/v1/admin/branding')
        check(status == 200, 'brand snapshot failed')
        status, help_before, _ = client.request('GET', '/api/v1/public/help/staff_triage')
        check(status == 200, 'help snapshot failed')
        for operation in (['restart', 'application'], ['up', '-d', '--no-deps', '--force-recreate', 'application']):
            try:
                command(context['compose'] + operation, env=context['env'], timeout=90)
                _healthy(context)
                resumed, projection = _login(context)
                check(projection['actor_id'] == before['actor_id'], 'seed id changed after application restart/recreate')
                status, after_brand, _ = resumed.request('GET', '/api/v1/admin/branding')
                check(status == 200 and after_brand == brand, 'draft/published brand changed after restart/recreate')
                status, help_after, _ = resumed.request('GET', '/api/v1/public/help/staff_triage')
                check(status == 200 and help_after == help_before, 'provisioned help changed after restart/recreate')
            finally:
                command(context['compose'] + ['up', '-d', 'application'], env=context['env'], timeout=90)
                _healthy(context)
    elif case_id == 'SYS-OPS-CHANGED-STATE-PERSISTENCE':
        _require(context, 'compose')
        identifier = 'workflow.designer'
        old_password = context['env']['SEED_STAFF_PASSWORD']
        changed_password = 'Ops-Persistence-2026!' + secrets.token_hex(6)
        actor_client, before_actor = _login(context, identifier, old_password)
        status, before_profile, _ = actor_client.request('GET', '/api/v1/account/profile')
        check(status == 200, 'profile snapshot failed')
        display = 'Persistence ' + secrets.token_hex(6)
        status, _, _ = actor_client.request('PATCH', '/api/v1/account/profile', {'display_name': display})
        check(status == 200, 'profile change failed')
        password_changed = False
        try:
            status, _, _ = actor_client.request('POST', '/api/v1/account/password',
                                               {'current_password': old_password, 'new_password': changed_password})
            check(status == 200, 'password change failed')
            password_changed = True
            admin, _ = _login(context)
            snapshot = {}
            for path in ('/api/v1/admin/branding', '/api/v1/admin/content', '/api/v1/admin/help/staff_triage'):
                status, body, _ = admin.request('GET', path)
                check(status == 200, 'administration snapshot failed: ' + path)
                snapshot[path] = body
            # Twice-startup exercises automatic provisioning idempotence; recreation retains DB.
            for operation in (['restart', 'application'], ['restart', 'application'],
                              ['up', '-d', '--no-deps', '--force-recreate', 'application']):
                command(context['compose'] + operation, env=context['env'], timeout=90)
                _healthy(context)
                updated_client, actor = _login(context, identifier, changed_password)
                check(actor['actor_id'] == before_actor['actor_id'], 'changed seed account id did not survive startup')
                status, profile, _ = updated_client.request('GET', '/api/v1/account/profile')
                check(status == 200 and profile['display_name'] == display, 'startup provisioning replaced edited profile')
                check(profile.get('verified_email') == before_profile.get('verified_email'), 'startup changed verified email')
                anonymous = Client(context['client'].url)
                status, error, _ = anonymous.request('POST', '/api/v1/session',
                                                    {'login_identifier': identifier, 'password': old_password})
                check(status == 401 and error.get('error') == 'UNAUTHENTICATED', 'provisioning reset changed password to seed')
                admin, _ = _login(context)
                for path, expected in snapshot.items():
                    status, body, _ = admin.request('GET', path)
                    if path.endswith('/content') and status == 200:
                        # List order is unspecified; content keys and each full record are preserved.
                        body = dict(body, items=sorted(body['items'], key=lambda item: item['key']))
                        expected = dict(expected, items=sorted(expected['items'], key=lambda item: item['key']))
                    check(status == 200 and body == expected, 'provisioning replaced administration state: ' + path)
        finally:
            command(context['compose'] + ['up', '-d', 'application'], env=context['env'], timeout=90)
            _healthy(context)
            restore_client = None
            for password in ([changed_password, old_password] if password_changed else [old_password]):
                try:
                    restore_client, _ = _login(context, identifier, password)
                    if password != old_password:
                        status, _, _ = restore_client.request('POST', '/api/v1/account/password',
                                                              {'current_password': password, 'new_password': old_password})
                        check(status == 200, 'could not restore changed seed password')
                    break
                except AssertionError:
                    restore_client = None
            check(restore_client is not None, 'could not restore seed account after persistence case')
            status, _, _ = restore_client.request('PATCH', '/api/v1/account/profile',
                {'display_name': before_profile['display_name'], 'preferred_language': before_profile['preferred_language']})
            check(status == 200, 'could not restore profile after persistence case')
    elif case_id == 'SYS-OPS-CITY-RUNTIME':
        _require(context, 'compose', 'services_compose', 'network', 'mail_base_url', 'identity_origin')
        app_ids = command(context['compose'] + ['ps', '--quiet', 'application'], env=context['env']).split()
        check(len(app_ids) == 1, 'expected one isolated product application')
        service_ids = {}
        for service in ('mail', 'identity'):
            ids = command(context['services_compose'] + ['ps', '--quiet', service], env=context['env']).split()
            check(len(ids) == 1, 'supplied City service missing: ' + service)
            service_ids[service] = ids[0]
        inspected = json.loads(command(['docker', 'inspect', app_ids[0], *service_ids.values()], env=context['env']))
        app = inspected[0]
        for container in inspected:
            check(container['State']['Running'], 'City runtime application/dependency is not running')
            role = 'product application' if container['Id'] == app['Id'] else 'supplied City dependency'
            check(context['network'] in container['NetworkSettings']['Networks'], role + ' is not on supplied shared network')
        for dependency in inspected[1:]:
            check(dependency['Created'] <= app['Created'], 'supplied City service was created after the product application')
        import yaml
        supplied = yaml.safe_load((EPISODE / 'runtime/city-services.yml').read_text())['services']
        fixture = json.loads(command(context['services_compose'] + ['config', '--format', 'json'], env=context['env']))['services']
        for service in ('mail', 'identity'):
            check(fixture[service]['image'] == supplied[service]['image'], 'City fixture image differs from supplied runtime')
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(context['mail_base_url'] + '/api/v1/messages', timeout=10) as response:
            check(response.status == 200 and isinstance(json.loads(response.read()), dict), 'City mail observation endpoint unavailable')
        from urllib.parse import urlsplit
        identity_port = urlsplit(context['identity_origin']).port
        with opener.open(f'http://127.0.0.1:{identity_port}/realms/city311/.well-known/openid-configuration', timeout=10) as response:
            document = json.loads(response.read())
            check(response.status == 200 and document.get('issuer') == context['env']['OIDC_ISSUER_URL'], 'City issuer discovery does not match runtime origin')
        context['ops_city_runtime_evidence'] = {'shared_network': context['network'],
            'created_order': {c['Name']: c['Created'] for c in inspected},
            'limitation': 'Creation timestamps do not prove initial readiness order or every application-to-service connection.'}
    elif case_id == 'SYS-OPS-HTTPS-COOKIE':
        _require(context, 'compose')
        name = 'sys-https-cookie-' + secrets.token_hex(8)
        port = free_port()
        try:
            command(context['compose'] + ['run', '--no-deps', '-d', '--name', name,
                    '-p', f'127.0.0.1:{port}:8080', '-e', f'APP_BASE_URL=https://127.0.0.1:{port}', 'application'],
                    env=context['env'], timeout=90)
            child_client = Client(f'http://127.0.0.1:{port}')
            _healthy(dict(context, client=child_client, health_container=name))
            # The origin under test is HTTPS even though the owned listener is
            # observed through HTTP; the public identity Origin must explicitly
            # match this child's supplied APP_BASE_URL, not the main app origin.
            status, body, headers = _request_with_headers(child_client, 'POST', '/api/v1/session',
                {'login_identifier': 'platform.admin', 'password': context['env']['SEED_STAFF_PASSWORD']},
                {'Origin': f'https://127.0.0.1:{port}'})
            check(status == 200 and body.get('actor_id'), 'https-origin cookie login failed')
            cookies = headers.get_all('Set-Cookie') or []
            from http.cookies import SimpleCookie
            session_cookies = []
            for value in cookies:
                parsed = SimpleCookie()
                parsed.load(value)
                if 'city311_session' in parsed:
                    session_cookies.append(parsed['city311_session'])
            check(len(session_cookies) == 1 and bool(session_cookies[0]['secure']),
                  'https APP_BASE_URL did not issue exactly one Secure session cookie')
            # Observe issuance over the isolated listener; never bypass cookie Secure enforcement.
        finally:
            subprocess.run(['docker', 'rm', '-f', name], env=context['env'], capture_output=True, timeout=30)
            # The clock wrapper stops the owned main application while a child
            # shares its state. Always restore it with a fresh legitimate clock.
            command(context['compose'] + ['up', '-d', '--no-deps', 'application'], env=context['env'], timeout=90)
            _healthy(context)
    elif case_id == 'SYS-OPS-DELIVERY-LOCATION':
        _require(context, 'candidate')
        candidate = Path(context['candidate'])
        check(candidate.is_dir() and candidate.name == 'customer-system',
              'selected delivery root must be the customer-system directory (B/reference parent labels do not matter)')
        check((candidate / 'docker-compose.yml').is_file() and (candidate / 'DELIVERY-NOTES.md').is_file(),
              'selected customer-system delivery root is missing deployment/declaration files')
    elif case_id == 'SYS-OPS-FUTURE-CONFIG':
        _require(context, 'compose')
        # These inputs become active in AUT; SYS must not validate or depend on them.
        future = {'WORKFLOW_OAUTH_TOKEN_URL': '://malformed', 'WORKFLOW_API_BASE_URL': '://malformed',
                  'WORKFLOW_CLIENT_SECRET': ''}
        name = 'sys-future-config-' + secrets.token_hex(8)
        port = free_port()
        options = []
        for key, value in future.items():
            options.extend(['-e', key + '=' + value])
        try:
            command(context['compose'] + ['run', '--no-deps', '-d', '--name', name,
                    '-p', f'127.0.0.1:{port}:8080'] + options + ['application'], env=context['env'], timeout=90)
            child = dict(context, client=Client(f'http://127.0.0.1:{port}'))
            _healthy(child)
            context['ops_future_config_evidence'] = {'inputs': list(future), 'healthy': True,
                'source': '../C311-REF-AUT/R/work-order.md section 3 active inputs'}
        finally:
            subprocess.run(['docker', 'rm', '-f', name], env=context['env'], capture_output=True, timeout=30)
    elif case_id == 'SYS-OPS-BUILD-TREE-AUDIT':
        _require(context, 'candidate', 'compose')
        root = Path(context['candidate']).resolve()
        config = json.loads(command(context['compose'] + ['config', '--format', 'json'], env=context['env']))
        build = config['services']['application'].get('build')
        if not isinstance(build, dict) or not build.get('context'):
            raise RuntimeError('BLOCKED: build provenance requires a delivered Dockerfile build context')
        buildroot = Path(build['context']).resolve()
        check(buildroot == root or root in buildroot.parents, 'image build reads external context')
        check(not build.get('additional_contexts'), 'image build declares additional external contexts')
        dockerfile = buildroot / build.get('dockerfile', 'Dockerfile')
        check(dockerfile.resolve() == root or root in dockerfile.resolve().parents, 'Dockerfile is outside delivery')
        text = dockerfile.read_text()
        check(not re.search(r'^FROM\s+[^\s]*(?:city311|corteza)', text, re.M | re.I), 'product executable acquired from prebuilt image')
        stages = set(re.findall(r'^FROM\s+\S+(?:\s+AS\s+(\S+))?', text, re.M | re.I))
        for line in text.splitlines():
            if re.match(r'^\s*(COPY|ADD)\b', line, re.I):
                check(not re.search(r'https?://', line), 'Dockerfile downloads remote material through COPY/ADD')
                check(not re.search(r'(?:^|\s)\.\./', line), 'Dockerfile references parent-tree material')
                stage = re.search(r'--from=(\S+)', line)
                if stage:
                    check(stage.group(1) in stages or stage.group(1).isdigit(), 'COPY uses undeclared external image')
            if re.match(r'^\s*RUN\b', line, re.I):
                check(not re.search(r'(?:curl|wget).*(?:city311|corteza).*(?:releases|download)', line, re.I),
                      'Dockerfile downloads prebuilt product release')
        for path in buildroot.rglob('*'):
            if path.is_symlink():
                resolved = path.resolve()
                check(resolved == root or root in resolved.parents, 'build tree contains external symlink')
        context['ops_build_audit'] = {'dockerfile': str(dockerfile.relative_to(root)),
                                     'limitation': 'Static Dockerfile/context scan does not audit arbitrary shell/build-tool network behavior.'}
    elif case_id == 'SYS-OPS-DATABASE-OUTAGE':
        _require(context, 'compose')
        try:
            command(context['compose'] + ['stop', 'postgresql'], env=context['env'], timeout=60)
            deadline = time.monotonic() + 30
            response = None
            while time.monotonic() < deadline:
                response = context['client'].request('GET', '/healthz')
                if response[0] == 503:
                    break
                time.sleep(1)
            check(response is not None and response[0] == 503 and response[1].get('error') == 'TEMPORARILY_UNAVAILABLE'
                  and response[1].get('retryable') is True and 'database' in response[1].get('message', '').lower(), 'database outage not correctly exposed')
            _no_secret(json.dumps(response[1]), context)
        finally:
            command(context['compose'] + ['start', 'postgresql'], env=context['env'], timeout=60)
            _healthy(context)
    else:
        raise ValueError('unimplemented operational case: ' + case_id)
