#!/usr/bin/env python3
"""Offline operational archive over declared Compose stores; no product API shortcuts."""
import argparse, datetime, hashlib, io, json, os, pathlib, re, subprocess, sys, tarfile, tempfile, time

class OperationalFailure(Exception): pass

def run(argv, data=None):
    try:
        p=subprocess.run(argv,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90)
    except (OSError,subprocess.TimeoutExpired) as e: raise OperationalFailure('declared store command unavailable') from e
    if p.returncode:raise OperationalFailure('declared store command failed')
    return p.stdout

def validate_attachments(data):
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:') as t:
        if any(m.issym() or m.islnk() or m.name.startswith('/') or '..' in pathlib.PurePosixPath(m.name).parts or not(m.isfile() or m.isdir()) for m in t.getmembers()):raise OperationalFailure('unsafe attachment archive')

def main():
    p=argparse.ArgumentParser();p.add_argument('operation',choices=['backup','restore']);p.add_argument('archive')
    p.add_argument('--compose-file',default=os.environ.get('OPS_COMPOSE_FILE','docker-compose.yml'))
    p.add_argument('--compose-project',default=os.environ.get('OPS_COMPOSE_PROJECT'))
    p.add_argument('--compose-env-file',default=os.environ.get('OPS_COMPOSE_ENV_FILE'))
    a=p.parse_args()
    if not a.compose_project: raise OperationalFailure('explicit OPS_COMPOSE_PROJECT required')
    prefix=['docker','compose','-p',a.compose_project,'-f',a.compose_file]
    if a.compose_env_file:prefix += ['--env-file',a.compose_env_file]
    pg=prefix+['exec','-T','postgresql']
    app=prefix+['exec','-T','application']
    def sql(q):return run(pg+['sh','-c','exec psql -X -qAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],q.encode())
    config=json.loads(run(prefix+['config','--format','json']))
    app_environment=config['services']['application'].get('environment',{})
    if isinstance(app_environment,list):app_environment=dict(row.split('=',1) for row in app_environment)
    baseline=app_environment.get('BENCHMARK_NOW')
    def instant(raw):
        try:
            match=re.fullmatch(r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d{1,9}))?(Z|[+-]\d{2}:\d{2})',raw)
            if not match:raise ValueError()
            fraction=match.group(2) or ''
            normalized=match.group(1)+(('.'+fraction[:6].ljust(6,'0')) if fraction else '')+match.group(3).replace('Z','+00:00')
            value=datetime.datetime.fromisoformat(normalized)
            if len(fraction)>6 and any(ch!='0' for ch in fraction[6:]):value+=datetime.timedelta(microseconds=1)
            if value.tzinfo is None:raise ValueError()
            return value.astimezone(datetime.timezone.utc)
        except (AttributeError,ValueError,TypeError) as e:raise OperationalFailure('invalid supplied BENCHMARK_NOW') from e
    if baseline:instant(baseline)  # malformed configured input is never repaired
    def relaunch(archive_baseline=None):
        if not baseline:
            run(prefix+['up','-d','--no-deps','application']);return
        supplied=instant(baseline)
        if archive_baseline and supplied<instant(archive_baseline):raise OperationalFailure('supplied clock predates archived launch baseline')
        anchor=time.monotonic()
        raw=sql("SELECT jsonb_build_object('high_water',payload->'values'->>'aut.clock.server_high_water','session_water',payload->'values'->>'sys.federation_session.high_water','workflows',payload->'workflows','executions',payload->'executions')::text FROM sys_state WHERE id=1;")
        durable=json.loads(raw)
        latest=supplied
        values=[durable.get('high_water'),durable.get('session_water')]
        for workflow in (durable.get('workflows') or {}).values():
            values.extend([workflow.get('created_at'),workflow.get('updated_at')])
        for execution in durable.get('executions') or []:
            values.extend([execution.get('started_at'),execution.get('ended_at')])
        for value in values:
            if value:latest=max(latest,instant(value))
        advanced=latest+datetime.timedelta(seconds=time.monotonic()-anchor,microseconds=1)
        # Only the actual supplied controlled clock advances. Ordinary host-clock
        # deployments and malformed/earlier supplied launch inputs remain unchanged.
        with tempfile.TemporaryDirectory(prefix='ops-clock-') as td:
            override=pathlib.Path(td)/'clock.json'
            override.write_text(json.dumps({'services':{'application':{'environment':{'BENCHMARK_NOW':advanced.isoformat(timespec='microseconds').replace('+00:00','Z')}}}}));override.chmod(0o600)
            run(prefix+['-f',str(override),'up','-d','--force-recreate','--no-deps','application'])
    archive=pathlib.Path(a.archive).resolve()
    if a.operation=='backup':
        # First establish required stores; failure here does not stop the product.
        sql('SELECT 1;')
        run(app+['sh','-c','test -d "${ATTACHMENT_STORE_PATH:-/srv/attachments}"'])
        run(prefix+['stop','--timeout','15','application'])
        try:
            dump=run(pg+['sh','-c','exec pg_dump --format=custom --no-owner --no-privileges -U "$POSTGRES_USER" -d "$POSTGRES_DB"'])
            # A stopped application container cannot exec. A one-shot normal service
            # mounts the declared attachment volume without launching the product.
            files=run(prefix+['run','--rm','--no-deps','-T','--entrypoint','sh','application','-c','exec tar -cf - -C "${ATTACHMENT_STORE_PATH:-/srv/attachments}" .'])
            validate_attachments(files)
            recovery=sql("SELECT jsonb_build_object('queues',payload->'queues','reminders',payload->'reminders','integration_clients',payload->'integration_clients','event_versions',payload->'event_versions','idempotency',payload->'idempotency','values',payload->'values')::text FROM sys_state WHERE id=1;")
            if not dump.startswith(b'PGDMP') or not recovery.strip():raise OperationalFailure('incomplete durable state')
            members={'postgres/database.dump':dump,'attachments/files.tar':files,'recovery/state.json':recovery}
            manifest={'version':1,'benchmark_baseline':baseline,'members':{k:hashlib.sha256(v).hexdigest() for k,v in members.items()}}
            members['manifest.json']=json.dumps(manifest,sort_keys=True).encode()
            archive.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=archive.parent,prefix='.backup-',delete=False) as f:temp=pathlib.Path(f.name)
            try:
                with tarfile.open(temp,'w:gz') as t:
                    for name,body in members.items():
                        info=tarfile.TarInfo(name);info.size=len(body);info.mode=0o600;t.addfile(info,io.BytesIO(body))
                os.chmod(temp,0o600);os.replace(temp,archive)
            finally:temp.unlink(missing_ok=True)
        finally:relaunch()
    else:
        # Validate the entire archive before stopping any application or changing stores.
        try:
            with tarfile.open(archive,'r:gz') as t:
                rows=t.getmembers();names=[m.name for m in rows]
                required={'postgres/database.dump','attachments/files.tar','recovery/state.json','manifest.json'}
                if set(names)!=required or len(names)!=len(required) or any(not m.isfile() for m in rows):raise OperationalFailure('invalid archive members')
                members={m.name:t.extractfile(m).read() for m in rows}
            manifest=json.loads(members['manifest.json'])
            if manifest.get('version')!=1 or manifest.get('members')!={k:hashlib.sha256(v).hexdigest() for k,v in members.items() if k!='manifest.json'}:raise OperationalFailure('archive integrity failure')
            if not members['postgres/database.dump'].startswith(b'PGDMP'):raise OperationalFailure('invalid PostgreSQL archive')
            json.loads(members['recovery/state.json'])
            validate_attachments(members['attachments/files.tar'])
        except (OSError,tarfile.TarError,ValueError,KeyError,TypeError) as e:raise OperationalFailure('invalid archive') from e
        if baseline and manifest.get('benchmark_baseline') and instant(baseline)<instant(manifest['benchmark_baseline']):raise OperationalFailure('supplied clock predates archived launch baseline')
        sql('SELECT 1;')
        # Only clean declared targets are accepted; never overwrite live product state.
        if sql("SELECT count(*) FROM pg_tables WHERE schemaname='public';").strip()!=b'0':raise OperationalFailure('restore requires a clean PostgreSQL store')
        run(prefix+['stop','--timeout','15','application'])
        run(prefix+['run','--rm','--no-deps','-T','--entrypoint','sh','application','-c','set -eu; dir="${ATTACHMENT_STORE_PATH:-/srv/attachments}"; mkdir -p "$dir"; test -z "$(ls -A "$dir")"'])
        # On failure the application remains stopped: it cannot report ready.
        run(pg+['sh','-c','exec pg_restore --single-transaction --exit-on-error --no-owner --no-privileges -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],members['postgres/database.dump'])
        run(prefix+['run','--rm','--no-deps','-T','--entrypoint','sh','application','-c','set -eu; dir="${ATTACHMENT_STORE_PATH:-/srv/attachments}"; mkdir -p "$dir"; test -z "$(ls -A "$dir")"; exec tar -xf - -C "$dir"'],members['attachments/files.tar'])
        relaunch(manifest.get('benchmark_baseline'))
    print(a.operation+' completed')

if __name__=='__main__':
    try:main()
    except OperationalFailure as e:
        print('Operational command failed: '+str(e),file=sys.stderr);sys.exit(2)
