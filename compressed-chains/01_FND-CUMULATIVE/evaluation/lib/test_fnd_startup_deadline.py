"""Deadline regressions with a controlled clock and Docker launch state."""

import datetime
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import fnd_startup_deadline as probe


class StartupDeadlineTests(unittest.TestCase):
    def observe(self, healthy_after, timer_after=0, started=None):
        epoch = 1791620000.0
        self.clock = timer_after
        document = {"Id": "evaluator-app", "RestartCount": 0,
                    "Config": {"Labels": {"com.docker.compose.project": "evaluator"}},
                    "State": {"StartedAt": started or datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).isoformat()}}
        args = SimpleNamespace(app_container="evaluator-app", database_container="evaluator-db", port=8080,
                               receipt="evaluator-owned-receipt.json")
        def request(_port, timeout):
            self.clock += min(0.001, timeout)
            return 200 if self.clock >= healthy_after else 503
        def sleep(duration):
            self.clock += duration
        with patch.object(probe, "docker_json", return_value=[document]), \
             patch.object(probe.Path, "read_text", return_value=json.dumps({"project": "evaluator", "launch_requested_at": epoch - 1})), \
             patch.object(probe, "empty_fixture", return_value={"user_relation_count": 0}), \
             patch.object(probe.time, "time", side_effect=lambda: epoch + self.clock), \
             patch.object(probe.time, "monotonic", side_effect=lambda: self.clock), \
             patch.object(probe.time, "sleep", side_effect=sleep), \
             patch.object(probe, "health_status", side_effect=request):
            return probe.observe(args)

    def test_normal_initial_health_passes(self):
        result = self.observe(2)
        self.assertTrue(result["within120"])
        self.assertLess(result["healthy_elapsed"], 2.2)

    def test_health_at_121_seconds_fails_product(self):
        result = self.observe(121)
        self.assertEqual(result["status"], "FAIL")
        self.assertFalse(result["within120"])
        self.assertIsNone(result["healthy_elapsed"])
        self.assertLessEqual(self.clock, 120.000001)

    def test_later_case_does_not_grant_another_120_seconds(self):
        result = self.observe(121, timer_after=119)
        self.assertEqual(result["status"], "FAIL")
        self.assertLessEqual(self.clock, 120.000001)

    def test_timer_started_after_deadline_is_probe_error(self):
        with self.assertRaises(RuntimeError):
            self.observe(1, timer_after=121)

    def test_unknown_launch_time_is_probe_error(self):
        with self.assertRaises(ValueError):
            self.observe(1, started="0001-01-01T00:00:00Z")

    def test_docker_nanosecond_timestamp_is_supported(self):
        self.assertAlmostEqual(probe.timestamp("2026-10-10T09:58:01.543736628Z"), 1791626281.543736, places=5)

    def test_existing_or_unknown_database_volume_is_probe_error(self):
        args = SimpleNamespace(receipt="evaluator-owned-receipt.json", database_container="evaluator-db")
        for absence in (False, None):
            receipt = {"project": "evaluator", "fresh_volume": "evaluator_database",
                       "volume_absent_before_launch": absence, "volume_checked_at": 10,
                       "launch_requested_at": 11}
            with patch.object(probe.Path, "read_text", return_value=json.dumps(receipt)):
                with self.assertRaises(RuntimeError):
                    probe.empty_fixture(args, 12)

    def test_postgresql_volume_binding_must_match_receipt(self):
        args = SimpleNamespace(receipt="evaluator-owned-receipt.json", database_container="evaluator-db")
        receipt = {"project": "evaluator", "fresh_volume": "evaluator_database",
                   "volume_absent_before_launch": True, "volume_checked_at": 10,
                   "launch_requested_at": 11}
        database = {"Config": {"Labels": {"com.docker.compose.project": "evaluator"}},
                    "Mounts": [{"Type": "volume", "Name": "another_database"}]}
        with patch.object(probe.Path, "read_text", return_value=json.dumps(receipt)), \
             patch.object(probe, "docker_json", return_value=[database]):
            with self.assertRaises(RuntimeError):
                probe.empty_fixture(args, 12)


if __name__ == "__main__":
    unittest.main()
