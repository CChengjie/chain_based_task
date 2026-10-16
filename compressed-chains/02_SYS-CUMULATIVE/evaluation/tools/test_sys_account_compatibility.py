"""Account observations accept specification-permitted representation choices."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime/foundation/sys-body'))
import evaluate
import identity_cases


class AccountCompatibilityTests(unittest.TestCase):
    def test_public_projection_does_not_require_an_invented_display_name(self):
        class Client:
            def request(self, method, path, body=None):
                return 200, {'actor_id': '', 'application_roles': ['public_visitor'], 'department_codes': [], 'district_codes': [], 'display_name': '', 'capabilities': []}, {}
        evaluate.run_case('SYS-PUBLIC-SESSION', {'client': Client()})

    def test_both_email_representations_preserve_profile_observation(self):
        for email_key in ('email', 'verified_email'):
            class Client:
                def __init__(self):
                    self.profile = {'display_name': 'Resident', email_key: 'resident@example.test', 'preferred_language': 'EN', 'actor_type': 'constituent', 'login_identifier': 'resident', 'contact_category': 'RESIDENT', 'email_opt_out': False}
                def request(self, method, path, body=None):
                    if method == 'PATCH':
                        self.profile.update(body)
                    return 200, dict(self.profile), {}
            client = Client()
            for case in ('SYS-PROFILE', 'SYS-PROFILE-SHAPE'):
                evaluate.run_case(case, {'client': client, 'actor_id': 'id'})

    def test_immutable_identifier_checks_effect_not_invented_error_code(self):
        for status, code in ((422, 'INVALID_VALUE'), (400, 'UNEDITABLE'), (200, None)):
            class Client:
                def __init__(self):
                    self.profile = {'display_name': 'Before', 'login_identifier': 'original', 'preferred_language': 'EN', 'contact_category': 'RESIDENT', 'email_opt_out': False}
                def request(self, method, path, body=None):
                    if method == 'PATCH' and 'login_identifier' in body:
                        return status, {'error': code, 'errors': [{'field':'/login_identifier','code':code}]}, {}
                    if method == 'PATCH':
                        self.profile.update(body)
                    return 200, dict(self.profile), {}
            with patch.object(identity_cases, '_new_account', return_value=('original','resident@example.test','Password-123!')), patch.object(identity_cases, '_login'):
                identity_cases.case_profile_editable_fields(Client(), {})

    def test_mutated_identifier_still_fails(self):
        class Client:
            def __init__(self):
                self.profile = {'display_name':'Before', 'login_identifier':'original'}
            def request(self, method, path, body=None):
                if method == 'PATCH':
                    self.profile.update(body)
                return 200, dict(self.profile), {}
        with patch.object(identity_cases, '_new_account', return_value=('original','resident@example.test','Password-123!')), patch.object(identity_cases, '_login'):
            with self.assertRaises(AssertionError):
                identity_cases.case_profile_editable_fields(Client(), {})


if __name__ == '__main__':
    unittest.main()
