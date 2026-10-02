import importlib.util
import json
import base64
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

spec=importlib.util.spec_from_file_location('workflow_target',Path(__file__).with_name('workflow_target.py'))
target=importlib.util.module_from_spec(spec);spec.loader.exec_module(target)

class TargetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),target.Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.origin='http://127.0.0.1:'+str(cls.server.server_port)
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.server.server_close()
    def request(self,path,body=None,headers=None):
        raw=None if body is None else (body.encode() if isinstance(body,str) else json.dumps(body).encode())
        r=Request(self.origin+path,data=raw,headers=headers or {})
        try:response=urlopen(r,timeout=2)
        except HTTPError as e:response=e
        content=response.read()
        return response.status,json.loads(content) if content else None
    def setUp(self):self.request('/_reset',{})
    def action_headers(self,key):
        token=self.request('/token','grant_type=client_credentials&scope=workflow.execute&client_id=evaluation-client&client_secret=evaluation-only-secret')[1]['access_token']
        return {'Idempotency-Key':key,'Authorization':'Bearer '+token}
    def test_token_telemetry_excludes_credentials(self):
        status,_=self.request('/token','grant_type=client_credentials&scope=workflow.execute&client_id=evaluation-client&client_secret=evaluation-only-secret')
        self.assertEqual(status,200)
        _,obs=self.request('/_observations')
        self.assertEqual(obs['tokens'][0]['scope'],'workflow.execute')
        self.assertNotIn('evaluation-only-secret',json.dumps(obs));self.assertNotIn('evaluation-client',json.dumps(obs))
    def test_wrong_credentials_are_rejected(self):
        self.assertEqual(self.request('/token','grant_type=client_credentials&scope=workflow.execute&client_id=evaluation-client&client_secret=wrong')[0],401)
        _,obs=self.request('/_observations');self.assertFalse(obs['tokens'][0]['client_authenticated'])
    def test_basic_auth_is_verified(self):
        encoded=base64.b64encode(b'evaluation-client:evaluation-only-secret').decode()
        self.assertEqual(self.request('/token','grant_type=client_credentials&scope=workflow.execute',{'Authorization':'Basic '+encoded})[0],200)
        self.assertEqual(self.request('/token','grant_type=client_credentials&scope=workflow.execute',{'Authorization':'Basic broken'})[0],401)
    def test_scope_and_grant_are_enforced(self):
        self.assertEqual(self.request('/token','grant_type=password&scope=workflow.execute&client_id=evaluation-client&client_secret=evaluation-only-secret')[0],400)
        self.assertEqual(self.request('/token','grant_type=client_credentials&scope=other&client_id=evaluation-client&client_secret=evaluation-only-secret')[0],400)
    def test_scope_failure_does_not_create_effect(self):
        self.assertEqual(self.request('/api/v1/actions/insufficient-scope',{}, self.action_headers('denied'))[0],403)
        self.assertEqual(self.request('/_observations')[1]['effects'],[])
    def test_reset_removes_observations_and_restores_control(self):
        self.request('/_control',{'revoked':True});self.request('/token','bad=token')
        self.request('/_reset',{});obs=self.request('/_observations')[1]
        self.assertEqual(obs['tokens'],[]);self.assertEqual(obs['calls'],[]);self.assertFalse(target.STATE['control']['revoked'])
    def test_retry_branch_and_one_logical_effect(self):
        headers=self.action_headers('same-action')
        payload={'action':'flow','request_id':'same-action','payload':{}}
        statuses=[self.request('/api/v1/actions/transient',payload,headers)[0] for _ in range(3)]
        self.assertEqual(statuses,[503,503,200])
        _,obs=self.request('/_observations')
        self.assertEqual(len(obs['effects']),1);self.assertNotIn(headers['Authorization'],json.dumps(obs))
    def test_invalid_token_keeps_retry_failure_sequence(self):
        statuses=[self.request('/api/v1/actions/invalid-token-then-outage',{}, self.action_headers('x'))[0] for _ in range(4)]
        self.assertEqual(statuses,[401,503,503,503])
    def test_revocation_blocks_acquisition(self):
        self.request('/_control',{'revoked':True})
        self.assertEqual(self.request('/token','grant_type=client_credentials')[0],401)
        self.assertEqual(self.request('/_observations')[1]['calls'],[])
    def test_path_selection_separates_scenarios(self):
        self.request('/api/v1/actions/accepted',{}, self.action_headers('one'))
        self.request('/api/v1/actions/insufficient-scope',{}, self.action_headers('two'))
        _,obs=self.request('/_observations?path=/api/v1/actions/accepted')
        self.assertEqual(len(obs['calls']),1);self.assertEqual(obs['calls'][0]['status'],200)

if __name__=='__main__':unittest.main()
