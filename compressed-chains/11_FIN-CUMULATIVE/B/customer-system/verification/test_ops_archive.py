#!/usr/bin/env python3
"""Real PostgreSQL/storage regression for candidate-owned OPS commands."""
import io,json,os,pathlib,secrets,subprocess,tarfile,tempfile,time
ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
    projects=['ops-archive-'+secrets.token_hex(5)+s for s in ['-source','-restore','-negative']]
    with tempfile.TemporaryDirectory(prefix='ops-archive-test-') as td:
        td=pathlib.Path(td);compose=td/'compose.yml';runtime_secret=secrets.token_hex(25)
        compose.write_text('''services:\n  postgresql:\n    image: postgres:16-alpine\n    environment:\n      POSTGRES_DB: ops_test\n      POSTGRES_USER: ops_test\n      POSTGRES_PASSWORD: local-isolated-database\n    volumes: ["db:/var/lib/postgresql/data"]\n  application:\n    image: alpine:3.20\n    entrypoint: ["sh", "-c", "exec sleep 100000"]\n    environment:\n      ATTACHMENT_STORE_PATH: /attachments\n      RUNTIME_SECRET: '''+runtime_secret+'''\n    volumes: ["attachments:/attachments"]\nvolumes:\n  db: {}\n  attachments: {}\n''')
        def run(argv,body=None,fail=False):
            p=subprocess.run(argv,input=body,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
            if (p.returncode!=0)!=fail:raise AssertionError('unexpected command outcome: '+argv[0])
            return p.stdout
        def dc(project,*args,body=None):return run(['docker','compose','-p',project,'-f',str(compose),*args],body)
        def query(project,q):return dc(project,'exec','-T','postgresql','psql','-X','-qAt','-v','ON_ERROR_STOP=1','-U','ops_test','-d','ops_test',body=q.encode())
        def ops(kind,project,archive,fail=False):return run([str(ROOT/kind),str(archive),'--compose-file',str(compose),'--compose-project',project],fail=fail)
        source,target,negative=projects
        try:
            for project in projects:
                dc(project,'up','-d','postgresql')
                for attempt in range(60):
                    try:
                        query(project,'SELECT 1;');break
                    except AssertionError:time.sleep(.2)
                else:raise AssertionError('database did not start within bounded wait')
            dc(source,'up','-d','application')
            state={'accounts':{'stable-account-id':{'hash':'irreversible-fixture-hash'}},'records':{'stable-record-id':{'summary':'accepted'}},'queues':[{'delivery_key':'stable-delivery-key','status':'QUEUED'}],'reminders':[{'id':'stable-reminder'}],'integration_clients':{'client':{'scope':'crm.export'}},'values':{'mapping':'stable-external-id'},'event_versions':{'stable-record-id':2},'idempotency':{'stable-key':'stable-record-id'}}
            query(source,"CREATE TABLE sys_state(id int primary key,payload jsonb not null); INSERT INTO sys_state VALUES(1,'"+json.dumps(state)+"'); CREATE TABLE audit_history(id text primary key,fact text); INSERT INTO audit_history VALUES('stable-audit-id','accepted');")
            dc(source,'exec','-T','application','sh','-c','printf "attachment-original-bytes" > /attachments/stable-file')
            archive=td/'backup.tar.gz';ops('backup',source,archive)
            assert archive.stat().st_mode&0o777==0o600
            with tarfile.open(archive) as t:
                body={m.name:t.extractfile(m).read() for m in t.getmembers()}
            assert runtime_secret.encode() not in b''.join(body.values())
            assert body['postgres/database.dump'].startswith(b'PGDMP')
            assert json.loads(body['recovery/state.json'])['queues']==state['queues']
            assert dc(source,'ps','--status','running','--services').split().count(b'application')==1
            ops('restore',target,archive)
            assert json.loads(query(target,'SELECT payload::text FROM sys_state WHERE id=1;'))==state
            assert query(target,'SELECT id FROM audit_history;').strip()==b'stable-audit-id'
            assert dc(target,'exec','-T','application','cat','/attachments/stable-file')==b'attachment-original-bytes'
            ops('restore',target,archive,fail=True)
            assert json.loads(query(target,'SELECT payload::text FROM sys_state WHERE id=1;'))==state
            invalid=td/'corrupt.tar.gz';invalid.write_bytes(b'not a valid archive');ops('restore',negative,invalid,fail=True)
            assert query(negative,"SELECT count(*) FROM pg_tables WHERE schemaname='public';").strip()==b'0'
            assert b'application' not in dc(negative,'ps','--status','running','--services').split()
            missing=td/'missing-store.tar.gz';ops('backup','ops-archive-missing-'+secrets.token_hex(4),missing,fail=True);assert not missing.exists()
            # Recompute outer manifest around a dangerous attachment archive: path
            # validation remains independent of archive integrity verification.
            import hashlib
            bad=io.BytesIO()
            with tarfile.open(fileobj=bad,mode='w') as t:
                m=tarfile.TarInfo('../escape');m.size=1;t.addfile(m,io.BytesIO(b'x'))
            body['attachments/files.tar']=bad.getvalue()
            body['manifest.json']=json.dumps({'version':1,'members':{k:hashlib.sha256(v).hexdigest() for k,v in body.items() if k!='manifest.json'}}).encode()
            unsafe=td/'unsafe.tar.gz'
            with tarfile.open(unsafe,'w:gz') as t:
                for name,value in body.items():
                    m=tarfile.TarInfo(name);m.size=len(value);t.addfile(m,io.BytesIO(value))
            ops('restore',negative,unsafe,fail=True)
            assert query(negative,"SELECT count(*) FROM pg_tables WHERE schemaname='public';").strip()==b'0'
            body['postgres/database.dump']=b'PGDMP'+b'corrupt-dump-body'
            body['manifest.json']=json.dumps({'version':1,'members':{k:hashlib.sha256(v).hexdigest() for k,v in body.items() if k!='manifest.json'}}).encode()
            # Restore a safe attachment member so the real PostgreSQL parser,
            # rather than the path validator, establishes this failure.
            with tarfile.open(archive) as t:body['attachments/files.tar']=t.extractfile('attachments/files.tar').read()
            body['manifest.json']=json.dumps({'version':1,'members':{k:hashlib.sha256(v).hexdigest() for k,v in body.items() if k!='manifest.json'}}).encode()
            pg_invalid=td/'pg-invalid.tar.gz'
            with tarfile.open(pg_invalid,'w:gz') as t:
                for name,value in body.items():
                    m=tarfile.TarInfo(name);m.size=len(value);t.addfile(m,io.BytesIO(value))
            ops('restore',negative,pg_invalid,fail=True)
            assert query(negative,"SELECT count(*) FROM pg_tables WHERE schemaname='public';").strip()==b'0'
            assert b'application' not in dc(negative,'ps','--status','running','--services').split()
            print('PASS: actual PostgreSQL dump/restore, attachment bytes, recovery relationships, runtime-secret exclusion, stopped invalid target, populated target, missing stores, unsafe archive')
        finally:
            for project in projects:dc(project,'down','--volumes','--remove-orphans')
if __name__=='__main__':main()
