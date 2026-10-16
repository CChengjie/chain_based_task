#!/usr/bin/env python3
"""Evaluator regression models: supported API forms and intentionally broken behaviors.

These tests calibrate the evaluator, and do not certify product behavior.
"""
import copy
import csv
import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit, parse_qs

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "sys-body"))
import service_cases as cases
import sys_case_adapter as adapter


class Model:
    def __init__(self, fields="short", mutation=None, write_status=200):
        self.fields, self.mutation, self.write_status = fields, mutation, write_status
        self.histories = {}
        self.events, self.requests, self.patch_count = [], 0, 0
        self.records = {}
        for key in ("TERMS", "FOOTER"):
            self.records["/api/v1/admin/content/" + key] = self.record("CONTENT", key, {"EN": "English", "ES": "Spanish", "VI": "Existing Vietnamese"})
        self.records["/api/v1/admin/branding"] = self.record("BRANDING", None, {"public_header": "Original header"})
        self.event("account.created", "", "", {}, {})

    def record(self, kind, key, state):
        return {"kind": kind, "key": key, "draft": copy.deepcopy(state), "published": copy.deepcopy(state), "version": 1, "updated_at": "2026-10-14T00:00:00Z"}

    def event(self, kind, correlation, actor, before, after):
        item = {"event_id": "event-" + str(len(self.events)), "entity_type": "publication", "entity_id": "record-1", "event_type": kind,
                "actor_type": "staff" if actor else "system", "actor_id": actor, "occurred_at": "2026-10-14T00:00:00Z",
                "source_channel": "HTTP" if correlation else "SYSTEM", "correlation_id": correlation}
        if self.fields == "unknown":
            item["opaque_changes"] = {"old": before, "new": after}
        else:
            suffix = "_values" if self.fields in ("long", "json") else ""
            item["before" + suffix] = json.dumps(before) if self.fields == "json" else copy.deepcopy(before)
            item["after" + suffix] = json.dumps(after) if self.fields == "json" else copy.deepcopy(after)
        self.events.append(item)
        return item

    def request(self, client, method, endpoint, body=None, headers=None):
        self.requests += 1
        correlation = "request-" + str(self.requests)
        response_headers = {"X-Request-Id": correlation}
        split = urlsplit(endpoint)
        path, query = split.path, {key: values[0] for key, values in parse_qs(split.query).items()}
        if path == "/api/v1/session":
            return 200, {"actor_id": "staff-1"}, response_headers
        if path == "/api/v1/preferences/language":
            client.language = body["language"]
            return 200, body, response_headers
        if path in self.records:
            record = self.records[path]
            if method == "PATCH":
                self.patch_count += 1
                record["draft"].update(body)  # A compliant merge preserves unspecified VI.
                record["version"] += 1
                # Draft updates intentionally produce no audit: 15.1(f) requires publish/rollback.
            if method == "PATCH":
                return self.write_status, None if self.write_status == 204 else copy.deepcopy(record), response_headers
            return 200, copy.deepcopy(record), response_headers
        if path.endswith("/preview"):
            record = self.records[path.removesuffix("/preview")]
            return 200, {"kind": record["kind"], "key": record["key"], "preview_version": record["version"]+1, "state": copy.deepcopy(record["draft"]), "generated_at": record["updated_at"]}, response_headers
        if path.endswith("/versions"):
            return 200, {"items": copy.deepcopy(self.histories[path.removesuffix("/versions")])}, response_headers
        if path.endswith("/rollback"):
            record = self.records[path.removesuffix("/rollback")]
            record["published"] = copy.deepcopy(self.histories[path.removesuffix("/rollback")][1]["state"])
            record["version"] += 1
            return self.write_status, None, response_headers
        if path.endswith("/publish"):
            record = self.records[path.removesuffix("/publish")]
            before = {"published": copy.deepcopy(record["published"])}
            if self.mutation != "ignored_publication":
                record["published"] = copy.deepcopy(record["draft"])
            record["version"] += 1
            self.histories.setdefault(path.removesuffix("/publish"), []).insert(0, {"version": record["version"], "state": copy.deepcopy(record["published"]), "published_at": record["updated_at"], "published_by": "staff-1"})
            after = {"published": copy.deepcopy(record["published"])}
            if self.mutation == "wrong_changed_value":
                after["published"] = {"public_header": "wrong"}
            if self.mutation != "missing_publication":
                self.event("publication.published", "wrong-request" if self.mutation == "wrong_correlation" else correlation, "staff-1", before, after)
            return self.write_status, None if self.write_status == 204 else copy.deepcopy(record), response_headers
        if path == "/api/v1/public/branding":
            return 200, copy.deepcopy(self.records["/api/v1/admin/branding"]["published"]), response_headers
        if path.startswith("/api/v1/public/content/"):
            state = self.records[path.replace("/public/", "/admin/")]["published"]
            language = query.get("language", client.language or "EN")
            used = language if state.get(language) or self.mutation == "broken_fallback" else "EN"
            return 200, {"content_language": used, "content": state.get(used, "")}, response_headers
        if path == "/api/v1/staff/audit-events" and method == "GET":
            filtered = self.filtered(query)
            offset, size = int(query.get("page_token", "0")), int(query.get("page_size", "50"))
            page = filtered[offset:offset+size]
            return 200, {"items": copy.deepcopy(page), "next_page_token": str(offset+size) if offset+size < len(filtered) else None,
                         "total_count": len(filtered), "applied_filters": query, "sort": "occurred_at"}, response_headers
        if path in ("/api/v1/staff/audit-events/export", "/api/v1/staff/contact-email-export"):
            audit = path.endswith("audit-events/export")
            columns = cases.AUDIT_COLUMNS if audit else cases.CONTACT_COLUMNS
            stream = io.StringIO(newline="")
            writer = csv.writer(stream, lineterminator="\r\n")
            writer.writerow(columns)
            emitted = self.filtered(query) if audit else []
            for event in emitted:
                row = dict(event)
                for side in ("before", "after"):
                    value = event.get(side, event.get(side+"_values", {}))
                    row[side+"_values"] = value if isinstance(value, str) else json.dumps(value)
                writer.writerow([row.get(column, "") for column in columns])
            details = {"export_kind": "audit-events" if audit else "contact-emails", "row_count": str(len(emitted)), "applied_filters": json.dumps(query)}
            if self.mutation == "wrong_count": details["row_count"] = str(len(emitted)+1)
            if self.mutation == "wrong_filters": details["applied_filters"] = '{"ignored":true}'
            self.event("export.completed", correlation, "staff-1", {}, details)
            return 200, stream.getvalue().encode(), response_headers
        raise AssertionError("regression model has no route: " + method + " " + endpoint)

    def filtered(self, filters):
        return [event for event in self.events if all(event.get(key) == value for key, value in filters.items() if key in ("entity_type", "event_type", "actor_id"))
                and ("from" not in filters or event["occurred_at"] >= filters["from"]) and ("to" not in filters or event["occurred_at"] <= filters["to"])]


