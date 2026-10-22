import importlib.util
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'runtime/foundation/sys-body'))
spec=importlib.util.spec_from_file_location('long_horizon_followup',HERE.parent/'runtime/long_horizon.py')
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


    def absolute_checks(self, *, early_expiry=False, delayed=False, separate_infra=False):
        with tempfile.TemporaryDirectory() as directory:
            clock=[0]
            def request(method,path,body):
                expired=clock[0]>=(3600 if early_expiry else module.ABSOLUTE_TTL)
                return (401,{'error':'UNAUTHENTICATED'}, {}) if expired else (200,{}, {})
            client=SimpleNamespace(request=request)
            def wait(delay):clock[0]+=delay+(module.IDLE_TTL if delayed else 0)
            with patch.object(module.time,'monotonic',side_effect=lambda:clock[0]), \
                 patch.object(module,'create_account',return_value=(client,'identifier','email','password')), \
                 patch.object(module,'login',return_value=(0,0,'actor')), \
                 patch.object(module,'SessionProbeClient',side_effect=lambda value:value), \
                 patch.object(module,'fixed_compose'),patch.object(module,'restart_application',return_value={'ready':True}):
                runner=module.LongHorizon('http://unused',{},Path(directory)/'result.json')
                runner.scheduler=module.Scheduler(lambda:clock[0],wait)
                runner.progress=lambda *args:None
                runner.schedule_reset=runner.schedule_link=runner.schedule_idle=lambda expired:None
                runner.schedule_attachment=lambda owned,expired:None
                if separate_infra:
                    runner.scheduler.add(3700,'unrelated.fixture',lambda:(_ for _ in ()).throw(module.ProbeError('fixture unavailable')))
                code=runner.run()
                return runner,code

    def test_absolute_early_expiry_keeps_product_failure_for_dependent_checks(self):
        runner,code=self.absolute_checks(early_expiry=True)
        observed={item['id']:item for item in runner.checks}
        first=observed['session.absolute.keepalive-3600']
        self.assertEqual(first['status'],'FAIL')
        self.assertIn('observed 401',first['actual'])
        for name in ('session.absolute.keepalive-4800','session.absolute.before','session.absolute.after'):
            self.assertEqual(observed[name]['status'],'FAIL')
            self.assertIn('session.absolute.keepalive-3600',observed[name]['actual'])
        self.assertEqual(runner.status,'FAIL')
        self.assertEqual(code,1)

    def test_absolute_normal_lifetime_and_real_missed_window_are_unchanged(self):
        runner,code=self.absolute_checks()
        self.assertEqual((runner.status,code),('PASS',0))
        runner,code=self.absolute_checks(delayed=True)
        self.assertEqual((runner.status,code),('INFRA_ERROR',20))
        self.assertTrue(any(item['status']=='INFRA_ERROR' for item in runner.checks))

    def test_absolute_product_failure_does_not_hide_independent_infrastructure_error(self):
        runner,code=self.absolute_checks(early_expiry=True,separate_infra=True)
        self.assertEqual((runner.status,code),('INFRA_ERROR',20))
        unrelated=next(item for item in runner.checks if item['id']=='unrelated.fixture')
        self.assertEqual(unrelated['status'],'INFRA_ERROR')


    def test_restart_health_timeout_is_product_failure_but_control_failure_is_infrastructure(self):
        for command_status in (0,1):
            with self.subTest(command_status=command_status):
                clock=[0]
                client=SimpleNamespace(request=lambda *args:(503,{},{}))
                with patch.object(module,'fixed_compose',return_value=['controlled-compose']), \
                     patch.object(module.subprocess,'run',return_value=SimpleNamespace(returncode=command_status)), \
                     patch.object(module,'Client',return_value=client), \
                     patch.object(module.time,'monotonic',side_effect=lambda:clock[0]), \
                     patch.object(module.time,'sleep',side_effect=lambda delay:clock.__setitem__(0,clock[0]+delay)):
                    with self.assertRaises(AssertionError if command_status==0 else module.ProbeError):
                        module.restart_application({},'http://unused')
                self.assertEqual(clock[0],120 if command_status==0 else 0)

    def test_attachment_quick_preserves_restart_failure_classification(self):
        probe=SimpleNamespace(declaration_sha256='hash',accepted=lambda *args:None,denied=lambda *args:None)
        for failure,expected in [(AssertionError('readiness not recovered'),'FAIL'),(module.ProbeError('compose failed'),'INFRA_ERROR')]:
            with self.subTest(expected=expected), \
                 patch.object(module.attachments,'ReceiptProbe',return_value=probe), \
                 patch.object(module.attachments,'Client',return_value=object()), \
                 patch.object(module.attachments,'actor',return_value=(object(),'identifier','password')), \
                 patch.object(module.attachments,'stage',return_value={'token':'synthetic'}):
                result=module.attachments.quick('http://unused',{},lambda *args:(_ for _ in ()).throw(failure))
            self.assertEqual(result['status'],expected)
            self.assertEqual(result['checks'][-1]['status'],expected)


if __name__=='__main__':unittest.main()
