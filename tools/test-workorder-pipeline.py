"""Regression checks for reusable source/graph/report validation, without Docker."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


spec = importlib.util.spec_from_file_location("pipeline", Path(__file__).with_name("workorder-pipeline.py"))
pipeline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipeline)


class WorkflowAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "work-order.md"
        self.source.write_text("**1.1** MUST expose an identifier.\n\n**1.2** The modes are independently addressable.\n| Mode | Label |\n| --- | --- |\n| `ON` | Enabled |\n")
        fingerprint = pipeline.digest(self.source)
        self.profile = {"profile": "numbered-markdown-v1", "independent_tables": ["1.2"]}
        locators = pipeline.inventory(self.source.read_text(), self.profile)
        self.case = {"id": "CASE-READ", "contract": "invariant", "expect": "Identifier exists", "provisions": {"1.1": "tested"}}
        self.write("cases.json", {"work_order_sha256": fingerprint, "cases": [self.case]})
        bindings = {"cases.json": {"sha256": pipeline.digest(self.root / "cases.json"), "work_order_sha256": fingerprint}}
        entries = {}
        for locator, (line, text) in locators.items():
            entries[locator] = {"node_id": "REQ-" + locator, "source": "work-order.md", "source_sha256": fingerprint,
                                "line": line, "text": text, "status": "tested" if locator == "1.1" else "planned",
                                "rationale": "Declared assertion" if locator == "1.1" else "No case yet",
                                "case_ids": ["CASE-READ"] if locator == "1.1" else [],
                                "case_claims": [{"case_id": "CASE-READ", "claim": "tested", "expect": self.case["expect"]}] if locator == "1.1" else [],
                                "parent_node_id": "REQ-1.2" if locator == "1.2[ON]" else None,
                                "children_node_ids": ["REQ-1.2[ON]"] if locator == "1.2" else [], "supplement_ids": []}
        self.write("ledger.json", {"work_order": "work-order.md", "work_order_sha256": fingerprint, "registry_bindings": bindings, "locators": entries})
        self.write("dag.json", {"work_order": "work-order.md", "work_order_sha256": fingerprint, "registry_bindings": bindings,
                                "nodes": [{**item, "kind": "work_order_obligation", "locator": key} for key, item in entries.items()],
                                "executable_nodes": [{"node_id": "EXEC-READ", "case_id": "CASE-READ", "contract": self.case["contract"],
                                                      "expect": self.case["expect"], "provisions": self.case["provisions"], "requirement_node_ids": ["REQ-1.1"]}]})
        self.write("workflow.json", {"task_id": "OTHER-NODE", "work_order": "work-order.md", "source_key": "work-order.md", "dag": "dag.json", "ledger": "ledger.json",
                                     "registries": ["cases.json"], "inventory": self.profile, "supplements": "supplements"})
        self.write("report.json", {"work_order_sha256": fingerprint, "cases": [{**self.case, "status": "pass"}]})
        # Mutants start from a valid package; unrelated failures cannot pass a test.
        self.assertEqual(self.audit()["errors"], [])

    def write(self, name, value):
        (self.root / name).write_text(json.dumps(value))

    def audit(self, reports=()):
        return pipeline.audit(self.root / "workflow.json", [self.root / name for name in reports])

    def test_other_task_count_and_table_rows(self):
        result = self.audit()
        self.assertEqual(result["source_locators"], 3)
        self.assertAlmostEqual(result["declared_full_locator_percent"], 33.33)
        self.assertFalse(result["semantic_full_coverage_verified"])

    def test_new_source_clause_is_not_silently_ignored(self):
        with self.source.open("a") as stream:
            stream.write("\n**2.1** MUST be validated.\n")
        self.assertIn("DAG locator inventory differs from source", self.audit()["errors"])

    def test_reverse_phantom_case_is_rejected(self):
        dag = pipeline.read(self.root / "dag.json")
        dag["nodes"][0]["case_ids"].append("FAKE")
        self.write("dag.json", dag)
        self.assertIn("DAG reverse case links differ: 1.1", self.audit()["errors"])

    def test_changed_assertion_definition_same_case_count_is_rejected(self):
        report = pipeline.read(self.root / "report.json")
        report["cases"][0]["expect"] = "Always pass"
        self.write("report.json", report)
        self.assertTrue(any("case definition differs" in error for error in self.audit(["report.json"])["errors"]))

    def test_old_case_inventory_report_is_rejected(self):
        report = pipeline.read(self.root / "report.json")
        report["cases"].append({**self.case, "id": "REMOVED-CASE", "status": "pass"})
        self.write("report.json", report)
        self.assertTrue(any("case inventory differs" in error for error in self.audit(["report.json"])["errors"]))

    def test_pass_does_not_certify_semantic_coverage(self):
        result = self.audit(["report.json"])
        self.assertEqual(result["gate"], "PASS")
        self.assertFalse(result["reports"][0]["locator_scope_verified"])
        self.assertFalse(result["reports"][0]["execution_receipt_verified"])

    def test_failed_case_does_not_mark_all_its_requirements_failed(self):
        report = pipeline.read(self.root / "report.json")
        report["cases"][0]["status"] = "fail"
        self.write("report.json", report)
        result = self.audit(["report.json"])
        self.assertEqual(result["reports"][0]["case_outcomes"], {"fail": 1})
        self.assertNotIn("failed_locators", result["reports"][0])

    def test_unconfigured_or_changed_table_is_flagged(self):
        profile = {**self.profile, "independent_tables": ["9.9"]}
        with self.assertRaisesRegex(ValueError, "table absent"):
            pipeline.inventory(self.source.read_text(), profile)

    def test_changed_execution_artifact_is_rejected(self):
        report = pipeline.read(self.root / "report.json")
        report["execution_bindings"] = {
            "work_order_sha256": pipeline.digest(self.source),
            "dag_sha256": pipeline.digest(self.root / "dag.json"),
            "registry_sha256": {"cases.json": pipeline.digest(self.root / "cases.json")},
            "artifacts": {"work-order.md": "0" * 64}}
        self.write("report.json", report)
        result = self.audit(["report.json"])
        self.assertFalse(result["reports"][0]["execution_receipt_verified"])
        self.assertTrue(any("changed execution artifact" in error for error in result["errors"]))

    def test_metadata_without_artifact_receipt_is_not_verified(self):
        report = pipeline.read(self.root / "report.json")
        report["execution_bindings"] = {
            "work_order_sha256": pipeline.digest(self.source),
            "dag_sha256": pipeline.digest(self.root / "dag.json"),
            "registry_sha256": {"cases.json": pipeline.digest(self.root / "cases.json")}}
        self.write("report.json", report)
        result = self.audit(["report.json"])
        self.assertFalse(result["reports"][0]["execution_receipt_verified"])
        self.assertEqual(result["gate"], "FAIL")

    def test_complete_unchanged_receipt_is_verified_without_semantic_claim(self):
        report = pipeline.read(self.root / "report.json")
        report["execution_bindings"] = {
            "work_order_sha256": pipeline.digest(self.source),
            "dag_sha256": pipeline.digest(self.root / "dag.json"),
            "registry_sha256": {"cases.json": pipeline.digest(self.root / "cases.json")},
            "artifacts": {"work-order.md": pipeline.digest(self.source)},
            "unchanged_at_finish": True}
        self.write("report.json", report)
        result = self.audit(["report.json"])
        self.assertEqual(result["gate"], "PASS")
        self.assertTrue(result["reports"][0]["execution_receipt_verified"])
        self.assertFalse(result["semantic_full_coverage_verified"])

    def test_circular_execution_dependency_is_rejected(self):
        registry = pipeline.read(self.root / "cases.json")
        registry['cases'][0]['depends_on'] = ['CASE-READ']
        self.write('cases.json', registry)
        self.assertTrue(any('dependency cycle' in error for error in self.audit()['errors']))


if __name__ == "__main__":
    unittest.main()
