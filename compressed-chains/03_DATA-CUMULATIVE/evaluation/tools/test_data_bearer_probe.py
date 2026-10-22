import base64
import json
from pathlib import Path
import sys
import time
import unittest

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / 'runtime'))
import data_bearer_probe as bearer
from data_probe import ProbeGap


class SignedClaimObserverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from cryptography.hazmat.primitives.asymmetric import rsa
        cls.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        numbers = cls.key.public_key().public_numbers()
        encode = lambda n: base64.urlsafe_b64encode(n.to_bytes((n.bit_length() + 7) // 8, 'big')).decode().rstrip('=')
        cls.jwks = {'keys': [{'kid': 'owned-test-key', 'kty': 'RSA', 'n': encode(numbers.n), 'e': encode(numbers.e)}]}

    def signed(self, claims):
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        encode = lambda raw: base64.urlsafe_b64encode(raw).decode().rstrip('=')
        header = encode(json.dumps({'alg': 'RS256', 'kid': 'owned-test-key'}).encode())
        payload = encode(json.dumps(claims).encode())
        message = header + '.' + payload
        return message + '.' + encode(self.key.sign(message.encode(), padding.PKCS1v15(), hashes.SHA256()))

    def test_independent_signature_verifier_rejects_body_tampering(self):
        token = self.signed({'azp': 'registered', 'iss': 'https://city.example'})
        valid, claims = bearer.verify_signature(token, self.jwks)
        self.assertTrue(valid)
        pieces = token.split('.')
        pieces[1] = base64.urlsafe_b64encode(b'{"azp":"attacker"}').decode().rstrip('=')
        self.assertFalse(bearer.verify_signature('.'.join(pieces), self.jwks)[0])
        self.assertFalse(bearer.verify_signature(token, {'keys': []})[0])

    def test_claim_cohorts_isolate_one_required_condition(self):
        context = {'issuer': 'https://city.example', 'integration_client_id': 'registered', 'env': {'OAUTH_AUDIENCE': 'product'}}
        claims = {'iss': context['issuer'], 'azp': 'registered', 'aud': 'product', 'scope': 'crm.export', 'exp': int(time.time()) + 300}
        self.assertTrue(bearer.claim_matches(claims, context, 'positive'))
        variants = {'wrong-issuer': {'iss': 'https://data-probe-wrong-issuer.invalid/realms/other'}, 'wrong-audience': {'aud': 'data-probe-wrong-audience'}, 'missing-scope': {'scope': ''}}
        for name, changed in variants.items():
            self.assertTrue(bearer.claim_matches({**claims, **changed}, context, name))
            self.assertFalse(bearer.claim_matches({**claims, **changed, 'azp': 'unregistered'}, context, name))
        self.assertFalse(bearer.claim_matches({**claims, 'exp': int(time.time()) - 1}, context, 'positive'))

    def test_ambiguous_duplicate_claim_is_not_an_isolated_fixture(self):
        with self.assertRaises(ValueError):
            bearer.unique_json(b'{"iss":"first","iss":"second"}')

    def test_fixture_http_cannot_leave_controlled_origin(self):
        city = object.__new__(bearer.CityClients)
        city.context = {'issuer': 'http://identity.city.example:12345/realms/city311'}
        with self.assertRaises(ProbeGap):
            city.request('https://attacker.example/collect')

    def test_fixed_checks_have_current_dag_owners(self):
        index = json.loads((E / 'review/data-source-contract-index.json').read_text())
        known = {o['id'] for n in index['nodes'] for o in n['observables']} | {'CONTROL'}
        self.assertTrue(all(oid in known for ids in bearer.checks().values() for oid in ids))


if __name__ == '__main__':
    unittest.main()
