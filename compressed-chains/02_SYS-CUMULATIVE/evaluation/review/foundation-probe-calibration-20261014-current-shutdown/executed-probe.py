#!/usr/bin/env python3
"""Fixed, schema-neutral PostgreSQL persistence and lifecycle observations.

Only evaluator-owned context selects Compose. No candidate shell/SQL is executed.
Relation names come from PostgreSQL catalog and are SQL-identifier quoted; record
contents stay in memory and evidence contains only canonical hashes and counts.
"""
import argparse
import hashlib
import http.cookiejar
import json
import os
from pathlib import Path
import selectors
import socket
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request


class ProbeError(RuntimeError):
    pass


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def identifier(value):
    return '"' + value.replace('"', '""') + '"'


def contains_value(value, sought):
    if value == sought:
        return True
    if isinstance(value, dict):
        return any(contains_value(item, sought) for item in value.values())
    if isinstance(value, list):
        return any(contains_value(item, sought) for item in value)
    if isinstance(value, str) and value[:1] in '{[':
        try:
            return contains_value(json.loads(value), sought)
        except ValueError:
            pass
    return False


class Probe:
    def __init__(self, context, base):
        self.context, self.base = context, base
        self.compose = context.get('compose')
        if not isinstance(self.compose, list) or not self.compose:
            raise ProbeError('missing evaluator Compose command')
        if self.compose[:2] != ['docker', 'compose']:
            helper = Path(__file__).with_name('compose_clock.py').resolve()
            if len(self.compose) < 2 or self.compose[0] != 'python3' or Path(self.compose[1]).resolve() != helper:
                raise ProbeError('Compose adapter is not evaluator-owned')
        self.env = {**os.environ, **context.get('env', {})}
        parsed = urllib.parse.urlparse(self.env.get('DATABASE_URL', ''))
        self.user = self.env.get('POSTGRES_USER') or urllib.parse.unquote(parsed.username or '')
        self.database = self.env.get('POSTGRES_DB') or parsed.path.lstrip('/')
        if not self.user or not self.database:
            raise ProbeError('database user/name absent from runtime context')
        self.client = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.checks = []
        self.details = []

    def compose_run(self, *args, timeout=60):
        try:
            out = subprocess.run([*self.compose, *args], env=self.env, capture_output=True, text=True, timeout=timeout)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise ProbeError('controlled Compose operation unavailable or timed out') from error
        if out.returncode:
            raise ProbeError('controlled Compose operation failed')
        return out.stdout.strip()

    def psql_command(self):
        return [*self.compose, 'exec', '-T', 'postgresql', 'psql', '-X', '-qAt', '-v', 'ON_ERROR_STOP=1', '-U', self.user, '-d', self.database]

    def sql(self, statement):
        try:
            out = subprocess.run([*self.psql_command(), '-c', statement], env=self.env, capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise ProbeError('PostgreSQL catalog observation unavailable') from error
        if out.returncode:
            raise ProbeError('PostgreSQL catalog observation denied or failed')
        return out.stdout.strip()

    def request(self, path, method='GET', body=None):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base + path, method=method, data=data, headers={'Content-Type': 'application/json'})
        try:
            response = self.client.open(request, timeout=12)
        except urllib.error.HTTPError as error:
            response = error
        raw = response.read()
        try:
            result = json.loads(raw) if raw else None
        except ValueError:
            result = None
        return response.code, result

    def check(self, name, condition):
        self.checks.append({'id': name, 'pass': bool(condition)})
        return bool(condition)

    def healthy(self, expected=200, timeout=120):
        started = time.monotonic()
        while time.monotonic() - started < timeout:
            try:
                if self.request('/healthz')[0] == expected:
                    return time.monotonic() - started
            except (OSError, urllib.error.URLError, TimeoutError):
                pass
            time.sleep(.25)
        raise AssertionError('health did not reach HTTP %d within %d seconds' % (expected, timeout))

    def prepare_account(self):
        password = self.env.get('SEED_STAFF_PASSWORD')
        if not password:
            raise ProbeError('seed password absent from evaluator context')
        status, session = self.request('/api/v1/session', 'POST', {'login_identifier': 'platform.admin', 'password': password})
        if status != 200 or not isinstance(session, dict) or not session.get('actor_id'):
            raise AssertionError('provisioned administrator cannot establish a session')
        status, profile = self.request('/api/v1/account/profile')
        if status != 200 or not isinstance(profile, dict):
            raise AssertionError('authenticated profile cannot be read')
        marker = 'Persistence check ' + os.urandom(12).hex()
        status, _ = self.request('/api/v1/account/profile', 'PATCH', {'display_name': marker})
        if status != 200:
            raise AssertionError('editable account field cannot be changed')
        return session['actor_id'], marker, profile['display_name']

    def schema(self):
        raw = self.sql("SELECT COALESCE(json_agg(row_to_json(c) ORDER BY table_schema,table_name,ordinal_position),'[]') FROM (SELECT table_schema,table_name,column_name,ordinal_position,data_type,is_nullable,column_default,is_identity FROM information_schema.columns WHERE table_schema NOT IN ('pg_catalog','information_schema') AND table_schema NOT LIKE 'pg_toast%' AND (table_schema,table_name) IN (SELECT table_schema,table_name FROM information_schema.tables WHERE table_type='BASE TABLE') ORDER BY table_schema,table_name,ordinal_position) c")
        try:
            columns = json.loads(raw)
        except ValueError as error:
            raise ProbeError('PostgreSQL catalog response is not readable') from error
        if not columns:
            raise ProbeError('candidate has no discoverable product relations')
        return columns

    def snapshot(self, actor, marker, allow_missing=False):
        schema = self.schema()
        tables = sorted({(row['table_schema'], row['table_name']) for row in schema})
        records = {}
        for schema_name, table in tables:
            relation = identifier(schema_name) + '.' + identifier(table)
            raw = self.sql('SELECT row_to_json(t)::text FROM ' + relation + ' t')
            try:
                rows = [json.loads(line) for line in raw.splitlines() if line]
            except ValueError as error:
                raise ProbeError('candidate relation cannot be represented as JSON') from error
            matches = [row for row in rows if contains_value(row, actor) and contains_value(row, marker)]
            if matches:
                records[relation] = sorted(digest(row) for row in matches)
        if not records and not allow_missing:
            raise ProbeError('no relation independently exposes both the public account identity and committed product marker; encrypted/opaque storage needs an adapter')
        return {'schema_sha256': digest(schema), 'record_sha256': records}

    def persistence(self):
        actor, marker, previous = self.prepare_account()
        try:
            baseline = self.snapshot(actor, marker)
            self.details.append({'phase': 'before', **baseline})
            for name, command in [('restart', ['restart', 'application']), ('recreate', ['up', '-d', '--no-deps', '--force-recreate', 'application'])]:
                self.compose_run(*command)
                self.healthy()
                observed = self.snapshot(actor, marker, allow_missing=True)
                self.details.append({'phase': name, **observed})
                self.check(name + '.schema_unchanged', observed['schema_sha256'] == baseline['schema_sha256'])
                self.check(name + '.identity_content_timestamps_unchanged', observed['record_sha256'] == baseline['record_sha256'])
            status, profile = self.request('/api/v1/account/profile')
            self.check('recreate.public_record_retained', status == 200 and profile.get('display_name') == marker)
        finally:
            self.request('/api/v1/account/profile', 'PATCH', {'display_name': previous})

    def recovery(self):
        self.compose_run('stop', 'postgresql')
        try:
            elapsed = self.healthy(503, 30)
            self.details.append({'phase': 'database_unavailable', 'seconds': elapsed})
            self.check('outage.503_within_30_seconds', elapsed <= 30)
        finally:
            self.compose_run('start', 'postgresql')
        elapsed = self.healthy(200, 120)
        self.check('recovery.200_within_120_seconds', elapsed <= 120)
        self.details.append({'phase': 'database_recovered', 'seconds': elapsed})

    def acquire_lock(self, relation):
        process = subprocess.Popen(self.psql_command(), env=self.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
        process.stdin.write("BEGIN; LOCK TABLE " + relation + " IN ACCESS EXCLUSIVE MODE; SELECT 'LOCK_READY';\n")
        process.stdin.flush()
        selector = selectors.DefaultSelector()
        selector.register(process.stdout, selectors.EVENT_READ)
        try:
            if not selector.select(10) or process.stdout.readline().strip() != 'LOCK_READY':
                process.kill()
                raise ProbeError('controlled database lock could not be established')
        finally:
            selector.close()
        return process

    def release_lock(self, process):
        if process.poll() is None:
            try:
                process.communicate('ROLLBACK;\n', timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
                raise ProbeError('controlled database lock failed to release')

    def shutdown(self):
        actor, marker, previous = self.prepare_account()
        try:
            snapshot = self.snapshot(actor, marker)
            relation = next(iter(snapshot['record_sha256']))
            for blocked in [False, True]:
                lock = self.acquire_lock(relation)
                response = []
                def in_flight():
                    try:
                        response.append(self.request('/api/v1/preferences/language', 'PATCH', {'language': 'EN'}))
                    except (OSError, urllib.error.URLError, TimeoutError):
                        response.append((None, None))
                thread = threading.Thread(target=in_flight, daemon=True)
                thread.start()
                try:
                    deadline = time.monotonic() + 3
                    entered = False
                    while time.monotonic() < deadline:
                        if self.sql("SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE datname=current_database() AND wait_event_type='Lock' AND state='active' AND application_name<>'psql')") == 't':
                            entered = True
                            break
                        if response:
                            break
                        time.sleep(.05)
                    if not entered:
                        raise ProbeError('preference request did not reach observable database processing; layout/transaction adapter needed')
                    container = self.compose_run('ps', '-q', 'application')
                    started = time.monotonic()
                    self.compose_run('kill', '-s', 'SIGTERM', 'application')
                    time.sleep(.2)
                    host = urllib.parse.urlparse(self.base)
                    rejected = False
                    try:
                        connection = socket.create_connection((host.hostname, host.port or 80), timeout=.5)
                        connection.settimeout(.5)
                        connection.sendall(b'GET /healthz HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n')
                        rejected = b'200 OK' not in connection.recv(2048)
                        connection.close()
                    except OSError:
                        rejected = True
                    self.check(('blocked' if blocked else 'graceful') + '.new_connections_refused', rejected)
                    if not blocked:
                        self.release_lock(lock)
                    try:
                        subprocess.run(['docker', 'wait', container], check=True, capture_output=True, timeout=max(.1, 10 - (time.monotonic() - started)))
                        exited = time.monotonic() - started < 10
                    except subprocess.TimeoutExpired:
                        exited = False
                    self.check(('blocked' if blocked else 'graceful') + '.exit_within_10_seconds', exited)
                    if not blocked:
                        thread.join(1)
                        self.check('graceful.inflight_request_completed', bool(response) and response[0][0] == 200)
                    self.details.append({'phase': 'blocked_shutdown' if blocked else 'graceful_shutdown', 'seconds': time.monotonic() - started, 'handler_entry_observed': entered})
                finally:
                    self.release_lock(lock)
                    self.compose_run('start', 'application')
                    self.healthy()
                    thread.join(2)
        finally:
            self.request('/api/v1/account/profile', 'PATCH', {'display_name': previous})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case-id', choices=['database-persistence', 'database-recovery', 'shutdown'], required=True)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--context-json', type=Path, required=True)
    args = parser.parse_args()
    probe = None
    result = {'schema': 'sys-foundation-probe-v1', 'case_id': args.case_id, 'status': 'error', 'checks': [], 'observations': [], 'coverage_gaps': []}
    try:
        probe = Probe(json.loads(args.context_json.read_text()), args.base_url)
        {'database-persistence': probe.persistence, 'database-recovery': probe.recovery, 'shutdown': probe.shutdown}[args.case_id]()
        result['status'] = 'pass' if probe.checks and all(row['pass'] for row in probe.checks) else 'fail'
    except ProbeError as error:
        result.update(status='infra_error', failure_category='probe_error', detail=str(error))
        result['coverage_gaps'].append(str(error))
    except AssertionError as error:
        result.update(status='fail', failure_category='product_assertion', detail=str(error))
    except (AttributeError, TypeError) as error:
        result.update(status='fail', failure_category='product_assertion', detail='product response shape did not support required observation')
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        result.update(status='infra_error', failure_category='probe_error', detail='foundation observation failed: ' + type(error).__name__)
    if probe:
        result['checks'], result['observations'] = probe.checks, probe.details
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
