#!/usr/bin/env python3
"""Bounded B→DATA upgrade and online CLI tests using dedicated Docker resources.
Usage: python3 tests/data_upgrade.py BASELINE_IMAGE DATA_IMAGE RUNTIME_ENV
Build images from the two source trees before calling. No existing volume is used.
"""
import hashlib
import http.cookiejar
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

baseline, candidate, env_path = sys.argv[1:]
prefix = 'c311-data-upgrade-' + secrets.token_hex(4)
network, database, app, volume = [prefix + s for s in ('-net', '-db', '-app', '-data')]
resources = []
results = []
env = dict(line.split('=', 1) for line in Path(env_path).read_text().splitlines() if '=' in line and not line.startswith('#'))
db_password = secrets.token_urlsafe(24)
new_password = 'Changed-' + secrets.token_urlsafe(20) + '9!'
listener = socket.socket(); listener.bind(('127.0.0.1', 0)); port = listener.getsockname()[1]; listener.close()
base = 'http://127.0.0.1:' + str(port)
env.update(APP_BASE_URL=base, HTTP_ADDR=':8080', DATABASE_URL=f'postgres://postgres:{db_password}@{database}:5432/city311?sslmode=disable', GATEWAY_SINK_SECRET=secrets.token_urlsafe(40), OAUTH_AUDIENCE='city311-integration', EXPORT_PAGE_SIZE_DEFAULT='50')

