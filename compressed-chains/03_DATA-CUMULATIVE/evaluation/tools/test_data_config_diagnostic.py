import importlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime/foundation/sys-body'))
module=importlib.import_module('ops_cases')


class ConfigurationDiagnosticTests(unittest.TestCase):
    def execute(self,extra=None):
        record={'level':'error','component':'bootstrap','event':'config_invalid','input':'EXPORT_PAGE_SIZE_DEFAULT',**(extra or {})}
        class Result:
            returncode=2
            stdout=''
            stderr='Container evaluator-20261016-0 Running\n'+json.dumps(record)+'\n'
        context={'client':object(),'env':{'GATEWAY_SINK_SECRET':'runtime-private-credential'},'compose':['docker','compose']}
        with patch.object(module,'INPUTS',['EXPORT_PAGE_SIZE_DEFAULT']),patch.object(module.subprocess,'run',return_value=Result()):
            module.run_ops_case('SYS-OPS-CONFIG-VALIDATION',context)

    def test_controller_ids_and_unrelated_numeric_metadata_are_allowed(self):
        self.execute({'code':400,'timestamp':'2026-10-16T00:00:00Z'})

    def test_disclosed_short_invalid_input_is_rejected(self):
        for value in ('0',0):
            with self.subTest(value=value),self.assertRaises(AssertionError):self.execute({'raw_value':value})

    def test_runtime_credential_is_still_rejected(self):
        with self.assertRaisesRegex(AssertionError,'credential'):
            self.execute({'message':'failed with runtime-private-credential'})


if __name__=='__main__':unittest.main()
