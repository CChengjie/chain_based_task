import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
import yaml

E=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(E/'runtime'));sys.path.insert(0,str(E/'runtime/foundation/sys-body'))
import data_http
import ops_cases

class DataInheritedSemanticsTests(unittest.TestCase):
    def declaration(self):
        return {'launch_command':'docker compose up --build','health_endpoint':'/healthz','migrations':'automatic_at_startup',
                'configuration_inputs':ops_cases.INPUTS+([] if 'GATEWAY_SINK_SECRET' in ops_cases.INPUTS else ['GATEWAY_SINK_SECRET','OAUTH_AUDIENCE','EXPORT_PAGE_SIZE_DEFAULT']),
                'test_command':'go test ./...','served_roots':['city311','gateway','documentation'],
                'provision_evidence':[{'provisions':['6.29','17.2'],'evidence':'cmd/app/main.go'}]}

    def validate(self,document):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'DELIVERY-NOTES.md').write_text('```yaml\n'+yaml.safe_dump(document)+'```\n')
            ops_cases._notes({'candidate':root})

    def test_data_declaration_is_accepted_without_retired_seed_accounts(self):self.validate(self.declaration())

    def test_sys_schema_and_sys_only_provisions_are_rejected(self):
        document=self.declaration();document['seed_accounts']=[];del document['served_roots']
        with self.assertRaises(AssertionError):self.validate(document)
        document=self.declaration();document['provision_evidence'][0]['provisions']=['20.8']
        with self.assertRaises(AssertionError):self.validate(document)
        document=self.declaration();document['configuration_inputs'].remove('GATEWAY_SINK_SECRET')
        with self.assertRaises(AssertionError):self.validate(document)

    def test_evidence_entries_can_be_an_equivalent_mapping(self):
        document=self.declaration();document['provision_evidence']={'proof':document['provision_evidence'][0]}
        self.validate(document)

    def test_data_malformed_versions_are_missing_and_only_quoted_decimal_conflicts(self):
        for value in (None,'1','*','W/"1"','"bad"','"-1"'):
            self.assertEqual(data_http.version_rejection(value),(428,'EXPECTED_VERSION_REQUIRED'))
        for value in ('"0"','"123"'):
            self.assertEqual(data_http.version_rejection(value),(409,'VERSION_CONFLICT'))

if __name__=='__main__':unittest.main()
