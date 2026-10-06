"""Read actual owned PostgreSQL/attachment stores; never award product credit here."""
import io,json,subprocess,tarfile,hashlib,os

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

class OwnedStoreExecutionFailure(RuntimeError):
    """Public failure metadata excludes argv, paths, input and output contents."""
    def __init__(self, meta):
        self.safe_execution_failure=meta
        super().__init__('owned declared-store operation failed '+json.dumps(meta,sort_keys=True))

def command_kind(argv):
    executable=os.path.basename(str(argv[0])) if argv else ''
    if executable in ('backup','restore'):return executable
    if executable=='docker' and len(argv)>1 and argv[1]=='compose':
        # Values supplied to global options must never be mistaken for verbs.
        i=2
        while i<len(argv) and str(argv[i]).startswith('-'):
            option=argv[i];i+=1
            if option in ('-p','--project-name','-f','--file','--project-directory','--env-file','--profile'):i+=1
        verb=argv[i] if i<len(argv) else ''
        if verb in ('images','up','down','restart','stop','start','port'):return 'compose-'+verb
        if verb=='exec':return 'compose-exec'
    return 'other'

def failure_meta(argv, outcome, exitcode, stdout=None, stderr=None):
    def digest(value):
        raw=value or b''
        if isinstance(raw,str):raw=raw.encode()
        return {'length':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
    return {'schema':'ops-safe-execution-failure-v1','command_kind':command_kind(argv),
            'outcome':outcome,'exitcode':exitcode,'stdout':digest(stdout),'stderr':digest(stderr)}

def execute(argv,data=None,timeout=90):
    try:p=subprocess.run(argv,input=data,capture_output=True,timeout=timeout)
    except subprocess.TimeoutExpired as e:
        raise OwnedStoreExecutionFailure(failure_meta(argv,'timeout',None,e.stdout,e.stderr)) from None
    except OSError:
        raise OwnedStoreExecutionFailure(failure_meta(argv,'spawn_error',None)) from None
    if p.returncode:raise OwnedStoreExecutionFailure(failure_meta(argv,'nonzero_exit',p.returncode,p.stdout,p.stderr))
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
