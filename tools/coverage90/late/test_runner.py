"""Exercise generated runner's actual secret scan, distinguishing inputs from outputs."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from collections import Counter


spec = importlib.util.spec_from_file_location("late_build", Path(__file__).with_name("build.py"))
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class RunnerSecretScanTests(unittest.TestCase):
    internal_inputs = ("late-context.json", "foundation-context.json",
                       "generated-predicate-values.json", "coverage90-original-compose.json",
                       "coverage90-compose.json")
    @classmethod
    def setUpClass(cls):
        base = build.ROOT / "compressed-chains/05_AUT-CUMULATIVE/evaluation/run.sh"
        generated = build.runner(base.read_text())
        cls.generated = generated
        start = generated.index("    sentinel_hits=0\n")
        end = generated.index("    jq -n --argjson hits", start)
        # Execute the real generated loop, including find and exact exclusions.
        cls.scan = generated[start:end] + '\nprintf "%s\\n" "$sentinel_hits"\n'

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.work = self.root / "work"
        self.evidence = self.root / "evidence"
        self.work.mkdir()
        self.evidence.mkdir()
        self.secret = "generated-db-password-regression-9d791"
        for name in self.internal_inputs:
            (self.work / name).write_text('{"env":{"DB_PASSWORD":"' + self.secret + '"}}')

    def tearDown(self):
        self.temp.cleanup()

    def hits(self):
        env = dict(os.environ, work_dir=str(self.work), evidence_dir=str(self.evidence),
                   generated_database_password=self.secret, generated_database_url="",
                   generated_metrics_username="", generated_metrics_password="")
        result = subprocess.run(["bash", "-c", self.scan], env=env,
                                text=True, capture_output=True, check=True)
        return int(result.stdout.strip())

    def test_only_internal_context_inputs_are_excluded(self):
        self.assertEqual(self.hits(), 0)

    def test_real_response_log_and_receipt_remain_scanned(self):
        paths = [self.work / "late-case-1.json", self.work / "cleanup-app.raw",
                 self.evidence / "requests/late-case-1.json"]
        for path in paths:
            with self.subTest(path=path.name):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(self.secret)
                self.assertEqual(self.hits(), 1)
                path.unlink()

    def test_same_context_filename_in_evidence_is_not_excluded(self):
        for name in self.internal_inputs:
            with self.subTest(name=name):
                path = self.evidence / name
                path.write_text(self.secret)
                self.assertEqual(self.hits(), 1)
                path.unlink()

    def test_context_like_temporary_file_is_not_excluded(self):
        (self.work / "foundation-context.tmp").write_text(self.secret)
        self.assertEqual(self.hits(), 1)

    def test_not_evaluated_jsonl_preserves_status_and_redacts_matcher(self):
        generated = self.generated
        start = generated.index("redact_json() {")
        end = generated.index("\nwrite_config_error()", start)
        redact_function = generated[start:end]
        start = generated.index("    jq -c --argjson selected")
        end = generated.index("\n  fi", start)
        omission = generated[start:end]
        secret = "C311_SENTINEL_regression_private_db_123"
        cases = self.root / "cases.json"
        output = self.evidence / "assertions.jsonl"
        cases.write_text(json.dumps({"cases": [
            {"id": "selected", "scope": "candidate", "steps": [{"assertions": [{"id": "selected.a"}]}]},
            {"id": "ops.metrics-auth.wrong-password", "scope": "candidate", "steps": [{"assertions": [
                {"id": "ops.header.metrics-wrong-password", "matcher": {"contains": secret}},
                {"id": "ops.metrics-auth.wrong-password", "matcher": {"equals": "SUBMITTED"}}
            ]}]}
        ]}))
        env = dict(os.environ, CASES_FILE=str(cases), assertions_file=str(output),
                   DIAGNOSTIC_CASE_IDS_JSON='["selected"]')
        subprocess.run(["bash", "-c", redact_function + "\n" + omission],
                       env=env, text=True, capture_output=True, check=True)
        records = [json.loads(line) for line in output.read_text().splitlines()]
        self.assertEqual([r["assertion_id"] for r in records],
                         ["ops.header.metrics-wrong-password", "ops.metrics-auth.wrong-password"])
        self.assertTrue(all(r["case_id"] == "ops.metrics-auth.wrong-password" for r in records))
        self.assertTrue(all(r["status"] == "NOT_EVALUATED" and not r["applicable"] for r in records))
        self.assertEqual(records[0]["matcher"], {"contains": "<REDACTED>"})
        self.assertEqual(records[1]["matcher"], {"equals": "SUBMITTED"})
        self.assertNotIn(secret, output.read_text())
        # Do not exclude JSONL evidence: a genuinely exposed secret remains detectable.
        self.secret = secret
        self.assertEqual(self.hits(), 0)
        with output.open("a") as handle:
            handle.write(json.dumps({"actual": secret}) + "\n")
        self.assertEqual(self.hits(), 1)

    def test_full_aut_registry_omission_preserves_every_id(self):
        registry = build.ROOT / "compressed-chains/05_AUT-CUMULATIVE/evaluation/config/cases.json"
        data = json.loads(registry.read_text())
        expected = []

        def collect(value, case_id):
            if isinstance(value, dict):
                if isinstance(value.get("assertions"), list):
                    expected.extend((case_id, assertion["id"]) for assertion in value["assertions"])
                for child in value.values():
                    collect(child, case_id)
            elif isinstance(value, list):
                for child in value:
                    collect(child, case_id)

        for case in data["cases"]:
            collect(case["steps"], case["id"])
        generated = self.generated
        start = generated.index("redact_json() {")
        end = generated.index("\nwrite_config_error()", start)
        functions = generated[start:end]
        start = generated.index("    jq -c --argjson selected")
        end = generated.index("\n  fi", start)
        output = self.evidence / "registry-omission.jsonl"
        env = dict(os.environ, CASES_FILE=str(registry), assertions_file=str(output),
                   DIAGNOSTIC_CASE_IDS_JSON="[]")
        subprocess.run(["bash", "-c", functions + "\n" + generated[start:end]],
                       env=env, text=True, capture_output=True, check=True)
        records = [json.loads(line) for line in output.read_text().splitlines()]
        self.assertGreater(len(records), 3000)
        self.assertEqual(Counter((r["case_id"], r["assertion_id"]) for r in records), Counter(expected))
        self.assertTrue(all(r["status"] == "NOT_EVALUATED" and not r["applicable"] for r in records))


if __name__ == "__main__":
    unittest.main()
