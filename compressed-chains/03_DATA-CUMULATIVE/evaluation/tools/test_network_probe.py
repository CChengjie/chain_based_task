#!/usr/bin/env python3
"""Connection observation rejects missed protocols without publishing DNS payloads."""
import importlib.util
import ipaddress
import json
from pathlib import Path
import socket
import struct
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('network_probe',Path(__file__).resolve().parents[1]/'runtime/network_probe.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


def dns(host, response=False):
    question=b''.join(bytes([len(label)])+label.encode() for label in host.split('.'))+b'\0'+struct.pack('!HH',1,1)
    return struct.pack('!HHHHHH',17,0x8180 if response else 0x100,1,0,0,0)+question


def udp(body,sport=41000,dport=53):return struct.pack('!HHHH',sport,dport,len(body)+8,0)+body

def tcp(body=b'',sport=41000,dport=5432,flags=2,seq=100):return struct.pack('!HHIIBBHHH',sport,dport,seq,0,5<<4,flags,1024,0,0)+body


def ipv4(segment,src='172.31.0.3',dst='172.31.0.2',proto=6,fragment=0):
    return struct.pack('!BBHHHBBH4s4s',0x45,0,20+len(segment),1,fragment,64,proto,0,socket.inet_aton(src),socket.inet_aton(dst))+segment


def ipv6(segment,src='fd00::3',dst='fd00::2',proto=6):
    return struct.pack('!IHBB16s16s',6<<28,len(segment),proto,64,ipaddress.IPv6Address(src).packed,ipaddress.IPv6Address(dst).packed)+segment


def sll(payload,kind=4,loopback=False):
    protocol=0x86dd if payload[0]>>4==6 else 0x0800
    return struct.pack('!HHIHBB8s',protocol,0,1,772 if loopback else 1,kind,6,b'\0'*8)+payload


class Tests(unittest.TestCase):
    def test_compose_entrypoint_override_does_not_append_image_default_command(self):
        image={'Entrypoint':['/image-entry'],'Cmd':['image-default']}
        self.assertEqual(module.effective_argv({'entrypoint':['/custom-entry']},image),['/custom-entry'])
        self.assertEqual(module.effective_argv({'entrypoint':['/custom-entry'],'command':['version']},image),['/custom-entry','version'])
        self.assertEqual(module.effective_argv({},image),['/image-entry','image-default'])
        self.assertEqual(module.effective_argv({'command':[]},image),['/image-entry'])
        self.assertEqual(module.effective_argv({'entrypoint':None,'command':None},image),['/image-entry','image-default'])
        self.assertEqual(module.effective_argv({'entrypoint':[]},image),[])
        self.assertEqual(module.effective_argv({'entrypoint':[],'command':['version']},image),['version'])
        self.assertEqual(module.effective_argv({'entrypoint':['/custom-entry'],'command':None},image),['/custom-entry'])
    def test_application_image_excludes_dependency_images(self):
        self.assertEqual(module.application_image({'build':'.'},'c311-eval-check',['postgres:16','c311-eval-check-application']),'c311-eval-check-application')
        self.assertEqual(module.application_image({'image':'custom-product'},'c311-eval-check',['postgres:16','custom-product']),'custom-product')
        with self.assertRaises(module.ProbeError):module.application_image({},'c311-eval-check',['postgres:16'])
    state={'application_ips':['172.31.0.3','127.0.0.1','::1'],'allowed_endpoints':[['172.31.0.2',5432]],'targets':[['postgresql',5432]]}
    def events(self,*frames):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'capture.pcap'
            with path.open('wb') as stream:
                stream.write(struct.pack('<IHHIIII',0xa1b2c3d4,2,4,0,0,2048,276))
                for frame in frames:stream.write(struct.pack('<IIII',1,0,len(frame),len(frame))+frame)
            return list(module.packets(path))
    def result(self,*frames):return module.assess(self.events(*frames),self.state)
    def test_docker_translated_dns_and_postgresql_are_allowed(self):
        result=self.result(sll(ipv4(udp(dns('postgresql'),dport=59103),src='127.0.0.1',dst='127.0.0.11',proto=17),kind=0,loopback=True),sll(ipv4(tcp())))
        self.assertEqual(result['status'],'PASS')
        self.assertEqual(len(result['attempts']),2)
    def test_forbidden_dns_hostname_is_rejected_and_redacted(self):
        result=self.result(sll(ipv4(udp(dns('secret-value.example'),dport=59103),src='127.0.0.1',dst='127.0.0.11',proto=17),kind=0,loopback=True))
        self.assertEqual(result['status'],'FAIL')
        self.assertNotIn('secret-value',json.dumps(result))
        self.assertIn('hostname_sha256',result['attempts'][0])
    def test_unknown_ipv6_source_cannot_be_silently_ignored(self):
        result=self.result(sll(ipv6(tcp(),src='fe80::123',dst='fd00::9')))
        self.assertEqual(result['status'],'FAIL')
        self.assertEqual(len(result['attempts']),1)
    def test_non_tcp_udp_echo_attempt_is_observed(self):
        result=self.result(sll(ipv4(b'\x08\x00'+b'\0'*6,proto=1,dst='172.31.0.9')))
        self.assertEqual(result['status'],'FAIL')
    def test_udp_after_ipv6_extension_header_is_observed(self):
        extension=bytes([17,0])+b'\0'*6
        result=self.result(sll(ipv6(extension+udp(b'payload',dport=9000),proto=60)))
        self.assertEqual(result['status'],'FAIL')
        self.assertEqual(result['attempts'][0]['port'],9000)
    def test_inbound_requests_and_dns_responses_are_excluded(self):
        result=self.result(sll(ipv4(tcp(sport=2000,dport=80),src='172.31.0.9',dst='172.31.0.3'),kind=0),sll(ipv4(udp(dns('postgresql',True),sport=53,dport=41000),src='127.0.0.11',dst='127.0.0.1',proto=17),kind=0,loopback=True),sll(ipv4(tcp(flags=0x12),src='172.31.0.3',dst='172.31.0.9')))
        self.assertEqual(result['attempts'],[])
    def test_fragmented_capture_cannot_claim_pass(self):
        with self.assertRaises(module.ProbeError):self.events(sll(ipv4(udp(b'data'),proto=17,fragment=0x2000)))
    def test_short_link_header_reports_probe_error(self):
        with self.assertRaises(module.ProbeError):self.events(b'\x08\x00')
    def test_split_tcp_dns_query_is_reassembled(self):
        query=dns('postgresql');body=struct.pack('!H',len(query))+query
        frames=[sll(ipv4(tcp(dport=38000),src='127.0.0.1',dst='127.0.0.11'),kind=0,loopback=True)]
        for index,piece in [(0,body[:9]),(9,body[9:])]:
            frames.append(sll(ipv4(tcp(piece,dport=38000,flags=0x18,seq=101+index),src='127.0.0.1',dst='127.0.0.11'),kind=0,loopback=True))
        result=self.result(*frames)
        self.assertEqual(result['status'],'PASS')
        self.assertTrue(any(item['kind']=='dns_query' for item in result['attempts']))
    def test_plain_forbidden_udp_fails(self):
        result=self.result(sll(ipv4(udp(b'raw',dport=7000),dst='172.31.0.9',proto=17)))
        self.assertEqual(result['status'],'FAIL')

if __name__=='__main__':unittest.main()
