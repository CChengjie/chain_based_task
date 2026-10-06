#!/usr/bin/env python3
import importlib.util
import json
from pathlib import Path
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("provision", ROOT / "runtime/provision_late_fed_bindings.py")
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

class BindingTests(unittest.TestCase):
    def exercise(self, login_status=200, items=None):
        calls = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_): pass
            def do_POST(self):
                calls.append((self.command, self.path, dict(self.headers), json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))))
                self.send_response(login_status)
                if login_status == 200: self.send_header("Set-Cookie", "city311_session=opaque-test-session; Path=/; HttpOnly")
                self.end_headers(); self.wfile.write(json.dumps({"actor_id":"admin"} if login_status == 200 else {"error":"UNAUTHENTICATED"}).encode())
            def do_GET(self):
                calls.append((self.command, self.path, dict(self.headers), None))
                self.send_response(200); self.end_headers(); self.wfile.write(json.dumps({"items":items if items is not None else [{"event_id":"real-login-event"}]}).encode())
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler); thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        try:
            with tempfile.TemporaryDirectory() as directory:
                output = Path(directory)/"private-bindings.json"
                if login_status != 200 or items == []:
                    with self.assertRaises(mod.FixtureBlocked):mod.provision(f"http://127.0.0.1:{server.server_port}", {"SEED_STAFF_PASSWORD":"real-test-password","APP_BASE_URL":"https://crm.test/path"},output)
                    self.assertFalse(output.exists()); return
                result=mod.provision(f"http://127.0.0.1:{server.server_port}", {"SEED_STAFF_PASSWORD":"real-test-password","APP_BASE_URL":"https://crm.test/path"},output)
                bound=json.loads(output.read_text());self.assertEqual(bound["roles"]["admin"]["X-Session"],"opaque-test-session");self.assertEqual(set(bound["fixtures"]),{"audit_secrecy","assurance_federation","assurance_discovery","assurance_direct","assurance_restart"})
                self.assertNotIn("fed_invalid_*",result["unbound"]);self.assertEqual({name for name in result["unbound"] if name.startswith("fed_invalid_")},{"fed_invalid_"+condition for condition in ("missing-claim","invalid-signature","invalid-audience","expired","disallowed-actor","invalid-issuer","invalid-nonce","invalid-state")})
                self.assertEqual(result["identity_fixture_precondition_failure"]["phase"],"owned_context");self.assertEqual(result["identity_fixture_precondition_failure"]["error_type"],"FixtureBlocked")
                self.assertNotIn("fed_claims",bound["fixtures"]);self.assertFalse(result["coverage_credit"]);self.assertEqual(output.stat().st_mode & 0o777,0o600)
                self.assertEqual(calls[0][2]["Origin"],"https://crm.test");self.assertIn("opaque-test-session",calls[1][2]["Cookie"])
                self.assertNotIn("real-test-password",json.dumps(result));self.assertTrue(all(x["coverage_credit"] is False for x in result["observations"]))
        finally:server.shutdown();server.server_close();thread.join(timeout=2)
    def test_real_observation_binding(self):self.exercise()
    def test_product_login_failure_not_fabricated(self):self.exercise(login_status=401)
    def test_empty_audit_not_vacuous(self):self.exercise(items=[])
    def test_resolved_launch_credentials_not_shell_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/"coverage90-compose.json").write_text(json.dumps({"services":{"app":{"environment":{"SEED_STAFF_PASSWORD":"actual-launch-password","APP_BASE_URL":"https://crm.test","UNRELATED":"never-copy"}}}}))
            result=mod.runtime_credentials({"work_dir":directory,"app_service":"app","env":{"SEED_STAFF_PASSWORD":"wrong-shell-value"}})
            self.assertEqual(result["SEED_STAFF_PASSWORD"],"actual-launch-password");self.assertNotIn("UNRELATED",result)
            with self.assertRaises(mod.FixtureBlocked):mod.runtime_credentials({"work_dir":directory,"app_service":"unknown"})
    def test_public_network_rejected(self):
        with self.assertRaises(mod.FixtureBlocked):mod.provision("https://public.example.test",{"SEED_STAFF_PASSWORD":"known-test-password"},Path("/tmp/never-write.json"))
if __name__=="__main__":unittest.main()
