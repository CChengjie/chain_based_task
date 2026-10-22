"""Reporting must distinguish missing observers, calibration and source resolution."""
import copy
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_projection as projection
import evaluator_source


class ProjectionReportingTests(unittest.TestCase):
    def test_observable_gaps_preserve_exact_requirement_and_distinguish_binding(self):
        node = {"contract_id": "C", "behavior_refs": [{"task_id": "T", "provisions": ["2.1"]}]}
        observations = [{"observable_id": "unbound", "statement": "Require every type", "assertion_ids": []},
                        {"observable_id": "mapped", "statement": "Reject invalid values", "assertion_ids": ["case.a"]}]
        reviewed = {"remaining_semantic_gaps": ["Public metadata cannot prove hidden field completeness."]}
        result = projection.observable_gap_report(node, observations, ["unbound", "mapped"], {}, reviewed)
        self.assertEqual(result[0]["categories"], ["missing_executable_observation"])
        self.assertIn("missing_current_calibration", result[1]["categories"])
        self.assertEqual(result[0]["statement"], observations[0]["statement"])
        self.assertEqual(result[1]["source_refs"], node["behavior_refs"])
        self.assertEqual(result[0]["contract_review_gaps"], reviewed["remaining_semantic_gaps"])
        self.assertFalse(result[0]["product_failure_inferred"])
        self.assertEqual(projection.observable_gap_report(node, observations, [], {}, reviewed), [])

    def test_compiler_rows_unchanged_and_candidate_output_not_missing_input(self):
        raw = [{"task_id": "01_FND-CUMULATIVE", "artifact": "docker-compose.yml", "status": "unresolved", "reason": "companion not loaded"},
               {"task_id": "02_SYS-CUMULATIVE", "artifact": "B/current-system.md", "status": "unresolved", "reason": "companion not loaded"}]
        before = copy.deepcopy(raw)
        result = projection.supplemental_source_resolutions(raw, {"sources": []}, {"sources": []}, Path("/unused"), "03_DATA-CUMULATIVE")
        self.assertEqual(raw, before)
        self.assertEqual(result[0]["status"], "candidate_output_not_normative_input")
        self.assertEqual(result[1]["status"], "inherited_description_not_rebound")
        self.assertFalse(result[0]["certification_evidence"])

    def test_resolved_source_is_hash_checked_and_path_is_constrained(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root / "annexes").mkdir()
            path = root / "annexes/export-schemas.md"; path.write_text("schema")
            record = {"artifact": "annexes/export-schemas.md", "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "resolution": "explicit_bound_inherited_content"}
            raw = [{"task_id": "T", "artifact": record["artifact"], "status": "unresolved"}]
            result = projection.supplemental_source_resolutions(raw, {"sources": [record]}, {"sources": [record]}, root, "T")
            self.assertEqual(result[0]["status"], "explicit_current_source_binding")
            path.write_text("changed")
            with self.assertRaisesRegex(ValueError, "source resolution hash"):
                projection.supplemental_source_resolutions(raw, {"sources": [record]}, {"sources": [record]}, root, "T")
            record["artifact"] = "../ref-answer/secret"; raw[0]["artifact"] = record["artifact"]
            with self.assertRaisesRegex(ValueError, "unsupported source resolution"):
                projection.supplemental_source_resolutions(raw, {"sources": [record]}, {"sources": [record]}, root, "T")

    def test_reporting_inputs_are_in_evaluator_hash(self):
        root = projection.EVALUATION
        baseline = evaluator_source.snapshot(root)
        for relative in ("review/data-certification-readiness.json", "review/data-source-resolutions.json", "review/data-source-manifest.json"):
            self.assertIn(relative, baseline["files"])
        self.assertIn("B/current-system.md", baseline["input_files"])
        read_bytes = Path.read_bytes
        for target in [root / name for name in ("review/data-certification-readiness.json", "review/data-source-resolutions.json", "review/data-source-manifest.json")] + [root.parent / "B/current-system.md"]:
            with patch.object(Path, "read_bytes", lambda path: read_bytes(path) + (b"\n" if path == target else b"")):
                self.assertNotEqual(baseline["tree_sha256"], evaluator_source.snapshot(root)["tree_sha256"])

    def test_unknown_review_contract_or_observable_is_a_clear_validation_error(self):
        read = projection.read
        original = read(projection.EVALUATION / "review/data-certification-readiness.json")
        for unknown in ("contract", "observable"):
            with self.subTest(unknown=unknown):
                changed = copy.deepcopy(original)
                if unknown == "contract":
                    changed["contracts"][0]["contract_id"] = "UNKNOWN"
                else:
                    changed["contracts"][0]["observables"][0]["observable_id"] = "UNKNOWN"
                with patch.object(projection, "read", lambda path: changed if path.name == "data-certification-readiness.json" else read(path)):
                    with self.assertRaisesRegex(ValueError, "readiness observable differs from DAG"):
                        projection.build()


if __name__ == "__main__":
    unittest.main()
