import importlib.util
from pathlib import Path
import tempfile
import unittest

path = Path(__file__).resolve().parents[1]/'runtime/go_test_probe.py'
spec = importlib.util.spec_from_file_location('probe', path)
probe = importlib.util.module_from_spec(spec); spec.loader.exec_module(probe)

class Tests(unittest.TestCase):
    def test_candidate_shell_is_never_executed(self):
        result = probe.probe(Path('/not-read'), {'parse_ok':True,'document':{'test_command':'go test ./...; touch /owned'}}, Path('/not-created'))
        self.assertFalse(result['test_command_supported'])

    def test_test_container_has_no_network_or_writable_source(self):
        command = probe.container_command('/candidate', '/modules', False)
        self.assertEqual(command[command.index('--network')+1], 'none')
        self.assertIn('type=bind,src=/candidate,dst=/src,readonly', command)
        self.assertIn('type=bind,src=/modules,dst=/go/pkg/mod,readonly', command)
        self.assertIn('--read-only', command)
        self.assertIn('--memory', command)
        self.assertEqual(command[-5:], ['go','test','-json','-count=1','./...'])

    def test_skip_does_not_count_as_test_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            events = Path(directory)/'events'
            events.write_text('{"Test":"TestDatabase","Action":"skip"}\n{"Action":"pass"}\n')
            self.assertEqual(probe.inspect_test_events(events), {'passed_tests':0,'failed_tests':0,'skipped_tests':1})

if __name__=='__main__': unittest.main()
