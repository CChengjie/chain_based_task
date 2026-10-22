"""Authored check IDs are definitions, never fabricated runtime PASS evidence."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import extend_identity_cases as identity
import extend_publication_cases as publication
import certify_identity


class AuthoringTests(unittest.TestCase):
    def prepare(self, root, observable):
        for name, value in {
            'config/cases.json': {'cases': []},
            'config/manifest.json': {'case_order': [], 'current_cases': [], 'contract_scope': {}},
            'review/assertion-bindings.json': {'bindings': []},
            'config/contract-evaluators.json': {'nodes': [{'contract_id': 'TEST', 'scope': 'current', 'requirement_source_refs': ['13'], 'observables': [{'observable_id': observable}]}]},
        }.items():
            path=root/name;path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(value))

    def test_identity_extends_old_inventory_without_rewriting_receipt(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);self.prepare(root,'sys-federated-signout.11-21')
            receipt=root/'old.json'
            receipt.write_text(json.dumps({'schema':'sys-identity-matrix-v1','status':'PASS','coverage_gaps':[],
                'checks':[{'id':p+'.old-cookie-rejected','observable_id':'sys-federated-signout.11-21','status':'PASS'} for p in ('oidc','saml')]}))
            original=receipt.read_bytes()
            with patch.object(identity,'E',root):identity.generate(receipt)
            rule=json.loads((root/'config/cases.json').read_text())['cases'][0]['steps'][0]['assertions'][0]['rule']
            for provider in ('oidc','saml'):
                for suffix in ('old-cookie-visitor','old-cookie-protected-denied'):self.assertIn(provider+'.'+suffix,rule)
            self.assertEqual(receipt.read_bytes(),original)

    def test_publication_adds_metadata_for_every_old_history_label(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);self.prepare(root,'sys-publication-history.13-13')
            paths=[]
            for mode in ('initial','lifecycle'):
                path=root/(mode+'.json');paths.append(path)
                path.write_text(json.dumps({'schema':'sys-publication-matrix-v1','mode':mode,'status':'PASS','coverage_gaps':[],
                    'checks':[{'id':f'lifecycle.content.{key}.history-keeps-existing','observable_id':'sys-publication-history.13-13','status':'PASS'} for key in ('HOME','TERMS')] if mode=='lifecycle' else []}))
            original=[path.read_bytes() for path in paths]
            with patch.object(publication,'E',root):publication.generate(*paths)
            cases=json.loads((root/'config/cases.json').read_text())['cases']
            rule=next(c for c in cases if c['id']=='complete-publication-lifecycle')['steps'][0]['assertions'][0]['rule']
            for key in ('HOME','TERMS'):self.assertIn(f'lifecycle.content.{key}.history-keeps-metadata',rule)
            self.assertEqual([path.read_bytes() for path in paths],original)

    def test_oidc_flow_cannot_be_certified_by_session_success(self):
        self.assertNotIn('SYS-OIDC-FLOW',certify_identity.SCENARIOS)
        self.assertIn('SYS-OIDC-FLOW',certify_identity.EXCLUDED)


if __name__=='__main__':unittest.main()
