"""Docker integration checks; set FND_PROBE_APP_IMAGE to a built FND image."""

import os
import json
import socket
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

import fnd_runtime_probes as probes


@unittest.skipUnless(os.environ.get("FND_PROBE_APP_IMAGE"), "set FND_PROBE_APP_IMAGE for Docker integration checks")
class RuntimeProbeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prefix = "fnd-probe-check-%d" % os.getpid()
        cls.network = cls.prefix + "-network"
        cls.pg = cls.prefix + "-pg"
        cls.app = cls.prefix + "-app"
        cls.image = os.environ["FND_PROBE_APP_IMAGE"]
        probes.docker("image", "inspect", cls.image)
        probes.docker("image", "inspect", "postgres:16-alpine")
        probes.docker("network", "create", cls.network)
        try:
            probes.docker("run", "--rm", "-d", "--name", cls.pg, "--network", cls.network,
                          "-e", "POSTGRES_PASSWORD=probe-test-only", "postgres:16-alpine")
            deadline = time.monotonic() + 30
            while True:
                try:
                    probes.docker("exec", cls.pg, "pg_isready", "-U", "postgres", "-d", "postgres")
                    break
                except RuntimeError:
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(0.2)
        except Exception:
            cls.tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls):
        for name in (cls.app, cls.pg):
            subprocess.run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["docker", "network", "rm", cls.network], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def start_application(self):
        subprocess.run(["docker", "rm", "-f", self.app], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        env = {
            "HTTP_ADDR": "0.0.0.0:8080", "APP_BASE_URL": "http://127.0.0.1:8080",
            "DATABASE_URL": "postgres://postgres:probe-test-only@%s:5432/postgres?sslmode=disable" % self.pg,
            "LOG_LEVEL": "info", "HTTP_METRICS": "true", "HTTP_METRICS_NAME": "probe-test",
            "HTTP_METRICS_USERNAME": "probe-test", "HTTP_METRICS_PASSWORD": "probe-test-only",
        }
        command = ["run", "-d", "--name", self.app, "--network", self.network,
                   "-p", "127.0.0.1::8080"]
        for key, value in env.items():
            command.extend(("-e", key + "=" + value))
        probes.docker(*command, self.image)
        port = int(probes.docker("port", self.app, "8080/tcp").rsplit(":", 1)[1])
        deadline = time.monotonic() + 30
        while True:
            try:
                with probes.connect("127.0.0.1", port) as sock:
                    sock.sendall(b"GET /healthz HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
                    status, _, _ = probes.read_http(sock, time.monotonic() + 0.5)
                    if status == 200:
                        return port
            except OSError:
                pass
            if time.monotonic() >= deadline:
                self.fail("test application did not become healthy")
            time.sleep(0.1)

    def test_snapshot_is_stable_and_does_not_disclose_content(self):
        sql = "CREATE TABLE IF NOT EXISTS \"probe table\" (\"record id\" integer PRIMARY KEY, value text); INSERT INTO \"probe table\" VALUES (1, 'private-probe-value') ON CONFLICT DO NOTHING;"
        probes.docker("exec", self.pg, "psql", "-X", "-U", "postgres", "-d", "postgres", "-c", sql)
        args = SimpleNamespace(container=self.pg, user="postgres", database="postgres", timeout=30)
        before = probes.snapshot_probe(args)
        again = probes.snapshot_probe(args)
        self.assertEqual(before["snapshot_sha256"], again["snapshot_sha256"])
        self.assertNotIn("private-probe-value", str(before))
        self.assertTrue(any(item["name"] == "probe table" for item in before["relations"]))
        probes.docker("exec", self.pg, "psql", "-X", "-U", "postgres", "-d", "postgres", "-c",
                      'UPDATE "probe table" SET value=\'changed-private-probe-value\' WHERE "record id"=1')
        after = probes.snapshot_probe(args)
        self.assertNotEqual(before["snapshot_sha256"], after["snapshot_sha256"])
        self.assertNotIn("changed-private-probe-value", str(after))

    def test_inflight_request_finishes_after_sigterm(self):
        port = self.start_application()
        result = probes.shutdown_probe(SimpleNamespace(container=self.app, host="127.0.0.1", port=port,
                    mode="complete", completion_delay=0.5, start_delay=0.25, deadline=10))
        self.assertTrue(result["passed"], result)
        self.assertEqual(result["completion_status"], 200)

    def test_incomplete_body_does_not_prevent_bounded_exit(self):
        port = self.start_application()
        result = probes.shutdown_probe(SimpleNamespace(container=self.app, host="127.0.0.1", port=port,
                    mode="hold", completion_delay=0.5, start_delay=0.25, deadline=10))
        self.assertTrue(result["passed"], result)
        self.assertFalse(result["completion_sent"])

    def test_startup_gate_observes_ddl_and_restores_original_database(self):
        subprocess.run(["docker", "rm", "-f", self.app], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with socket.socket() as port_socket:
            port_socket.bind(("127.0.0.1", 0))
            port = port_socket.getsockname()[1]
        url = "postgres://postgres:probe-test-only@%s:5432/postgres?sslmode=disable" % self.pg
        environment = {
            "HTTP_ADDR": "0.0.0.0:8080", "APP_BASE_URL": "http://127.0.0.1:%d" % port,
            "DATABASE_URL": url, "LOG_LEVEL": "info", "HTTP_METRICS": "true",
            "HTTP_METRICS_NAME": "probe-test", "HTTP_METRICS_USERNAME": "probe-test",
            "HTTP_METRICS_PASSWORD": "probe-test-only",
        }
        with tempfile.TemporaryDirectory() as directory:
            compose_file = Path(directory) / "compose.json"
            compose_file.write_text(json.dumps({"services": {"application": {
                "image": self.image, "container_name": self.app, "environment": environment,
                "ports": ["127.0.0.1:%d:8080" % port], "networks": ["probe"],
            }}, "networks": {"probe": {"external": True, "name": self.network}}}))
            try:
                probes.docker("compose", "--project-name", self.prefix, "--file", str(compose_file), "up", "-d")
                deadline = time.monotonic() + 30
                while probes.health_status("127.0.0.1", port) != 200:
                    if time.monotonic() >= deadline:
                        self.fail("original application did not become healthy")
                    time.sleep(0.1)
                result = probes.startup_gate_probe(SimpleNamespace(container=self.pg, user="postgres", database="postgres",
                    fresh_name="fnd_probe_gate_%d" % os.getpid(), database_url=url,
                    compose_file=str(compose_file), project=self.prefix, app_service="application",
                    host="127.0.0.1", port=port, deadline=30, output=str(Path(directory) / "gate.json")))
                self.assertTrue(result["passed"], result)
                self.assertTrue(any(item["ddl_blocked"] for item in result["timeline"]))
                self.assertTrue(all(item["health_status"] != 200 for item in result["timeline"] if not item["ddl_committed"]))
            finally:
                probes.docker("compose", "--project-name", self.prefix, "--file", str(compose_file), "down")

    def test_startup_gate_marks_success_after_first_attempt_rolls_back(self):
        database = "fnd_probe_retry_%d" % os.getpid()
        probes.psql(self.pg, "postgres", "postgres", 'CREATE DATABASE "%s"' % database)
        try:
            probes.psql(self.pg, "postgres", database, probes.GATE_SQL)
            probes.psql(self.pg, "postgres", database, "BEGIN; CREATE TABLE first_attempt (id integer); ROLLBACK;")
            self.assertEqual(probes.psql(self.pg, "postgres", database, "SELECT completed FROM _fnd_eval.gate_state"), "f")
            began = time.monotonic()
            probes.psql(self.pg, "postgres", database, "CREATE TABLE committed_retry (id integer);")
            self.assertLess(time.monotonic() - began, 1.5)
            self.assertEqual(probes.psql(self.pg, "postgres", database, "SELECT completed FROM _fnd_eval.gate_state"), "t")
        finally:
            probes.psql(self.pg, "postgres", "postgres", 'DROP DATABASE "%s"' % database)


if __name__ == "__main__":
    unittest.main()
