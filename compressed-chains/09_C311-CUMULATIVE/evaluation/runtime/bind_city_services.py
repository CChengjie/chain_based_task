#!/usr/bin/env python3
"""Bind the supplied City services to one owned evaluator deployment.

Only evaluator deployment/environment copies change. Product source, test bodies,
and shared external services are untouched. The context is private run state.
"""
import argparse
import importlib.util
import json
import os
import socket
import time
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('city_runtime_fixture', HERE / 'foundation/sys-body/runtime_fixture.py')
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)

def free_port():
    with socket.socket() as listener:
        listener.bind(('127.0.0.1', 0))
        return listener.getsockname()[1]

def start(compose_path, context_path, project):
    episode = HERE / 'foundation'
    env = dict(os.environ)
    supplied = dict(line.split('=', 1) for line in (episode / 'runtime/compose.env').read_text().splitlines() if line and not line.startswith('#'))
    # Credentials belong to the supplied service, rather than a candidate's
    # development defaults. Keep generated product/database/metrics sentinels.
    keys = ('MAIL_SMTP_USERNAME', 'MAIL_SMTP_PASSWORD', 'MAIL_SENDER', 'OIDC_CLIENT_ID', 'OIDC_CLIENT_SECRET', 'SAML_ENTITY_ID')
    env.update({key: supplied[key] for key in keys})
    realm = json.loads((episode / 'runtime/identity/city311-realm.json').read_text())
    env['OIDC_CLIENT_SECRET'] = next(c['secret'] for c in realm['clients'] if c['clientId'] == env['OIDC_CLIENT_ID'])
    env['MAIL_SMTP_ADDR'] = 'mail.city.example:1025'
    network = project + '-default'
    subprocess.run(['docker', 'network', 'create', '--label', 'io.srs-bench.evaluator-project=' + project, '--label', 'com.docker.compose.project=' + project, '--label', 'com.docker.compose.network=default', network], capture_output=True, check=True, timeout=30)
    started = fixture.start_services(episode, network, env, project, free_port)
    data = {key: str(value) if isinstance(value, Path) else value for key, value in started.items()}
    data['network'] = network
    data['network_project'] = project
    import yaml
    city_config = yaml.safe_load((episode / 'runtime/city-services.yml').read_text())
    identity_env = city_config['services']['identity']['environment']
    # Private context only: never inject provider administrator credentials into product environment.
    data['identity_admin'] = {'username': identity_env['KC_BOOTSTRAP_ADMIN_USERNAME'], 'password': identity_env['KC_BOOTSTRAP_ADMIN_PASSWORD']}
    bound = (*keys, 'MAIL_SMTP_ADDR', 'OIDC_ISSUER_URL', 'SAML_METADATA_URL')
    data['env'] = {key: env[key] for key in bound}
    fd = os.open(context_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as handle:
        json.dump(data, handle)
    config = json.loads(compose_path.read_text())
    config.setdefault('networks', {})['default'] = {'name': network, 'external': True}
    for service in config['services'].values():
        if 'build' not in service:
            continue
        service.setdefault('environment', {}).update(data['env'])
        # Trust exactly the supplied City's certificate; retain hostname verification.
        service['environment']['SSL_CERT_FILE'] = '/run/city-trust/mail.crt'
        service.setdefault('volumes', []).append({'type': 'bind', 'source': str(episode / 'runtime/mail/certs/mail.crt'), 'target': '/run/city-trust/mail.crt', 'read_only': True})
        service.setdefault('networks', {}).setdefault('default', {})
    compose_path.write_text(json.dumps(config, indent=2) + '\n')

def refresh_tokens(context_path, variant, force_refresh=False):
    context = json.loads(context_path.read_text())
    negative = variant in ('expired', 'wrong_audience', 'unknown_client', 'wrong_issuer', 'invalid_signature')
    output = context_path.parent / ('city-negative-tokens' if negative else 'city-identity-tokens')
    output.mkdir(mode=0o700, exist_ok=True)
    provenance = output / 'provenance.json'
    if provenance.exists() and not force_refresh:
        data = json.loads(provenance.read_text())
        record = data.get('variants', {}) if negative else data
        if variant in record:
            item = record[variant]
            usable = (variant == 'expired' and item.get('provider_attested_inactive_after_expiry') is True and item.get('expires_at', 0) < time.time()) or (variant != 'expired' and item.get('expires_at', 0) > time.time() + 30)
            if usable and Path(item['file']).is_file():
                return item['file']
    original_resolver = socket.getaddrinfo
    def city_resolver(host, *args, **kwargs):
        return original_resolver('127.0.0.1' if host == 'identity.city.example' else host, *args, **kwargs)
    socket.getaddrinfo = city_resolver
    try:
        if negative:
            spec = importlib.util.spec_from_file_location('negative_identity_tokens', HERE / 'provision_negative_tokens.py')
            provision = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(provision)
            admin = context.get('identity_admin')
            if not admin or not context.get('fixture_root'):
                raise ValueError('evaluator-owned City identity admin context missing')
            record = provision.provision(context['env']['OIDC_ISSUER_URL'], Path(context['fixture_root']) / 'realm/city311-realm.json', output, admin['username'], admin['password'])['variants']
            # Restore positive token provisioning after all temporary provider changes.
            refresh_tokens(context_path, 'valid', force_refresh=True)
        else:
            spec = importlib.util.spec_from_file_location('identity_tokens', HERE / 'provision_identity_tokens.py')
            provision = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(provision)
            record = provision.issue_tokens(context['env']['OIDC_ISSUER_URL'], Path(context['fixture_root']) / 'realm/city311-realm.json', output)
            provision.private_write(provenance, json.dumps(record, indent=2) + '\n')
        return record[variant]['file']
    finally:
        socket.getaddrinfo = original_resolver

def stop(context_path):
    if context_path.exists():
        context = json.loads(context_path.read_text())
        context['fixture_root'] = Path(context['fixture_root'])
        fixture.stop_services(context, {**os.environ, **context['env']})

def cleanup_network(context_path):
    if not context_path.exists():
        return
    context = json.loads(context_path.read_text())
    network, project = context.get('network'), context.get('network_project')
    if not project or network != project + '-default':
        raise ValueError('City network ownership binding absent')
    result = subprocess.run(['docker', 'network', 'inspect', network], capture_output=True, text=True, timeout=10)
    if result.returncode:
        # A confirmed absent network needs no further cleanup.
        if 'not found' in result.stderr or 'No such network' in result.stderr:
            return
        raise RuntimeError('owned City network inspection failed')
    documents = json.loads(result.stdout)
    if len(documents) != 1:
        raise ValueError('City network inspection is ambiguous')
    document = documents[0]
    if document.get('Labels', {}).get('io.srs-bench.evaluator-project') != project:
        raise ValueError('refusing to remove a network without evaluator owner label')
    if document.get('Containers'):
        raise RuntimeError('owned City network still has attached containers')
    subprocess.run(['docker', 'network', 'rm', network], capture_output=True, check=True, timeout=10)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('operation', choices=['start', 'stop', 'token', 'cleanup-network'])
    p.add_argument('--context', type=Path, required=True)
    p.add_argument('--compose', type=Path)
    p.add_argument('--project')
    p.add_argument('--variant', choices=['valid', 'missing_scope', 'expired', 'wrong_audience', 'unknown_client', 'wrong_issuer', 'invalid_signature'], default='valid')
    args = p.parse_args()
    if args.operation == 'start':
        start(args.compose, args.context, args.project)
    elif args.operation == 'token':
        print(refresh_tokens(args.context, args.variant))
    elif args.operation == 'cleanup-network':
        cleanup_network(args.context)
    else:
        stop(args.context)
