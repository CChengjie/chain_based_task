"""Read actual owned PostgreSQL/attachment stores; never award product credit here."""
import io,json,subprocess,tarfile,hashlib

# Session activity changes on authenticated reads. All committed business state,
# password hashes, attachment metadata, queues and mappings remain in the comparison.
BUSINESS_SQL="""SELECT jsonb_build_object(
 'business',jsonb_set(payload - ARRAY['sessions','session_times','fed_issued','fed_activity'], '{values}', (payload->'values') - 'aut.clock.server_high_water'),
 'migrations',(SELECT jsonb_agg(to_jsonb(m) ORDER BY version) FROM schema_migrations m),
 'help',(SELECT jsonb_agg(to_jsonb(h) ORDER BY help_key) FROM help_content h),
 'sentinel',(SELECT jsonb_agg(to_jsonb(v) ORDER BY id) FROM runtime_sentinel v),
 'runtime_records',(SELECT jsonb_agg(to_jsonb(r) ORDER BY id) FROM runtime_records r)
)::text FROM sys_state WHERE id=1;"""
RECOVERY_SQL="""SELECT jsonb_build_object('queues',payload->'queues','reminders',payload->'reminders','integration_clients',payload->'integration_clients','event_versions',payload->'event_versions','idempotency',payload->'idempotency','values',(payload->'values')-'aut.clock.server_high_water')::text FROM sys_state WHERE id=1;"""

def execute(argv,data=None,timeout=90):
    p=subprocess.run(argv,input=data,capture_output=True,timeout=timeout)
    if p.returncode:raise RuntimeError('owned declared-store operation failed')
    return p.stdout

def sql(compose,query,database=None,timeout=90):
    env=['-e','PGDATABASE='+database] if database else []
    argv=compose+['exec','-T']+env+['postgresql','sh','-c','exec psql -X -qAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "${PGDATABASE:-$POSTGRES_DB}"']
    return json.loads(execute(argv,query.encode(),timeout=timeout))

def attachment_hashes(raw):
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as archive:
        rows=archive.getmembers()
        if any(m.issym() or m.islnk() or m.name.startswith('/') or '..' in m.name.split('/') for m in rows):raise RuntimeError('unsafe attachment snapshot')
        return {m.name.removeprefix('./'):hashlib.sha256(archive.extractfile(m).read()).hexdigest() for m in rows if m.isfile()}
