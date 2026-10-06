#!/usr/bin/env python3
"""Create owned evaluator networks and an optional workflow observer service."""
import argparse, json, secrets
from pathlib import Path

def prepare(config, project, fixture=None):
    # The original config remains an observation input. Only the isolated
    # deployment copy is changed; no user's shared external network is removed.
    for key, network in config.get('networks', {}).items():
        network.pop('external', None)
        network['name'] = project+'-'+key
    config.pop('name', None)
    # Replace publicly documented development credentials only in the owned copy.
    # Explicit deployment credentials are preserved. The observer receives the
    # very same value used by the candidate, never a matcher-authored credential.
    for service in config.get('services', {}).values():
        if 'build' not in service: continue
        environment = service.setdefault('environment', {})
        if isinstance(environment, list):
            environment = dict(item.split('=', 1) for item in environment if '=' in item)
            service['environment'] = environment
        if environment.get('WORKFLOW_CLIENT_SECRET') in ('evaluation-only-secret', 'WORKFLOW_CLIENT_SECRET'):
            environment['WORKFLOW_CLIENT_SECRET'] = 'owned-workflow-' + secrets.token_hex(24)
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
        application = next((service for name, service in config['services'].items() if name != 'cov90-workflow-target' and 'build' in service), None)
        if application is not None:
            application_environment = application.get('environment', {})
            config['services']['cov90-workflow-target']['environment'] = {
                'EXPECTED_CLIENT_ID': application_environment.get('WORKFLOW_CLIENT_ID', 'evaluation-client'),
                'EXPECTED_CLIENT_SECRET': application_environment.get('WORKFLOW_CLIENT_SECRET', '')}
        for name, service in config['services'].items():
            if name == 'cov90-workflow-target' or 'build' not in service: continue
            service.setdefault('environment', {}).update(
                WORKFLOW_OAUTH_TOKEN_URL='http://cov90-workflow-target:8090/token',
                WORKFLOW_API_BASE_URL='http://cov90-workflow-target:8090')
    return config

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('target');ap.add_argument('project');ap.add_argument('--fixture')
    args=ap.parse_args()
    Path(args.target).write_text(json.dumps(prepare(json.loads(Path(args.source).read_text()),args.project,args.fixture),indent=2)+'\n')
