import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
import network_probe as probe

class Tests(unittest.TestCase):
    def state(self,root):
        (root/'gate').mkdir();(root/'capture').mkdir()
        state=root/'state.json';state.write_text(json.dumps({'project':'c311-eval-capture-defense','compose':str(root/'compose.json'),
            'scratch':str(root),'capture':str(root/'capture'),'capture_root':str(root/'capture'),'gate':str(root/'gate'),
            'targets':[['192.0.2.2',5432]],'segments':[]}))
        return state
    def attach(self,state,logs='capture-prepared-v1\nlistening on any',running=True):
        calls=[]
        def command(args,timeout=45):
            calls.append(args)
            if args[1]=='compose':return 'app'
            if args[1]=='inspect':
                if args[2]=='app':return json.dumps([{'NetworkSettings':{'Networks':{'owned':{'IPAddress':'192.0.2.1'}}},'State':{'StartedAt':'now'}}])
                return json.dumps([{'State':{'Running':running,'ExitCode':0 if running else 1}}])
            if args[1]=='exec':return 'net:[123]'
            if args[1]=='logs':return logs
            return ''
        with patch.object(probe,'command',side_effect=command),patch.object(probe.subprocess,'run',return_value=subprocess.CompletedProcess([],0,'',logs)),patch.object(probe.time,'sleep'),patch.object(probe.time,'monotonic',side_effect=range(20)):
            probe.attach(state)
        return calls
    def test_each_segment_uses_new_capture_directory_and_prepares_inside_observer(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);state=self.state(root)
            calls=self.attach(state);first=json.loads(state.read_text())
            self.assertNotEqual(first['capture'],str(root/'capture'))
            launch=next(args for args in calls if args[1]=='run')
            self.assertEqual(launch[launch.index('--entrypoint')+1],'sh')
            self.assertIn('capture-prepared-v1',' '.join(launch))
            self.assertTrue((root/'gate/open').exists())
            (root/'gate/open').unlink();first['segments']=[{'status':'PASS'}];state.write_text(json.dumps(first))
            self.attach(state);second=json.loads(state.read_text())
            self.assertNotEqual(first['capture'],second['capture'])
            self.assertEqual(second['capture_preparation']['status'],'PASS')
    def test_missing_preparation_receipt_or_exited_observer_never_opens_gate(self):
        for logs,running in [('listening on any',True),('capture-prepared-v1',True),('capture-prepared-v1\nlistening on any',False)]:
            with self.subTest(logs=logs,running=running),tempfile.TemporaryDirectory() as folder:
                root=Path(folder);state=self.state(root)
                with self.assertRaises(probe.ProbeError):self.attach(state,logs,running)
                self.assertFalse((root/'gate/open').exists())
                value=json.loads(state.read_text());self.assertIn('observer_startup_error',value)
                self.assertTrue(value['monitor'])
    def test_existing_segment_directory_is_rejected_without_reuse(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);state=self.state(root);(root/'capture/segment-1').mkdir()
            with self.assertRaises(FileExistsError):self.attach(state)
            self.assertFalse((root/'gate/open').exists())
    def test_unknown_launch_outcome_keeps_exact_cleanup_state_without_retry(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);state=self.state(root);calls=[]
            def command(args,timeout=45):
                if args[1]=='compose':return 'app'
                if args[1]=='inspect':return json.dumps([{'NetworkSettings':{'Networks':{'owned':{'IPAddress':'192.0.2.1'}}},'State':{'StartedAt':'now'}}])
                if args[1]=='run':calls.append(args);raise subprocess.TimeoutExpired('docker',45)
                return ''
            with patch.object(probe,'command',side_effect=command),self.assertRaises(subprocess.TimeoutExpired):probe.attach(state)
            self.assertEqual(len(calls),1);value=json.loads(state.read_text())
            self.assertEqual(value['capture'],str(root/'capture/segment-1'))
            self.assertTrue(value['monitor']);self.assertFalse((root/'gate/open').exists())
            Path(value['capture'],'traffic.pcap').write_bytes(b'partial capture')
            with patch.object(probe,'command') as cleanup:probe.cleanup(state)
            self.assertFalse(Path(value['capture'],'traffic.pcap').exists())
            cleanup.assert_called_once_with(['docker','rm','-f',value['monitor']])
    def test_window_check_rejects_pending_or_failed_observer_but_allows_planned_stop(self):
        for values in [{'pending_transition':{'operation':'restart'}},{'observer_startup_error':{'kind':'capture-failed'}},{'monitor':'failed'}]:
            with tempfile.TemporaryDirectory() as folder:
                state=self.state(Path(folder));body=json.loads(state.read_text());body.update(values);state.write_text(json.dumps(body))
                with patch.object(probe,'command',return_value=json.dumps([{'State':{'Running':False,'ExitCode':1}}])):
                    with self.assertRaises(probe.ProbeError):probe.check_window(state)
        for values in [{'monitor':None},{'monitor':None,'finished':True},{'monitor':None,'cleanup':True}]:
            with tempfile.TemporaryDirectory() as folder:
                state=self.state(Path(folder));body=json.loads(state.read_text());body.update(values);state.write_text(json.dumps(body))
                with patch.object(probe,'command',side_effect=AssertionError('planned stop needs no inspection')):probe.check_window(state)
    def test_fatal_receipt_retains_prior_forbidden_attempts_without_certifying_window(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);state=self.state(root);value=json.loads(state.read_text())
            value.update(pending_transition={'operation':'restart'},segments=[{'segment':1,'status':'FAIL','attempts':[{'kind':'tcp_syn','destination':'192.0.2.9','port':5999,'allowed':False}]}])
            state.write_text(json.dumps(value));output=root/'failure.json'
            result=subprocess.run([sys.executable,str(Path(probe.__file__)),'check','--state',str(state),'--output',str(output)],capture_output=True,text=True)
            self.assertEqual(result.returncode,20);receipt=json.loads(output.read_text())
            self.assertEqual(receipt['status'],'INFRA_ERROR');self.assertFalse(receipt['window_complete'])
            self.assertEqual(receipt['completed_segment_forbidden_attempts'],1)
            self.assertEqual(receipt['completed_segments'],value['segments'])

if __name__=='__main__':unittest.main()
