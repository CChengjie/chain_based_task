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
import inspect
import os
from pathlib import Path
import selectors
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
sys.path.insert(0, str(Path(__file__).resolve().parent))
from observer_flows import CONNECT_SOURCE, register
from secret_registry import install_http_observer
from data_http import DataOpener, success_version_resource
from product_record_observer import partition_records

install_http_observer()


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


def listener_refusal(base):
    host = urllib.parse.urlparse(base)
    try:
        connection = socket.create_connection((host.hostname, host.port or 80), timeout=.5)
    except ConnectionRefusedError:
        return True, 'connection_refused'
    except ConnectionResetError:
        return True, 'connection_reset'
    except (TimeoutError, socket.timeout):
        return False, 'connect_timeout'
    except OSError as error:
        raise ProbeError('listener connection observation unavailable') from error
    try:
        connection.settimeout(.5)
        connection.sendall(b'GET /healthz HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n')
        received = connection.recv(2048)
        # A responder, partial response or read timeout is not refusal. Docker's
        # port forwarder may accept TCP and then close after its backend exits.
        return (True, 'eof') if received == b'' else (False, 'response_received')
    except (ConnectionResetError, BrokenPipeError):
        return True, 'connection_reset'
    except (TimeoutError, socket.timeout):
        return False, 'read_timeout'
    except OSError as error:
        raise ProbeError('listener response observation unavailable') from error
    finally:
        connection.close()


def shutdown_event_timing(events, container):
    if not isinstance(events, list) or any(not isinstance(event, dict) or not isinstance(event.get('Actor'), dict) for event in events):
        raise ProbeError('shutdown daemon events have an unreadable shape')
    owned = [event for event in events if event.get('Actor', {}).get('ID') == container]
    kills = [event for event in owned if event.get('Action') == 'kill'
             and event.get('Actor', {}).get('Attributes', {}).get('signal') in ('15', 'TERM', 'SIGTERM')]
    if len(kills) != 1 or type(kills[0].get('timeNano')) is not int or kills[0]['timeNano'] <= 0:
        raise ProbeError('exactly one timestamped SIGTERM daemon event is required')
    signal = kills[0]['timeNano']
    dies = [event for event in owned if event.get('Action') == 'die']
    if any(type(event.get('timeNano')) is not int or event['timeNano'] < signal for event in dies) or len(dies) > 1:
        raise ProbeError('container exit daemon events are ambiguous')
    exited = dies[0]['timeNano'] if dies else None
    duration = exited - signal if exited is not None else None
    return {'signal_time_ns': signal, 'exit_time_ns': exited,
            'process_seconds': duration / 1_000_000_000 if duration is not None else None,
            'within_deadline': duration is not None and duration <= 10_000_000_000}


def restart_policy_argument(policy):
    if not isinstance(policy, dict):
        raise ProbeError('container restart policy is unreadable')
    name = policy.get('Name') or 'no'
    retries = policy.get('MaximumRetryCount', 0)
    if name not in ('no', 'always', 'unless-stopped', 'on-failure') or type(retries) is not int or retries < 0:
        raise ProbeError('container restart policy is unsupported')
    return name + ':' + str(retries) if name == 'on-failure' and retries else name


def collect_shutdown_events(container, started_at):
    # --since uses the daemon's container-start timestamp. --until only bounds
    # collection; acceptance compares the two daemon timeNano values, never CLI latency.
    until = str(int(time.time()) + 2)
    try:
        response = subprocess.run(['docker', 'events', '--since', started_at, '--until', until,
                                   '--filter', 'container=' + container, '--filter', 'event=kill',
                                   '--filter', 'event=die', '--format', '{{json .}}'],
                                  check=True, capture_output=True, text=True, timeout=6)
        return [json.loads(line) for line in response.stdout.splitlines() if line.strip()]
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise ProbeError('shutdown daemon-event observation unavailable') from error



