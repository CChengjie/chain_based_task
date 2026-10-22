import copy
import json
from pathlib import Path
import unittest

import extend_configuration_acceptance as generator


class Tests(unittest.TestCase):
    def setUp(self):
        self.cases={'cases':[]};self.bindings={'bindings':[]}
        self.projection={'nodes':[{'contract_id':generator.identity(key),'scope':'current',
                                  'observables':[{'observable_id':generator.observable(key,suffix),'statement':suffix}
                                                 for suffix in ('syntax','rejection','diagnostic','secrecy')]}
                                 for key in generator.KEYS]}

    def generate(self):
        return generator.generate(self.cases,self.projection,self.bindings)

    def test_every_input_has_independent_valid_acceptance_and_restoration(self):
        bundle=self.generate();owners={b['assertion_id']:b for b in bundle['bindings']}
        positive=[case for case in bundle['cases'] if case['id'].startswith('config-valid-')]
        self.assertEqual({next(iter(case['steps'][0]['environment'])) for case in positive},set(generator.KEYS))
        for case in positive:
            self.assertEqual(len(case['steps'][0]['environment']),1)
            self.assertEqual(case['steps'][0]['expect_exit'],'zero')
            self.assertEqual(case['steps'][0]['assertions'][0]['matcher'],{'exit':'zero','listener':'open'})
            self.assertEqual(case['steps'][-1]['environment'],{})
            self.assertTrue(all(owners[a['id']]['observable_id'].endswith('.syntax') for s in case['steps'] for a in s['assertions']))

    def test_explicit_boundaries_include_characters_ports_and_saml_url_forms(self):
        values=dict(generator.VALID['SESSION_SECRET'])
        self.assertEqual(len(values['32-unicode']),32)
        self.assertGreater(len(values['32-unicode'].encode()),32)
        self.assertEqual(set(dict(generator.VALID['MAIL_SMTP_ADDR'])),{'port-1','port-65535','ipv4','ipv6'})
        self.assertTrue({'query','fragment','userinfo'}<=set(dict(generator.VALID['SAML_METADATA_URL'])))

    def test_invalid_diagnostics_count_and_value_secrecy_are_separate_assertions(self):
        for case in self.generate()['cases']:
            if not case['id'].startswith('config-form-'):continue
            diagnostic,secrecy=case['steps'][1]['assertions']
            self.assertEqual(diagnostic['matcher']['json_document_count'],1)
            value=next(iter(case['steps'][0]['environment'].values()))
            self.assertIn(json.dumps(value),secrecy['matcher']['predicate'])

    def test_no_source_mutation_or_coverage_claim(self):
        original=copy.deepcopy((self.cases,self.projection,self.bindings))
        bundle=self.generate()
        self.assertEqual((self.cases,self.projection,self.bindings),original)
        self.assertTrue(bundle['draft_only'])
        self.assertTrue(all(row['certification_state']=='unverified' for row in bundle['audit']))

    def test_old_catch_all_ownership_is_corrected_without_changing_ids(self):
        key='SESSION_SECRET';aid='core.invalid.session_secret.exit'
        self.bindings['bindings']=[{'assertion_id':aid,'contract_id':generator.identity(key),'observable_id':generator.observable(key,'secrecy')}]
        updates=self.generate()['binding_updates']
        self.assertEqual(updates[0]['assertion_id'],aid)
        self.assertEqual(updates[0]['observable_id'],generator.observable(key,'rejection'))

    def test_existing_cases_are_not_duplicated(self):
        first=self.generate();self.cases['cases']=first['cases']
        self.assertEqual(self.generate()['cases'],[])


if __name__=='__main__':unittest.main()
