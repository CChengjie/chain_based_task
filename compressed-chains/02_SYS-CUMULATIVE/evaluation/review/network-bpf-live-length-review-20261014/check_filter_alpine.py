#!/usr/bin/env python3
"""Offline BPF with simulated Linux live network length and cooked frame bytes."""
import ctypes
import ctypes.util
import hashlib
import io
import json
from pathlib import Path
import socket
import struct
import subprocess

ROOT = Path(__file__).resolve().parent
CURRENT = ROOT / 'executed-original.py'
CANDIDATE = ROOT / 'executed-candidate.py'


class Program(ctypes.Structure):
    _fields_ = [('length', ctypes.c_uint), ('instructions', ctypes.c_void_p)]


class Instruction(ctypes.Structure):
    _fields_ = [('code',ctypes.c_ushort),('jt',ctypes.c_ubyte),('jf',ctypes.c_ubyte),('k',ctypes.c_uint)]


class Timeval(ctypes.Structure):
    _fields_ = [('seconds', ctypes.c_long), ('microseconds', ctypes.c_long)]


class Header(ctypes.Structure):
    _fields_ = [('timeval', Timeval), ('captured', ctypes.c_uint), ('original', ctypes.c_uint)]


class MemoryCapture:
    def __init__(self, packets, link, snaplen=65535):
        data = struct.pack('<IHHIIII', 0xa1b2c3d4, 2, 4, 0, 0, snaplen, link)
        for packet in packets:
            captured = packet[:snaplen]
            data += struct.pack('<IIII', 0, 0, len(captured), len(packet)) + captured
        self.data = data

    def open(self, mode):
        assert mode == 'rb'
        return io.BytesIO(self.data)


def cooked(payload, protocol=0x0800, link=276):
    if link == 276:
        return struct.pack('!HHIHBB8s', protocol, 0, 1, 1, 4, 6, b'\0' * 8) + payload
    return struct.pack('!HHH8sH', 4, 1, 6, b'\0' * 8, protocol) + payload


def tcp(flags=0x10, offset=5, body=b'x', sequence=100, port=4444):
    return struct.pack('!HHIIBBHHH', 50000, port, sequence, 0, offset << 4, flags, 1000, 0, 0) + body


def ipv4(segment, protocol=6, fragment=0, destination='198.51.100.9', total=None, ihl=5, version=4, link=276, options=False):
    padding = b'\0' * max(0, (ihl - 5) * 4) if options else b''
    header = struct.pack('!BBHHHBBH4s4s', version << 4 | ihl, 0,
                         20 + len(padding) + len(segment) if total is None else total,
                         1, fragment, 64, protocol, 0,
                         socket.inet_aton('172.20.0.3'), socket.inet_aton(destination))
    return cooked(header + padding + segment, link=link)


def ipv6(segment, protocol=6, link=276):
    header = struct.pack('!IHBB16s16s', 6 << 28, len(segment), protocol, 64,
                         socket.inet_pton(socket.AF_INET6, 'fd00::3'),
                         socket.inet_pton(socket.AF_INET6, 'fd00::9'))
    return cooked(header + segment, 0x86dd, link)


def source_namespace(path):
    namespace = {'__name__': 'offline_source_review'}
    exec(compile(path.read_text(), str(path), 'exec'), namespace)
    return namespace


