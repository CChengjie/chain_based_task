#!/usr/bin/env python3
"""Validate only a disposable DATA City fixture; never start a candidate."""
import argparse
import base64
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'))
sys.path.insert(0,str(E/'runtime/foundation/sys-body'))
from runtime_fixture import start_services,stop_services
from evaluate import AliasHTTPHandler


def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0));return sock.getsockname()[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    project='c311-eval-data-infra-'+str(os.getpid())+'-'+str(int(time.time()))
    network=project+'-city-network'
    fixture=None;network_created=False;started=time.monotonic()
    receipt={'schema':'data-city-fixture-validation-v1','scope':'City only; no candidate evaluation','checks':[]}
    env={**os.environ,**json.loads((E/'config/manifest.json').read_text())['runtime']['env_defaults'],
         'CITY_NETWORK':network,'APP_BASE_URL':'http://127.0.0.1:'+str(free_port())}
    def check(name,condition):
        receipt['checks'].append({'id':name,'status':'PASS' if condition else 'FAIL'})
        if not condition:raise AssertionError(name)
    def request(url,form=None,bearer=None):
        headers={}
        if bearer:headers['Authorization']='Bearer '+bearer
        data=None
        if form is not None:data=urllib.parse.urlencode(form).encode();headers['Content-Type']='application/x-www-form-urlencoded'
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),AliasHTTPHandler())
        with opener.open(urllib.request.Request(url,data=data,headers=headers),timeout=20) as response:return json.loads(response.read())
    try:
        subprocess.run(['docker','info','--format','{{.ServerVersion}}'],check=True,capture_output=True,timeout=15)
        subprocess.run(['docker','network','create',network],check=True,capture_output=True,timeout=15);network_created=True
        with tempfile.TemporaryDirectory(prefix='c311-data-fixture-validation-') as directory:
            fixture=start_services(E.parent,network,env,project,free_port,Path(directory))
            try:
                discovery=request(fixture['discovery_endpoint']);check('issuer-discovery',discovery.get('issuer')==fixture['issuer'])
                token=request(fixture['token_endpoint'],{'grant_type':'client_credentials','client_id':fixture['integration_client_id'],
                    'client_secret':fixture['integration_client_secret'],'scope':'crm.export'})['access_token']
                payload=token.split('.')[1];claims=json.loads(base64.urlsafe_b64decode(payload+'='*(-len(payload)%4)))
                check('records-office-client-credentials',claims.get('azp')=='city311-records-office')
                check('records-office-scope','crm.export' in claims.get('scope','').split())
                check('records-office-audience','city-311-crm' in ([claims['aud']] if isinstance(claims.get('aud'),str) else claims.get('aud',[])))
                check('token-five-minute-lifetime',claims.get('exp',0)-claims.get('iat',0)==300)
                admin=fixture['identity_admin']
                admin_token=request(admin['token_endpoint'],{'grant_type':'password','client_id':'admin-cli','username':admin['username'],'password':admin['password']})['access_token']
                clients=request(admin['base_url']+'/clients',bearer=admin_token)
                identities={client['clientId'] for client in clients}
                check('application-and-records-clients-distinct',{env['OIDC_CLIENT_ID'],'city311-records-office',env['SAML_ENTITY_ID']}<=identities)
                check('mail-observer-ready','messages' in request(fixture['mail_base_url']+'/api/v1/messages'))
            finally:
                stop_services(fixture,env);fixture=None
        receipt['status']='PASS'
    except Exception as error:
        receipt['status']='FAIL' if isinstance(error,AssertionError) else 'INFRA_ERROR'
        receipt['error_type']=type(error).__name__
    finally:
        if fixture:
            try:stop_services(fixture,env)
            except Exception:receipt['cleanup_error']='City cleanup failed'
        if network_created:
            result=subprocess.run(['docker','network','rm',network],capture_output=True,timeout=30)
            receipt['cleanup_status']=result.returncode
        receipt['duration_seconds']=round(time.monotonic()-started,3)
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt));return 0 if receipt['status']=='PASS' and receipt.get('cleanup_status')==0 else 1

if __name__=='__main__':sys.exit(main())
