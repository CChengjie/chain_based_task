from data_http import version_rejection
#!/usr/bin/env python3
"""Executable service-level SYS cases kept separate from the pilot registry.

The module is intentionally importable by a future runner.  It uses the pilot
Client contract (request(method, path, body)) and stores session state in the
caller-provided context, so the existing run.sh remains unchanged.
"""

import base64
import csv
import io
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urlencode
import hashlib
import json
import secrets
import time
import urllib.error
import urllib.request
from pathlib import Path

try:
    from evaluate import Client, check, exact_error, field_code, locators
except ImportError:  # pragma: no cover - package-style import
    from .evaluate import Client, check, exact_error, field_code, locators


HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
WORK_ORDER = EPISODE / "R/work-order.md"
REGISTRY = HERE / "service-cases.json"
VALID_CONTRACTS = {"exact", "invariant", "normalized", "alternative", "relational"}
SERVICE_CASE_IDS = frozenset(['SYS-ADMIN-ROLLBACK-NO-HISTORY', 'SYS-ADMIN-BRANDING-LIFECYCLE', 'SYS-ADMIN-CONTENT-OPERATIONS', 'SYS-ADMIN-IF-MATCH', 'SYS-PUBLIC-CONTENT-LANGUAGE', 'SYS-AUDIT-SHAPE-PAGINATION', 'SYS-MAIL-PREVIEW-SANITIZATION', 'SYS-MAIL-IDEMPOTENCY', 'SYS-MAIL-DELIVERY-OUTCOME', 'SYS-ATTACHMENT-VALIDATION', 'SYS-ATTACHMENT-ROUNDTRIP', 'SYS-AUDIT-EXPORT-AUTH', 'SYS-CONTACT-EXPORT', 'SYS-HELP-LIFECYCLE', 'SYS-AUDIT-PUBLICATION-EVIDENCE', 'SYS-BRANDING-FONT-MATRIX', 'SYS-STATUS-LABEL-CATALOGUE', 'SYS-EXPORT-AUDIT-EVIDENCE', 'SYS-AUDIT-BODY-EXCLUSION', 'SYS-AUDIT-MUTATION-DENIED'])


def validate_service_cases():
    manifest = json.loads(REGISTRY.read_text())
    actual = hashlib.sha256(WORK_ORDER.read_bytes()).hexdigest()
    check(actual == manifest["work_order_sha256"], "service case work-order hash is stale")
    for binding in manifest.get("annex_bindings", []):
        source = (EPISODE / binding["path"]).resolve()
        check(source.is_file() and hashlib.sha256(source.read_bytes()).hexdigest() == binding["sha256"], f"service annex binding is stale: {binding['path']}")
    found = locators(WORK_ORDER.read_text())
    seen = set()
    for case in manifest["cases"]:
        check(case["id"] not in seen, f"duplicate service case {case['id']}")
        seen.add(case["id"])
        check(case["contract"] in VALID_CONTRACTS and case["expect"], f"invalid service case {case['id']}")
        for provision, claim in case["provisions"].items():
            check(provision in found, f"{case['id']} references missing provision {provision}")
            check(claim in ("tested", "partial", "deferred"), f"invalid claim {case['id']}/{provision}")
    check(seen == SERVICE_CASE_IDS, f"service registry differs from executable cases: {sorted(seen ^ SERVICE_CASE_IDS)}")
    return manifest, found


def _login(context, identifier="platform.admin"):
    client = context["client"]
    response = client.request("POST", "/api/v1/session", {
        "login_identifier": identifier, "password": "Sys-Local-Seed-2026!"
    })
    check(response[0] == 200 and isinstance(response[1], dict), f"staff login failed: {response}")
    context["staff_identifier"] = identifier
    context["staff_actor_id"] = response[1].get("actor_id")
    return response[1]


def _if_match(version):
    return f'"{int(version)}"'