def shutdown_listener_timing(signal_ns, started_ns, ended_ns):
    # This is an evaluator scheduling bound, not an additional product deadline.
    if any(type(value) is not int or value <= 0 for value in (signal_ns, started_ns, ended_ns)):
        raise ProbeError('listener sample timestamps are missing or unreadable')
    if started_ns < signal_ns or ended_ns < started_ns:
        raise ProbeError('listener sample does not have an ordered post-SIGTERM window')
    if ended_ns - signal_ns > 2_000_000_000:
        raise ProbeError('listener observation exceeded the two-second evaluator scheduling window')
    return {'sample_start_delay_seconds': (started_ns - signal_ns) / 1_000_000_000,
            'sample_end_delay_seconds': (ended_ns - signal_ns) / 1_000_000_000,
            'sample_duration_seconds': (ended_ns - started_ns) / 1_000_000_000,
            'scheduling_limit_seconds': 2, 'listener_schedule_status': 'observed_within_window'}


class NamespaceListener:
    """Keep the original application network namespace while its process exits."""
    IMAGE = 'python:3.12-alpine'

    def __init__(self, container, address, network_state=None):
        self.container, self.helper = container, None
        self.network_state = network_state
        try:
            parsed = urllib.parse.urlsplit('//' + address)
            host, port = parsed.hostname, parsed.port
            if not port or not 1 <= port <= 65535:
                raise ValueError('invalid listener port')
        except (AttributeError, TypeError, ValueError) as error:
            raise ProbeError('HTTP_ADDR does not support direct namespace observation') from error
        host = '127.0.0.1' if host in (None, '', '0.0.0.0', 'localhost') else '::1' if host == '::' else host
        self.base = 'http://' + ('[' + host + ']' if ':' in host else host) + ':' + str(port)
        self.name = 'sys-shutdown-observer-' + uuid.uuid4().hex
        self.metadata = {}

    def execute(self, script, *args):
        try:
            completed = subprocess.run(['docker', 'exec', self.name, 'python3', '-c', script, *args],
                                       capture_output=True, text=True, check=True, timeout=8)
            return json.loads(completed.stdout)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            raise ProbeError('direct namespace listener observation unavailable') from error

    def start(self):
        try:
            subprocess.run(['docker', 'run', '-d', '--pull=never', '--name', self.name,
                            '--network', 'container:' + self.container,
                            '--read-only', '--user', '65534:65534', '--cap-drop', 'ALL',
                            '--security-opt', 'no-new-privileges', '--pids-limit', '32',
                            '--memory', '128m', '--cpus', '0.5', '--entrypoint', 'python3',
                            self.IMAGE, '-c', 'import time;time.sleep(120)'],
                           capture_output=True, text=True, check=True, timeout=30)
            self.helper = self.name
            # This is the prescribed existing health endpoint, not a test hook.
            observed = self.execute(CONNECT_SOURCE + '\nimport http.client,os,sys,urllib.parse\n'
                                    'url=urllib.parse.urlsplit(sys.argv[1]); '
                                    'connection=http.client.HTTPConnection(url.hostname,url.port,timeout=2); '
                                    'connection.request("GET","/healthz"); response=connection.getresponse(); '
                                    'print(json.dumps({"status":response.status,"namespace":os.readlink("/proc/self/ns/net"),'
                                    '"observer_flows":observer_flows})); connection.close()', self.base)
            if self.network_state is not None:
                register(self.network_state,self.container,self.name,observed)
            if observed.get('status') != 200 or not isinstance(observed.get('namespace'), str):
                raise ProbeError('direct namespace health preflight did not reach the application')
            self.metadata = {'helper': self.name, 'target': self.base, 'namespace_before': observed['namespace'],
                             'observer_flows': observed.get('observer_flows',[])}
        except Exception:
            self.close()
            raise
        return self

    def observe(self):
        # Execute this exact evaluator-owned function in the retained namespace.
        # No candidate code, shell command, mount or external destination is used.
        script = (CONNECT_SOURCE + '\nimport json,os,socket,sys,time,urllib.parse\nclass ProbeError(RuntimeError):pass\n'
                  + inspect.getsource(listener_refusal)
                  + '\nstarted=time.time_ns(); refused,reason=listener_refusal(sys.argv[1]); ended=time.time_ns(); '
                    'print(json.dumps({"refused":refused,"reason":reason,"namespace":os.readlink("/proc/self/ns/net"),'
                    '"sample_started_ns":started,"sample_ended_ns":ended,"observer_flows":observer_flows}))')
        observed = self.execute(script, self.base)
        if observed.get('namespace') != self.metadata['namespace_before']:
            raise ProbeError('listener observer changed network namespace')
        if type(observed.get('refused')) is not bool or not isinstance(observed.get('reason'), str):
            raise ProbeError('listener observer returned an unreadable result')
        if self.network_state is not None:
            register(self.network_state,self.container,self.name,observed)
        self.metadata.setdefault('observer_flows',[]).extend(observed.get('observer_flows',[]))
        self.metadata.update(namespace_after=observed['namespace'],
                             sample_started_ns=observed.get('sample_started_ns'),
                             sample_ended_ns=observed.get('sample_ended_ns'))
        return observed['refused'], observed['reason']

    def close(self):
        # Use the evaluator-generated name even after an ambiguous launch result.
        removed = subprocess.run(['docker', 'rm', '-f', self.name],
                                 capture_output=True, text=True, timeout=15)
        if removed.returncode and 'No such container' not in removed.stderr:
            raise ProbeError('owned listener observer could not be removed')
        self.helper = None


