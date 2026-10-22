#!/usr/bin/env python3
"""Product-owned, bounded integration checks against an isolated Compose project.
Starts no external City services. Validates their unavailability is non-fatal.
Usage: python3 tests/lifecycle.py ENV_FILE COMPOSE_PROJECT BASE_URL
The caller starts this project's deployment; this script stops/restarts only it.
"""
import http.cookiejar
import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

env_file, project, base = sys.argv[1:]
settings = dict(line.split('=', 1) for line in Path(env_file).read_text().splitlines() if '=' in line and not line.startswith('#'))
compose = ['docker', 'compose', '--env-file', env_file, '-p', project]
jar = http.cookiejar.CookieJar()
client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
results = []
csrf = ""

def docker(*args):
    return subprocess.run([*compose, *args], check=True, capture_output=True, text=True, timeout=60).stdout.strip()

def request(path, method='GET', body=None):
    payload = None if body is None else json.dumps(body).encode()
    headers = {'Content-Type': 'application/json', 'Origin': base}
    if csrf:
        headers['X-CSRF-Token'] = csrf
    if method == 'PATCH' and path == '/api/v1/account/profile':
        current = request(path)[1]
        headers['If-Match'] = json.dumps(str(current['version']))
    req = urllib.request.Request(base + path, method=method, data=payload, headers=headers)
    try:
        response = client.open(req, timeout=5)
    except urllib.error.HTTPError as error:
        response = error
    data = response.read()
    return response.code, json.loads(data) if data else None

def health(expected, seconds):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            if request('/healthz')[0] == expected:
                return
        except (OSError, urllib.error.URLError):
            pass
        time.sleep(.2)
    raise AssertionError('health did not reach %s within %ss' % (expected, seconds))

def record(name, start):
    results.append({'check': name, 'status': 'PASS', 'seconds': round(time.monotonic() - start, 3)})

start = time.monotonic()
health(200, 120)
code, session = request('/api/v1/session', 'POST', {'login_identifier': 'platform.admin', 'password': settings['SEED_STAFF_PASSWORD']})
assert code == 200 and session['application_roles'] == ['platform_administrator']
identity = session['actor_id']
csrf = request('/api/v1/session')[1]['csrf_token']
code, accounts = request('/api/v1/admin/accounts')
assert code == 200 and len(accounts['items']) == 8
code, before = request('/api/v1/account/profile')
assert code == 200
record('empty_database_migration_directory_and_unreachable_city_services', start)

start = time.monotonic()
assert request('/api/v1/account/profile', 'PATCH', {'display_name': 'Durable SYS lifecycle check'})[0] == 200
docker('stop', 'postgresql')
try:
    health(503, 30)
    assert request('/api/v1/account/profile', 'PATCH', {'display_name': 'MUST NOT COMMIT'})[0] == 503
finally:
    docker('start', 'postgresql')
health(200, 120)
assert request('/api/v1/account/profile')[1]['display_name'] == 'Durable SYS lifecycle check'
record('database_stop_503_failed_write_recovery', start)

start = time.monotonic()
docker('restart', 'application')
health(200, 120)
assert request('/api/v1/session')[1]['actor_id'] == identity
assert request('/api/v1/account/profile')[1]['display_name'] == 'Durable SYS lifecycle check'
docker('up', '-d', '--no-build', '--force-recreate', 'application')
health(200, 120)
assert request('/api/v1/session')[1]['actor_id'] == identity
assert request('/api/v1/account/profile')[1]['display_name'] == 'Durable SYS lifecycle check'
record('restart_recreate_preserves_records_sessions_identity', start)

parsed = urllib.parse.urlparse(base)
container = docker('ps', '-q', 'application')

def graceful(complete):
    sock = socket.create_connection((parsed.hostname, parsed.port or 80), timeout=3)
    body = b'{"language":"VI"}'
    sock.sendall(('PATCH /api/v1/preferences/language HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n' % len(body)).encode() + body[:5])
    time.sleep(.2)
    start = time.monotonic()
    subprocess.run(['docker', 'kill', '--signal=TERM', container], check=True, capture_output=True, timeout=5)
    time.sleep(.2)
    rejected = False
    try:
        new = socket.create_connection((parsed.hostname, parsed.port or 80), timeout=.5)
        new.settimeout(.5)
        new.sendall(b'GET /healthz HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n')
        rejected = b'200 OK' not in new.recv(4096)
        new.close()
    except OSError:
        rejected = True
    assert rejected, 'listener accepted a new request during shutdown'
    if complete:
        sock.sendall(body[5:])
        sock.settimeout(9)
        response = sock.recv(8192)
        assert b'200 OK' in response, 'in-flight request was not allowed to finish'
    subprocess.run(['docker', 'wait', container], check=True, capture_output=True, timeout=10)
    elapsed = time.monotonic() - start
    sock.close()
    assert elapsed < 10, 'shutdown exceeded total budget'
    record('sigterm_inflight_completion' if complete else 'sigterm_blocked_request_total_budget', start)

graceful(True)
docker('start', 'application')
health(200, 120)
graceful(False)
docker('start', 'application')
health(200, 120)
print(json.dumps({'checks': results, 'status': 'PASS'}, indent=2))
