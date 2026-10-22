"""Fixed successful CLI imports and live HTTP state observations."""
import hashlib
import json
from pathlib import Path
import tempfile
import urllib.parse

import data_cli_listener


def checks():
    return {
        'login.platform.admin':['CONTROL'],
        'session.platform.admin':['data-csrf-lifecycle.9-15'],
        'matrix.import-success':['data-cli-import.15-2'],
        'matrix.live-account':['data-cli-import.15-2','data-record-identity.4-12'],
        'matrix.repeat':['data-import-convergence.14-6','data-import-convergence.14-7'],
        'matrix.case-update':['data-import-convergence.108-5','data-import-convergence.108-6'],
        'matrix.failed-atomic':['data-cli-boundary.15-3','data-cli-boundary.15-5','data-import-atomicity.14-4'],
        'matrix.diagnostic-stream':['data-cli-boundary.15-6'],
        'matrix.known-output-secrets':['data-cli-secrecy.15-7'],
        'matrix.listener-absent':['data-cli-boundary.15-4'],
    }


def accounts(body):
    if isinstance(body,list):
        return body
    if isinstance(body,dict):
        present=[body[key] for key in ('items','accounts') if key in body]
        if len(present)==1 and isinstance(present[0],list):
            return present[0]
    raise ValueError('account administration collection requires a representation adapter')


def stable_identity(row):
    values=[row[key] for key in ('account_id','id') if key in row]
    if not values or any(not isinstance(value,str) or not value for value in values) or len(set(values))!=1:
        raise ValueError('account administration stable identity requires an unambiguous adapter')
    return values[0]


def digest_rows(rows):
    return hashlib.sha256(json.dumps(sorted(rows,key=stable_identity),sort_keys=True,separators=(',',':')).encode()).hexdigest()


def run(probe):
    probe.authenticate()
    directory=json.loads((Path(__file__).resolve().parents[2]/'annexes/city-directory.json').read_text())
    record={'email':probe.prefix+'.cli@resident.example','login_identifier':probe.prefix+'.cli',
            'display_name':'CLI imported resident','contact_category':directory['constituents'][0]['contact_category']}
    streams=[]
    def current():
        response=probe.request(probe.admin,'/api/v1/admin/accounts')
        if response['status']!=200:
            raise ValueError('controlled account administration read is unavailable')
        return accounts(response['body'])
    def imported(rows):
        return [row for row in rows if str(row.get('email','')).lower()==record['email'].lower()]
    with tempfile.TemporaryDirectory(prefix='data-cli-state-') as temporary:
        fixture=Path(temporary)/'import.json'
        def execute(records):
            fixture.write_text(json.dumps({'model':'resident_account','records':records}))
            result=probe.cli_command(['import','/data-probe-input.json'],fixture)
            streams.extend([result.stdout,result.stderr])
            return result
        result=execute([record])
        probe.check('matrix.import-success',[],result.returncode==0,'valid CLI file import completes with zero exit',{'exit_code':result.returncode})
        first=imported(current())
        probe.check('matrix.live-account',[],len(first)==1 and first[0].get('display_name')==record['display_name'] and bool(stable_identity(first[0])), 'the already-running HTTP service observes the CLI-created account')
        if len(first)!=1:
            raise ValueError('CLI account observation is unavailable after a recorded product failure')
        result=execute([record]);again=imported(current())
        probe.check('matrix.repeat',[],result.returncode==0 and len(again)==1 and stable_identity(again[0])==stable_identity(first[0]),'repeating the CLI document preserves one account and its identity')
        changed={**record,'email':record['email'].upper(),'display_name':'CLI updated resident','preferred_language':'VI','email_opt_out':True}
        result=execute([changed]);updated=imported(current())
        probe.check('matrix.case-update',[],result.returncode==0 and len(updated)==1 and stable_identity(updated[0])==stable_identity(first[0]) and all(updated[0].get(key)==changed[key] for key in ('display_name','preferred_language','email_opt_out')), 'case-insensitive CLI import updates the same live account')
        before=current()
        result=execute([{**record,'display_name':'must not commit'},{**record,'email':probe.prefix+'.invalid@resident.example','preferred_language':'INVALID'}])
        after=current()
        probe.check('matrix.failed-atomic',[],result.returncode!=0 and digest_rows(before)==digest_rows(after), 'one invalid later CLI row fails the entire import without changing any observed account',{'exit_code':result.returncode})
        probe.check('matrix.diagnostic-stream',[],bool(result.stderr.strip()),'failed CLI import writes a product diagnostic to stderr')
    secrets=[]
    for key in ('DATABASE_URL','SESSION_SECRET','SEED_STAFF_PASSWORD','HTTP_METRICS_PASSWORD','MAIL_SMTP_PASSWORD','OIDC_CLIENT_SECRET','GATEWAY_SINK_SECRET'):
        value=probe.context.get('env',{}).get(key)
        if isinstance(value,str) and value:
            secrets.append(value)
    database=probe.context.get('env',{}).get('DATABASE_URL','')
    password=urllib.parse.urlsplit(database).password
    if password:
        secrets.append(urllib.parse.unquote(password))
    leaked=any(value.encode() in stream for value in secrets for stream in streams)
    probe.check('matrix.known-output-secrets',[],not leaked,'CLI stdout and stderr exclude the independently known runtime secrets',{'stream_count':len(streams),'leak_detected':leaked})
    listener = data_cli_listener.observe(probe.context)
    if listener['status'] in ('PASS', 'FAIL'):
        probe.check('matrix.listener-absent',[],listener['status']=='PASS',
                    'a successful CLI export starts no HTTP listener throughout its observed process lifetime',listener)
    else:
        probe.gap(['data-cli-boundary.15-4'], 'CLI listener observation is incomplete: '+listener.get('detail',listener['status']))
        probe.diagnostics.append({'id':'cli.listener-observer','status':listener['status'],'actual':listener})