class Probe:
    def __init__(self, context, base):
        self.context, self.base = context, base
        self.compose = context.get('compose')
        if not isinstance(self.compose, list) or not self.compose:
            raise ProbeError('missing evaluator Compose command')
        if self.compose[:2] != ['docker', 'compose']:
            helper = Path(__file__).with_name('compose_clock.py').resolve()
            observed = Path(__file__).with_name('observed_compose.py').resolve()
            if len(self.compose) >= 2 and self.compose[0] == 'python3' and Path(self.compose[1]).resolve() == observed:
                from observed_compose import validate_prefix
                validate_prefix(self.compose)
            elif len(self.compose) < 2 or self.compose[0] != 'python3' or Path(self.compose[1]).resolve() != helper:
                raise ProbeError('Compose adapter is not evaluator-owned')
        self.env = {**os.environ, **context.get('env', {})}
        parsed = urllib.parse.urlparse(self.env.get('DATABASE_URL', ''))
        self.user = self.env.get('POSTGRES_USER') or urllib.parse.unquote(parsed.username or '')
        self.database = self.env.get('POSTGRES_DB') or parsed.path.lstrip('/')
        if not self.user or not self.database:
            raise ProbeError('database user/name absent from runtime context')
        jar = http.cookiejar.CookieJar()
        self.client = DataOpener(urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(jar)), self.base, jar, request_origin=self.env.get('APP_BASE_URL'))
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

    def request(self, path, method='GET', body=None, timeout=12):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.base + path, method=method, data=data, headers={'Content-Type': 'application/json'})
        request.data_version_resource=success_version_resource(method, path)
        try:
            response = self.client.open(request, timeout=timeout)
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

    def class_snapshot(self, selectors, allow_missing=False):
        schema = self.schema()
        tables = sorted({(row['table_schema'], row['table_name']) for row in schema})
        records = {name: [] for name in selectors}
        for schema_name, table in tables:
            relation = identifier(schema_name) + '.' + identifier(table)
            raw = self.sql('SELECT row_to_json(t)::text FROM ' + relation + ' t')
            if len(raw) > 16 * 1024 * 1024:
                raise ProbeError('product relation exceeds bounded catalog snapshot support')
            rows = [json.loads(line) for line in raw.splitlines() if line]
            for row in rows:
                try:
                    selected = partition_records(row, selectors, contains_value)
                except ValueError as error:
                    raise ProbeError(str(error)) from error
                for name, entries in selected.items():
                    for path, record in entries:
                        records[name].append({'relation': relation, 'record_path_sha256': digest(path), 'record_sha256': digest(record)})
        for name, values in records.items():
            records[name] = sorted(values, key=canonical)
            if not values and not allow_missing:
                raise ProbeError(name + ': public/directory anchors do not identify a complete product row; split or opaque layouts require an adapter')
        return {'schema_sha256': digest(schema), 'classes': records}

    def provisioned_persistence(self):
        directory = json.loads(Path(__file__).resolve().parents[2].joinpath('annexes/city-directory.json').read_text())
        selectors, accounts, records = {}, [], []
        try:
            for index, entry in enumerate(directory['staff'] + directory['constituents']):
                client = Probe(self.context, self.base)
                code, session = client.request('/api/v1/session', 'POST', {'login_identifier': entry['login_identifier'], 'password': self.env['SEED_STAFF_PASSWORD']})
                if code != 200 or not isinstance(session, dict) or not session.get('actor_id'):
                    raise AssertionError('a directory account could not establish its initial session')
                code, profile = client.request('/api/v1/account/profile')
                if code != 200 or not isinstance(profile, dict) or not isinstance(profile.get('display_name'), str):
                    raise AssertionError('a directory account profile was unavailable')
                marker = 'Provisioning persistence ' + uuid.uuid4().hex
                code, changed = client.request('/api/v1/account/profile', 'PATCH', {'display_name': marker})
                if code != 200:
                    raise AssertionError('a directory account could not change its editable profile')
                accounts.append((client, profile['display_name'], marker, session['actor_id']))
                selectors['accounts/' + str(index)] = [session['actor_id'], marker]
                if 'platform_administrator' in session.get('application_roles', []):
                    admin = client
            if 'admin' not in locals():
                raise AssertionError('the directory administrator lacks its required role')
            for family in ('departments', 'districts'):
                for index, entry in enumerate(directory[family]):
                    selectors[family + '/' + str(index)] = list(entry.values())
            help_keys = ['public_request_submission', 'anonymous_status_lookup', 'staff_triage', 'reassignment', 'bulk_update', 'workflow_authoring', 'report_creation', 'branding_publication']
            routes = [('branding/0', '/api/v1/admin/branding')]
            routes += [('content/' + key, '/api/v1/admin/content/' + key) for key in ['HOME', 'SERVICE_CATALOGUE', 'HELP', 'FOOTER', 'TERMS']]
            routes += [('help/' + key, '/api/v1/admin/help/' + key) for key in help_keys]
            for name, route in routes:
                code, record = admin.request(route)
                if code != 200 or not isinstance(record, dict):
                    raise AssertionError('a required administration content record could not be read')
                state = record.get('draft')
                if not isinstance(state, dict) or not all(isinstance(value, str) for value in state.values()):
                    raise ProbeError('content draft is not a flat text object; persistence adapter required')
                texts = sorted((value for value in state.values() if value), key=len, reverse=True)
                if not texts:
                    raise ProbeError('content record has no discoverable text anchor')
                anchors = [texts[0]]
                if record.get('key') is not None:
                    anchors.append(record['key'])
                elif len(texts) > 1:
                    anchors.append(texts[1])
                selectors[name] = anchors
                records.append((route, record))
            baseline = self.class_snapshot(selectors)
            self.details.append({'phase': 'all_product_classes_before', **baseline})
            for phase, command in [('restart', ['restart', 'application']), ('recreate', ['up', '-d', '--no-deps', '--force-recreate', 'application'])]:
                self.compose_run(*command)
                self.healthy()
                observed = self.class_snapshot(selectors, allow_missing=True)
                self.details.append({'phase': 'all_product_classes_' + phase, **observed})
                self.check(phase + '.all_classes_schema_unchanged', observed['schema_sha256'] == baseline['schema_sha256'])
                for name in selectors:
                    self.check(phase + '.' + name + '.record_preserved', observed['classes'][name] == baseline['classes'][name])
                for index, (client, previous, marker, actor) in enumerate(accounts):
                    code, profile = client.request('/api/v1/account/profile')
                    scode, session = client.request('/api/v1/session')
                    self.check(phase + '.accounts/' + str(index) + '.public_identity_and_change_preserved', code == 200 and isinstance(profile, dict) and profile.get('display_name') == marker and scode == 200 and isinstance(session, dict) and session.get('actor_id') == actor)
                for route, expected in records:
                    code, observed_record = admin.request(route)
                    self.check(phase + '.' + route.removeprefix('/api/v1/admin/') + '.public_state_preserved', code == 200 and observed_record == expected)
        finally:
            for client, previous, _, _ in accounts:
                client.request('/api/v1/account/profile', 'PATCH', {'display_name': previous})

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

    def acquire_lock(self, relation, mode='ACCESS EXCLUSIVE'):
        if mode not in ('ACCESS EXCLUSIVE', 'SHARE'):
            raise ProbeError('unsupported fixed lock mode')
        process = subprocess.Popen(self.psql_command(), env=self.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
        process.stdin.write("BEGIN; LOCK TABLE " + relation + " IN " + mode + " MODE; SELECT 'LOCK_READY';\n")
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

    def startup_wait_observed(self):
        return self.sql("SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE datname=current_database() AND wait_event_type='Lock' AND state='active' AND application_name<>'psql')") == 't'

    def sample_initialization_gate(self, phase, seconds=6, require_wait=True):
        deadline = time.monotonic() + seconds
        samples, entered = [], False
        while time.monotonic() < deadline:
            entered = self.startup_wait_observed() or entered
            try:
                code = self.request('/healthz', timeout=.5)[0]
            except (OSError, urllib.error.URLError, TimeoutError):
                code = None
            samples.append(code)
            time.sleep(.1)
        self.details.append({'phase': phase, 'startup_database_wait_observed': entered, 'health_samples': samples})
        if not entered and require_wait:
            raise ProbeError(phase + ': no startup database lock wait was observed; migration/provisioning layout is unsupported')
        self.check(phase + '.not_healthy_before_database_work', bool(samples) and 200 not in samples)
        return entered

    def initialization_gate(self):
        actor, marker, previous = self.prepare_account()
        try:
            relation = next(iter(self.snapshot(actor, marker)['record_sha256']))
        finally:
            self.request('/api/v1/account/profile', 'PATCH', {'display_name': previous})
        lock = self.acquire_lock(relation)
        try:
            self.compose_run('restart', 'application')
            self.sample_initialization_gate('existing_database')
        finally:
            self.release_lock(lock)
        elapsed = self.healthy(200, 120)
        self.check('existing_database.healthy_after_unblock', elapsed <= 120)
        self.details.append({'phase': 'existing_database_recovered', 'seconds': elapsed})
        self.clean_database_gate()

    def clean_database_gate(self):
        # The variant gets a separate database and fresh replacements for every
        # writable application mount. The evaluated deployment is not erased.
        name = 'sysgate_' + uuid.uuid4().hex[:16]
        container = 'city311-' + name
        volumes = []
        lock = None
        created = False
        started = False
        try:
            self.sql('CREATE DATABASE ' + identifier(name) + ' OWNER ' + identifier(self.user))
            created = True
            variant = Probe(self.context, self.base)
            variant.database = name
            lock = variant.acquire_lock('pg_catalog.pg_class', 'SHARE')
            primary = self.compose_run('ps', '-q', 'application')
            info = subprocess.run(['docker', 'inspect', primary], check=True, capture_output=True, text=True, timeout=20)
            mounts = json.loads(info.stdout)[0]['Mounts']
            mount_args = []
            for mount in mounts:
                if not mount.get('RW'):
                    continue
                volume = container + '-data-' + str(len(volumes))
                subprocess.run(['docker', 'volume', 'create', volume], check=True, capture_output=True, timeout=20)
                volumes.append(volume)
                mount_args.extend(['--volume', volume + ':' + mount['Destination']])
            parsed = urllib.parse.urlparse(self.env.get('DATABASE_URL', ''))
            if parsed.scheme not in ('postgres', 'postgresql'):
                raise ProbeError('clean initialization probe supports PostgreSQL URL configuration only')
            database_url = urllib.parse.urlunparse(parsed._replace(path='/' + name))
            try:
                port = int(self.env['HTTP_ADDR'].rsplit(':', 1)[1])
                if not 1 <= port <= 65535:
                    raise ValueError()
            except (KeyError, ValueError, IndexError) as error:
                raise ProbeError('HTTP_ADDR does not expose a supported container TCP port') from error
            self.compose_run('run', '-d', '--no-deps', '--name', container, '--publish', '127.0.0.1::' + str(port), '--env', 'DATABASE_URL=' + database_url, *mount_args, 'application')
            started = True
            bound = subprocess.run(['docker', 'port', container, str(port) + '/tcp'], check=True, capture_output=True, text=True, timeout=20).stdout.strip()
            if not bound.startswith('127.0.0.1:') or not bound.rsplit(':', 1)[1].isdigit():
                raise ProbeError('isolated application port was not discoverable')
            variant = Probe(self.context, 'http://' + bound)
            variant.database = name
            entered = variant.sample_initialization_gate('empty_database', require_wait=False)
            self.checks.extend(variant.checks)
            self.details.extend(variant.details)
            self.release_lock(lock)
            lock = None
            elapsed = variant.healthy(200, 120)
            self.check('empty_database.healthy_after_unblock', elapsed <= 120)
            self.details.append({'phase': 'empty_database_recovered', 'seconds': elapsed})
            columns = variant.schema()
            self.check('empty_database.created_product_schema', bool(columns))
            account, marker, _ = variant.prepare_account()
            snapshot = variant.snapshot(account, marker)
            self.check('empty_database.created_persisted_account', bool(snapshot['record_sha256']))
            self.details.append({'phase': 'empty_database_product_record', **snapshot})
            if not entered:
                raise ProbeError('empty database became ready but no blocked startup database operation was observed')
        finally:
            if lock is not None:
                self.release_lock(lock)
            removed = subprocess.run(['docker', 'rm', '-f', container], capture_output=True, timeout=20)
            cleanup = not started or removed.returncode == 0
            for volume in volumes:
                cleanup = subprocess.run(['docker', 'volume', 'rm', volume], capture_output=True, timeout=20).returncode == 0 and cleanup
            if created:
                self.sql('DROP DATABASE ' + identifier(name) + ' WITH (FORCE)')
            self.check('initialization.temporary_resources_removed', cleanup)
            if not cleanup:
                raise ProbeError('controlled initialization resources could not be removed')

    def shutdown(self):
        actor, marker, previous = self.prepare_account()
        status, initial_profile = self.request('/api/v1/account/profile')
        if status != 200 or initial_profile.get('preferred_language') not in ('EN', 'ES', 'VI'):
            raise ProbeError('account preference was not observable before shutdown')
        original_language = initial_profile['preferred_language']
        try:
            snapshot = self.snapshot(actor, marker)
            relation = next(iter(snapshot['record_sha256']))
            for blocked in [False, True]:
                container = self.compose_run('ps', '-q', 'application')
                if not container or any(character not in '0123456789abcdef' for character in container):
                    raise ProbeError('application container identity is not uniquely observable')
                # Start and preflight before blocking the product's database work.
                compose=self.context.get('compose',[])
                network_state=None
                if '--state' in compose:
                    from observed_compose import validate_prefix
                    network_state=Path(validate_prefix(compose)[7])
                listener = NamespaceListener(container, self.env.get('HTTP_ADDR'), network_state).start()
                lock, thread, restart_policy = None, None, None
                response = []
                try:
                    # Fetch session/record preconditions before taking the lock;
                    # the observed blocked operation must be the preference write.
                    status, profile = self.request('/api/v1/account/profile')
                    if status != 200 or profile.get('preferred_language') not in ('EN', 'ES', 'VI'):
                        raise ProbeError('account preference was not observable before lock')
                    language = 'VI' if profile['preferred_language'] == 'ES' else 'ES'
                    preference = urllib.request.Request(self.base + '/api/v1/preferences/language',
                        method='PATCH', data=json.dumps({'language': language}).encode(),
                        headers={'Content-Type': 'application/json'})
                    preference.data_version_resource = '/api/v1/account/profile'
                    self.client.prepare(preference)
                    preference.data_preconditions = False
                    lock = self.acquire_lock(relation)
                    def in_flight():
                        try:
                            with self.client.open(preference, timeout=12) as result:
                                result.read()
                                response.append((result.status, None))
                        except (OSError, urllib.error.URLError, TimeoutError):
                            response.append((None, None))
                    thread = threading.Thread(target=in_flight, daemon=True)
                    thread.start()
                    deadline = time.monotonic() + 3
                    entered = False
                    while time.monotonic() < deadline:
                        if self.sql("SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE datname=current_database() AND wait_event_type='Lock' AND state='active' AND application_name<>'psql')") == 't':
                            entered = True
                            break
                        if response:
                            break
                        time.sleep(.05)
                    if not entered or response:
                        raise ProbeError('preference request was not still waiting in observable database processing; layout/transaction adapter needed')
                    if self.compose_run('ps', '-q', 'application') != container:
                        raise ProbeError('application identity changed after listener preflight')
                    inspected = subprocess.run(['docker', 'inspect', '--format',
                                                '{"started_at":"{{.State.StartedAt}}","restart":{{json .HostConfig.RestartPolicy}}}', container],
                                               check=True, capture_output=True, text=True, timeout=5)
                    metadata = json.loads(inspected.stdout)
                    started_at = metadata.get('started_at')
                    if not isinstance(started_at, str) or not started_at:
                        raise ProbeError('application daemon start timestamp unavailable')
                    restart_policy = restart_policy_argument(metadata.get('restart'))
                    subprocess.run(['docker', 'update', '--restart=no', container], check=True,
                                   capture_output=True, timeout=5)
                    started = time.monotonic()
                    self.compose_run('kill', '-s', 'SIGTERM', 'application')
                    if not blocked:
                        self.release_lock(lock)
                    time.sleep(.2)
                    rejected, refusal_reason = listener.observe()
                    try:
                        subprocess.run(['docker', 'wait', container], check=True, capture_output=True, timeout=12)
                    except subprocess.TimeoutExpired:
                        pass
                    timing = shutdown_event_timing(collect_shutdown_events(container, started_at), container)
                    detail = {'phase': 'blocked_shutdown' if blocked else 'graceful_shutdown',
                              'observation_seconds': time.monotonic() - started,
                              'handler_entry_observed': entered, 'listener_observation': refusal_reason,
                              'listener_namespace': dict(listener.metadata), **timing}
                    # Retain the complete daemon and helper timing even if late
                    # Docker scheduling makes this observation unusable.
                    self.details.append(detail)
                    try:
                        detail.update(shutdown_listener_timing(timing['signal_time_ns'],
                                      listener.metadata.get('sample_started_ns'),
                                      listener.metadata.get('sample_ended_ns')))
                    except ProbeError:
                        detail['listener_schedule_status'] = 'probe_error'
                        raise
                    self.check(('blocked' if blocked else 'graceful') + '.new_connections_refused', rejected)
                    self.check(('blocked' if blocked else 'graceful') + '.exit_within_10_seconds', timing['within_deadline'])
                    if not blocked:
                        thread.join(1)
                        self.check('graceful.inflight_request_completed', bool(response) and response[0][0] == 200)
                finally:
                    try:
                        if restart_policy is not None:
                            subprocess.run(['docker', 'update', '--restart=' + restart_policy, container],
                                           check=True, capture_output=True, timeout=5)
                    finally:
                        try:
                            if lock is not None:
                                self.release_lock(lock)
                        finally:
                            # Drop the old namespace before Compose creates its replacement.
                            try:
                                listener.close()
                            finally:
                                self.compose_run('start', 'application')
                                self.healthy()
                                if thread is not None:
                                    thread.join(2)
        finally:
            self.request('/api/v1/account/profile', 'PATCH', {'display_name': previous, 'preferred_language': original_language})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case-id', choices=['database-persistence', 'database-recovery', 'shutdown', 'initialization-gate', 'provisioned-persistence'], required=True)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--context-json', type=Path, required=True)
    args = parser.parse_args()
    probe = None
    result = {'schema': 'sys-foundation-probe-v1', 'case_id': args.case_id, 'status': 'error', 'checks': [], 'observations': [], 'coverage_gaps': []}
    try:
        probe = Probe(json.loads(args.context_json.read_text()), args.base_url)
        {'database-persistence': probe.persistence, 'database-recovery': probe.recovery, 'shutdown': probe.shutdown, 'initialization-gate': probe.initialization_gate, 'provisioned-persistence': probe.provisioned_persistence}[args.case_id]()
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
