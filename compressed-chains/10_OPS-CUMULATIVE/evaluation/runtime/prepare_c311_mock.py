#!/usr/bin/env python3
"""Supply owned real mapping/CivicWorks consumer services, never score receipts."""
import argparse,hashlib,json,os,secrets,subprocess
from pathlib import Path

def prepare(compose,context,project,source,app):
    config=json.loads(compose.read_text()); services=config['services']
    if 'c311-customer-mock' in services:raise ValueError('reserved evaluator service collision')
    if app not in services:raise ValueError('application service absent')
    service=services[app]; targets=[p.get('target') for p in service.get('ports',[]) if isinstance(p,dict)]
    target=next((int(p) for p in targets if p),8080)
    consumer=secrets.token_hex(32); control=secrets.token_hex(32); secret=secrets.token_hex(32)
    cert_dir=context.parent/'c311-owned-smtp';cert_dir.mkdir(mode=0o700,exist_ok=False)
    cert=cert_dir/'server.pem';key=cert_dir/'server.key';smtp_user='c311-owned-'+secrets.token_hex(8);smtp_password=secrets.token_urlsafe(32)
    subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','2','-subj','/CN=c311-customer-mock','-addext','subjectAltName=DNS:c311-customer-mock,IP:127.0.0.1','-keyout',str(key),'-out',str(cert)],check=True,capture_output=True,timeout=15)
    for p in (cert,key):os.chmod(p,0o600)
    workflow_id='c311-owned-'+secrets.token_hex(8);workflow_secret=secrets.token_urlsafe(40)
    env={'MAP_BASE_URL':'http://c311-customer-mock:8080','MAP_API_TOKEN':consumer,'CIVICWORKS_BASE_URL':'http://c311-customer-mock:8080/civicworks','CIVICWORKS_API_TOKEN':consumer,'CIVICWORKS_WEBHOOK_SECRET':secret,'CIVICWORKS_CALLBACK_BASE_URL':f'http://{app}:{target}','BENCHMARK_RUN_ID':project}
    service.setdefault('environment',{}).update(env); service.setdefault('networks',{}).setdefault('default',{})
    services['c311-customer-mock']={'build':{'context':str(source.resolve())},'environment':{'MOCK_DATA_PATH':'/data','C311_MAILPIT_BASE_URL':'http://mail.city.example:8025','MAP_API_TOKEN':consumer,'CIVICWORKS_API_TOKEN':consumer,'CIVICWORKS_CONTROL_TOKEN':control,'CIVICWORKS_WEBHOOK_SECRET':secret,'BENCHMARK_RUN_ID':project,'C311_SMTP_FAULT_ADDR':':2525','C311_SMTP_FAULT_CERT_FILE':'/owned-smtp/server.pem','C311_SMTP_FAULT_KEY_FILE':'/owned-smtp/server.key','C311_SMTP_FAULT_USERNAME':smtp_user,'C311_SMTP_FAULT_PASSWORD':smtp_password,'C311_SMTP_FAULT_STATE_FILE':'/data/smtp-fault.json','C311_WORKFLOW_CLIENT_ID':workflow_id,'C311_WORKFLOW_CLIENT_SECRET':workflow_secret},'ports':[{'target':port,'published':'0','host_ip':'127.0.0.1','protocol':'tcp'} for port in (8080,2525)],'networks':{'default':{}},'volumes':[{'type':'volume','source':'c311_mock_data','target':'/data'},{'type':'bind','source':str(cert_dir.resolve()),'target':'/owned-smtp','read_only':True}],'labels':{'io.srs-bench.evaluator-fixture':'c311-consumer','io.srs-bench.evaluator-project':project}}
    config.setdefault('volumes',{})['c311_mock_data']={}
    compose.write_text(json.dumps(config,indent=2)+'\n');os.chmod(compose,0o600)
    hashes={str(p.relative_to(source)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(source.rglob('*')) if p.is_file() and (p.suffix=='.go' or p.name in ('Dockerfile','go.mod'))}
    data={'schema':'c311-owned-external-context-v1','project':project,'app_service':app,'environment':env,'control_token':control,'smtp':{'username':smtp_user,'password':smtp_password,'ca_file':str(cert.resolve())},'workflow':{'client_id':workflow_id,'client_secret':workflow_secret},'source_sha256':hashes,'coverage_credit':False}
    fd=os.open(context,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600);os.fchmod(fd,0o600)
    with os.fdopen(fd,'w') as f:json.dump(data,f)
    return {'schema':data['schema'],'project':project,'source_sha256':hashes,'coverage_credit':False}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--compose',type=Path,required=True);p.add_argument('--context',type=Path,required=True);p.add_argument('--project',required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--app',required=True);a=p.parse_args()
    print(json.dumps(prepare(a.compose,a.context,a.project,a.source,a.app)))
