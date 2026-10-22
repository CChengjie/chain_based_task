"""A browser clearing its cookie is insufficient evidence of session revocation."""
import http.cookiejar
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
import identity_matrix as module


class SignoutTests(unittest.TestCase):
    def exercise(self, revoke, signout_status=200, profile_only=False):
        sessions = {'first', 'independent'}
        signed_out=set()

        class Client:
            def __init__(self, url):
                self.jar = http.cookiejar.CookieJar()

            def request(self, method, path):
                token = next((cookie.value for cookie in self.jar), '')
                if method == 'DELETE':
                    signed_out.add(token)
                    if revoke:
                        sessions.discard(token)
                    self.jar.clear()
                    return signout_status, {}, {}
                if path == '/api/v1/session':
                    return 200, {'actor_id': 'account' if token in sessions else None,'application_roles':['staff'] if token in sessions else ['public_visitor']}, {}
                if profile_only and token in signed_out and path=='/api/v1/account/profile':return 401,{},{}
                return (200 if token in sessions else 401), {}, {}

        def client(token):
            value = Client('http://fixture')
            value.jar.set_cookie(http.cookiejar.Cookie(0, 'session', token, None, False, 'fixture', False, False, '/', True, False, None, True, None, None, {}))
            return value

        with patch.object(module.evaluate, 'Client', Client):
            matrix = module.Matrix('http://fixture', {})
            if revoke:
                matrix.signout('oidc', client('first'), client('independent'))
            else:
                with self.assertRaisesRegex(AssertionError, 'old-cookie-visitor' if profile_only else 'old-cookie-rejected'):
                    matrix.signout('oidc', client('first'), client('independent'))
            return matrix.checks

    def test_revoked_cookie_replay_fails_but_other_session_stays_valid(self):
        self.assertTrue(all(c['status'] == 'PASS' for c in self.exercise(True)))

    def test_only_clearing_browser_cookie_is_detected(self):
        checks = self.exercise(False)
        self.assertEqual(checks[-1]['id'], 'oidc.old-cookie-rejected')
        self.assertEqual(checks[-1]['status'], 'FAIL')

    def test_successful_no_content_signout_is_allowed(self):
        self.assertTrue(all(c['status'] == 'PASS' for c in self.exercise(True,204)))

    def test_profile_only_denial_cannot_mask_live_session(self):
        checks=self.exercise(False,profile_only=True)
        self.assertEqual(checks[-1]['id'],'oidc.old-cookie-visitor')
        self.assertEqual(checks[-1]['status'],'FAIL')


if __name__ == '__main__':
    unittest.main()
