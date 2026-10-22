import importlib.util
import json
from pathlib import Path
import unittest
import socket
import socketserver
import threading
import time
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

spec = importlib.util.spec_from_file_location('probe', Path(__file__).with_name('sys_foundation_probe.py'))
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)

class FoundationProbeTests(unittest.TestCase):
    def test_supported_layouts_do_not_require_reference_names(self):
        for record in [
            {'id':'opaque-id','display_name':'marker','created_at':'2026-01-01T00:00:00Z'},
            {'person_key':'opaque-id','legal_name':'marker','revision':8},
            {'pk':42,'payload':{'ID':'opaque-id','DisplayName':'marker'}},
            {'pk':42,'payload':json.dumps({'ID':'opaque-id','DisplayName':'marker'})},
        ]:
            self.assertTrue(probe.contains_value(record, 'opaque-id'))
            self.assertTrue(probe.contains_value(record, 'marker'))

    def test_substring_does_not_identify_a_record(self):
        self.assertFalse(probe.contains_value({'payload':'prefixopaque-idsuffix'}, 'opaque-id'))

    def test_counterexample_identity_or_timestamp_changes_hash(self):
        original={'id':'opaque-id','name':'marker','version':1,'updated_at':'2026-01-01T00:00:00Z'}
        for change in [{'id':'replacement'},{'version':2},{'updated_at':'2026-01-02T00:00:00Z'},{'name':'overwritten'}]:
            self.assertNotEqual(probe.digest(original),probe.digest({**original,**change}))

    def test_catalog_identifiers_are_quoted_as_data(self):
        self.assertEqual(probe.identifier('public"; DROP TABLE people;--'),'"public""; DROP TABLE people;--"')

    def test_untrusted_context_executable_is_rejected(self):
        with self.assertRaises(probe.ProbeError):
            probe.Probe({'compose':['sh','-c','anything']},'http://localhost')

    def test_class_snapshot_supports_flat_and_nested_record_rows(self):
        for row in [{'opaque_key':'actor-id','display':'marker','rev':7}, {'entry':{'ID':'actor-id','name':'marker'},'created':'2026-01-01'}]:
            instance = probe.Probe.__new__(probe.Probe)
            instance.schema = lambda: [{'table_schema':'alternate','table_name':'people'}]
            instance.sql = lambda statement, row=row: json.dumps(row)
            result = instance.class_snapshot({'accounts/0':['actor-id','marker']})
            self.assertEqual(len(result['classes']['accounts/0']), 1)

    def test_unexplained_or_cross_family_aggregate_is_a_gap(self):
        instance = probe.Probe.__new__(probe.Probe)
        instance.schema = lambda: [{'table_schema':'public','table_name':'opaque'}]
        instance.sql = lambda statement: json.dumps({'encrypted':'unreadable'})
        with self.assertRaises(probe.ProbeError):
            instance.class_snapshot({'accounts/0':['actor-id','marker']})
        instance.sql = lambda statement: json.dumps({'whole_state':{'person':['actor-id','marker'],'brand':['brand-text']}})
        with self.assertRaises(probe.ProbeError):
            instance.class_snapshot({'accounts/0':['actor-id','marker'],'branding/0':['brand-text']})

    def test_previously_identified_lost_record_remains_product_failure(self):
        instance = probe.Probe.__new__(probe.Probe)
        instance.schema = lambda: [{'table_schema':'public','table_name':'people'}]
        instance.sql = lambda statement: ''
        result = instance.class_snapshot({'accounts/0':['actor-id','marker']}, allow_missing=True)
        self.assertEqual(result['classes']['accounts/0'], [])

    def test_shutdown_connection_observation_rejects_http_and_timeout(self):
        class Server(socketserver.ThreadingTCPServer):
            allow_reuse_address = True
            daemon_threads = True
        for response in (b'HTTP/1.1 200 OK\r\nContent-Length: 0\r\n\r\n',
                         b'HTTP/1.1 503 Unavailable\r\nContent-Length: 0\r\n\r\n',
                         b'HTTP/1.', None, b''):
            with self.subTest(response=response):
                class Handler(socketserver.BaseRequestHandler):
                    def handle(self):
                        self.request.recv(2048)
                        if response is None:
                            time.sleep(.7)
                        elif response:
                            self.request.sendall(response)
                with Server(('127.0.0.1',0),Handler) as server:
                    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
                    refused,reason=probe.listener_refusal('http://127.0.0.1:'+str(server.server_address[1]))
                    server.shutdown();thread.join()
                self.assertEqual(refused,response==b'',reason)

    def test_shutdown_connection_refusal_is_a_positive_observation(self):
        with patch.object(probe.socket,'create_connection',side_effect=ConnectionRefusedError()):
            self.assertEqual(probe.listener_refusal('http://127.0.0.1:1'),(True,'connection_refused'))
        with patch.object(probe.socket,'create_connection',side_effect=socket.gaierror()):
            with self.assertRaises(probe.ProbeError):probe.listener_refusal('http://missing.invalid:1')

    def test_shutdown_timing_uses_same_daemon_event_clock_and_inclusive_deadline(self):
        for nanos,wanted in ((10_000_000_000,True),(10_000_000_001,False)):
            events=[{'Action':'kill','Actor':{'ID':'owned','Attributes':{'signal':'15'}},'timeNano':1_000_000_000},
                    {'Action':'die','Actor':{'ID':'owned','Attributes':{}},'timeNano':1_000_000_000+nanos}]
            timing=probe.shutdown_event_timing(events,'owned')
            self.assertEqual(timing['within_deadline'],wanted)
        events=events[:1]
        self.assertFalse(probe.shutdown_event_timing(events,'owned')['within_deadline'])
        with self.assertRaises(probe.ProbeError):probe.shutdown_event_timing([], 'owned')
        with self.assertRaises(probe.ProbeError):probe.shutdown_event_timing([None], 'owned')
        events[0]['Actor']['Attributes']['signal']='9'
        with self.assertRaises(probe.ProbeError):probe.shutdown_event_timing(events,'owned')

    def test_restart_policy_is_preserved_as_controlled_docker_arguments(self):
        for policy,argument in (({'Name':'always','MaximumRetryCount':0},'always'),
                                ({'Name':'unless-stopped','MaximumRetryCount':0},'unless-stopped'),
                                ({'Name':'on-failure','MaximumRetryCount':3},'on-failure:3'),
                                ({'Name':'no','MaximumRetryCount':0},'no')):
            self.assertEqual(probe.restart_policy_argument(policy),argument)
        for policy in ({'Name':'unrecognized'}, {'Name':'on-failure','MaximumRetryCount':-1}, None):
            with self.assertRaises(probe.ProbeError):probe.restart_policy_argument(policy)

    def test_completed_request_cannot_certify_inflight_grace(self):
        instance=probe.Probe.__new__(probe.Probe);instance.context={}
        instance.prepare_account=Mock(return_value=('actor','marker','previous'))
        instance.snapshot=Mock(return_value={'record_sha256':{'public.accounts':[]}})
        instance.acquire_lock=Mock(return_value=object())
        instance.release_lock=Mock()
        instance.request=Mock(return_value=(200,{'preferred_language':'EN'}))
        instance.base='http://localhost:8080'
        instance.client=MagicMock()
        instance.client.open.return_value.__enter__.return_value.status=200
        instance.sql=Mock(return_value='t')
        instance.compose_run=Mock(return_value='a'*64)
        instance.env={'HTTP_ADDR':':8080'}
        instance.healthy=Mock()
        class ImmediateThread:
            def __init__(self,target,**kwargs):self.target=target
            def start(self):self.target()
            def join(self,*args):pass
        listener=Mock();listener.start.return_value=listener
        with patch.object(probe.threading,'Thread',ImmediateThread), patch.object(probe,'NamespaceListener',return_value=listener):
            with self.assertRaisesRegex(probe.ProbeError,'not still waiting'):
                instance.shutdown()
        self.assertNotIn(('kill','-s','SIGTERM','application'),[call.args for call in instance.compose_run.call_args_list])

    def test_cleanup_failure_is_probe_error_and_keeps_observation(self):
        instance = probe.Probe.__new__(probe.Probe)
        instance.context, instance.base = {}, 'http://localhost:8080'
        instance.env = {'DATABASE_URL':'postgres://user:password@postgresql:5432/main','HTTP_ADDR':':8080'}
        instance.user = 'user'
        instance.checks, instance.details = [], []
        instance.sql = Mock(return_value='')
        instance.compose_run = Mock(return_value='primary-container')
        instance.release_lock = Mock()
        variant = Mock()
        variant.checks, variant.details = [], []
        variant.sample_initialization_gate.return_value = True
        variant.healthy.return_value = .1
        variant.schema.return_value = [{'table_name':'accounts'}]
        variant.prepare_account.return_value = ('account','marker','previous')
        variant.snapshot.return_value = {'record_sha256':{'table':['digest']}}
        def run(args, **kwargs):
            if args[:2] == ['docker','inspect']:
                return SimpleNamespace(returncode=0,stdout='[{"Mounts":[]}]')
            if args[:2] == ['docker','port']:
                return SimpleNamespace(returncode=0,stdout='127.0.0.1:18100')
            return SimpleNamespace(returncode=1,stdout='')
        with patch.object(probe,'Probe',return_value=variant), patch.object(probe.subprocess,'run',side_effect=run):
            with self.assertRaisesRegex(probe.ProbeError,'resources could not be removed'):
                instance.clean_database_gate()
        self.assertIn({'id':'initialization.temporary_resources_removed','pass':False},instance.checks)


