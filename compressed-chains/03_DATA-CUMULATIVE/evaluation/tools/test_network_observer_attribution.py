"""Evaluator connections require exact tuple, namespace and packet time evidence."""
import copy
import importlib.util
import json
from pathlib import Path
import socket
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_network_probe import module as network, sll, ipv4, tcp

class Tests(unittest.TestCase):
    def event(self):
        return dict(kind='tcp_syn',source='127.0.0.1',source_port=41234,destination='127.0.0.1',port=8080,
                    direction='loopback',timestamp_ns=1_234_567_000,timestamp_resolution_ns=1000)
    def state(self):
        return dict(allowed_endpoints=[],targets=[],application_namespace='net:[123]',observer_flows=[
            dict(helper='sys-shutdown-observer-abc',namespace='net:[123]',source='127.0.0.1',source_port=41234,
                 destination='127.0.0.1',port=8080,started_ns=1_234_566_500,ended_ns=1_234_568_100)])
    def test_proven_helper_attempt_is_retained_and_marked(self):
        result=network.assess([self.event()],self.state())
        self.assertEqual(result['status'],'PASS')
        self.assertEqual(len(result['attempts']),1)
        attempt=result['attempts'][0]
        self.assertEqual(attempt['origin'],'evaluator_observer')
        self.assertFalse(attempt['product_allowed'])
        self.assertEqual(attempt['observer_helper'],'sys-shutdown-observer-abc')
        self.assertEqual(attempt['source_port'],41234)
    def test_same_endpoint_without_exact_flow_ownership_is_product_failure(self):
        for change in ({'source_port':41235},{'source':'127.0.0.2'},{'port':8081},
                       {'timestamp_ns':1_234_569_000},{'timestamp_ns':1_234_565_000},
                       {'kind':'udp'},{'timestamp_ns':None}):
            with self.subTest(change=change):
                result=network.assess([{**self.event(),**change}],self.state())
                self.assertEqual(result['status'],'FAIL')
        state=self.state();state['application_namespace']='net:[124]'
        self.assertEqual(network.assess([self.event()],state)['status'],'FAIL')
    def test_duplicate_helper_and_product_flows_are_not_hidden(self):
        result=network.assess([self.event(),{**self.event(),'source_port':41235}],self.state())
        self.assertEqual(result['status'],'FAIL')
        self.assertEqual(len(result['attempts']),2)
        self.assertEqual(result['checks'][0]['actual']['forbidden_attempts'],1)
    def test_pcap_microsecond_and_nanosecond_timestamps_are_preserved(self):
        frame=sll(ipv4(tcp()))
        for magic,endian,fraction,expected,precision in (
            (0xa1b2c3d4,'<',123456,1_123_456_000,1000),
            (0xa1b2c3d4,'>',123456,1_123_456_000,1000),
            (0xa1b23c4d,'<',123456789,1_123_456_789,1),
            (0xa1b23c4d,'>',123456789,1_123_456_789,1)):
            with self.subTest(magic=magic,endian=endian),tempfile.TemporaryDirectory() as root:
                path=Path(root)/'packets.pcap'
                path.write_bytes(struct.pack(endian+'IHHIIII',magic,2,4,0,0,65535,276)+
                                 struct.pack(endian+'IIII',1,fraction,len(frame),len(frame))+frame)
                event=list(network.packets(path))[0]
                self.assertEqual(event['timestamp_ns'],expected)
                self.assertEqual(event['timestamp_resolution_ns'],precision)
    def test_city_pin_never_accepts_a_dns_fallback_address(self):
        state={'city_fixture':'/private/owned-city.json','dependency_bindings':{'services':{
            'mail':{'hostname':'mail.city.example','port':1025,'ipv4':'172.30.0.3'},
            'identity':{'hostname':'identity.city.example','port':55180,'ipv4':'172.30.0.2'}}}}
        with patch.object(network,'verify_city_bindings',return_value=state['dependency_bindings']),patch.object(network,'command',side_effect=AssertionError('City must not resolve through fallback DNS')):
            self.assertEqual(network.target_addresses('mail.city.example',1025,state,'owned'),['172.30.0.3'])
            self.assertEqual(network.target_addresses('identity.city.example',55180,state,'owned'),['172.30.0.2'])
            with self.assertRaises(network.ProbeError):network.target_addresses('mail.city.example',9999,state,'owned')
        state.update(allowed_endpoints=[['172.30.0.3',1025]],targets=[['mail.city.example',1025]])
        event={**self.event(),'destination':'198.18.0.82','port':1025}
        self.assertEqual(network.assess([event],state)['status'],'FAIL')

    def test_registry_rejects_foreign_helpers_namespaces_and_malformed_receipts(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
        import observer_flows
        helper='sys-shutdown-observer-'+'b'*32;container='a'*64
        flow={key:value for key,value in self.state()['observer_flows'][0].items() if key not in ('helper','namespace')}
        observed={'namespace':'net:[123]','observer_flows':[flow]}
        info={'Name':'/'+helper,'HostConfig':{'NetworkMode':'container:'+container},
              'Config':{'Image':'python:3.12-alpine','User':'65534:65534'}}
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'state.json'
            state={'container':container,'monitor':'owned-monitor','application_namespace':'net:[123]'}
            def invoke(receipt=observed,inspection=info,name=helper):
                path.write_text(json.dumps(state))
                completed=subprocess.CompletedProcess([],0,json.dumps([inspection]),'')
                with patch.object(observer_flows.subprocess,'run',return_value=completed):
                    return observer_flows.register(path,container,name,receipt)
            self.assertTrue(invoke())
            self.assertEqual(json.loads(path.read_text())['observer_flows'][0]['helper'],helper)
            for receipt in (None,{},dict(observed,namespace='net:[124]'),dict(observed,observer_flows=[]),
                            dict(observed,observer_flows=[{**flow,'ended_ns':flow['started_ns']+11_000_000_000}])):
                with self.subTest(receipt=receipt),self.assertRaises(ValueError):invoke(receipt)
            for inspection in (None,{},dict(info,HostConfig={'NetworkMode':'container:foreign'}),
                               dict(info,Config={'Image':'candidate','User':'65534:65534'})):
                with self.subTest(inspection=inspection),self.assertRaises(ValueError):invoke(inspection=inspection)
            with self.assertRaises(ValueError):invoke(name='arbitrary-product-container')

    def test_instrumentation_records_refused_connection_source_port_and_time(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
        import observer_flows
        with socket.socket() as listener:
            listener.bind(('127.0.0.1',0));port=listener.getsockname()[1]
        script=observer_flows.CONNECT_SOURCE+'''\ntry:observer_connection(('127.0.0.1',int(sys.argv[1])),timeout=.2)\nexcept OSError:pass\nprint(json.dumps(observer_flows))\n'''
        result=subprocess.run([sys.executable,'-c','import sys\n'+script,str(port)],capture_output=True,text=True,check=True)
        flow=json.loads(result.stdout)[0]
        self.assertGreater(flow['source_port'],0);self.assertEqual(flow['port'],port)
        self.assertEqual(flow['source'],'127.0.0.1');self.assertEqual(flow['destination'],'127.0.0.1')
        self.assertLessEqual(flow['started_ns'],flow['ended_ns'])

if __name__=='__main__':unittest.main()
