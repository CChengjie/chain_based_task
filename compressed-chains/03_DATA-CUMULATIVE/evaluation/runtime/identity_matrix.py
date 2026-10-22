#!/usr/bin/env python3
"""City protocol flow and server-side federated session revocation observations."""
import argparse
import copy
import json
from pathlib import Path
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent / 'foundation/sys-body'))
import evaluate
import external_cases as city


class Matrix:
    def __init__(self, base_url, context):
        self.base_url = base_url
        self.context = {**context, 'client': evaluate.Client(base_url)}
        self.checks = []
        self.gaps = []

    def check(self, name, observable, condition):
        self.checks.append({'id': name, 'observable_id': observable, 'status': 'PASS' if condition else 'FAIL'})
        if not condition:
            raise AssertionError(name)

    @staticmethod
    def authenticated(client):
        status, body, _ = client.request('GET', '/api/v1/session')
        return status == 200 and isinstance(body, dict) and bool(body.get('actor_id'))

    def oidc(self, index):
        label = 'oidc.' + str(index)
        client = evaluate.Client(self.base_url)
        status, _, headers = city.browser_request(client, urllib.request.Request(self.base_url + '/api/v1/auth/oidc/start'))
        self.check(label + '.start', 'sys-oidc-flow.11-1', status in (302, 303, 307, 308) and city.same_origin(headers.get('Location', ''), self.context['identity_origin']))
        auth_url = city.city_location(self.context, headers['Location'])
        params = urllib.parse.parse_qs(urllib.parse.urlsplit(auth_url).query)
        self.check(label + '.code', 'sys-oidc-flow.11-4', params.get('response_type') == ['code'])
        self.check(label + '.pkce', 'sys-oidc-flow.11-4', params.get('code_challenge_method') == ['S256'] and len(params.get('code_challenge', [''])[0]) == 43)
        self.check(label + '.scopes', 'sys-oidc-flow.11-5', {'openid', 'profile', 'email'} <= set(params.get('scope', [''])[0].split()))
        status, html, _ = city.browser_request(client, urllib.request.Request(auth_url))
        form = city.LoginForm(); form.feed(html.decode())
        if status != 200 or not form.action:
            raise RuntimeError('City login form unavailable')
        action = city.city_location(self.context, form.action, auth_url)
        data = urllib.parse.urlencode({'username': 'federated.agent', 'password': self.context['federated_password'], 'credentialId': ''}).encode()
        status, _, headers = city.browser_request(client, urllib.request.Request(action, data=data, headers={'Content-Type': 'application/x-www-form-urlencoded'}))
        if status not in (302, 303, 307, 308) or not city.same_origin(headers.get('Location', ''), self.base_url):
            raise RuntimeError('City authorization did not return the callback')
        callback = headers['Location'][len(self.base_url):]
        self.check(label + '.callback-path', 'sys-oidc-flow.11-2', urllib.parse.urlsplit(callback).path == '/api/v1/auth/oidc/callback')
        status, body, _ = city.callback_result(client, headers['Location'])
        self.check(label + '.callback', 'sys-oidc-flow.11-2', status == 200 and isinstance(body, dict) and bool(body.get('actor_id')))
        # This observes only the resulting application session. The historical
        # check ID is retained for bindings; successful authentication does not
        # independently prove that the candidate redeemed the City code.
        self.check(label + '.code-exchange', 'sys-oidc-flow.11-4', self.authenticated(client))
        return client

    def saml(self, index):
        label = 'saml.' + str(index)
        probe = evaluate.Client(self.base_url)
        status, _, headers = city.browser_request(probe, urllib.request.Request(self.base_url + '/api/v1/auth/saml/start'))
        self.check(label + '.start', 'sys-oidc-flow.11-1', status in (302, 303, 307, 308) and city.same_origin(headers.get('Location', ''), self.context['identity_origin']))
        client, fields = city.saml_assertion(self.context)
        status, body, _ = city.saml_submit(client, fields)
        if status != 200 or not isinstance(body, dict) or not body.get('actor_id'):
            raise AssertionError('signed City SAML sign-in failed')
        return client

    def signout(self, provider, first, independent):
        replay = evaluate.Client(self.base_url)
        for cookie in first.jar:
            replay.jar.set_cookie(copy.copy(cookie))
        oid = 'sys-federated-signout.11-21'
        self.check(provider + '.before-replay', oid, self.authenticated(replay))
        self.check(provider + '.signout', oid, 200 <= first.request('DELETE', '/api/v1/session')[0] < 300)
        self.check(provider + '.old-cookie-rejected', oid, replay.request('GET', '/api/v1/account/profile')[0] == 401)
        status, body, _ = replay.request('GET', '/api/v1/session')
        self.check(provider + '.old-cookie-visitor', oid, status == 200 and isinstance(body, dict) and not body.get('actor_id') and body.get('application_roles') == ['public_visitor'])
        self.check(provider + '.old-cookie-protected-denied', oid, replay.request('GET', '/api/v1/staff/audit-events')[0] == 401)
        self.check(provider + '.independent-session-retained', oid, self.authenticated(independent))

    def run(self):
        try:
            city.require_fixture(self.context)
            for provider, login in (('oidc', self.oidc), ('saml', self.saml)):
                try:
                    self.signout(provider, login(1), login(2))
                except AssertionError as error:
                    self.checks.append({'id': provider + '.prerequisite', 'observable_id': 'control', 'status': 'FAIL', 'reason': str(error)})
        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            self.gaps.append('City protocol probe incomplete: ' + type(error).__name__)
        return {'schema': 'sys-identity-matrix-v1', 'status': 'INFRA_ERROR' if self.gaps else 'PASS' if self.checks and all(c['status'] == 'PASS' for c in self.checks) else 'FAIL',
                'checks': self.checks, 'coverage_gaps': self.gaps,
                'limitations': ['SYS 11.4: City authorization-code redemption and matching PKCE verifier are not independently observed. SYS-OIDC-FLOW remains uncertified.'],
                'boundary': 'Real supplied Keycloak authorization redirects, requested S256 challenge and scopes, public callbacks and resulting application sessions; captured pre-signout cookie replayed at session, profile and audit endpoints; OIDC and SAML independent sessions. No complete token-exchange claim.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--context', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    receipt = Matrix(args.base_url, json.loads(args.context.read_text())).run()
    args.output.write_text(json.dumps(receipt, indent=2) + '\n')
    return 0 if receipt['status'] == 'PASS' else 20 if receipt['status'] == 'INFRA_ERROR' else 1


if __name__ == '__main__':
    raise SystemExit(main())
