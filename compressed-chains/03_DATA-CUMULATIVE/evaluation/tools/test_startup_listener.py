import http.server
import json
from pathlib import Path
import subprocess
import sys
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
import startup_listener as probe


class Tests(unittest.TestCase):
    def test_targets_are_local_and_port_bounded(self):
        for address,expected in ((':1',('127.0.0.1',1)),('[::]:65535',('::1',65535)),
                                 ('[::1]:8080',('::1',8080)),('127.0.0.1:8080',('127.0.0.1',8080))):
            self.assertEqual(probe.target(address),expected)
        for address in (':0',':65536','[::]:0','[::1]:65536','https://foreign.example',
                        'user@localhost:8080','localhost:8080/private','remote.example:8080'):
            with self.subTest(address=address),self.assertRaises(ValueError):probe.target(address)

    def test_non_success_http_response_is_listener_evidence_but_not_readiness(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_GET(self):
                self.send_response(503 if self.path=='/healthz' else 404)
                self.end_headers();self.wfile.write(b'private-product-body')
        server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
        self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        script='import os;os.readlink=lambda path:"synthetic-namespace"\n'+probe.SCRIPT
        result=subprocess.run([sys.executable,'-c',script,'127.0.0.1',str(server.server_port),'any-http','1'],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        receipt=json.loads(result.stdout)
        self.assertTrue(receipt['listener_open']);self.assertFalse(receipt['ready'])
        self.assertEqual(receipt['http_status'],503)
        self.assertNotIn('private-product-body',result.stdout+result.stderr)

    def test_controlled_helper_and_cleanup_are_bound_to_owned_container(self):
        inspected=SimpleNamespace(stdout=json.dumps([{'Config':{'Labels':{'com.docker.compose.project':'c311-eval-test'}}}]))
        observed=SimpleNamespace(stdout=json.dumps({'status':'OBSERVED','listener_open':True,'ready':True,'namespace':'net:[123]'}))
        removed=SimpleNamespace(returncode=0,stderr='')
        with patch.object(probe.subprocess,'run',side_effect=[inspected,observed,removed]) as run:
            receipt=probe.observe('a'*64,'c311-eval-test','[::1]:8080')
        self.assertEqual(receipt['status'],'OBSERVED');self.assertTrue(receipt['cleanup'])
        command=run.call_args_list[1].args[0]
        self.assertEqual(command[command.index('--network')+1],'container:'+'a'*64)
        for arg in ('--pull=never','--read-only','--cap-drop','--pids-limit','--memory','--cpus',probe.IMAGE):self.assertIn(arg,command)
        self.assertNotIn('--mount',command);self.assertNotIn('sh',command)
        self.assertEqual(command[-4:],['::1','8080','ready','120'])
        self.assertEqual(run.call_args_list[2].args[0],['docker','rm','-f',receipt['helper']])

    def test_timeout_and_cleanup_failure_remain_infrastructure_errors(self):
        inspected=SimpleNamespace(stdout=json.dumps([{'Config':{'Labels':{'com.docker.compose.project':'c311-eval-test'}}}]))
        for removed,cleanup in ((SimpleNamespace(returncode=0,stderr=''),True),
                                (SimpleNamespace(returncode=1,stderr='daemon unavailable'),False)):
            with patch.object(probe.subprocess,'run',side_effect=[inspected,subprocess.TimeoutExpired('docker',155),removed]):
                receipt=probe.observe('a'*64,'c311-eval-test','[::1]:8080')
            self.assertEqual(receipt['status'],'INFRA_ERROR')
            self.assertFalse(receipt['listener_open']);self.assertEqual(receipt['cleanup'],cleanup)

    def test_foreign_container_is_never_joined(self):
        inspected=SimpleNamespace(stdout=json.dumps([{'Config':{'Labels':{'com.docker.compose.project':'another-project'}}}]))
        with patch.object(probe.subprocess,'run',return_value=inspected) as run:
            receipt=probe.observe('a'*64,'c311-eval-test','[::1]:8080')
        self.assertEqual(run.call_count,1)
        self.assertEqual(receipt['status'],'INFRA_ERROR');self.assertTrue(receipt['cleanup'])


if __name__=='__main__':unittest.main()
