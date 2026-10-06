#!/usr/bin/env python3
"""Exercise the actual runner's curl/pagination functions against real HTTP pages."""
import http.server
import json
from pathlib import Path
import os
import socketserver
import subprocess
import tempfile
import threading
import unittest
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]


def function(source, start, end):
    return source[source.index(start):source.index(end, source.index(start))]


class Handler(http.server.BaseHTTPRequestHandler):
    scenario = "valid"
    observed = []

    def log_message(self, *args):
        pass

    def do_GET(self):
        parsed = urllib.parse.urlsplit(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        token = query.get("page_token", [None])[0]
        self.observed.append((self.path, self.headers.get("Authorization")))
        if self.headers.get("Authorization") != "Bearer regression-owned-token":
            status, body = 401, {"error": "UNAUTHENTICATED"}
        elif self.scenario == "error" and token:
            status, body = 503, {"error": "TEMPORARILY_UNAVAILABLE"}
        elif self.scenario == "malformed" and token:
            status, body = 200, {"items": [], "next_page_token": {"fake": "cursor"}}
        else:
            status = 200
            if token is None:
                body = {"items": [{"account_id": "a", "email": "first"}], "next_page_token": "cursor + /?&"}
            elif self.scenario == "loop":
                body = {"items": [{"account_id": "b", "email": "middle"}], "next_page_token": "cursor + /?&"}
            elif self.scenario == "duplicate":
                body = {"items": [{"account_id": "a", "email": "duplicate"}], "next_page_token": None}
            elif token == "cursor + /?&":
                body = {"items": [{"account_id": "b", "email": "middle"}], "next_page_token": "last-token"}
            else:
                body = {"items": [{"account_id": "c", "email": "target"}], "next_page_token": None}
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


class PaginationRunnerTests(unittest.TestCase):
    def exercise(self, scenario, max_pages=20):
        Handler.scenario, Handler.observed = scenario, []
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as directory:
                work = Path(directory)
                (work / "requests").mkdir()
                token_file = work / "actual-token"
                token_file.write_text("regression-owned-token")
                source = (ROOT / "run.sh").read_text()
                source_functions = function(source, "  capture_value() {", "  note_failure() {") + function(source, "  http_request() {", "  run_entrypoint() {")
                step = {"request": {"method": "GET", "path": "/accounts?updated_since=preserved", "auth_fixture": "city311-records-office"}, "pagination": {"max_pages": max_pages, "max_items": 2000, "max_seconds": 10, "id_field": "account_id"}, "captures": [{"key": "target", "source": "response_json", "path": '.items[]|select(.email=="target")|.account_id'}]}
                script = work / "run-test.sh"
                script.write_text('''#!/usr/bin/env bash
set -euo pipefail
sequence=0
last_error=
last_variant_log_file=
last_body=
current_case=regression
expand_runtime_value() { printf '%s' "$1"; }
redact() { cat; }
redact_json() { jq .; }
''' + source_functions + '''
step="$(cat "$work_dir/step.json")"
paginated_http_request "$step" || true
jq -n --arg error "$last_error" --arg status "$last_status" --arg evidence "$last_request_file" '{error:$error,http_status:$status,evidence:$evidence}' > "$work_dir/outcome.json"
''')
                (work / "step.json").write_text(json.dumps(step))
                env = {**os.environ, "work_dir": str(work), "requests_dir": str(work / "requests"), "EVAL_ROOT": str(ROOT), "port": str(server.server_address[1]), "EVAL_RECORDS_OFFICE_TOKEN_FILE": str(token_file)}
                process = subprocess.run(["bash", str(script)], env=env, capture_output=True, text=True, timeout=20)
                self.assertEqual(process.returncode, 0, process.stderr)
                outcome = json.loads((work / "outcome.json").read_text())
                evidence = json.loads(Path(outcome["evidence"]).read_text())
                body_files = list((work / "requests").glob("pagination-*-page-*.body.json"))
                self.assertEqual(len(body_files), len(Handler.observed))
                self.assertTrue(all(auth == "Bearer regression-owned-token" for _, auth in Handler.observed))
                self.assertTrue(all("updated_since=preserved" in path for path, _ in Handler.observed))
                if not outcome["error"]:
                    aggregate = json.loads(Path(evidence["aggregate_body_evidence"]).read_text())
                    saved = json.loads((work / "save-target").read_text())
                    return outcome, evidence, aggregate, saved
                self.assertFalse((work / "save-target").exists(), "failed pages must not capture partial data")
                return outcome, evidence, None, None
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_three_actual_pages_preserve_auth_query_evidence_and_terminal_capture(self):
        outcome, evidence, aggregate, saved = self.exercise("valid")
        self.assertEqual(outcome["error"], "")
        self.assertTrue(evidence["complete"])
        self.assertEqual(len(evidence["pages"]), 3)
        self.assertEqual([row["account_id"] for row in aggregate["items"]], ["a", "b", "c"])
        self.assertEqual(saved, "c")
        self.assertIsNone(aggregate["next_page_token"])

    def test_repeated_cursor_is_rejected_without_partial_capture(self):
        outcome, evidence, _, _ = self.exercise("loop")
        self.assertIn("cursor cycle", outcome["error"])
        self.assertFalse(evidence["complete"])

    def test_non200_second_page_is_rejected_and_actual_status_preserved(self):
        outcome, evidence, _, _ = self.exercise("error")
        self.assertIn("HTTP 503", outcome["error"])
        self.assertEqual(outcome["http_status"], "503")
        self.assertEqual(evidence["pages"][-1]["http_status"], "503")

    def test_malformed_token_duplicate_row_and_nonterminal_budget_are_rejected(self):
        for scenario, expected in [("malformed", "next_page_token"), ("duplicate", "duplicate identifier")]:
            with self.subTest(scenario=scenario):
                outcome, evidence, _, _ = self.exercise(scenario)
                self.assertIn(expected, outcome["error"])
                self.assertFalse(evidence["complete"])
        outcome, _, _, _ = self.exercise("valid", max_pages=2)
        self.assertIn("budget exhausted", outcome["error"])


if __name__ == "__main__":
    unittest.main()
