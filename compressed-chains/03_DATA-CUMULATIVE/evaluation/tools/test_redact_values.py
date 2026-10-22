import importlib.util
import json
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('redact_values',Path(__file__).resolve().parents[1]/'runtime/redact_values.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class Tests(unittest.TestCase):
    def test_metadata_url_credentials_are_not_published(self):
        value='https://fixture-user:fixture-password@identity.city.example/metadata?realm=city'
        result=module.redact(json.dumps({'SAML_METADATA_URL':value}),{})
        self.assertNotIn('fixture-password',result)
        self.assertNotIn('fixture-user',result)
        self.assertIn('identity.city.example/metadata',json.loads(result)['SAML_METADATA_URL'])

    def test_literal_credential_inside_assertion_is_not_published(self):
        secret='fixture-seed-credential'
        text=json.dumps({'matcher':{'predicate':f'contains("{secret}")|not'}})
        result=module.redact(text,{'SEED_STAFF_PASSWORD':secret})
        self.assertNotIn(secret,result);self.assertIn('contains',json.loads(result)['matcher']['predicate'])

    def test_escaped_and_unicode_values_remain_valid_json(self):
        secret='sensitive"值\\'
        for ascii in (True,False):
            result=module.redact(json.dumps({'value':secret},ensure_ascii=ascii),{'SESSION_SECRET':secret})
            self.assertEqual(json.loads(result)['value'],'<REDACTED_RUNTIME_SECRET>')

if __name__=='__main__':unittest.main()