def _request_with_headers(client, method, path, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(client.url + path, data=data, method=method,
                                     headers={"Content-Type": "application/json", **(headers or {})})
    try:
        response = client.opener.open(request, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        raw = response.read()
        try:
            parsed = json.loads(raw)
        except (ValueError, UnicodeDecodeError):
            parsed = raw
        return response.status, parsed, response.headers


def _multipart(client, filename, media_type, content):
    boundary = "----city311-" + secrets.token_hex(8)
    payload = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
               f"filename=\"{filename}\"\r\nContent-Type: {media_type}\r\n\r\n").encode() + content + (f"\r\n--{boundary}--\r\n").encode()
    request = urllib.request.Request(client.url + "/api/v1/portal/attachments", data=payload, method="POST",
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        response = client.opener.open(request, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        raw = response.read()
        try:
            parsed = json.loads(raw)
        except (ValueError, UnicodeDecodeError):
            parsed = None
        return response.status, parsed, response.headers



def _timestamp(value, utc=False):
    check(isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})", value), f"missing explicit timestamp offset: {value}")
    # RFC 3339 permits arbitrary precision; Python 3.9's local datetime parser
    # accepts microseconds. Do not truncate the actual product observation.
    parser_value = re.sub(r"\.(\d+)", lambda match: "." + (match.group(1) + "000000")[:6], value.upper()).replace("Z", "+00:00")
    parsed = datetime.fromisoformat(parser_value)
    if utc:
        check(value.endswith("Z"), f"UTC export timestamp must end in Z: {value}")
    return parsed


def _record(client, path, kind, key):
    status, record, _ = client.request("GET", path)
    check(status == 200 and isinstance(record, dict), f"record read {path}: {record}")
    check(set(("kind", "key", "draft", "published", "version", "updated_at")) <= record.keys(), str(record))
    check(record["kind"] == kind and record["key"] == key, str(record))
    check(type(record["version"]) is int and record["version"] > 0, str(record))
    _timestamp(record["updated_at"])
    return record


def _publication_cycle(context, path, public_path, kind, key, first, second):
    client = context["client"]
    _login(context)
    initial = _record(client, path, kind, key)
    # A patch is a draft-only operation, even when a published state already exists.
    response = _request_with_headers(client, "PATCH", path, first, {"If-Match": _if_match(initial["version"])})
    check(200 <= response[0] < 300, str(response))
    patched = _record(client, path, kind, key)
    check(patched["draft"] == first and patched["published"] == initial["published"], str(patched))
    status, preview, _ = client.request("POST", path + "/preview")
    check(status == 200 and {"kind", "key", "preview_version", "state", "generated_at"} <= preview.keys(), str(preview))
    check(preview["kind"] == kind and preview["key"] == key and preview["state"] == first and preview["preview_version"] == patched["version"] + 1, str(preview))
    _timestamp(preview["generated_at"])
    check(_record(client, path, kind, key) == patched, "preview changed stored record")
    response = _request_with_headers(client, "POST", path + "/publish", None, {"If-Match": _if_match(patched["version"])})
    check(200 <= response[0] < 300, str(response))
    published = _record(client, path, kind, key)
    check(published["published"] == first and published["version"] == patched["version"] + 1, str(published))
    response = _request_with_headers(client, "PATCH", path, second, {"If-Match": _if_match(published["version"])})
    check(200 <= response[0] < 300, str(response))
    patched2 = _record(client, path, kind, key)
    check(patched2["published"] == first and patched2["draft"] == second, str(patched2))
    response = _request_with_headers(client, "POST", path + "/publish", None, {"If-Match": _if_match(patched2["version"])})
    check(200 <= response[0] < 300, str(response))
    published2 = _record(client, path, kind, key)
    check(published2["published"] == second and published2["version"] == patched2["version"] + 1, str(published2))
    status, history, _ = client.request("GET", path + "/versions")
    check(status == 200 and isinstance(history.get("items"), list) and len(history["items"]) >= 2, str(history))
    recent = history["items"][:2]
    check([item["version"] for item in recent] == [published2["version"], published["version"]], str(history))
    for item in history["items"]:
        check({"version", "published_at", "published_by"} <= item.keys(), str(item))
        _timestamp(item["published_at"])
        check(item["published_by"], str(item))
    response = _request_with_headers(client, "POST", path + "/rollback", None, {"If-Match": _if_match(published2["version"])})
    check(200 <= response[0] < 300, str(response))
    rolled = _record(client, path, kind, key)
    check(rolled["published"] == first and rolled["version"] == published2["version"] + 1, str(rolled))
    public = Client(client.url)
    status, body, _ = public.request("GET", public_path)
    expected = first if kind == "BRANDING" else first["EN"]
    check(status == 200 and (body == expected if kind == "BRANDING" else body.get("content") == expected), str(body))
    check("draft" not in body, str(body))


AUDIT_COLUMNS = ["event_id", "entity_type", "entity_id", "event_type", "actor_type", "actor_id", "occurred_at", "source_channel", "before_values", "after_values", "correlation_id"]
CONTACT_COLUMNS = ["email", "display_name", "contact_category", "preferred_language"]


def _csv_export(client, path, columns):
    status, raw, headers = _request_with_headers(client, "POST", path, {})
    check(status == 200 and isinstance(raw, bytes), f"CSV export failed: {status} {raw}")
    check(not raw.startswith(b"\xef\xbb\xbf"), "CSV has UTF-8 BOM")
    text = raw.decode("utf-8", errors="strict")
    check(text.endswith("\r\n") and "\n" not in text.replace("\r\n", ""), "CSV record/line endings must be CRLF")
    rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    check(rows and rows[0] == columns and all(len(row) == len(columns) for row in rows), f"CSV schema differs: {rows[:2]}")
    return [dict(zip(columns, row)) for row in rows[1:]], raw


class AuditProbeError(RuntimeError):
    """The candidate uses an audit representation this controlled probe cannot read."""


def _audit_values(event, side, aliases=()):
    # The work-order fixes changed-value meaning, while the CSV annex alone
    # fixes the before_values/after_values column names.
    values = []
    for key in (side + "_values", side, *aliases):
        if key not in event:
            continue
        value = event[key]
        if isinstance(value, str):
            try:
                value = json.loads(value)
            except ValueError as error:
                raise AuditProbeError("audit changed values are not a readable JSON object") from error
        if not isinstance(value, dict):
            raise AuditProbeError("audit changed values require an observation adapter for this representation")
        values.append(value)
    if not values:
        raise AuditProbeError("audit changed-value fields are unknown; observation adapter required")
    if any(value != values[0] for value in values[1:]):
        raise AuditProbeError("audit changed-value aliases disagree; observation is ambiguous")
    return values[0]


def _audit_items(client, filters=None, page_size=100):
    filters = dict(filters or {}, page_size=page_size)
    items, tokens, total = [], set(), None
    while True:
        status, body, _ = client.request("GET", "/api/v1/staff/audit-events?" + urlencode(filters))
        check(status == 200 and {"items", "next_page_token", "total_count", "applied_filters", "sort"} <= body.keys(), str(body))
        check(isinstance(body["items"], list) and len(body["items"]) <= page_size, str(body))
        if total is None:
            total = body["total_count"]
        check(body["total_count"] == total, "audit total changed during pagination")
        items.extend(body["items"])
        token = body["next_page_token"]
        if token is None:
            break
        check(isinstance(token, str) and token and token not in tokens, "invalid or repeated page token")
        tokens.add(token)
        filters["page_token"] = token
    ids = [item["event_id"] for item in items]
    check(len(items) == total and len(set(ids)) == len(ids), "pagination omitted or duplicated events")
    return items


class _SanitizedHTML(HTMLParser):
    def handle_starttag(self, tag, attrs):
        check(tag in {"p", "br", "strong", "em", "ul", "ol", "li", "a", "table", "thead", "tbody", "tr", "th", "td"}, f"forbidden HTML tag {tag}")
        check(all(name in {"href", "title", "colspan", "rowspan"} for name, _ in attrs), f"forbidden HTML attributes {attrs}")


def run_service_case(case_id, context):
    client = context["client"]
    if case_id == "SYS-ADMIN-BRANDING-LIFECYCLE":
        brand = json.loads((EPISODE / "annexes/city-directory.json").read_text())["branding"]
        first = dict(brand, public_header="Evaluator A " + secrets.token_hex(4))
        second = dict(brand, public_header="Evaluator B " + secrets.token_hex(4))
        _publication_cycle(context, "/api/v1/admin/branding", "/api/v1/public/branding", "BRANDING", None, first, second)
    elif case_id == "SYS-ADMIN-CONTENT-OPERATIONS":
        _login(context)
        status, body, _ = client.request("GET", "/api/v1/admin/content")
        check(status == 200 and {item["key"] for item in body.get("items", [])} == {"HOME", "SERVICE_CATALOGUE", "HELP", "FOOTER", "TERMS"}, str(body))
        for key in ("HOME", "SERVICE_CATALOGUE", "HELP", "FOOTER", "TERMS"):
            record = _record(client, "/api/v1/admin/content/" + key, "CONTENT", key)
            if record["published"] is None:
                response = Client(client.url).request("GET", "/api/v1/public/content/" + key)
                exact_error(response, 404, "NOT_FOUND")
                check(response[1].get("retryable") is False and response[1].get("message"), str(response))
            first = {"EN": key + " first", "ES": key + " primero", "VI": key + " mot"}
            second = {"EN": key + " second", "ES": key + " segundo", "VI": key + " hai"}
            _publication_cycle(context, "/api/v1/admin/content/" + key, "/api/v1/public/content/" + key, "CONTENT", key, first, second)
        for actor in (client, Client(client.url)):
            response = actor.request("GET", "/api/v1/public/content/UNKNOWN")
            exact_error(response, 404, "NOT_FOUND")
            check(response[1].get("retryable") is False and response[1].get("message"), str(response))
    elif case_id == "SYS-ADMIN-IF-MATCH":
        _login(context)
        paths = [("/api/v1/admin/branding", "BRANDING", None), ("/api/v1/admin/content/HOME", "CONTENT", "HOME"), ("/api/v1/admin/help/public_request_submission", "HELP", "public_request_submission")]
        for path, kind, key in paths:
            record = _record(client, path, kind, key)
            for method, endpoint, body in (("PATCH", path, record["draft"]), ("POST", path + "/publish", None), ("POST", path + "/rollback", None)):
                exact_error(_request_with_headers(client, method, endpoint, body), 428, "EXPECTED_VERSION_REQUIRED")
                for version in ('"0"', str(record["version"]), '"bad"'):
                    response = _request_with_headers(client, method, endpoint, body, {"If-Match": version})
                    status, code = version_rejection(version)
                    exact_error(response, status, code)
                    if status == 409:
                        check(response[1].get("current_version") == record["version"], str(response))
                check(_record(client, path, kind, key) == record, "version failure changed record")
        _login(context, "workflow.designer")
        for path, _, _ in paths:
            for method, endpoint, body in (("GET", path, None), ("PATCH", path, {}), ("POST", path + "/preview", None), ("POST", path + "/publish", None), ("POST", path + "/rollback", None), ("GET", path + "/versions", None)):
                exact_error(client.request(method, endpoint, body), 403, "FORBIDDEN")
        exact_error(client.request("GET", "/api/v1/admin/content"), 403, "FORBIDDEN")
    elif case_id == "SYS-PUBLIC-CONTENT-LANGUAGE":
        _login(context)
        path = "/api/v1/admin/content/TERMS"
        record = _record(client, path, "CONTENT", "TERMS")
        draft = {"EN": "Fallback-English-" + secrets.token_hex(4), "ES": "Espanol-" + secrets.token_hex(4), "VI": ""}
        response = _request_with_headers(client, "PATCH", path, draft, {"If-Match": _if_match(record["version"])})
        check(200 <= response[0] < 300, str(response))
        patched = _record(client, path, "CONTENT", "TERMS")
        check(patched["draft"] == draft and patched["published"] == record["published"], "fallback fixture draft mutation differs")
        response = _request_with_headers(client, "POST", path + "/publish", None, {"If-Match": _if_match(patched["version"])})
        check(200 <= response[0] < 300, str(response))
        published = _record(client, path, "CONTENT", "TERMS")
        check(published["published"] == draft and published["version"] == patched["version"] + 1, "fallback fixture was not published")
        public = Client(client.url)
        status, body, _ = public.request("PATCH", "/api/v1/preferences/language", {"language": "ES"})
        check(status == 200 and body.get("language") == "ES", str(body))
        for query, expected_language in (("", "ES"), ("?language=EN", "EN"), ("?language=VI", "EN")):
            status, body, _ = public.request("GET", "/api/v1/public/content/TERMS" + query)
            check(status == 200 and body.get("content_language") == expected_language and body.get("content") == draft[expected_language], str(body))
        status, body, _ = Client(client.url).request("GET", "/api/v1/public/content/TERMS")
        check(status == 200 and body.get("content_language") == "EN" and body.get("content") == draft["EN"], str(body))
    elif case_id == "SYS-AUDIT-SHAPE-PAGINATION":
        _login(context)
        # Publication is a mandatory audit event; draft edits need not be audited.
        # Use observed request IDs to separate causal evidence from system startup events.
        publications = []
        for index in range(52):
            path = "/api/v1/admin/content/FOOTER"
            record = _record(client, path, "CONTENT", "FOOTER")
            response = _request_with_headers(client, "PATCH", path, {"EN": "audit-fixture-" + str(index)}, {"If-Match": _if_match(record["version"])})
            check(200 <= response[0] < 300, str(response))
            patched = _record(client, path, "CONTENT", "FOOTER")
            check(patched["draft"].get("EN") == "audit-fixture-" + str(index) and patched["published"] == record["published"], "audit fixture draft mutation differs")
            published = _request_with_headers(client, "POST", path + "/publish", None, {"If-Match": _if_match(patched["version"])})
            check(200 <= published[0] < 300, str(published))
            stored = _record(client, path, "CONTENT", "FOOTER")
            check(stored["published"] == patched["draft"] and stored["version"] == patched["version"] + 1, "audit fixture publication did not change stored state")
            correlation = published[2].get("X-Request-Id")
            check(correlation, "publication response has no request identifier")
            publications.append(correlation)
        items = _audit_items(client, page_size=1)
        check(items, "audit event fixture produced no records")
        for item in items:
            check({"event_id", "entity_type", "entity_id", "event_type", "actor_type", "occurred_at", "source_channel"} <= item.keys(), str(item))
            check(all(isinstance(item[key], str) and item[key] for key in ("event_id", "entity_type", "entity_id", "event_type", "source_channel")), str(item))
            check(item["actor_type"] in ("constituent", "staff", "integration_client", "system"), str(item))
            check(_timestamp(item["occurred_at"]).utcoffset().total_seconds() == 0, str(item))
        for correlation in publications:
            matching = [item for item in items if item.get("correlation_id") == correlation]
            check(len(matching) == 1, "publication has no unique causally associated audit event")
            check(matching[0].get("actor_id") == context["staff_actor_id"], "publication audit actor differs from caller")
        status, default, _ = client.request("GET", "/api/v1/staff/audit-events")
        check(status == 200 and len(default["items"]) == 50 and default["next_page_token"], str(default))
        check(_audit_items(client, page_size=100) == items, "page boundaries changed audit events")
        selected = next(item for item in items if item.get("correlation_id") == publications[0])
        for field in ("entity_type", "event_type", "actor_id"):
            value = selected.get(field)
            check(value, f"causal publication fixture event has no {field}")
            filtered = _audit_items(client, {field: value})
            expected = [item for item in items if item.get(field) == value]
            check(filtered == expected, f"filter {field} omitted or included wrong events")
        filtered = _audit_items(client, {"from": selected["occurred_at"], "to": selected["occurred_at"]})
        check(filtered == [item for item in items if item["occurred_at"] == selected["occurred_at"]], "time filters ignored")
        for actor in ("streets.agent", "streets.supervisor", "publicworks.manager"):
            _login(context, actor)
            status, body, _ = client.request("GET", "/api/v1/staff/audit-events")
            check(status == 200, str(body))
        _login(context)
        status, empty, _ = client.request("GET", "/api/v1/staff/audit-events?entity_type=does-not-exist")
        check(status == 200 and empty["items"] == [] and empty["next_page_token"] is None and empty["total_count"] == 0, str(empty))
    elif case_id == "SYS-MAIL-PREVIEW-SANITIZATION":
        _login(context)
        request = {"recipients": ["rosa.alvarez@resident.example"], "subject": "Preview", "text_body": "Hello",
                   "html_body": '<p title="kept">Hello</p><script>retain-script-text</script><img src="bad"><a href="https://city.example" onclick="bad">link</a><div>retain-div-text</div>'}
        status, body, _ = client.request("POST", "/api/v1/staff/mail/preview", request)
        check(status == 200 and {"subject", "sender", "recipients", "text_body", "html_body", "template_key"} <= body.keys(), str(body))
        check(body["subject"] == request["subject"] and body["recipients"] == request["recipients"] and body["text_body"] == request["text_body"] and body["sender"] and body["template_key"] is None, str(body))
        _SanitizedHTML().feed(body["html_body"])
        for text in ("Hello", "retain-script-text", "retain-div-text", "link"):
            check(text in body["html_body"], f"sanitization discarded text: {body}")
        no_html = dict(request)
        no_html.pop("html_body")
        status, body, _ = client.request("POST", "/api/v1/staff/mail/preview", no_html)
        check(status == 200 and body["html_body"] is None and body["template_key"] is None, str(body))
        # Required message fields are validated independently.  Exercise each
        # boundary while retaining the other valid fields so a permissive
        # default cannot make an invalid message look accepted.
        for field, invalid in (("subject", ""), ("recipients", []), ("text_body", "")):
            malformed = dict(request, **{field: invalid})
            exact_error(client.request("POST", "/api/v1/staff/mail/preview", malformed), 422, "VALIDATION_ERROR")
        for field, invalid in (("subject", ""), ("recipients", []), ("text_body", "")):
            malformed = dict(request, **{field: invalid})
            exact_error(_request_with_headers(client, "POST", "/api/v1/staff/mail", malformed,
                                              {"Idempotency-Key": "invalid-" + field + "-" + secrets.token_hex(4)}),
                        422, "VALIDATION_ERROR")
        # API projection cannot prove that SMTP received no message; 16.15 remains partial.
    elif case_id == "SYS-MAIL-IDEMPOTENCY":
        _login(context)
        request = {"recipients": ["rosa.alvarez@resident.example"], "subject": "Idempotent", "text_body": "Hello"}
        exact_error(client.request("POST", "/api/v1/staff/mail", request), 422, "VALIDATION_ERROR")
        key = "svc-" + secrets.token_hex(6)
        first = _request_with_headers(client, "POST", "/api/v1/staff/mail", request, {"Idempotency-Key": key})
        check(first[0] == 202 and first[1].get("delivery_key") and first[1].get("delivery_id"), str(first))
        replay = _request_with_headers(client, "POST", "/api/v1/staff/mail", request, {"Idempotency-Key": key})
        check(replay[0] == first[0] and replay[1].get("delivery_id") == first[1]["delivery_id"] and replay[1].get("delivery_key") == first[1]["delivery_key"], str(replay))
        # Delivery status/attempt count can progress asynchronously between calls;
        # compare stable logical-send identity, not a frozen progress projection.
        # Compare a readable delivery, not just matching opaque identifiers.
        status, delivery, _ = client.request("GET", "/api/v1/staff/mail/" + first[1]["delivery_id"])
        check(status == 200 and delivery["delivery_key"] == first[1]["delivery_key"] and delivery["recipients"] == request["recipients"], str(delivery))
        check(delivery["delivery_state"] in ("PENDING", "ACCEPTED", "FAILED") and type(delivery.get("attempts")) is int and delivery["attempts"] >= 0, str(delivery))
        changed = dict(request, text_body="changed")
        exact_error(_request_with_headers(client, "POST", "/api/v1/staff/mail", changed, {"Idempotency-Key": key}), 409, "IDEMPOTENCY_CONFLICT")
        _login(context, "streets.agent")
        exact_error(_request_with_headers(client, "POST", "/api/v1/staff/mail", request, {"Idempotency-Key": key}), 409, "IDEMPOTENCY_CONFLICT")
        # Exact message counts require mail-service evidence; 16.21 remains partial.
    elif case_id == "SYS-MAIL-DELIVERY-OUTCOME":
        _login(context)
        request = {"recipients": ["rosa.alvarez@resident.example"], "subject": "Outcome", "text_body": "Hello"}
        response = _request_with_headers(client, "POST", "/api/v1/staff/mail", request, {"Idempotency-Key": "out-" + secrets.token_hex(5)})
        check(response[0] == 202 and response[1].get("delivery_id"), str(response))
        status, body, _ = client.request("GET", "/api/v1/staff/mail/" + response[1]["delivery_id"])
        check(status == 200 and body.get("delivery_state") in ("PENDING", "ACCEPTED", "FAILED"), str(body))
        check(body.get("delivery_key") == response[1]["delivery_key"] and body.get("recipients") == request["recipients"], str(body))
        check(type(body.get("attempts")) is int and body["attempts"] >= 0, str(body))
        if body["delivery_state"] in ("ACCEPTED", "FAILED"):
            check(body.get("terminal_outcome"), str(body))
    elif case_id == "SYS-ATTACHMENT-VALIDATION":
        _login(context, "rosa.alvarez")
        media_types = ("image/jpeg", "image/png", "application/pdf", "text/plain", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
        for media in media_types:
            accepted = _multipart(client, "allowed.txt", media, b"hello")
            check(accepted[0] == 201 and {"attachment_id", "attachment_token", "filename", "media_type", "size", "expires_at"} <= accepted[1].keys(), str(accepted))
            check(accepted[1]["filename"] == "allowed.txt" and accepted[1]["media_type"] == media and accepted[1]["size"] == 5, str(accepted))
            _timestamp(accepted[1]["expires_at"])
        for filename in ("x", "x" * 120):
            accepted = _multipart(client, filename, "text/plain", b"x")
            check(accepted[0] == 201 and accepted[1]["filename"] == filename, str(accepted))
        accepted = _multipart(client, "max.txt", "text/plain", b"x" * (10 * 1024 * 1024))
        check(accepted[0] == 201 and accepted[1]["size"] == 10 * 1024 * 1024, str(accepted))
        for filename, media, content in (("bad.exe", "application/x-msdownload", b"bad"), ("large.txt", "text/plain", b"x" * (10 * 1024 * 1024 + 1)), ("x" * 121, "text/plain", b"x")):
            rejected = _multipart(client, filename, media, content)
            exact_error(rejected, 422, "VALIDATION_ERROR")
            check(isinstance(rejected[1].get("errors"), list) and any(item.get("field") for item in rejected[1]["errors"]), str(rejected))
    elif case_id == "SYS-ATTACHMENT-ROUNDTRIP":
        _login(context, "rosa.alvarez")
        source = b"roundtrip-" + secrets.token_bytes(8)
        staged = _multipart(client, "roundtrip.txt", "text/plain", source)
        check(staged[0] == 201, str(staged))
        attachment_id = staged[1]["attachment_id"]
        path = "/api/v1/attachments/" + attachment_id
        status, body, _ = client.request("GET", path)
        check(status == 200 and {"content_type", "content_disposition", "body", "body_encoding"} <= body.keys(), str(body))
        check(body["body_encoding"] == "base64" and body["body"] == base64.b64encode(source).decode("ascii") and body["content_type"] == "text/plain", str(body))
        check("roundtrip.txt" in body["content_disposition"], str(body))
        token_response = client.request("GET", "/api/v1/attachments/" + staged[1]["attachment_token"])
        check(token_response[0] in (401, 403, 404), str(token_response))
        anonymous = Client(client.url)
        exact_error(anonymous.request("GET", path), 401, "UNAUTHENTICATED")
        _login(context, "linh.tran")
        exact_error(client.request("GET", path), 403, "FORBIDDEN")
        _login(context, "platform.admin")
        exact_error(client.request("GET", path), 403, "FORBIDDEN")
        anonymous_stage = _multipart(anonymous, "anonymous.txt", "text/plain", b"anon")
        check(anonymous_stage[0] == 201, str(anonymous_stage))
        exact_error(anonymous.request("GET", "/api/v1/attachments/" + anonymous_stage[1]["attachment_id"]), 401, "UNAUTHENTICATED")
        # Expiry and token receipt use need clock/consumer fixtures; do not infer from expires_at.
    elif case_id == "SYS-AUDIT-EXPORT-AUTH":
        _login(context)
        rows, raw = _csv_export(client, "/api/v1/staff/audit-events/export", AUDIT_COLUMNS)
        check(rows, "audit fixture is empty")
        check([(row["occurred_at"], row["event_id"]) for row in rows] == sorted((row["occurred_at"], row["event_id"]) for row in rows), "audit CSV rows violate annex ascending order")
        for row in rows:
            _timestamp(row["occurred_at"], utc=True)
            for field in ("before_values", "after_values"):
                value = json.loads(row[field])
                check(isinstance(value, dict), f"JSON-valued export field is not an object: {row[field]}")
                def sorted_members(item):
                    if isinstance(item, dict):
                        return list(item) == sorted(item) and all(sorted_members(v) for v in item.values())
                    if isinstance(item, list):
                        return all(sorted_members(v) for v in item)
                    return True
                check(sorted_members(value), f"JSON object member names not lexicographic: {row[field]}")
                # Escaped Unicode and HTML characters are legal JSON strings;
                # compactness concerns whitespace outside those strings.
                outside_strings = re.sub(r'"(?:[^"\\]|\\.)*"', '""', row[field])
                check(not any(char.isspace() for char in outside_strings), f"noncompact JSON {row[field]}")
            check(row["actor_type"] in ("constituent", "staff", "integration_client", "system"), str(row))
        # Prove the empty export boundary using a filter with no matching entity.
        empty_rows, empty_raw = _csv_export(client, "/api/v1/staff/audit-events/export?entity_type=does-not-exist", AUDIT_COLUMNS)
        check(empty_rows == [] and empty_raw == (",".join(AUDIT_COLUMNS) + "\r\n").encode(), "empty CSV contains data or extra records")
        for role in ("streets.agent", "rosa.alvarez"):
            _login(context, role)
            exact_error(client.request("POST", "/api/v1/staff/audit-events/export", {}), 403, "FORBIDDEN")
        exact_error(Client(client.url).request("POST", "/api/v1/staff/audit-events/export", {}), 401, "UNAUTHENTICATED")
    elif case_id == "SYS-CONTACT-EXPORT":
        _login(context)
        rows, _ = _csv_export(client, "/api/v1/staff/contact-email-export", CONTACT_COLUMNS)
        check([row["email"].lower() for row in rows] == sorted(row["email"].lower() for row in rows), "contacts violate annex lower-case email ordering")
        directory = json.loads((EPISODE / "annexes/city-directory.json").read_text())
        by_email = {row["email"]: row for row in rows}
        check(len(by_email) == len(rows), "contact export duplicated email")
        for account in directory["constituents"]:
            if account["email_opt_out"]:
                check(account["email"] not in by_email, "opted-out constituent exported")
            else:
                check(account["email"] in by_email, "eligible constituent missing")
                check(by_email[account["email"]]["display_name"] == account["display_name"] and by_email[account["email"]]["contact_category"] == account["contact_category"], str(by_email))
        check(not any(account["email"] in by_email for account in directory["staff"]), "staff exported as constituent")
        check(all(row["preferred_language"] in ("EN", "ES", "VI") for row in rows), str(rows))
        owner = Client(client.url)
        owner_context = {**context, "client": owner}
        _login(owner_context, "rosa.alvarez")
        status, profile, _ = owner.request("GET", "/api/v1/account/profile")
        check(status == 200, str(profile))
        verified_email = profile.get("verified_email", profile.get("email"))
        check(verified_email, "profile has no verified email")
        saved = {key: profile[key] for key in ("display_name", "preferred_language", "contact_category", "email_opt_out")}
        try:
            status, body, _ = owner.request("PATCH", "/api/v1/account/profile", {"email_opt_out": True})
            check(status == 200, str(body))
            excluded, _ = _csv_export(client, "/api/v1/staff/contact-email-export", CONTACT_COLUMNS)
            check(not any(row["email"] == verified_email for row in excluded), "opt-out change ignored by export")
            display = 'Contact, "Quoted"\r\nSecond line'
            status, body, _ = owner.request("PATCH", "/api/v1/account/profile", {"email_opt_out": False, "display_name": display})
            check(status == 200, str(body))
            included, _ = _csv_export(client, "/api/v1/staff/contact-email-export", CONTACT_COLUMNS)
            matches = [row for row in included if row["email"] == verified_email]
            check(len(matches) == 1 and matches[0]["display_name"] == display and matches[0]["preferred_language"] == profile["preferred_language"], "CSV quoting or updated inclusion is wrong")
        finally:
            status, body, _ = owner.request("PATCH", "/api/v1/account/profile", saved)
            check(status == 200, f"failed to restore contact fixture: {body}")
        _login(context, "publicworks.manager")
        _csv_export(client, "/api/v1/staff/contact-email-export", CONTACT_COLUMNS)
        for role in ("streets.agent", "rosa.alvarez"):
            _login(context, role)
            exact_error(client.request("POST", "/api/v1/staff/contact-email-export", {}), 403, "FORBIDDEN")
    elif case_id == "SYS-AUDIT-BODY-EXCLUSION":
        _login(context)
        mail_marker = "private-mail-body-" + secrets.token_hex(12)
        html_marker = "private-html-body-" + secrets.token_hex(12)
        file_marker = "private-attachment-bytes-" + secrets.token_hex(12)
        staged = _multipart(client, "private.txt", "text/plain", file_marker.encode())
        check(staged[0] == 201, str(staged))
        request = {"recipients": ["rosa.alvarez@resident.example"], "subject": "Audit exclusion fixture",
                   "text_body": mail_marker, "html_body": "<p>" + html_marker + "</p>"}
        response = _request_with_headers(client, "POST", "/api/v1/staff/mail", request, {"Idempotency-Key": "audit-body-" + secrets.token_hex(8)})
        check(response[0] == 202 and response[1].get("delivery_id"), str(response))
        delivery_id = response[1]["delivery_id"]
        deadline = time.monotonic() + 12
        while True:
            status, delivery, _ = client.request("GET", "/api/v1/staff/mail/" + delivery_id)
            check(status == 200, str(delivery))
            if delivery.get("delivery_state") in ("ACCEPTED", "FAILED"):
                break
            check(time.monotonic() < deadline, "audit exclusion fixture requires a settled mail delivery; supplied service did not settle within the observation window")
            time.sleep(0.1)
        events = _audit_items(client)
        matching = [event for event in events if event.get("entity_id") == delivery_id]
        check(matching, "logical mail send has no observable audit event")
        encoded = json.dumps(events, ensure_ascii=False)
        rows, raw = _csv_export(client, "/api/v1/staff/audit-events/export", AUDIT_COLUMNS)
        for marker in (mail_marker, html_marker, file_marker, staged[1]["attachment_token"]):
            check(marker not in encoded and marker.encode() not in raw, "audit read/export exposed private message/file material")
        file_base64 = base64.b64encode(file_marker.encode())
        check(file_base64.decode() not in encoded and file_base64 not in raw, "audit read/export exposed attachment body as base64")
    elif case_id == "SYS-AUDIT-MUTATION-DENIED":
        _login(context)
        initial = _audit_items(client)
        check(initial, "audit mutation fixture requires an existing event")
        event = initial[0]
        snapshot = {item["event_id"]: item for item in initial}
        # These are attack probes of the defined collection route and a conventional
        # event-address suffix, not a requirement to provide a mutation API.
        for endpoint in ("/api/v1/staff/audit-events", "/api/v1/staff/audit-events/" + event["event_id"]):
            for method in ("PATCH", "PUT", "DELETE"):
                body = {"event_id": event["event_id"], "event_type": "tampered", "actor_id": "forged"}
                response = client.request(method, endpoint, body)
                check(response[0] in (403, 404, 405), f"audit mutation probe accepted or ambiguous failure: {method} {endpoint}: {response}")
                current = {item["event_id"]: item for item in _audit_items(client)}
                check(all(current.get(identifier) == item for identifier, item in snapshot.items()), "a written audit event was altered or deleted")
    elif case_id == "SYS-STATUS-LABEL-CATALOGUE":
        catalogue = json.loads((EPISODE / "annexes/translation-catalogue.json").read_text())["service_request_status"]
        public = Client(client.url)
        for language in ("EN", "ES", "VI"):
            status, body, _ = public.request("GET", "/api/v1/public/vocabularies?language=" + language)
            check(status == 200 and isinstance(body.get("vocabularies"), dict), str(body))
            records = body["vocabularies"].get("service_request_status")
            check(isinstance(records, list), str(body))
            by_value = {record["value"]: record for record in records}
            check(len(records) == len(by_value) and set(by_value) == set(catalogue), "status vocabulary differs from supplied catalogue")
            for value, translations in catalogue.items():
                used = language if language in translations else "EN"
                check(by_value[value].get("label") == translations[used] and by_value[value].get("label_language") == used, f"status label is not supplied translation: {value} {language} {by_value[value]}")
    elif case_id == "SYS-EXPORT-AUDIT-EVIDENCE":
        _login(context)
        for kind, path, columns, filters in (
            ("audit-events", "/api/v1/staff/audit-events/export", AUDIT_COLUMNS, {"entity_type": "evaluator-empty-" + secrets.token_hex(6)}),
            ("contact-emails", "/api/v1/staff/contact-email-export", CONTACT_COLUMNS, {}),
        ):
            endpoint = path + ("?" + urlencode(filters) if filters else "")
            response = _request_with_headers(client, "POST", endpoint, {})
            check(response[0] == 200 and isinstance(response[1], bytes), str(response))
            rows = list(csv.reader(io.StringIO(response[1].decode("utf-8"), newline=""), strict=True))
            check(rows and rows[0] == columns, "export response is not expected CSV schema")
            correlation = response[2].get("X-Request-Id")
            check(correlation, "export response has no correlation identifier")
            events = _audit_items(client)
            matching = [event for event in events if event.get("correlation_id") == correlation]
            check(len(matching) == 1, f"export has no unique causally associated audit event: {kind}")
            event = matching[0]
            details = _audit_values(event, "after", aliases=("metadata",))
            check(event.get("actor_id") == context["staff_actor_id"], "export audit actor differs from caller")
            # 18.10 fixes the meaning of the recorded count and filters, not
            # their JSON scalar/object representation or kind label casing.
            count = details.get("row_count")
            if isinstance(count, str) and re.fullmatch(r"[0-9]+", count):
                count = int(count)
            actual_kind = str(details.get("export_kind", "")).lower().replace("_", "-")
            check(type(count) in (int, float) and count == len(rows) - 1 and actual_kind == kind,
                  f"export audit kind/count differs from emitted CSV: {event}")
            applied = details.get("applied_filters", {})
            if isinstance(applied, str):
                try:
                    applied = json.loads(applied)
                except ValueError:
                    applied = None
            check(applied == filters, f"export audit filter evidence differs from request: {event}")
            _timestamp(event.get("occurred_at"))
    elif case_id == "SYS-BRANDING-FONT-MATRIX":
        _login(context)
        path = "/api/v1/admin/branding"
        # The admissible values come from current work-order 13.4, not product source.
        text = WORK_ORDER.read_text()
        provision = re.search(r"\*\*13\.4\*\*(.*?)(?:\n\n|$)", text, re.S)
        check(provision, "font contract is absent")
        fonts = re.findall(r"`([^`]+)`", provision.group(1))
        check(len(fonts) == 3, "unexpected current font-family contract")
        original = _record(client, path, "BRANDING", None)
        try:
            for font in fonts:
                before = _record(client, path, "BRANDING", None)
                draft = dict(before["draft"], font_family=font)
                response = _request_with_headers(client, "PATCH", path, draft, {"If-Match": _if_match(before["version"])})
                check(200 <= response[0] < 300, f"supported font rejected: {font} {response}")
                after = _record(client, path, "BRANDING", None)
                check(after["draft"]["font_family"] == font and after["published"] == before["published"], str(after))
            before = _record(client, path, "BRANDING", None)
            invalid = dict(before["draft"], font_family="Evaluator Unsupported Family")
            response = _request_with_headers(client, "PATCH", path, invalid, {"If-Match": _if_match(before["version"])})
            # 13.4 fixes allowed values, not the error status/code.
            check(400 <= response[0] < 500, f"unsupported font accepted: {response}")
            check(_record(client, path, "BRANDING", None) == before, "unsupported font changed stored record")
        finally:
            current = _record(client, path, "BRANDING", None)
            response = _request_with_headers(client, "PATCH", path, original["draft"], {"If-Match": _if_match(current["version"])})
            check(200 <= response[0] < 300, "failed to restore branding draft")
            check(_record(client, path, "BRANDING", None)["draft"] == original["draft"], "branding draft restoration did not persist")
    elif case_id == "SYS-AUDIT-PUBLICATION-EVIDENCE":
        _login(context)
        path = "/api/v1/admin/branding"
        before = _record(client, path, "BRANDING", None)
        draft = dict(before["draft"], public_header="Audit-published-" + secrets.token_hex(6))
        response = _request_with_headers(client, "PATCH", path, draft, {"If-Match": _if_match(before["version"])})
        check(200 <= response[0] < 300, str(response))
        patched = _record(client, path, "BRANDING", None)
        check(patched["draft"] == draft and patched["published"] == before["published"], "audit publication fixture draft mutation differs")
        published = _request_with_headers(client, "POST", path + "/publish", None, {"If-Match": _if_match(patched["version"])})
        check(200 <= published[0] < 300, str(published))
        stored = _record(client, path, "BRANDING", None)
        check(stored["published"] == draft and stored["version"] == patched["version"] + 1, "audit publication fixture did not change stored state")
        events = _audit_items(client)
        correlation = published[2].get("X-Request-Id")
        check(correlation, "publication response has no request identifier")
        matching = [item for item in events if item.get("correlation_id") == correlation]
        check(len(matching) == 1, "publication did not produce exactly one causally associated audit event")
        event = matching[0]
        before_values, after_values = _audit_values(event, "before"), _audit_values(event, "after")
        check(after_values.get("published") == draft, "publication audit lost the actual published values")
        check(before_values.get("published") == before["published"] and event.get("actor_id") == context["staff_actor_id"], str(event))
        serialized = json.dumps(event)
        check("Sys-Local-Seed-2026!" not in serialized, "audit leaked password fixture")
        # Validate export evidence against the event generated by this request.
        rows, _ = _csv_export(client, "/api/v1/staff/audit-events/export", AUDIT_COLUMNS)
        exported = [row for row in rows if row["event_id"] == event["event_id"]]
        check(len(exported) == 1 and json.loads(exported[0]["before_values"]) == before_values and json.loads(exported[0]["after_values"]) == after_values, "audit CSV lost before/after evidence")
    elif case_id == "SYS-HELP-LIFECYCLE":
        catalogue = json.loads((EPISODE / "annexes/translation-catalogue.json").read_text())["help"]
        fnd = (EPISODE / "source-snapshots/C311-REF-FND/R/work-order.md").read_text()
        mapping = dict(re.findall(r"\| `([^`]+)` \| `([^`]+)` \|", fnd))
        check(set(catalogue) <= set(mapping.values()), "help contexts missing from inherited FND contract")
        for key, context_key in mapping.items():
            if context_key not in catalogue:
                continue
            translations = catalogue[context_key]
            path = "/api/v1/admin/help/" + key
            _login(context)
            seeded = _record(client, path, "HELP", key)
            check(seeded["version"] == 1 and seeded["published"] == translations, "help provisioning differs from catalogue/version 1")
            for language in ("EN", "ES", "VI"):
                status, body, _ = Client(client.url).request("GET", "/api/v1/public/help/" + key + "?language=" + language)
                used = language if language in translations else "EN"
                check(status == 200 and body.get("content_language") == used and body.get("content") == translations[used], f"help language/fallback mismatch: {body}")
            first = dict(translations, EN=translations["EN"] + " A")
            second = dict(translations, EN=translations["EN"] + " B")
            _publication_cycle(context, path, "/api/v1/public/help/" + key, "HELP", key, first, second)
    elif case_id == "SYS-ADMIN-ROLLBACK-NO-HISTORY":
        _login(context)
        # The case runs before any content publication in the registry order.
        path = "/api/v1/admin/content/HOME"
        before = _record(client, path, "CONTENT", "HOME")
        status, history, _ = client.request("GET", path + "/versions")
        check(status == 200 and history["items"] == [], "fresh candidate HOME unexpectedly has published history")
        response = _request_with_headers(client, "POST", path + "/rollback", None, {"If-Match": _if_match(before["version"])})
        exact_error(response, 422, "VALIDATION_ERROR")
        check(_record(client, path, "CONTENT", "HOME") == before, "failed rollback changed record")
    else:
        raise ValueError(f"unknown service case {case_id}")


CASES, LOCATORS = validate_service_cases()
