import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

RUNTIME=Path(__file__).resolve().parents[1]/'runtime'
spec=importlib.util.spec_from_file_location('run_data_probe',RUNTIME/'run_data_probe.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class DataProbeDispatchTests(unittest.TestCase):
    def arguments(self,directory,group):
        return ['--base-url','http://127.0.0.1:43210','--context-json',str(Path(directory)/'context.json'),
                '--output',str(Path(directory)/'receipt.json'),'--group',group]

    def test_only_fixed_groups_and_bundled_program_can_run(self):
        for group in module.GROUPS:
            args=module.parse_args(self.arguments('/tmp',group))
            command=module.command(args)
            self.assertEqual(Path(command[1]),RUNTIME/'data_probe.py')
            self.assertEqual(command[-2:],['--group',group])
        for group in ['../candidate/script','gateway; echo secret','all --candidate /etc/passwd']:
            with contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):
                module.parse_args(self.arguments('/tmp',group))

    def test_timeout_is_explicit_probe_error_not_product_pass(self):
        class Process:
            pid=12345
            def __init__(self):self.count=0
            def wait(self,timeout):
                self.count+=1
                if self.count==1:raise subprocess.TimeoutExpired('fixed-probe',timeout)
                return -15
        with tempfile.TemporaryDirectory() as directory,patch.object(module.subprocess,'Popen',return_value=Process()) as start,patch.object(module.os,'killpg') as kill:
            self.assertEqual(module.main(self.arguments(directory,'gateway')),20)
            receipt=json.loads((Path(directory)/'receipt.json').read_text())
            self.assertEqual(receipt['status'],'INFRA_ERROR')
            self.assertEqual(receipt['checks'],[])
            self.assertIn('900',receipt['coverage_gaps'][0])
            self.assertTrue(start.call_args.kwargs['start_new_session'])
            kill.assert_called_once()

    def test_large_import_uses_its_fixed_observation_budget(self):
        for group,budget in [('gateway',900),('import',3600),('all',9000)]:
            with self.subTest(group=group),tempfile.TemporaryDirectory() as directory:
                with patch.object(module.subprocess,'Popen') as start:
                    start.return_value.wait.return_value=0
                    self.assertEqual(module.main(self.arguments(directory,group)),0)
                    start.return_value.wait.assert_called_once_with(timeout=budget)

if __name__=='__main__':unittest.main()
