"""Real City-signed bearer claim cohorts from isolated temporary fixture clients.

The normal records-office client and realm are never modified. Temporary
clients must emit independently verified claims before any rejection counts.
"""
import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request

VARIANTS = ('positive', 'wrong-audience', 'missing-scope')


def checks():
    result = {'extra.bearer.fixture.' + name: ['CONTROL'] for name in VARIANTS + ('issuer-control', 'wrong-issuer')}
    result['extra.bearer.positive'] = ['data-bearer-validation.12-1', 'data-bearer-validation.12-2']
    result['extra.bearer.wrong-issuer'] = ['data-bearer-validation.12-2']
    result['extra.bearer.issuer-control'] = ['CONTROL']
    result['extra.bearer.wrong-audience'] = ['data-bearer-validation.12-2']
    result['extra.bearer.missing-scope'] = ['data-client-scopes.12-4', 'data-client-scopes.12-10']
    result['extra.bearer.cleanup'] = ['CONTROL']
    return result


def decoded(value):
    return base64.urlsafe_b64decode(value + '=' * (-len(value) % 4))


def unique_json(raw):
    def members(values):
        result = {}
        for key, value in values:
            if key in result:
                raise ValueError('ambiguous duplicate signed claim')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=members)


def verify_signature(token, jwks):
    """Verify fixture RS256 using its independently fetched public JWK."""
    try:
        first, second, third = token.split('.')
        header, claims = unique_json(decoded(first)), unique_json(decoded(second))
        keys = [key for key in jwks['keys'] if key.get('kid') == header.get('kid') and key.get('kty') == 'RSA']
        if header.get('alg') != 'RS256' or len(keys) != 1:
            return False, {}
        key = keys[0]
        modulus, exponent = int.from_bytes(decoded(key['n']), 'big'), int.from_bytes(decoded(key['e']), 'big')
        size = (modulus.bit_length() + 7) // 8
        signature = decoded(third)
        if len(signature) != size or int.from_bytes(signature, 'big') >= modulus:
            return False, {}
        actual = pow(int.from_bytes(signature, 'big'), exponent, modulus).to_bytes(size, 'big')
        tail = bytes.fromhex('3031300d060960864801650304020105000420') + hashlib.sha256((first + '.' + second).encode()).digest()
        padding = size - len(tail) - 3
        if padding < 8:
            return False, {}
        expected = b'\x00\x01' + b'\xff' * padding + b'\x00' + tail
        return secrets.compare_digest(actual, expected), claims
    except (ValueError, KeyError, TypeError, OverflowError):
        return False, {}


def claim_matches(claims, context, variant):
    audience = claims.get('aud', [])
    audience = [audience] if isinstance(audience, str) else audience
    expected_audience = 'data-probe-wrong-audience' if variant == 'wrong-audience' else context['env']['OAUTH_AUDIENCE']
    expected_issuer = 'https://data-probe-wrong-issuer.invalid/realms/other' if variant == 'wrong-issuer' else context['issuer']
    scopes = str(claims.get('scope', '')).split()
    return (claims.get('iss') == expected_issuer and expected_audience in audience
            and (variant != 'wrong-audience' or context['env']['OAUTH_AUDIENCE'] not in audience)
            and claims.get('azp') == context['integration_client_id']
            and ('crm.export' in scopes) == (variant != 'missing-scope')
            and type(claims.get('exp')) is int and claims['exp'] > time.time() + 30)


