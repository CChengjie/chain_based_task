#!/usr/bin/env python3
"""Protocol fixture tests; these controls do not contribute product score."""
import hashlib
import hmac
import http.cookiejar
import importlib.util
import json
import threading
import unittest
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sys_csrf_fixture", ROOT / "runtime/foundation/sys_csrf_fixture.py")
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)

class FixtureControls(unittest.TestCase):
    def test_real_projection_and_explicit_headers(self):
        calls = []
        token = hmac.new(b"isolated-test-secret", b"csrf:session-one", hashlib.sha256).hexdigest()
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_): pass
            def do_GET(self):
                calls.append(("GET", self.path, dict(self.headers)))
                self.send_response(200); self.end_headers()
                self.wfile.write(json.dumps({"actor_id": "staff", "csrf_token": token}).encode())
            def do_POST(self):
                calls.append(("POST", self.path, dict(self.headers)))
                self.send_response(204); self.end_headers()
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        try:
            class Client: pass
            client = Client(); client.url = f"http://127.0.0.1:{server.server_port}"; client.jar = http.cookiejar.CookieJar()
            client.jar.set_cookie(http.cookiejar.Cookie(0, "city311_session", "session-one", None, False, "127.0.0.1", False, False, "/", True, False, None, True, None, None, {}))
            client.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(client.jar))
            observations = []; wrapped = fixture.SessionFixtureOpener(client, "https://crm.test/app", observations)
            with wrapped.open(urllib.request.Request(client.url + "/api/v1/accounts", data=b"{}", method="POST")) as response: self.assertEqual(response.status, 204)
            self.assertEqual(calls[0][0], "GET"); self.assertEqual(calls[0][1], "/api/v1/session")
            self.assertEqual(calls[1][2]["X-Csrf-Token"], token); self.assertEqual(calls[1][2]["Origin"], "https://crm.test")
            self.assertFalse(observations[0]["coverage_credit"])
            count = len(calls)
            with wrapped.open(urllib.request.Request(client.url + "/api/v1/accounts", data=b"{}", method="POST", headers={"X-CSRF-Token": "explicit-wrong", "Origin": "https://attacker.invalid"})): pass
            self.assertEqual(len(calls), count + 1)
            self.assertEqual(calls[-1][2]["X-Csrf-Token"], "explicit-wrong"); self.assertEqual(calls[-1][2]["Origin"], "https://attacker.invalid")
            with wrapped.open(urllib.request.Request(client.url + "/api/v1/export/accounts", data=b"{}", method="POST", headers={"Authorization": "Bearer independent"})): pass
            self.assertNotIn("X-Csrf-Token", calls[-1][2])
        finally:
            server.shutdown(); server.server_close(); thread.join(timeout=2)

    def test_explicit_data_negative_requests_unchanged(self):
        cases = json.loads((ROOT / "config/cases.json").read_text())["cases"]
        protected = {"cov90-data-csrf-post", "cov90-data-csrf-put", "cov90-data-csrf-patch", "cov90-data-csrf-delete", "cov90-data-csrf-cross-session", "cov90-data-csrf-ended-session", "cov90-data-csrf-before-handler", "cov90-data-local-origin-foreign", "cov90-data-local-origin-missing"}
        observed = set()
        for case in cases:
            if case["id"] in protected:
                observed.add(case["id"])
                for step in case["steps"]:
                    for item in step.get("requests", [step]):
                        request = item.get("request", {})
                        self.assertNotIn("csrf_fixture", request)
                        self.assertNotIn("origin_fixture", request)
        self.assertEqual(observed, protected)

if __name__ == "__main__": unittest.main()
