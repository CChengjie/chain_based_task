#!/usr/bin/env python3
"""Create owned evaluator networks and an optional workflow observer service."""
import argparse, json, os, subprocess
from pathlib import Path

def verified_city_bindings(path):
    completed=subprocess.run(['python3',str(Path(__file__).with_name('bind_city_services.py')),'verify','--state',str(path)],
                             capture_output=True,text=True,check=True,timeout=45)
    return json.loads(completed.stdout)['dependency_bindings']


def prepare(config, project, fixture=None, city_fixture=None):
    # The original config remains an observation input. Only the isolated
    # deployment copy is changed; no user's shared external network is removed.
    city_network = os.environ.get('CITY_NETWORK')
    for key, network in config.get('networks', {}).items():
        # Keep the supplied City network outside Compose's lifecycle.
        if city_network and network.get('external') is True and network.get('name') == city_network:
            continue
        network.pop('external', None)
        network['name'] = project+'-'+key
    config.pop('name', None)
    if city_fixture:
        bindings=verified_city_bindings(city_fixture)
        app=config['services']['application']
        extra=app.get('extra_hosts') or {}
        if isinstance(extra,list):
            extra=dict(item.split('=',1) if '=' in item else item.split(':',1) for item in extra)
        if not isinstance(extra,dict):raise ValueError('Compose extra_hosts is unreadable')
        app['extra_hosts']={**extra,**{item['hostname']:item['ipv4'] for item in bindings['services'].values()}}
    if fixture:
        existing=config.get('services',{}).get('cov90-workflow-target')
        if existing and (existing.get('labels',{}).get('io.srs-bench.evaluator-fixture')!='workflow-observer' or existing.get('labels',{}).get('io.srs-bench.evaluator-project')!=project):
            raise ValueError('candidate service collides with evaluator fixture name')
        networks = {key: {} for key in config.get('networks', {})}
        networks.setdefault('default', {})
        config.setdefault('networks', {}).setdefault('default', {'name':project+'-default'})
        config['services']['cov90-workflow-target'] = {
            'image':'python:3.12-alpine',
            'labels':{'io.srs-bench.evaluator-fixture':'workflow-observer','io.srs-bench.evaluator-project':project},
            'command':['python','/fixture/server.py'],
            'volumes':[str(Path(fixture).resolve())+':/fixture/server.py:ro'],
            'networks':networks,
            'ports':[{'target':8090,'published':'0','host_ip':'127.0.0.1','protocol':'tcp'}],
            'healthcheck':{'test':['CMD','python','-c',"import urllib.request; urllib.request.urlopen('http://127.0.0.1:8090/_observations')"],'interval':'1s','timeout':'2s','retries':30},
        }
        for name, service in config['services'].items():
            if name == 'cov90-workflow-target' or 'build' not in service: continue
            service.setdefault('environment', {}).update(
                WORKFLOW_OAUTH_TOKEN_URL='http://cov90-workflow-target:8090/token',
                WORKFLOW_API_BASE_URL='http://cov90-workflow-target:8090')
    return config

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('target');ap.add_argument('project');ap.add_argument('--fixture');ap.add_argument('--city-fixture')
    args=ap.parse_args()
    Path(args.target).write_text(json.dumps(prepare(json.loads(Path(args.source).read_text()),args.project,args.fixture,args.city_fixture),indent=2)+'\n')