class CityClients:
    def __init__(self, context):
        from data_probe import AliasHTTPHandler, NoRedirect, ProbeGap
        self.context, self.created, self.providers = context, [], []
        self.client_names, self.provider_names = [], []
        admin = context.get('identity_admin', {})
        origin = urllib.parse.urlsplit(context['issuer'])
        origin_text = origin.scheme + '://' + origin.netloc
        realm = admin.get('realm')
        if not isinstance(realm, str) or not realm or admin.get('base_url') != origin_text + '/admin/realms/' + realm or admin.get('token_endpoint') != origin_text + '/realms/master/protocol/openid-connect/token':
            raise ProbeGap('controlled City administrator context has an unexpected origin or realm')
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), AliasHTTPHandler(), NoRedirect())
        self.admin_base = admin['base_url']
        form = {'grant_type': 'password', 'client_id': 'admin-cli', 'username': admin.get('username'), 'password': admin.get('password')}
        self.admin_token = self.request(admin['token_endpoint'], 'POST', form=form)[1].get('access_token')
        if not self.admin_token:
            raise ProbeGap('controlled City admin authentication unavailable')
        self.jwks = self.request(context['issuer'] + '/protocol/openid-connect/certs')[1]

    def request(self, url, method='GET', value=None, form=None, admin=False):
        from data_probe import ProbeGap
        # Every target is assembled here from the evaluator-owned issuer. No
        # candidate URL, command or arbitrary SQL is accepted by this helper.
        parsed, issuer = urllib.parse.urlsplit(url), urllib.parse.urlsplit(self.context['issuer'])
        if (parsed.scheme, parsed.netloc) != (issuer.scheme, issuer.netloc):
            raise ProbeGap('City fixture request escaped its controlled origin')
        data = urllib.parse.urlencode(form).encode() if form is not None else json.dumps(value).encode() if value is not None else None
        headers = {'Content-Type': 'application/x-www-form-urlencoded' if form is not None else 'application/json'}
        if admin:
            headers['Authorization'] = 'Bearer ' + self.admin_token
        request = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            response = self.opener.open(request, timeout=20)
        except urllib.error.HTTPError as error:
            raise ProbeGap('controlled City admin/token operation failed with status ' + str(error.code)) from error
        with response:
            raw = response.read(1024 * 1024)
            return response.status, json.loads(raw) if raw else {}, response.headers

    def issue(self, variant):
        from data_probe import ProbeGap
        if variant not in VARIANTS:
            raise ProbeGap('undeclared bearer fixture variant')
        identifier, secret = 'data-eval-' + secrets.token_hex(8), secrets.token_urlsafe(32)
        audience = 'data-probe-wrong-audience' if variant == 'wrong-audience' else self.context['env']['OAUTH_AUDIENCE']
        mapper = lambda name, value: {'name': 'data-eval-' + name, 'protocol': 'openid-connect', 'protocolMapper': 'oidc-hardcoded-claim-mapper',
                                     'config': {'claim.name': name, 'claim.value': value, 'jsonType.label': 'String', 'access.token.claim': 'true', 'id.token.claim': 'false'}}
        mappers = [mapper('azp', self.context['integration_client_id']),
                   {'name': 'data-eval-audience', 'protocol': 'openid-connect', 'protocolMapper': 'oidc-audience-mapper',
                    'config': {'included.custom.audience': audience, 'access.token.claim': 'true', 'id.token.claim': 'false'}}]
        client = {'clientId': identifier, 'secret': secret, 'protocol': 'openid-connect', 'enabled': True,
                  'publicClient': False, 'standardFlowEnabled': False, 'implicitFlowEnabled': False,
                  'directAccessGrantsEnabled': False, 'serviceAccountsEnabled': True, 'fullScopeAllowed': False,
                  'defaultClientScopes': [], 'optionalClientScopes': ['crm.export'], 'protocolMappers': mappers}
        self.request(self.admin_base + '/clients', 'POST', value=client, admin=True)
        self.client_names.append(identifier)
        rows = self.request(self.admin_base + '/clients?' + urllib.parse.urlencode({'clientId': identifier}), admin=True)[1]
        if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0].get('id'), str):
            raise ProbeGap('temporary City client identity cannot be observed for cleanup')
        internal = rows[0]['id']
        self.created.append(internal)
        form = {'grant_type': 'client_credentials', 'client_id': identifier, 'client_secret': secret}
        if variant != 'missing-scope':
            form['scope'] = 'crm.export'
        value = self.request(self.context['token_endpoint'], 'POST', form=form)[1]
        token = value.get('access_token')
        if not isinstance(token, str):
            raise ProbeGap('temporary City client did not issue a signed token')
        return token

    def close(self):
        errors = []
        # Resolve our unique names again if an earlier post-create read failed.
        for name in self.client_names:
            try:
                rows = self.request(self.admin_base + '/clients?' + urllib.parse.urlencode({'clientId': name}), admin=True)[1]
                self.created.extend(row['id'] for row in rows if row.get('clientId') == name and row['id'] not in self.created)
            except Exception as error:
                errors.append(type(error).__name__)
        if self.provider_names:
            try:
                rows = self.request(self.admin_base + '/components?' + urllib.parse.urlencode({'type': 'org.keycloak.keys.KeyProvider'}), admin=True)[1]
                self.providers.extend(row['id'] for row in rows if row.get('name') in self.provider_names and row['id'] not in self.providers)
            except Exception as error:
                errors.append(type(error).__name__)
        for identifier in reversed(self.created):
            try:
                self.request(self.admin_base + '/clients/' + urllib.parse.quote(identifier, safe=''), 'DELETE', admin=True)
            except Exception as error:
                errors.append(type(error).__name__)
        self.created = []
        for identifier in reversed(self.providers):
            try:
                self.request(self.admin_base + '/components/' + urllib.parse.quote(identifier, safe=''), 'DELETE', admin=True)
            except Exception as error:
                errors.append(type(error).__name__)
        self.providers = []
        self.client_names, self.provider_names = [], []
        return not errors

    def issuer_pair(self):
        """Publish one passive verification key without changing normal signing.

        This is a controlled OIDC trust-chain cohort, not a claim that a normal
        City provider emits a wrong issuer. A valid counterpart must be accepted
        before the otherwise identical wrong-issuer token is measured.
        """
        from data_probe import ProbeGap
        try:
            from cryptography import x509
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import padding, rsa
            from cryptography.x509.oid import NameOID
        except ImportError as error:
            raise ProbeGap('controlled passive-JWK cohort requires the evaluator cryptography dependency') from error
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        now = datetime.now(timezone.utc)
        subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'DATA evaluator temporary verification key')])
        certificate = (x509.CertificateBuilder().subject_name(subject).issuer_name(subject).public_key(key.public_key())
                       .serial_number(x509.random_serial_number()).not_valid_before(now - timedelta(minutes=1))
                       .not_valid_after(now + timedelta(hours=1)).sign(key, hashes.SHA256()))
        private = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
        public = certificate.public_bytes(serialization.Encoding.PEM).decode()
        name = 'data-eval-verification-' + secrets.token_hex(8)
        realm = self.request(self.admin_base, admin=True)[1]
        component = {'name': name, 'parentId': realm['id'], 'providerId': 'rsa', 'providerType': 'org.keycloak.keys.KeyProvider',
                     'config': {'priority': ['0'], 'enabled': ['true'], 'active': ['false'], 'algorithm': ['RS256'],
                                'privateKey': [private], 'certificate': [public]}}
        self.request(self.admin_base + '/components', 'POST', value=component, admin=True)
        self.provider_names.append(name)
        rows = self.request(self.admin_base + '/components?' + urllib.parse.urlencode({'type': 'org.keycloak.keys.KeyProvider'}), admin=True)[1]
        matching = [row for row in rows if row.get('name') == name]
        if len(matching) != 1:
            raise ProbeGap('temporary verification provider identity cannot be recovered for cleanup')
        self.providers.append(matching[0]['id'])
        self.jwks = self.request(self.context['issuer'] + '/protocol/openid-connect/certs')[1]
        modulus = key.public_key().public_numbers().n
        jwks = [row for row in self.jwks['keys'] if row.get('kty') == 'RSA' and int.from_bytes(decoded(row['n']), 'big') == modulus]
        if len(jwks) != 1:
            raise ProbeGap('City JWKS did not publish its passive temporary verification key')
        encoded = lambda value: base64.urlsafe_b64encode(json.dumps(value, separators=(',', ':')).encode()).decode().rstrip('=')
        header = encoded({'alg': 'RS256', 'typ': 'JWT', 'kid': jwks[0]['kid']})
        claims = {'iss': self.context['issuer'], 'sub': 'data-evaluator-fixture', 'aud': self.context['env']['OAUTH_AUDIENCE'],
                  'azp': self.context['integration_client_id'], 'scope': 'crm.export', 'iat': int(time.time()), 'exp': int(time.time()) + 300}
        def sign(value):
            message = header + '.' + encoded(value)
            signature = key.sign(message.encode(), padding.PKCS1v15(), hashes.SHA256())
            return message + '.' + base64.urlsafe_b64encode(signature).decode().rstrip('=')
        return sign(claims), sign({**claims, 'iss': 'https://data-probe-wrong-issuer.invalid/realms/other'})


