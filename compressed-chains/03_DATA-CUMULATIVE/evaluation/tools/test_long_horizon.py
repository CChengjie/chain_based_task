import importlib.util
from pathlib import Path
import tempfile
import json
from unittest.mock import patch
from http.cookiejar import Cookie
from types import SimpleNamespace
from email.message import Message
from io import BytesIO
import unittest

path = Path(__file__).resolve().parents[1]/'runtime/long_horizon.py'
spec = importlib.util.spec_from_file_location('long_horizon',path)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class FakeClock:
    def __init__(self): self.now=0;self.waits=[]
    def clock(self): return self.now
    def wait(self,seconds): self.waits.append(seconds);self.now+=seconds

class SchedulerTests(unittest.TestCase):
    def test_real_contract_durations_are_fixed(self):
        self.assertEqual((module.RESET_TTL,module.LINK_TTL,module.IDLE_TTL,module.ABSOLUTE_TTL),(900,900,1800,28800))
        self.assertLess(module.KEEPALIVE_INTERVAL,module.IDLE_TTL)

    def test_scheduler_orders_boundaries_without_shortening(self):
        fake=FakeClock();scheduler=module.Scheduler(fake.clock,fake.wait);observed=[]
        for deadline in (28805,895,905,1790,1805,28790):
            scheduler.add(deadline,str(deadline),lambda deadline=deadline:observed.append((deadline,fake.clock())))
        scheduler.run(lambda name,action:action(),lambda name,remaining:None)
        self.assertEqual(observed,[(d,d) for d in (895,905,1790,1805,28790,28805)])
        self.assertLessEqual(max(fake.waits),30)

    def test_handler_can_add_sliding_expiry_event(self):
        fake=FakeClock();scheduler=module.Scheduler(fake.clock,fake.wait);observed=[]
        scheduler.add(1790,'touch',lambda:scheduler.add(fake.clock()+1805,'expired',lambda:observed.append(fake.clock())))
        scheduler.run(lambda name,action:action(),lambda name,remaining:None)
        self.assertEqual(observed,[3595])

    def test_compose_prefix_rejects_arbitrary_command(self):
        for command in (['sh','-c','touch /tmp/no'],['docker','compose','--project-name','other','--file','/tmp/a'],['docker','compose','--project-name','c311-eval-test','--file','/tmp/a','down']):
            with self.assertRaises(module.ProbeError):module.fixed_compose({'compose':command})

    def test_server_expiry_is_probed_with_cookie_even_if_browser_would_drop_it(self):
        cookie=Cookie(0,'city311_session','private-cookie',None,False,'127.0.0.1',False,False,'/',True,False,1,False,None,None,{})
        client=module.SessionProbeClient(SimpleNamespace(url='http://127.0.0.1',jar=[cookie]))
        observed=[]
        class Response(BytesIO):
            status=200
            headers=Message()
        class Opener:
            def open(self,request,timeout):
                observed.append(request.get_header('Cookie'))
                return Response(b'{}')
        client.opener=Opener()
        client.request('GET','/api/v1/account/profile')
        self.assertEqual(observed,['city311_session=private-cookie'])

    def test_dynamic_identity_keeps_required_admin_attributes(self):
        class Opener:
            def open(self,*args,**kwargs):return BytesIO(b'{"access_token":"private"}')
        principal={'emailVerified':True,'attributes':{'actor_type':['constituent'],'department_codes':['STREETS'],'district_codes':['CENTRAL'],'city_roles':['constituent']}}
        for saved in (principal,{'emailVerified':True}):
            replies=[(200,{}),(200,None),(201,None),(200,[saved])]
            with patch.object(module.urllib.request,'build_opener',return_value=Opener()),patch.object(module,'json_request',side_effect=replies) as calls:
                if 'attributes' in saved:module.provision_identity({'identity_origin':'http://identity.city.example','identity_admin':{'username':'controlled-admin','password':'controlled-admin-password'},'federated_password':'controlled-federated-password'},'test-user','test@resident.example')
                else:
                    with self.assertRaises(module.ProbeError):module.provision_identity({'identity_origin':'http://identity.city.example','identity_admin':{'username':'controlled-admin','password':'controlled-admin-password'},'federated_password':'controlled-federated-password'},'test-user','test@resident.example')
                self.assertEqual(calls.call_args_list[1].args[2]['unmanagedAttributePolicy'],'ADMIN_EDIT')

    def test_setup_smoke_never_claims_lifetime_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'result.json'
            runner=module.LongHorizon('http://127.0.0.1',{},output)
            runner.schedule_reset=runner.schedule_link=runner.schedule_idle=lambda expired:runner.scheduler.add(999999,'boundary',lambda:None)
            runner.schedule_absolute=lambda:runner.scheduler.add(999999,'absolute',lambda:None)
            runner.schedule_attachment=lambda owned,expired:runner.scheduler.add(999999,'attachment',lambda:None)
            with patch.object(module,'fixed_compose'):
                self.assertEqual(runner.run(setup_only=True),0)
            result=json.loads(output.read_text())
            self.assertEqual(result['status'],'SETUP_ONLY')
            self.assertTrue(all(item['status']=='NOT_RUN' for item in result['checks'] if not item['id'].startswith('setup.')))

    def test_receipt_does_not_publish_private_context(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'result.json'
            runner=module.LongHorizon('http://127.0.0.1',{'env':{'PASSWORD':'private-must-not-appear'}},output)
            runner.receipt()
            self.assertNotIn('private-must-not-appear',output.read_text())
            self.assertIn('17.9',output.read_text())

    def test_attachment_uses_issued_clock_and_reauthenticates_owner(self):
        for owned in (False,True):
            for expired in (False,True):
                with self.subTest(owned=owned,expired=expired), tempfile.TemporaryDirectory() as directory:
                    clock=FakeClock();issued={'before':0,'after':1,'token':'private','metadata':{}}
                    actions=[];client=object()
                    probe=SimpleNamespace(declaration_sha256='hash',accepted=lambda *args:actions.append(('accepted',clock.now)) or {},
                                          denied=lambda *args:actions.append(('denied',clock.now)) or {})
                    with patch.object(module.time,'monotonic',side_effect=clock.clock),patch.object(module.attachments,'ReceiptProbe',return_value=probe),\
                         patch.object(module.attachments,'actor',return_value=(client,'identifier','password')),\
                         patch.object(module.attachments,'stage',return_value=issued),patch.object(module.attachments,'relogin') as relogin:
                        runner=module.LongHorizon('http://unused',{},Path(directory)/'result.json')
                        runner.scheduler=module.Scheduler(clock.clock,clock.wait)
                        runner.schedule_attachment(owned,expired);runner.scheduler.run(runner.execute,lambda *args:None)
                    self.assertEqual(actions,[('accepted',0),('denied' if expired else 'accepted',3606 if expired else 3590)])
                    self.assertEqual(relogin.call_count,int(owned));self.assertEqual(runner.checks[0]['status'],'PASS')

    def test_attachment_coverage_requires_all_real_boundaries(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'result.json';runner=module.LongHorizon('http://unused',{},output)
            runner.attachment_capability_sha256='hash';runner.receipt()
            self.assertTrue(json.loads(output.read_text())['coverage_gaps'])
            runner.checks=[{'id':'attachment.'+kind+'.'+boundary,'status':'PASS'} for kind in ('anonymous','owner') for boundary in ('before','after')]
            runner.receipt();self.assertEqual(json.loads(output.read_text())['coverage_gaps'],[])

if __name__=='__main__':unittest.main()