class FakeClient:
    model = None
    def __init__(self, url): self.url, self.language = url, None
    def request(self, method, path, body=None): return self.model.request(self, method, path, body)


class Regressions(unittest.TestCase):
    def run_case(self, case, model):
        FakeClient.model = model
        context = {"client": FakeClient("http://model.invalid")}
        with patch.object(cases, "Client", FakeClient), patch.object(cases, "_request_with_headers", lambda client, method, path, body=None, headers=None: model.request(client, method, path, body, headers)):
            cases.run_service_case(case, context)
        return context

    def test_existing_vi_is_cleared_before_fallback(self):
        self.run_case("SYS-PUBLIC-CONTENT-LANGUAGE", Model())

    def test_broken_fallback_rejected(self):
        with self.assertRaises(AssertionError):
            self.run_case("SYS-PUBLIC-CONTENT-LANGUAGE", Model(mutation="broken_fallback"))

    def test_pagination_uses_mandatory_publish_and_accepts_bootstrap_event(self):
        model = Model()
        self.run_case("SYS-AUDIT-SHAPE-PAGINATION", model)
        self.assertEqual(sum(event["event_type"] == "publication.published" for event in model.events), 52)
        self.assertEqual(model.patch_count, 52)

    def test_missing_publication_events_rejected(self):
        with self.assertRaises(AssertionError):
            self.run_case("SYS-AUDIT-SHAPE-PAGINATION", Model(mutation="missing_publication"))

    def test_request_correlation_remains_required(self):
        for case in ("SYS-AUDIT-SHAPE-PAGINATION", "SYS-AUDIT-PUBLICATION-EVIDENCE"):
            with self.subTest(case=case), self.assertRaises(AssertionError):
                self.run_case(case, Model(mutation="wrong_correlation"))

    def test_publication_accepts_equivalent_api_fields(self):
        for fields in ("short", "long", "json"):
            with self.subTest(fields=fields):
                self.run_case("SYS-AUDIT-PUBLICATION-EVIDENCE", Model(fields=fields))

    def test_wrong_publication_value_rejected(self):
        with self.assertRaises(AssertionError):
            self.run_case("SYS-AUDIT-PUBLICATION-EVIDENCE", Model(mutation="wrong_changed_value"))

    def test_export_accepts_equivalent_api_fields_and_string_count(self):
        for fields in ("short", "long", "json"):
            with self.subTest(fields=fields):
                self.run_case("SYS-EXPORT-AUDIT-EVIDENCE", Model(fields=fields))

    def test_wrong_export_values_rejected(self):
        for mutation in ("wrong_count", "wrong_filters"):
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                self.run_case("SYS-EXPORT-AUDIT-EVIDENCE", Model(mutation=mutation))

    def test_successful_writes_need_no_response_body_or_fixed_success_status(self):
        for status in (201, 202, 204):
            for case in ("SYS-PUBLIC-CONTENT-LANGUAGE", "SYS-AUDIT-SHAPE-PAGINATION", "SYS-AUDIT-PUBLICATION-EVIDENCE"):
                with self.subTest(status=status, case=case):
                    self.run_case(case, Model(write_status=status))

    def test_accepted_write_without_actual_state_change_fails(self):
        for case in ("SYS-PUBLIC-CONTENT-LANGUAGE", "SYS-AUDIT-SHAPE-PAGINATION", "SYS-AUDIT-PUBLICATION-EVIDENCE"):
            with self.subTest(case=case), self.assertRaises(AssertionError):
                self.run_case(case, Model(mutation="ignored_publication", write_status=202))

    def test_publication_cycle_supports_empty_204_writes(self):
        model = Model(write_status=204)
        FakeClient.model = model
        with patch.object(cases, "Client", FakeClient), patch.object(cases, "_request_with_headers", lambda client, method, path, body=None, headers=None: model.request(client, method, path, body, headers)):
            cases._publication_cycle({"client": FakeClient("http://model.invalid")}, "/api/v1/admin/branding", "/api/v1/public/branding", "BRANDING", None, {"public_header": "First"}, {"public_header": "Second"})

    def test_unknown_audit_shape_is_explicit_probe_error(self):
        for case in ("SYS-AUDIT-PUBLICATION-EVIDENCE", "SYS-EXPORT-AUDIT-EVIDENCE"):
            with self.subTest(case=case), self.assertRaises(cases.AuditProbeError) as failure:
                self.run_case(case, Model(fields="unknown"))
            self.assertEqual(adapter.classify_error(failure.exception, (cases.AuditProbeError,)), ("infra_error", "probe_error"))

    def test_ambiguous_or_unreadable_aliases_are_probe_errors(self):
        for event in ({"before": {}, "before_values": {"x": 1}}, {"before": []}, {"before": "not-json"}, {}):
            with self.subTest(event=event), self.assertRaises(cases.AuditProbeError):
                cases._audit_values(event, "before")


if __name__ == "__main__": unittest.main()