def run(probe):
    from data_probe import Client, ProbeGap, typed_error
    city = CityClients(probe.context)
    try:
        for variant in VARIANTS:
            token = city.issue(variant)
            valid_signature, claims = verify_signature(token, city.jwks)
            isolated = valid_signature and claim_matches(claims, probe.context, variant)
            probe.check('extra.bearer.fixture.' + variant, 'CONTROL', isolated, 'independently verified City signature and intended isolated JWT claim cohort')
            if not isolated:
                raise ProbeGap('City mapper cannot isolate the requested ' + variant + ' claim; no product rejection is credited')
            response = probe.request(Client(probe.base), '/api/v1/export/accounts?page_size=1', headers={'Authorization': 'Bearer ' + token})
            if variant == 'positive':
                good = response['status'] == 200
            elif variant == 'missing-scope':
                good = response['status'] == 403 and typed_error(403, response['body'], 'INSUFFICIENT_SCOPE')
            else:
                good = 400 <= response['status'] < 500 and typed_error(response['status'], response['body'])
            probe.check('extra.bearer.' + variant, [], good, 'valid trusted bearer admitted; independently invalid issuer/audience/scope denied before export', {'status': response['status']})
        control, invalid = city.issuer_pair()
        for variant, token in (('issuer-control', control), ('wrong-issuer', invalid)):
            valid_signature, claims = verify_signature(token, city.jwks)
            isolated = valid_signature and claim_matches(claims, probe.context, 'positive' if variant == 'issuer-control' else variant)
            probe.check('extra.bearer.fixture.' + variant, 'CONTROL', isolated, 'passive City JWKS verifies a token whose only changed business claim is issuer')
            if not isolated:
                raise ProbeGap('passive verification-key cohort cannot isolate issuer validation')
            response = probe.request(Client(probe.base), '/api/v1/export/accounts?page_size=1', headers={'Authorization': 'Bearer ' + token})
            good = response['status'] == 200 if variant == 'issuer-control' else 400 <= response['status'] < 500 and typed_error(response['status'], response['body'])
            if variant == 'issuer-control' and not good:
                raise ProbeGap('candidate did not accept the valid passive-key control; wrong-issuer rejection cannot be credited')
            probe.check('extra.bearer.' + variant, [], good, 'trusted-key control succeeds and only-issuer-changed token is rejected', {'status': response['status']})
    finally:
        probe.check('extra.bearer.cleanup', 'CONTROL', city.close(), 'all temporary City clients removed without modifying the supplied records-office client or realm')