def main():
    current = source_namespace(CURRENT)
    candidate = source_namespace(CANDIDATE)
    expression = candidate['CAPTURE_FILTER']
    library = ctypes.CDLL(ctypes.util.find_library('pcap'))
    library.pcap_open_dead.argtypes = [ctypes.c_int, ctypes.c_int]
    library.pcap_open_dead.restype = ctypes.c_void_p
    library.pcap_compile.argtypes = [ctypes.c_void_p, ctypes.POINTER(Program), ctypes.c_char_p, ctypes.c_int, ctypes.c_uint]
    library.pcap_compile.restype = ctypes.c_int
    library.pcap_offline_filter.argtypes = [ctypes.POINTER(Program), ctypes.POINTER(Header), ctypes.c_void_p]
    library.pcap_offline_filter.restype = ctypes.c_uint
    library.pcap_freecode.argtypes = [ctypes.POINTER(Program)]
    library.pcap_close.argtypes = [ctypes.c_void_p]
    state = {'allowed_endpoints': [], 'targets': [['postgresql', 5432]]}
    results = []
    failures = []
    excluded_capture_artifacts = []
    total_comparisons = 0
    retained = 0
    dropped_bulk = 0
    for link in (276,):
        handle = library.pcap_open_dead(link, 65535)
        programs = []
        for text in ('ip or ip6', expression):
            program = Program()
            args=['docker','run','--rm','--entrypoint','tcpdump',candidate['IMAGE'],'-i','any','-y','LINUX_SLL2','-s','65535','-ddd',text]
            output=subprocess.run(args,check=True,capture_output=True,text=True,timeout=30).stdout
            values=[tuple(map(int,line.split())) for line in output.strip().splitlines()[1:]]
            program._storage=(Instruction * len(values))(*(Instruction(*value) for value in values))
            program.length=len(values);program.instructions=ctypes.cast(program._storage,ctypes.c_void_p).value
            programs.append(program)

        def keep(packet, program):
            header = Header(Timeval(0, 0), len(packet), max(0, len(packet) - (20 if link == 276 else 16)))
            buffer = ctypes.create_string_buffer(packet)
            return bool(library.pcap_offline_filter(ctypes.byref(program), ctypes.byref(header), buffer))

        def outcome(packets, snaplen=65535):
            try:
                return current['assess'](current['packets'](MemoryCapture(packets, link, snaplen)), state)
            except current['ProbeError'] as error:
                return {'error': str(error)}

        def check(name, packets, named=False):
            nonlocal total_comparisons, retained
            total_comparisons += 1
            old = [packet for packet in packets if keep(packet, programs[0])]
            new = [packet for packet in packets if keep(packet, programs[1])]
            original, filtered = outcome(old), outcome(new)
            equal = original == filtered
            if not equal and name == 'ipv4_capture_snaplen_truncation' and link == 276:
                full_wire = outcome(old, snaplen=262144)
                if original == {'error': 'truncated packet'} and not new and filtered == full_wire:
                    excluded_capture_artifacts.append({'name': name, 'link': link, 'original': original,
                                                      'complete_wire': full_wire, 'new': filtered})
                    equal = True
            retained += len(new)
            if not equal:
                failures.append({'name': name, 'link': link, 'old': original, 'new': filtered})
            if named:
                results.append({'name': name, 'link': link, 'old_packets': len(old), 'new_packets': len(new),
                                'same_parser_assessment': equal, 'old_error': original.get('error'),
                                'old_status': original.get('status')})
            return new

        v4 = lambda segment, **kwargs: ipv4(segment, link=link, **kwargs)
        v6 = lambda segment, **kwargs: ipv6(segment, link=link, **kwargs)
        samples = {
            'tcp_syn': [v4(tcp(2))],
            'tcp_syn_ack': [v4(tcp(0x12))],
            'ordinary_ack_payload': [v4(tcp(body=b'x' * 1400))],
            'tcp_options_syn': [v4(tcp(2), ihl=15, options=True)],
            'tcp_options_ack': [v4(tcp(body=b'x' * 1400), ihl=15, options=True)],
            'ipv4_fragment_first_MF': [v4(tcp(), fragment=0x2000)],
            'ipv4_fragment_nonfirst': [v4(tcp(), fragment=1)],
            'udp': [v4(b'\x01\x00\x00\x35\x00\x08\0\0', protocol=17)],
            'icmp_echo': [v4(b'\x08\0\0\0', protocol=1)],
            'other_ip': [v4(b'x' * 8, protocol=47)],
            'bad_tcp_offset': [v4(tcp(offset=4))],
            'excessive_tcp_offset': [v4(tcp(offset=15))],
            'short_tcp': [v4(b'\x01\x00\x11\x5c\0\0\0\0')],
            'bad_ipv4_total': [v4(tcp(), total=10)],
            'truncated_ipv4_total': [v4(tcp(), total=60000)],
            'bad_ipv4_ihl': [v4(tcp(), ihl=4)],
            'bad_ipv4_version': [v4(tcp(), version=5)],
            'ipv4_capture_snaplen_truncation': [v4(tcp(body=b'x' * 65495))],
            'gro_bad_tcp_offset': [v4(tcp(body=b'x' * 65495, offset=4))],
            'gro_bad_ipv4_ihl': [v4(tcp(body=b'x' * 65495), ihl=4)],
            'gro_tcp_syn': [v4(tcp(2, body=b'x' * 65495))],
            'ipv6_hopbyhop_tcp_syn': [v6(bytes([6, 0]) + b'\0' * 6 + tcp(2), protocol=0)],
            'ipv6_fragment': [v6(bytes([6, 0]) + b'\0' * 6 + tcp(), protocol=44)],
            'ipv6_short_extension': [v6(bytes([6, 0]), protocol=0)],
            'ipv6_other_protocol': [v6(b'x' * 8, protocol=47)],
        }
        question = struct.pack('!HHHHHH', 1, 0x100, 1, 0, 0, 0) + b'\x0apostgresql\0\0\x01\0\x01'
        framed = struct.pack('!H', len(question)) + question
        samples['docker_dns_tcp_translated_port'] = [
            v4(tcp(2, body=b'', port=43210), destination='127.0.0.11'),
            v4(tcp(0x18, body=framed[:9], sequence=101, port=43210), destination='127.0.0.11'),
            v4(tcp(0x18, body=framed[9:], sequence=110, port=43210), destination='127.0.0.11')]
        samples['dns_tcp_without_observed_syn'] = [v4(tcp(body=framed), destination='127.0.0.11')]
        for kind in range(256):
            packet = bytearray(v4(tcp(body=b'x' * 1400)))
            if link == 276:
                packet[10] = kind
            else:
                packet[:2] = struct.pack('!H', kind)
            check('cooked-packet-type-' + str(kind), [bytes(packet)])
        for name, packets in samples.items():
            new = check(name, packets, named=True)
            if link == 276 and name == 'ordinary_ack_payload':
                assert not new, 'Valid bulk payload must be removed on SLL2'
                dropped_bulk += 1
        for version in range(16):
            for ihl in range(16):
                for length in (0, 10, 19, 20, 39, 40, 41, 60, 4000, 65535):
                    check('header-boundary', [v4(tcp(), total=length, version=version, ihl=ihl)])
        for offset in range(16):
            for flags in (0, 2, 0x10, 0x12):
                check('tcp-offset-flags', [v4(tcp(flags, offset=offset))])
        ordinary = v4(tcp(body=b'x' * 80))
        for length in range(len(ordinary) + 1):
            check('physical-truncation', [ordinary[:length]])
        for program in programs:
            pass  # instruction memory belongs to ctypes, not libpcap
        library.pcap_close(handle)
    report = {'schema': 'sys-network-bpf-differential-audit-v1', 'compiler': 'Alpine image tcpdump optimized DLT276', 'status': 'FAIL' if failures else 'PASS',
              'candidate_sha256': hashlib.sha256(CANDIDATE.read_bytes()).hexdigest(),
              'experiment_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'current_sha256': hashlib.sha256(CURRENT.read_bytes()).hexdigest(),
              'filter': expression, 'comparisons': total_comparisons, 'retained_packets': retained,
              'sll2_bulk_drop_verified': dropped_bulk == 1, 'named_cases': results, 'failures': failures,
              'excluded_capture_artifacts': excluded_capture_artifacts,
              'boundary': 'Offline BPF byte access uses full cooked bytes; BPF len is simulated Linux live packet length excluding cooked header. Parser still receives ordinary captured PCAP lengths. Real Docker capture/drop calibration remains separate.'}
    print(json.dumps(report, indent=2))
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
