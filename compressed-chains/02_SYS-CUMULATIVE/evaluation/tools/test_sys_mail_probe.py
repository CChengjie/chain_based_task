import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('sys_mail_probe',Path(__file__).resolve().parents[1]/'runtime/sys_mail_probe.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class Tests(unittest.TestCase):
    def probe(self):return module.MailProbe('http://127.0.0.1',{'env':{'MAIL_SENDER':'mail@city.example','SESSION_SECRET':'secret-not-public'}})
    def event(self,start,reply,code=421):return {'started':start,'replies':[{'at':reply,'code':code}]}
    def test_real_retry_boundaries_accept_overhead_but_reject_early_or_late(self):
        events=[self.event(10,10.1),self.event(11.2,11.3),self.event(16.4,16.5)]
        self.assertTrue(module.timing(events)[1])
        for starts in ((10,10.2,10.4),(10,11.2,13),(10,15,21)):
            wrong=[self.event(value,value+.01) for value in starts]
            self.assertFalse(module.timing(wrong)[1])
    def test_notification_translation_variant_is_detected(self):
        probe=self.probe();expected=module.CATALOGUE['account.password_reset.completed']['VI']
        message={'Subject':expected['subject'],'Text':expected['body'],'From':{'Address':'mail@city.example'}}
        probe.notification('VI','account.password_reset.completed',message)
        self.assertTrue(all(c['status']=='PASS' for c in probe.checks))
        probe=self.probe();message['Subject']='wrong translation';probe.notification('VI','account.password_reset.completed',message)
        self.assertEqual(probe.checks[0]['status'],'FAIL')
    def test_notification_secret_fails_without_exporting_secret(self):
        probe=self.probe();probe.notification('EN','account.password_reset.completed',{'Subject':'secret-not-public','Text':'secret-not-public'})
        self.assertEqual(probe.checks[-1]['status'],'FAIL')
        self.assertNotIn('secret-not-public',json.dumps(probe.checks))
    def test_reset_link_is_the_only_variable_body_exception(self):
        probe=self.probe();expected=module.CATALOGUE['account.password_reset.request']['EN']
        probe.known_secrets.append('one-time-reset-token')
        message={'Subject':expected['subject'],'Text':expected['body']+'\n\nhttps://app.example/reset?token=one-time-reset-token','From':{'Address':'mail@city.example'}}
        probe.notification('EN','account.password_reset.request',message,allow_token='one-time-reset-token')
        self.assertTrue(all(c['status']=='PASS' for c in probe.checks))
    def test_cleanup_failure_is_visible_and_container_cleanup_still_attempted(self):
        observer=object.__new__(module.ProtocolObserver);observer.rule=['owned-rule'];observer.started=True;observer.name='owned-observer';observer.context={}
        observer.firewall=lambda operation:(_ for _ in ()).throw(module.ProbeError('denied'))
        with patch.object(module,'command') as command:
            with self.assertRaises(module.ProbeError):observer.close()
            command.assert_called_once_with(['docker','rm','-f','owned-observer'],{})
    def test_arbitrary_city_commands_are_rejected(self):
        for prefix in (['sh','-c','anything'],['docker','compose','--project-name','production','--env-file','/tmp/env','-f','/tmp/compose']):
            with self.assertRaises(module.ProbeError):module.city_prefix({'services_compose':prefix})
    def test_allowed_delivery_member_variants_have_same_observation(self):
        explicit={'delivery_id':'a','delivery_key':'k','delivery_state':'ACCEPTED','attempts':1,'terminal_outcome':'250','recipients':['a@b.test']}
        alternate={'id':'a','key':'k','state':'ACCEPTED','attempt_count':1,'outcome':'250','to':['a@b.test']}
        self.assertEqual(module.delivery_projection(explicit,complete=True),module.delivery_projection(alternate,complete=True))
        self.assertEqual(module.delivery_projection({'key':'k'},{'Location':'/api/v1/staff/mail/a'}),{'delivery_id':'a','delivery_key':'k'})
    def test_unknown_or_conflicting_delivery_shape_is_probe_gap(self):
        for value in ({'opaque_result':'unknown'}, {'id':'a','delivery_id':'b','key':'k'}):
            with self.assertRaises(module.ProbeError):module.delivery_projection(value)

    def scope_result(self, fault=None, alternate=False):
        recipients=[]
        class Client:
            def __init__(self,url):self.url=url;self.actor=None
            def request(self,method,path,body=None):
                if path=='/api/v1/session':
                    self.actor=body['login_identifier'];return 200,{},{}
                if method=='GET' and path=='/api/v1/staff/mail/delivery':
                    if self.actor=='sanitation.agent' and fault!='scope-bypass':
                        return 403,{'error':'UNAUTHENTICATED' if fault=='wrong-error' else 'FORBIDDEN'},{}
                    if self.actor=='platform.admin' and fault=='admin-denied':
                        return 403,{'error':'FORBIDDEN'},{}
                    body={'key':'key','to':recipients,'state':'ACCEPTED','attempt_count':1,'outcome':'250'} if alternate else {'delivery_key':'key','recipients':recipients,'delivery_state':'ACCEPTED','attempts':1,'terminal_outcome':'250'}
                    if fault=='different-record' and self.actor=='streets.supervisor':body['key' if alternate else 'delivery_key']='wrong'
                    return 200,body,{}
                raise AssertionError('unexpected request')
        with patch.object(module,'Client',Client):
            probe=module.MailProbe('http://127.0.0.1',{'env':{'SEED_STAFF_PASSWORD':'private-password'}})
            for name in ('notifications','normal','protocols','outage'):setattr(probe,name,lambda:None)
            def send(client,payload):
                recipients.extend(payload['recipients'])
                return {'delivery_id':'delivery','delivery_key':'key'}
            probe.send=send
            return probe.run()

    def test_delivery_scope_legal_representations_are_checked(self):
        expected={'scope.owner-read','scope.supervisor-read','scope.manager-read','scope.admin-read','scope.outside-denied'}
        for alternate in (False,True):
            result=self.scope_result(alternate=alternate)
            self.assertEqual(result['status'],'PASS')
            self.assertTrue(expected<={row['id'] for row in result['checks']})

    def test_delivery_scope_bypasses_and_overrestriction_are_detected(self):
        for fault in ('scope-bypass','wrong-error','admin-denied','different-record'):
            with self.subTest(fault=fault):
                result=self.scope_result(fault)
                self.assertEqual(result['status'],'FAIL')
                self.assertNotIn('private-password',json.dumps(result))
                self.assertNotIn('private-recipient',json.dumps(result))

if __name__=='__main__':unittest.main()
