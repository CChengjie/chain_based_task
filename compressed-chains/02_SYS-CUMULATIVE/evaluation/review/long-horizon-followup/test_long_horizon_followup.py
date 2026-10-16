import importlib.util
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'runtime/foundation/sys-body'))
spec=importlib.util.spec_from_file_location('long_horizon_followup',HERE/'long_horizon.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class Tests(unittest.TestCase):
    def test_unspecified_success_code_accepts_204_but_rejects_failure(self):
        for status in (200,202,204):
            client=SimpleNamespace(request=lambda *args:(status,None,{}))
            self.assertIsNone(module.request_status(client,'DELETE','/api/v1/session',None,'success'))
        with self.assertRaises(AssertionError):
            module.request_status(SimpleNamespace(request=lambda *args:(401,{},{})),'DELETE','/api/v1/session',None,'success')

    def test_declared_text_and_html_query_adapters_do_not_fetch_links(self):
        with patch.object(module.urllib.request,'build_opener',side_effect=AssertionError('URL must not be fetched')):
            self.assertEqual(module.reset_token_from_message({'Text':'Reset: https://city.example/reset?token=synthetic%2Btoken'}),'synthetic+token')
            self.assertEqual(module.reset_token_from_message({'HTML':'<a href="https://city.example/reset?a=1&amp;reset_code=other">reset</a>'},
                {'source':'HTML','query_parameter':'reset_code'}),'other')

    def test_unknown_or_ambiguous_link_representation_is_probe_gap(self):
        for message,adapter in [({'Text':'https://city.example/reset/code-in-path'},None),
                                ({'Text':'https://city.example/?token=a&token=b'},None),
                                ({'Text':'https://city.example/?token=a https://city.example/?token=b'},None),
                                ({'Text':'https://city.example/?token=a'},{'shell':'anything'})]:
            with self.assertRaises(module.ProbeError):module.reset_token_from_message(message,adapter)

    def test_before_boundary_missed_or_crossed_is_probe_error(self):
        with patch.object(module.time,'monotonic',return_value=900):
            with self.assertRaises(module.ProbeError):module.before_deadline(900,lambda:None)
        with patch.object(module.time,'monotonic',side_effect=[899,901]):
            with self.assertRaises(module.ProbeError):
                module.before_deadline(900,lambda:(_ for _ in ()).throw(AssertionError('expired product response')))

    def test_idle_renewal_detects_fixed_expiry_mutant(self):
        for sliding in (False,True):
            with self.subTest(sliding=sliding),tempfile.TemporaryDirectory() as directory:
                clock=[0];last=[0]
                def request(method,path,body):
                    now=clock[0];valid=now < (last[0]+1800 if sliding else 1800)
                    if valid:last[0]=now
                    return (200,{}, {}) if valid else (401,{'error':'UNAUTHENTICATED'}, {})
                client=SimpleNamespace(request=request)
                with patch.object(module.time,'monotonic',side_effect=lambda:clock[0]),\
                     patch.object(module,'create_account',return_value=(client,'identifier','email','old-password')),\
                     patch.object(module,'login',return_value=(0,0,'actor')),\
                     patch.object(module,'SessionProbeClient',side_effect=lambda value:value):
                    runner=module.LongHorizon('http://unused',{},Path(directory)/'result.json')
                    runner.scheduler=module.Scheduler(lambda:clock[0],lambda delay:clock.__setitem__(0,clock[0]+delay))
                    runner.schedule_idle(False);runner.scheduler.run(runner.execute,lambda *args:None)
                observed={item['id']:item['status'] for item in runner.checks}
                self.assertEqual(observed['session.idle.sliding-before'],'PASS' if sliding else 'FAIL')
                if sliding:self.assertEqual(observed['session.idle.sliding-after'],'PASS')

    def test_successful_reset_verifies_new_and_old_password(self):
        with tempfile.TemporaryDirectory() as directory:
            clock=[0];calls=[]
            def request(client,method,path,body,expected,error=None):
                calls.append((path,body,expected,error));return {}
            with patch.object(module.time,'monotonic',side_effect=lambda:clock[0]),\
                 patch.object(module,'create_account',return_value=(object(),'identifier','email','old-password')),\
                 patch.object(module,'request_status',side_effect=request),\
                 patch.object(module,'wait_messages',return_value=[{}]),\
                 patch.object(module,'full_message',return_value={'Text':'https://city.example/reset?token=synthetic'}),\
                 patch.object(module,'Client',return_value=object()),patch.object(module,'login') as login:
                runner=module.LongHorizon('http://unused',{},Path(directory)/'result.json')
                runner.scheduler=module.Scheduler(lambda:clock[0],lambda delay:clock.__setitem__(0,clock[0]+delay))
                runner.schedule_reset(False);runner.scheduler.run(runner.execute,lambda *args:None)
            self.assertEqual(runner.checks[0]['status'],'PASS')
            self.assertIn(('/api/v1/session',{'login_identifier':'identifier','password':'old-password'},401,'UNAUTHENTICATED'),calls)
            changed=next(body['new_password'] for path,body,expected,error in calls if path.endswith('/confirm') and expected=='success')
            self.assertEqual(login.call_args.args[1:],('identifier',changed))


if __name__=='__main__':unittest.main()
