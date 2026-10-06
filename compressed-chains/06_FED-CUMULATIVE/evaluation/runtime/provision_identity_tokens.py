#!/usr/bin/env python3
"""Fetch isolated external capabilities; never synthesize product PASS receipts."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import urllib.parse
import urllib.request


def local_url(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ('http', 'https') or parsed.hostname not in (
            'localhost', '127.0.0.1', '::1', 'identity.city.example'):
        raise ValueError('Only isolated loopback / supplied City identity URLs are accepted')
    if parsed.username or parsed.password:
        raise ValueError('Credentials must not appear in URLs')
    return url


def request(url, form=None, headers=None):
    local_url(url)
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    req = urllib.request.Request(url, data=data, headers=headers or {})
    if form is not None:
        req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=10) as response:
        return json.load(response)


def private_write(path, text):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.fchmod(fd, 0o600)
    with os.fdopen(fd, 'w') as handle:
        handle.write(text)


def issue_tokens(issuer, realm_path, output):
    realm = json.loads(realm_path.read_text())
    client = next(c for c in realm['clients'] if c['clientId'] == 'city311-records-office')
    if not client.get('serviceAccountsEnabled') or not client.get('secret'):
        raise ValueError('Supplied realm does not provision a confidential records-office client')
    discovery = request(issuer.rstrip('/') + '/.well-known/openid-configuration')
    if discovery.get('issuer') != issuer.rstrip('/'):
        raise ValueError('Discovery issuer differs from configured issuer')
    for key in ('token_endpoint', 'introspection_endpoint'):
        local_url(discovery[key])
        if urllib.parse.urlsplit(discovery[key]).netloc != urllib.parse.urlsplit(issuer).netloc:
            raise ValueError('Identity endpoint escapes supplied isolated issuer origin')
    results = {}
    for variant, scope in [('valid', 'crm.export'), ('missing_scope', '')]:
        form = {'grant_type': 'client_credentials', 'client_id': client['clientId'],
                'client_secret': client['secret']}
        if scope:
            form['scope'] = scope
        token = request(discovery['token_endpoint'], form)['access_token']
        observed = request(discovery['introspection_endpoint'], {
            'client_id': client['clientId'], 'client_secret': client['secret'], 'token': token})
        if observed.get('active') is not True:
            raise ValueError('Identity provider did not attest an active token')
        audiences = observed.get('aud', [])
        if isinstance(audiences, str):
            audiences = [audiences]
        if 'city-311-crm' not in audiences:
            raise ValueError('Records-office token lacks required city-311-crm audience')
        scopes = observed.get('scope', '').split()
        if ('crm.export' in scopes) != (variant == 'valid'):
            raise ValueError('Identity-issued token scope does not match requested variant')
        if observed.get('client_id', observed.get('azp')) != client['clientId']:
            raise ValueError('Identity-issued token has unexpected client')
        path = output / ('records-office-' + variant + '.token')
        private_write(path, token)
        env_key = 'EVAL_RECORDS_OFFICE_TOKEN_FILE' if variant == 'valid' else 'EVAL_RECORDS_OFFICE_TOKEN_MISSING_SCOPE_FILE'
        results[variant] = {'source': discovery['token_endpoint'], 'attestation': 'active provider introspection',
                            'issuer': issuer, 'client_id': client['clientId'], 'scope': scopes,
                            'audience': audiences, 'expires_at': observed.get('exp'),
                            'file': str(path), 'sha256': hashlib.sha256(token.encode()).hexdigest(),
                            'environment_variable': env_key}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mock-url', default='http://127.0.0.1:18080')
    parser.add_argument('--identity-issuer')
    parser.add_argument('--realm-file', type=Path, default=Path(__file__).resolve().parents[2] / 'specification-first/episodes/C311-REF-DATA/runtime/identity/city311-realm.json')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True, mode=0o700)
    report = {'schema': 'external-evaluator-fixture-provenance-v1',
              'created_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'mock': {}, 'records_office': {}, 'unavailable': {
                  'csrf': 'Acquire from candidate authenticated login; external mock cannot issue candidate CSRF tokens',
                  'platform_admin': 'Provision / authenticate actual candidate actor; external role seed is not candidate authorization',
                  'aut_execution': 'Execute actual candidate workflow; external action receipt is not execution history',
                  'negative_identity_variants': 'Expired / wrong issuer / audience / signature / unknown client require separately isolated provider scenarios',
                  'late_bindings': 'Map inspected candidate public paths and seed real isolated product rows'}}
    failures = []
    try:
        base = args.mock_url.rstrip('/')
        health = request(base + '/healthz')
        discovery = request(base + '/identity/.well-known/openid-configuration')
        response = request(base + '/workflow/oauth/token', {'grant_type': 'client_credentials'})
        token = response['access_token']
        path = output / 'workflow.token'
        private_write(path, token)
        report['mock'] = {'source': base, 'health': health, 'workflow_token_file': str(path),
                          'workflow_token_sha256': hashlib.sha256(token.encode()).hexdigest(),
                          'identity_discovery': discovery,
                          'identity_contract': 'opaque access token; no signed identity assertion or JWKS attestation'}
    except Exception as error:
        failures.append('mock: ' + type(error).__name__)
        report['mock'] = {'status': 'BLOCKED', 'reason': failures[-1]}
    if args.identity_issuer:
        try:
            report['records_office'] = issue_tokens(args.identity_issuer, args.realm_file, output)
            report['realm_source'] = str(args.realm_file.resolve())
            report['realm_sha256'] = hashlib.sha256(args.realm_file.read_bytes()).hexdigest()
        except Exception as error:
            failures.append('records_office: ' + type(error).__name__)
            report['records_office'] = {'status': 'BLOCKED', 'reason': failures[-1]}
    else:
        report['records_office'] = {'status': 'BLOCKED', 'reason': '--identity-issuer not supplied; opaque mock token is not a substitute'}
    private_write(output / 'provenance.json', json.dumps(report, indent=2) + '\n')
    print(json.dumps({'provenance': str(output / 'provenance.json'), 'errors': failures}))
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
