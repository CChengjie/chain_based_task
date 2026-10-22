import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('sys_mail_probe',Path(__file__).resolve().parents[1]/'runtime/sys_mail_probe.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class Tests(unittest.TestCase):
    def probe(self):return module.MailProbe('http://127.0.0.1',{'env':{'MAIL_SENDER':'mail@city.example','SESSION_SECRET':'secret-not-public'}})
    def event(self,start,reply,code=421):return {'started':start,'replies':[{'at':reply,'code':code}]}
    def test_city_lifecycle_error_is_reported_as_probe_error(self):
        with patch.object(module,'control_service',create=True,side_effect=RuntimeError('binding changed')),self.assertRaises(module.ProbeError):
            module.controlled_city_service({'env':{}},'mail','stop')
    def test_city_lifecycle_receipt_is_retained(self):
        receipt={'status':'PASS','service':'mail','operation':'stop','dependency_bindings':{'services':{}}}
        context={'env':{'FIXTURE_ONLY':'example'}}
        with patch.object(module,'control_service',create=True,return_value=receipt) as control:
            self.assertIs(module.controlled_city_service(context,'mail','stop'),receipt)
        self.assertEqual(context['city_lifecycle'],[receipt])
        self.assertEqual(control.call_args.args[1]['FIXTURE_ONLY'],'example')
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
        observer=object.__new__(module.ProtocolObserver);observer.rules=[('PREROUTING',['owned-rule']),('POSTROUTING',['owned-return-rule'])];observer.started=True;observer.name='owned-observer';observer.context={}
        attempted=[]
        def firewall(operation,chain,rule):
            attempted.append(chain)
            raise module.ProbeError('denied')
        observer.firewall=firewall;observer.container_present=lambda:True
        with patch.object(module,'command') as command:
            with self.assertRaises(module.ProbeError):observer.close()
            command.assert_called_once_with(['docker','rm','-f','owned-observer'],{})
        self.assertEqual(attempted,['POSTROUTING','PREROUTING'])
    def test_smtp_fault_rules_are_exact_and_only_use_owned_city_namespace(self):
        observer=object.__new__(module.ProtocolObserver);observer.container='owned-city-mail';observer.context={}
        with patch.object(module,'command',return_value='') as command:
            observer.firewall('-I','PREROUTING',['fixed-rule'])
        args=command.call_args.args[0]
        self.assertIn('container:owned-city-mail',args)
        self.assertEqual(args[-3:],['-I','PREROUTING','fixed-rule'])
    def test_rule_installation_keeps_unknown_outcome_for_cleanup(self):
        observer=object.__new__(module.ProtocolObserver);observer.rules=[];observer.name='owned-observer'
        def firewall(operation,chain,rule):
            if chain=='PREROUTING':raise module.ProbeError('denied')
        observer.firewall=firewall
        with self.assertRaises(module.ProbeError):observer.install_rules('172.18.0.2','172.18.0.3','172.18.0.4')
        self.assertEqual([chain for chain,rule in observer.rules],['POSTROUTING','PREROUTING'])
        rule=observer.rules[0][1]
        self.assertEqual(rule[rule.index('--ctorigdst')+1],'172.18.0.3')
        self.assertEqual(rule[rule.index('--to-source')+1],'172.18.0.3')
    def test_cleanup_checks_unknown_rule_outcome_and_removes_only_present_rules(self):
        observer=object.__new__(module.ProtocolObserver);observer.rules=[('POSTROUTING',['return']),('PREROUTING',['destination'])];observer.started=False;observer.name='owned'
        calls=[]
        def firewall(operation,chain,rule):
            calls.append((operation,chain))
            return chain=='POSTROUTING'
        observer.firewall=firewall;observer.close()
        self.assertEqual(calls,[('-C','PREROUTING'),('-C','POSTROUTING'),('-D','POSTROUTING')])
        self.assertEqual(observer.rules,[])
    def test_absent_rule_is_distinct_from_unavailable_docker_or_permissions(self):
        observer=object.__new__(module.ProtocolObserver);observer.container='owned-city';observer.context={}
        absent=subprocess.CompletedProcess([],1,'','iptables: Bad rule (does a matching rule exist in that chain?).')
        with patch.object(module.subprocess,'run',return_value=absent):self.assertFalse(observer.firewall('-C','PREROUTING',['exact']))
        for result in (subprocess.CompletedProcess([],1,'','Cannot connect to Docker'),subprocess.CompletedProcess([],4,'','Permission denied')):
            with patch.object(module.subprocess,'run',return_value=result),self.assertRaises(module.ProbeError):observer.firewall('-C','PREROUTING',['exact'])
    def test_city_project_must_belong_to_the_same_application(self):
        with tempfile.TemporaryDirectory() as folder:
            config=Path(folder)/'compose';config.touch()
            context={'compose':['docker','compose','--project-name','c311-eval-one','--file',str(config)],
                     'services_compose':['docker','compose','--project-name','c311-eval-other-city','--env-file',str(config),'--file',str(config)]}
            with patch.object(module,'command') as command,self.assertRaises(module.ProbeError):module.ProtocolObserver(context)
            command.assert_not_called()
    def test_container_create_unknown_outcome_retains_cleanup_intent(self):
        with tempfile.TemporaryDirectory() as folder:
            config=Path(folder)/'compose';config.touch()
            prefix=['docker','compose','--project-name','c311-eval-one','--file',str(config)]
            city=['docker','compose','--project-name','c311-eval-one-city','--env-file',str(config),'--file',str(config)]
            context={'compose':prefix,'services_compose':city,'private_root':folder,
                     'env':{'MAIL_SMTP_ADDR':'mail.city.example:1025','MAIL_SMTP_USERNAME':'fixture','MAIL_SMTP_PASSWORD':'private'}}
            observer=module.ProtocolObserver(context);removed=[]
            def command(args,context,timeout=60):
                if args==prefix+['ps','-q','application']:return 'app-id'
                if args==city+['ps','-q','mail']:return 'mail-id'
                if args[:2]==['docker','inspect']:
                    project,ip=('c311-eval-one','172.18.0.2') if args[2]=='app-id' else ('c311-eval-one-city','172.18.0.3')
                    return json.dumps([{'Config':{'Labels':{'com.docker.compose.project':project}},'NetworkSettings':{'Networks':{'owned':{'IPAddress':ip}}}}])
                if args[:2]==['docker','run']:
                    if '--name' in args:raise subprocess.TimeoutExpired('docker',60)
                    return '1'
                if args[:3]==['docker','rm','-f']:removed.append(args[-1])
                return ''
            with patch.object(module,'prepare_observer_image'),patch.object(module,'controlled_city_service',create=True),patch.object(module,'command',side_effect=command),patch.object(observer,'container_present',side_effect=[False,True]):
                with self.assertRaises(subprocess.TimeoutExpired):observer.start()
                self.assertTrue(observer.started);observer.close()
            self.assertEqual(removed,[observer.name])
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
