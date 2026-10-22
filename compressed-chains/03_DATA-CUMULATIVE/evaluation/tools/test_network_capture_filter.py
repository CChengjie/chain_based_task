#!/usr/bin/env python3
"""Linux SLL2 BPF boundaries; real Docker tcpdump calibration remains required.

Offline byte access includes the cooked header, while simulated live BPF len
excludes it. Ordinary pcap_offline_filter wire lengths are not live semantics.
"""
import ctypes
import ctypes.util
import struct
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
import unittest

from test_network_probe import module, sll, ipv4, ipv6, tcp, udp, dns


class Program(ctypes.Structure):
    _fields_ = [('length', ctypes.c_uint), ('instructions', ctypes.c_void_p)]


class Timeval(ctypes.Structure):
    _fields_ = [('seconds', ctypes.c_long), ('microseconds', ctypes.c_long)]


class Header(ctypes.Structure):
    _fields_ = [('timeval', Timeval), ('captured', ctypes.c_uint), ('original', ctypes.c_uint)]


class CaptureFilterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ctypes.util.find_library('pcap')
        if not path:
            raise unittest.SkipTest('libpcap unavailable: offline BPF unverified; real Docker calibration is still required')
        cls.lib = ctypes.CDLL(path)
        cls.lib.pcap_open_dead.argtypes = [ctypes.c_int, ctypes.c_int]
        cls.lib.pcap_open_dead.restype = ctypes.c_void_p
        cls.lib.pcap_compile.argtypes = [ctypes.c_void_p, ctypes.POINTER(Program), ctypes.c_char_p, ctypes.c_int, ctypes.c_uint]
        cls.lib.pcap_compile.restype = ctypes.c_int
        cls.lib.pcap_geterr.argtypes = [ctypes.c_void_p]
        cls.lib.pcap_geterr.restype = ctypes.c_char_p
        cls.lib.pcap_offline_filter.argtypes = [ctypes.POINTER(Program), ctypes.POINTER(Header), ctypes.c_void_p]
        cls.lib.pcap_offline_filter.restype = ctypes.c_uint
        cls.lib.pcap_freecode.argtypes = [ctypes.POINTER(Program)]
        cls.lib.pcap_close.argtypes = [ctypes.c_void_p]
        cls.programs = {}
        expression = getattr(module, 'CAPTURE_FILTER', 'ip or ip6').encode()
        for link in (276,):
            handle = cls.lib.pcap_open_dead(link, 65535)
            if not handle:
                raise RuntimeError('libpcap cannot create the required Linux cooked link type')
            program = Program()
            result = cls.lib.pcap_compile(handle, ctypes.byref(program), expression, 1, 0xffffffff)
            error = cls.lib.pcap_geterr(handle)
            cls.lib.pcap_close(handle)
            if result:
                raise AssertionError('capture filter did not compile: ' + error.decode())
            cls.programs[link] = program

    @classmethod
    def tearDownClass(cls):
        for program in cls.programs.values():
            cls.lib.pcap_freecode(ctypes.byref(program))

    def kept(self, packet, network_length=None):
        wire_length = max(0, len(packet) - 20) if network_length is None else network_length
        header = Header(Timeval(0, 0), len(packet), wire_length)
        buffer = ctypes.create_string_buffer(packet)
        return bool(self.lib.pcap_offline_filter(ctypes.byref(self.programs[276]), ctypes.byref(header), buffer))

    def test_bulk_and_gro_without_syn_are_filtered(self):
        for length in (1400, 65495):
            with self.subTest(payload=length):
                self.assertFalse(self.kept(sll(ipv4(tcp(b'x' * length, flags=0x10)))))

    def test_syn_and_complete_translated_dns_tcp_remain(self):
        for body in (b'', b'x' * 65495):
            self.assertTrue(self.kept(sll(ipv4(tcp(body)))))
        body = dns('postgresql')
        body = struct.pack('!H', len(body)) + body
        for payload, flags in ((b'', 2), (body[:9], 0x18), (body[9:], 0x18)):
            self.assertTrue(self.kept(sll(ipv4(tcp(payload, dport=39103, flags=flags),
                                             src='127.0.0.1', dst='127.0.0.11'), kind=0, loopback=True)))

    def test_ipv4_fragments_and_non_tcp_remain(self):
        for fragment in (1, 0x2000):
            self.assertTrue(self.kept(sll(ipv4(tcp(flags=0x10), fragment=fragment))))
        for protocol, payload in ((17, udp(b'x')), (1, b'\x08\0\0\0'), (47, b'x' * 8), (4, b'x' * 8)):
            self.assertTrue(self.kept(sll(ipv4(payload, proto=protocol))))

    def test_ipv6_extensions_fragments_and_other_protocols_remain(self):
        for next_header in (0, 43, 44, 51, 60, 47):
            payload = bytes([6, 0]) + b'\0' * 6 + tcp(flags=0x10)
            self.assertTrue(self.kept(sll(ipv6(payload, proto=next_header))))

    def test_malformed_ipv4_even_large_remains(self):
        for body in (b'x', b'x' * 65495):
            original = ipv4(tcp(body, flags=0x10))
            for offset, data in ((0, b'\x44'), (0, b'\x55'), (2, b'\0\x0a')):
                packet = bytearray(original)
                packet[offset:offset + len(data)] = data
                self.assertTrue(self.kept(sll(bytes(packet))))
        packet = bytearray(ipv4(tcp(b'x' * 100, flags=0x10)))
        packet[2:4] = struct.pack('!H', 60000)
        self.assertTrue(self.kept(sll(bytes(packet))))

    def test_malformed_tcp_and_short_cooked_headers_remain(self):
        for body in (b'x', b'x' * 65495):
            packet = bytearray(ipv4(tcp(body, flags=0x10)))
            packet[20 + 12] = 4 << 4
            self.assertTrue(self.kept(sll(bytes(packet))))
        packet = bytearray(ipv4(tcp(flags=0x10)))
        packet[20 + 12] = 15 << 4
        self.assertTrue(self.kept(sll(bytes(packet))))
        packet = sll(ipv4(tcp(b'x' * 100, flags=0x10)))
        for length in range(2, 60):
            with self.subTest(length=length):
                self.assertTrue(self.kept(packet[:length]))

    def test_unknown_cooked_packet_types_remain(self):
        for kind in range(5, 256):
            with self.subTest(kind=kind):
                self.assertTrue(self.kept(sll(ipv4(tcp(b'x' * 1400, flags=0x10)), kind=kind)))

    def test_live_and_offline_length_semantics_are_not_interchangeable(self):
        complete = sll(ipv4(tcp(b'x' * 100, flags=0x10)))
        truncated = complete[:-10]
        self.assertTrue(self.kept(truncated))
        # An ordinary offline pcap wire length includes SLL2 and hides this
        # ten-byte network truncation; simulate live len in the other tests.
        self.assertFalse(self.kept(truncated, network_length=len(truncated)))

    def test_live_observer_requires_sll2(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / 'state.json'
            path.write_text(json.dumps({'project': 'c311-eval-filter-test',
                                        'compose': str(root / 'compose.json'),
                                        'capture': str(root), 'capture_root': str(root), 'gate': str(root), 'targets': []}))
            calls = []

            def command(args, timeout=45):
                calls.append(args)
                if args[1] == 'compose':
                    return 'application-id'
                if args[1] == 'inspect':
                    return json.dumps([{'NetworkSettings': {'Networks': {}},
                                        'State': {'StartedAt': '2026-10-14T00:00:00Z','Running':True}}])
                if args[1] == 'exec':
                    return 'net:[123]'
                if args[1] == 'logs':
                    return 'listening on any, link-type LINUX_SLL2'
                return 'observer-id'

            with patch.object(module, 'command', command),patch.object(module.subprocess,'run',return_value=__import__('subprocess').CompletedProcess([],0,'','capture-prepared-v1\nlistening on any, link-type LINUX_SLL2')):
                module.attach(path)
            capture = next(args for args in calls if args[1] == 'run')
            self.assertEqual(capture[capture.index('-y') + 1], 'LINUX_SLL2')
            self.assertEqual(capture[-1], module.CAPTURE_FILTER)


if __name__ == '__main__':
    unittest.main()
