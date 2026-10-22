import io
import json
import os
import struct
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

import fnd_network_probe as probe


class PacketDecoderTests(unittest.TestCase):
    def test_pcap_syn_contains_only_connection_metadata(self):
        # Ethernet IPv4 TCP SYN with a sentinel payload: the metadata must omit it.
        ethernet = bytes(12) + b"\x08\x00"
        ipv4 = b"\x45\x00\x00\x28\x00\x00\x00\x00\x40\x06\x00\x00" + bytes((172, 30, 0, 2, 198, 51, 100, 8))
        tcp = struct.pack("!HHII", 40000, 443, 1, 0) + b"\x50\x02\x20\x00\x00\x00\x00\x00"
        packet = ethernet + ipv4 + tcp + b"private-payload"
        pcap = b"\xd4\xc3\xb2\xa1" + struct.pack("<HHIIII", 2, 4, 0, 0, 65535, 1)
        pcap += struct.pack("<IIII", 1, 0, len(packet), len(packet)) + packet
        records = list(probe.pcap_packets(io.BytesIO(pcap)))
        metadata, payload = probe.decode_packet(records[0][1], records[0][2])
        self.assertEqual(metadata["destination_ip"], "198.51.100.8")
        self.assertEqual(metadata["tcp_flags"], 2)
        self.assertNotIn("private-payload", str(metadata))
        self.assertEqual(payload, b"private-payload")

    def test_dns_question_and_invalid_compression(self):
        message = struct.pack("!HHHHHH", 1, 0x100, 1, 0, 0, 0) + b"\x0apostgresql\x00" + struct.pack("!HH", 1, 1)
        self.assertEqual(probe.dns_questions(message), [("postgresql", 1, 1)])
        with self.assertRaises(ValueError):
            probe.dns_name(b"\xc0\x00", 0)


@unittest.skipUnless(os.environ.get("FND_NETWORK_DOCKER_TEST") == "1", "set FND_NETWORK_DOCKER_TEST=1 for Docker integration")
class PassiveDockerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prefix = "fnd-passive-check-%d" % os.getpid()
        cls.network = cls.prefix + "-net"
        cls.network2 = cls.prefix + "-city"
        cls.pg = cls.prefix + "-pg"
        cls.app = cls.prefix + "-app"
        cls.image = probe.observer_image()
        probe.docker("network", "create", cls.network)
        probe.docker("network", "create", cls.network2)
        try:
            for container, alias in ((cls.pg, "postgresql"), (cls.app, "application")):
                probe.docker("run", "-d", "--name", container, "--network", cls.network, "--network-alias", alias,
                             "--entrypoint", "python3", cls.image, "-c", "import time; time.sleep(180)")
            probe.docker("network", "connect", cls.network2, cls.app)
            cls.subnet = json.loads(probe.docker("network", "inspect", cls.network))[0]["IPAM"]["Config"][0]["Subnet"]
            cls.app_ip = json.loads(probe.docker("inspect", cls.app))[0]["NetworkSettings"]["Networks"][cls.network]["IPAddress"]
            cls.app_ip2 = json.loads(probe.docker("inspect", cls.app))[0]["NetworkSettings"]["Networks"][cls.network2]["IPAddress"]
            cls.pg_ip = json.loads(probe.docker("inspect", cls.pg))[0]["NetworkSettings"]["Networks"][cls.network]["IPAddress"]
        except Exception:
            cls.tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls):
        for container in (cls.app, cls.pg):
            subprocess.run(["docker", "rm", "-f", container], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["docker", "network", "rm", cls.network], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["docker", "network", "rm", cls.network2], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def observe(self, code, namespaces=True, app_ips=None):
        with tempfile.TemporaryDirectory() as directory:
            started = probe.start_probe(SimpleNamespace(subnet=self.subnet, app_ip=app_ips or [self.app_ip, self.app_ip2], database_ip=[self.pg_ip],
                database_port=5432, database_host=["postgresql"], dns_ip=["127.0.0.11"],
                app_container=[self.app] if namespaces else [], output_dir=directory))
            try:
                probe.docker("exec", self.app, "python3", "-c", code)
                time.sleep(0.25)
            finally:
                result = probe.stop_probe(SimpleNamespace(state_file=started["state_file"], output=str(Path(directory) / "result.json")))
            return result

    def test_only_postgresql_attempt_and_lookup_pass_observed_window(self):
        result = self.observe("import socket; socket.getaddrinfo('postgresql',5432); s=socket.socket(); s.settimeout(.3); s.connect_ex(('%s',5432)); s.close()" % self.pg_ip)
        self.assertEqual(result["status"], "OBSERVED_WINDOW_PASS", result)
        self.assertGreater(result["outbound_attempt_count"], 0)
        self.assertGreater(result["dns_question_packet_count"], 0)
        self.assertNotIn("postgresql", json.dumps(result["metadata_events"]))

    def test_failed_external_syn_and_udp_are_violations_without_payload(self):
        result = self.observe("import socket; s=socket.socket(); s.bind(('%s',0)); s.settimeout(.3); s.connect_ex(('198.51.100.8',4444)); s.close(); u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.bind(('%s',0)); u.sendto(b'private-network-sentinel',('198.51.100.8',1234)); u.close()" % (self.app_ip2, self.app_ip2))
        self.assertEqual(result["status"], "FAIL", result)
        self.assertTrue(any(item["protocol"] == "tcp" for item in result["violations"]))
        self.assertTrue(any(item["protocol"] == "udp" for item in result["violations"]))
        self.assertNotIn("private-network-sentinel", json.dumps(result))

    def test_non_database_dns_lookup_is_a_violation(self):
        result = self.observe("import socket\ntry: socket.getaddrinfo('non-database-probe.invalid',80)\nexcept OSError: pass")
        self.assertEqual(result["status"], "FAIL", result)
        self.assertTrue(any(item["violation"] == "non_database_dns_lookup" for item in result["violations"]))
        self.assertNotIn("non-database-probe.invalid", json.dumps(result))

    def test_host_only_capture_reports_partial_dns_coverage(self):
        result = self.observe("import socket; socket.getaddrinfo('postgresql',5432)", namespaces=False)
        self.assertEqual(result["status"], "PARTIAL", result)

    def test_omitted_second_network_is_partial(self):
        result = self.observe("import socket; socket.getaddrinfo('postgresql',5432)", app_ips=[self.app_ip])
        self.assertEqual(result["status"], "PARTIAL", result)
        self.assertTrue(any(item.get("reason") == "application_network_addresses_not_fully_supplied" for item in result["capture_gaps"]))

    def test_unowned_application_address_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                probe.start_probe(SimpleNamespace(subnet=self.subnet, app_ip=[self.app_ip, self.app_ip2, "203.0.113.9"],
                    database_ip=[self.pg_ip], database_port=5432, database_host=["postgresql"],
                    dns_ip=["127.0.0.11"], app_container=[self.app], output_dir=directory))


if __name__ == "__main__":
    unittest.main()