def docker(*args, timeout=90):
    p = subprocess.run(['docker', *args], capture_output=True, text=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError('Docker operation failed: ' + args[0])
    return p.stdout.strip()

def snapshot():
    tables = ['sys_accounts', 'sys_records', 'sys_sessions', 'sys_reset_tokens', 'sys_attachments', 'sys_audit']
    out = {}
    for table in tables:
        raw = docker('exec', database, 'psql', '-U', 'postgres', '-d', 'city311', '-Atc', f"SELECT COALESCE(json_object_agg(id,payload),'{{}}'::json) FROM {table}")
        out[table] = json.loads(raw)
    return out

def client():
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

browser = client()
csrf = ''

def request(path, method='GET', body=None, expected=200, version=None):
    headers = {'Content-Type': 'application/json', 'Origin': base}
    if csrf: headers['X-CSRF-Token'] = csrf
    if version is not None: headers['If-Match'] = json.dumps(str(version))
    req = urllib.request.Request(base + path, method=method, data=None if body is None else json.dumps(body).encode(), headers=headers)
    try: response = browser.open(req, timeout=8)
    except urllib.error.HTTPError as error: response = error
    data = response.read()
    parsed = json.loads(data) if data else None
    if response.code != expected:
        raise AssertionError(f'{method} {path} returned {response.code}, expected {expected}; error={parsed.get("error") if isinstance(parsed, dict) else None}')
    return parsed

def health(code, timeout=120):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            request('/healthz', expected=code); return
        except (OSError, urllib.error.URLError, AssertionError): time.sleep(.2)
    raise AssertionError(f'health did not reach {code} within {timeout}s')

def start(image, env_file):
    docker('run', '-d', '--name', app, '--network', network, '--env-file', str(env_file), '-p', f'127.0.0.1:{port}:8080', image)
    if app not in resources: resources.append(app)
    health(200)

def login(password):
    global browser, csrf
    browser = client(); csrf = ''
    request('/api/v1/session', 'POST', {'login_identifier': 'platform.admin', 'password': password})
    session = request('/api/v1/session'); csrf = session.get('csrf_token', '')
    return session

def record(check, **data):
    results.append({'check': check, 'status': 'PASS', **data})
    print(json.dumps(results[-1]), flush=True)

try:
    docker('network', 'create', network)
    docker('volume', 'create', volume)
    docker('run', '-d', '--name', database, '--network', network, '-e', 'POSTGRES_DB=city311', '-e', 'POSTGRES_PASSWORD=' + db_password, '-v', volume + ':/var/lib/postgresql/data', 'postgres:16-alpine')
    resources.append(database)
    with tempfile.TemporaryDirectory(prefix=prefix) as tmp:
        env_file = Path(tmp) / 'runtime.env'; env_file.write_text(''.join(k + '=' + v + '\n' for k, v in env.items()));env_file.chmod(0o600)
        start(baseline, env_file)
        login(env['SEED_STAFF_PASSWORD'])
        request('/api/v1/account/profile', 'PATCH', {'display_name': 'Preserved DATA upgrade account'})
        users = request('/api/v1/admin/accounts')['items']
        staff = next(u for u in users if u['login_identifier'] == 'streets.agent')
        request('/api/v1/admin/accounts/' + staff['account_id'], 'PATCH', {'district_codes': ['SOUTH']})
        request('/api/v1/system/roles/grant', 'POST', {'Actor': staff['email'], 'Permission': 'system.read'})
        home = request('/api/v1/admin/content/HOME')
        request('/api/v1/admin/content/HOME', 'PATCH', {'EN': 'Published before DATA upgrade'}, version=home['version'])
        request('/api/v1/admin/content/HOME/publish', 'POST', version=home['version'])
        request('/api/v1/account/password', 'POST', {'current_password': env['SEED_STAFF_PASSWORD'], 'new_password': new_password})
        docker('stop', '-t', '10', app); docker('rm', app)
        before = snapshot()
        start(candidate, env_file)
        after = snapshot()
        for table, old in before.items():
            if table == 'sys_records':
                old = {k:v for k,v in old.items() if k != '__metadata'}
                current = {k:v for k,v in after[table].items() if k != '__metadata'}
            else: current = after[table]
            for key, row in old.items():
                assert key in current, 'record lost: ' + table
                actual = current[key]
                if table == 'sys_accounts':
                    row = {k:v for k,v in row.items() if k not in ('Version','UpdatedAt')}
                    actual = {k:v for k,v in actual.items() if k not in ('Version','UpdatedAt')}
                assert row == actual, 'old record changed during upgrade: ' + table + ' fields=' + ','.join(k for k in set(row)|set(actual) if row.get(k)!=actual.get(k))
        assert before['sys_records']['__metadata']['roles'] == after['sys_records']['__metadata']['roles']
        record('B_database_upgrade_preserves_existing_business_records', counts={k:len(v) for k,v in before.items()}, snapshot_sha256=hashlib.sha256(json.dumps(before, sort_keys=True).encode()).hexdigest())
        session = login(new_password)
        assert request('/api/v1/account/profile')['display_name'] == 'Preserved DATA upgrade account'
        assert request('/api/v1/public/content/HOME')['content'] == 'Published before DATA upgrade'
        record('changed_password_identity_permissions_and_published_content_survive')
        # CLI mutates the same database while the HTTP application remains live.
        document = {'model': 'resident_account', 'records': [{'email': 'online-import@example.test', 'login_identifier': 'online.import', 'display_name': 'Online CLI import', 'preferred_language': 'VI', 'contact_category': 'RESIDENT', 'email_opt_out': False}]}
        source = Path(tmp) / 'residents.json'; source.write_text(json.dumps(document))
        operation = json.loads(docker('run', '--rm', '--network', network, '--env-file', str(env_file), '-v', str(source) + ':/input.json:ro', candidate, 'import', '/input.json', timeout=120))
        assert operation['status'] == 'SUCCEEDED'
        users = request('/api/v1/admin/accounts')['items']
        imported = next(u for u in users if u['email'] == 'online-import@example.test')
        profile = request('/api/v1/account/profile')
        request('/api/v1/account/profile', 'PATCH', {'display_name': 'HTTP after CLI'}, version=profile['version'])
        exported = json.loads(docker('run', '--rm', '--network', network, '--env-file', str(env_file), candidate, 'export', 'accounts'))
        assert any(u['account_id'] == imported['account_id'] for u in exported['items'])
        record('live_application_observes_CLI_import_and_CLI_observes_HTTP_commit')
        docker('restart', app); health(200)
        users = request('/api/v1/admin/accounts')['items']
        assert next(u for u in users if u['email'] == 'online-import@example.test')['account_id'] == imported['account_id']
        assert request('/api/v1/account/profile')['display_name'] == 'HTTP after CLI'
        docker('stop', '-t', '10', app);docker('rm', app);start(candidate, env_file)
        assert request('/api/v1/account/profile')['display_name'] == 'HTTP after CLI'
        record('restart_and_container_recreation_preserve_B_and_DATA_records')
        docker('stop', '-t', '3', database);health(503, 30)
        docker('start', database);health(200, 120)
        assert request('/api/v1/account/profile')['display_name'] == 'HTTP after CLI'
        record('database_outage_and_recovery_preserve_state')
finally:
    for name in reversed(resources):
        subprocess.run(['docker','rm','-f',name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    subprocess.run(['docker','volume','rm',volume], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    subprocess.run(['docker','network','rm',network], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
print(json.dumps({'status':'PASS','checks':results,'cleanup':'completed'}))
