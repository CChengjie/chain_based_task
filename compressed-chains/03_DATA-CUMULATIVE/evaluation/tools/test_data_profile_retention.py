import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

SOURCE=Path(__file__).resolve().parents[1]/'runtime/foundation/sys-body/identity_cases.py'
spec=importlib.util.spec_from_file_location('profile_identity_cases',SOURCE)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class ProfileRetentionTests(unittest.TestCase):
    def execute(self,change):
        class Client:
            state={'display_name':'Before','email_opt_out':True,'preferred_language':'VI',
                   'version':4,'updated_at':'2026-01-01T00:00:00Z'}
            def request(self,method,path,body=None):
                if method=='PATCH':
                    self.state={**self.state,**body,'version':5,'updated_at':'2026-01-01T00:00:01Z',**change}
                return 200,dict(self.state),{}
        with patch.object(module,'_new_account',return_value=('test-id','test-email','test-password')),patch.object(module,'_login'):
            module.case_profile_retains_omitted(Client(),{})

    def test_data_transaction_metadata_may_advance(self):
        self.execute({})

    def test_omitted_business_field_change_is_still_rejected(self):
        for change in ({'email_opt_out':False},{'preferred_language':'EN'}):
            with self.subTest(change=change),self.assertRaisesRegex(AssertionError,'omitted profile field changed'):
                self.execute(change)


if __name__=='__main__':unittest.main()