class NamespaceListenerTests(unittest.TestCase):
    def test_controlled_direct_addresses(self):
        for value,base in ((':8080','http://127.0.0.1:8080'),('0.0.0.0:80','http://127.0.0.1:80'),('[::]:8080','http://[::1]:8080'),('127.0.0.2:8080','http://127.0.0.2:8080')):
            self.assertEqual(probe.NamespaceListener('owned',value).base,base)
        for value in (None,'bad','localhost:0','localhost:65536'):
            with self.assertRaises(probe.ProbeError):probe.NamespaceListener('owned',value)

    def test_timeout_and_response_are_never_refusal(self):
        listener=probe.NamespaceListener('owned',':8080');listener.metadata={'namespace_before':'net:[42]'}
        for reason in ('read_timeout','connect_timeout','response_received'):
            listener.execute=Mock(return_value={'refused':False,'reason':reason,'namespace':'net:[42]','sample_started_ns':1,'sample_ended_ns':2})
            self.assertEqual(listener.observe(),(False,reason))
            self.assertEqual(listener.metadata['sample_started_ns'],1)
            self.assertEqual(listener.metadata['sample_ended_ns'],2)
        listener.execute=Mock(return_value={'refused':True,'reason':'connection_refused','namespace':'net:[42]','sample_started_ns':1,'sample_ended_ns':2})
        self.assertEqual(listener.observe(),(True,'connection_refused'))

    def test_changed_or_unreadable_namespace_cannot_pass(self):
        listener=probe.NamespaceListener('owned',':8080');listener.metadata={'namespace_before':'net:[42]'}
        for result in ({'refused':True,'reason':'connection_refused','namespace':'net:[43]'}, {'refused':None,'reason':'observation_error','namespace':'net:[42]'}):
            listener.execute=Mock(return_value=result)
            with self.assertRaises(probe.ProbeError):listener.observe()

    def test_fixed_helper_boundaries_and_health_preflight(self):
        listener=probe.NamespaceListener('owned',':8080')
        listener.execute=Mock(return_value={'status':200,'namespace':'net:[42]'})
        with patch.object(probe.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout='id',stderr='')) as run:
            listener.start();listener.close()
        command=run.call_args_list[0].args[0]
        self.assertEqual(command[command.index('--network')+1],'container:owned')
        self.assertIn('python:3.12-alpine',command)
        self.assertIn('--pull=never',command);self.assertIn('--read-only',command)
        self.assertIn('--cap-drop',command);self.assertNotIn('--mount',command)
        self.assertEqual(run.call_args_list[-1].args[0],['docker','rm','-f',listener.name])

    def test_bad_preflight_removes_helper(self):
        listener=probe.NamespaceListener('owned',':8080');listener.execute=Mock(return_value={'status':503,'namespace':'net:[42]'})
        with patch.object(probe.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout='id',stderr='')) as run:
            with self.assertRaises(probe.ProbeError):listener.start()
        self.assertEqual(run.call_args_list[-1].args[0],['docker','rm','-f',listener.name])

    def test_helper_cleanup_failure_is_probe_error(self):
        listener=probe.NamespaceListener('owned',':8080')
        with patch.object(probe.subprocess,'run',return_value=SimpleNamespace(returncode=1,stdout='',stderr='daemon unavailable')):
            with self.assertRaises(probe.ProbeError):listener.close()

    def test_two_second_scheduling_window_is_inclusive(self):
        result=probe.shutdown_listener_timing(1_000_000_000,1_200_000_000,3_000_000_000)
        self.assertEqual(result['sample_start_delay_seconds'],.2)
        self.assertEqual(result['sample_end_delay_seconds'],2)
        with self.assertRaisesRegex(probe.ProbeError,'scheduling window'):
            probe.shutdown_listener_timing(1_000_000_000,1_200_000_000,3_000_000_001)

    def test_pre_signal_reversed_and_missing_timestamps_are_probe_errors(self):
        for values in ((10,9,11),(10,12,11),(None,12,13),(10,True,13),(10,12,None)):
            with self.assertRaises(probe.ProbeError):probe.shutdown_listener_timing(*values)

    def test_late_sample_keeps_timing_and_does_not_emit_product_check(self):
        instance=probe.Probe.__new__(probe.Probe);instance.context={}
        instance.prepare_account=Mock(return_value=('actor','marker','previous'))
        instance.snapshot=Mock(return_value={'record_sha256':{'public.accounts':[]}})
        instance.acquire_lock=Mock(return_value=object());instance.release_lock=Mock()
        instance.request=Mock(return_value=(200,{'preferred_language':'EN'}));instance.sql=Mock(return_value='t')
        instance.base='http://localhost:8080';instance.client=Mock()
        instance.compose_run=Mock(return_value='a'*64);instance.healthy=Mock()
        instance.env={'HTTP_ADDR':':8080'};instance.checks=[];instance.details=[]
        class DelayedThread:
            def __init__(self,target,**kwargs):self.target=target
            def start(self):pass
            def join(self,*args):pass
        listener=Mock();listener.start.return_value=listener
        listener.observe.return_value=(True,'connection_refused')
        listener.metadata={'namespace_before':'net:[42]','namespace_after':'net:[42]','sample_started_ns':3_000_000_000,'sample_ended_ns':3_100_000_000}
        events=[{'Action':'kill','Actor':{'ID':'a'*64,'Attributes':{'signal':'15'}},'timeNano':1_000_000_000},
                {'Action':'die','Actor':{'ID':'a'*64,'Attributes':{}},'timeNano':1_300_000_000}]
        def run(args,**kwargs):
            return SimpleNamespace(returncode=0,stdout=json.dumps({'started_at':'2026-10-14T00:00:00Z','restart':{'Name':'no','MaximumRetryCount':0}}) if args[1]=='inspect' else '',stderr='')
        with patch.object(probe.threading,'Thread',DelayedThread), patch.object(probe,'NamespaceListener',return_value=listener), patch.object(probe.subprocess,'run',side_effect=run), patch.object(probe,'collect_shutdown_events',return_value=events), patch.object(probe.time,'sleep'):
            with self.assertRaisesRegex(probe.ProbeError,'scheduling window'):instance.shutdown()
        self.assertEqual(listener.observe.call_count,1)
        self.assertEqual(instance.checks,[])
        self.assertEqual(instance.details[0]['listener_namespace']['sample_started_ns'],3_000_000_000)
        self.assertEqual(instance.details[0]['signal_time_ns'],1_000_000_000)
        self.assertEqual(instance.details[0]['listener_schedule_status'],'probe_error')
        listener.close.assert_called_once()
        self.assertIn(('start','application'),[call.args for call in instance.compose_run.call_args_list])

if __name__=='__main__':unittest.main()
