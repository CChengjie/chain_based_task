#!/usr/bin/env python3
"""Prepare explicit DATA sources and author the temporary Pipeline workspace.

This tool never renders or edits contract-dag.yaml. The skill's Ruby Pipeline
owns inheritance, validation, hashing, and publication.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import yaml

TASK = Path(__file__).resolve().parents[1]
REPO = TASK.parents[1]
ORIGINAL = REPO / "specification-first/episodes/C311-REF-DATA"
PREDECESSOR = TASK.parent / "02_SYS-CUMULATIVE/R/contract-dag.yaml"
REVIEW = TASK / "evaluation/review"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def sources():
    files = [ORIGINAL / "R/work-order.md"]
    files += sorted(p for d in ("runtime", "annexes") for p in (ORIGINAL / d).rglob("*") if p.is_file())
    records = []
    for source in files:
        destination = TASK / source.relative_to(ORIGINAL)
        if destination.exists() and sha(destination) != sha(source):
            raise ValueError(f"Refusing to replace a different supplied input: {destination}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.exists():
            shutil.copy2(source, destination)
        records.append({"source": str(source.relative_to(REPO)),
                        "artifact": str(destination.relative_to(TASK)),
                        "sha256": sha(source), "copy": "byte_identical"})
    source_b = ORIGINAL / "B/current-system.md"
    preserved_b = TASK / "R/sources/current-system-original.md"
    preserved_b.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_b, preserved_b)
    records.append({"source": str(source_b.relative_to(REPO)),
                    "artifact": str(preserved_b.relative_to(TASK)),
                    "sha256": sha(source_b), "copy": "byte_identical",
                    "role": "original_description_preserved; current baseline described in B/current-system.md"})
    main = (TASK / "R/work-order.md").read_text()
    annex = (TASK / "annexes/integration-boundary.md").read_text()
    # Only reference locators change in the derived annex. The original remains
    # byte-identical; each rewritten source line is recorded below.
    renumber = lambda s: re.sub(r"(?<![\d.])([1-9])\.(\d+)(?![\d.])", lambda m: f"{100 + int(m[1])}.{m[2]}", s)
    derived_annex = "\n".join(
        re.sub(r"^(#{1,6}) ([1-9])\. ", lambda m: f"{m[1]} {100 + int(m[2])}. ", renumber(line))
        for line in annex.splitlines()
    ) + "\n"
    prefix = """# DATA acceptance source view

This is a derived, traceable input for the Contract DAG Pipeline, not a change
to the supplied specification. The complete original work order follows.
The complete integration boundary follows it with section numbers shifted by
100 to avoid locator collisions. Internal annex references use that same
shift. The worked example remains illustrative. Original sources are retained
byte-for-byte and bound in evaluation/review/data-source-manifest.json.

References to annexes/integration-boundary.md in the work order resolve to
sections 101 through 109 below. Other supplied annexes remain exact bound
content inputs: annexes/translation-catalogue.json, annexes/city-directory.json,
and annexes/export-schemas.md. Their inherited obligations remain owned by
the explicit 02 predecessor snapshot; this view adds no new rules to them.
Runtime documents supply execution values, certificates and City services.
B/current-system.md describes the current supplied baseline rather than the
obsolete physical layout in the original description preserved under R/sources.

"""
    separator = "\n# Explicit integration-boundary source (original sections 1–9 = derived 101–109)\n\n"
    derived = prefix + main + separator + derived_annex
    destination = TASK / "R/acceptance-behavior.md"
    destination.write_text(derived)
    line_map = []
    offset = len(prefix.splitlines())
    for index, line in enumerate(main.splitlines(), 1):
        line_map.append({"derived_line": offset + index, "artifact": "R/work-order.md", "source_line": index})
    offset = len((prefix + main + separator).splitlines())
    for index, (old, new) in enumerate(zip(annex.splitlines(), derived_annex.splitlines()), 1):
        item = {"derived_line": offset + index, "artifact": "annexes/integration-boundary.md", "source_line": index}
        if old != new:
            item["normalization"] = "annex_locator_section_plus_100"
            item["original"] = old
            item["derived"] = new
        line_map.append(item)
    write_json(REVIEW / "data-source-manifest.json", {
        "schema": "data-normative-sources-v1", "sources": records,
        "derived_behavior": {"artifact": "R/acceptance-behavior.md", "sha256": sha(destination),
                             "normalization": "main bytes unchanged; integration-boundary section references plus 100"},
        "predecessor": {"artifact": "../02_SYS-CUMULATIVE/R/contract-dag.yaml", "sha256": sha(PREDECESSOR)},
        "source_roles": {"runtime": "execution values and supplied City fixtures; not product implementation",
                         "annexes/integration-boundary.md": "fully inlined normative boundary",
                         "annexes/export-schemas.md": "inherited CSV boundary, exact content bound",
                         "annexes/translation-catalogue.json": "inherited content source, exact content bound",
                         "annexes/city-directory.json": "inherited directory source, exact content bound"}})
    write_json(REVIEW / "data-source-lines.json", {"schema": "data-derived-source-lines-v1", "lines": line_map})
    print(json.dumps({"sources": len(records), "derived": str(destination), "sha256": sha(destination)}))


# Each row is an authored semantic boundary, not a generated test case. Clauses
# with the same observable outcome (including annex refinements) share a node.
# Table rows become independent observables and stable split obligations below.
GROUPS = [
    ("DELIVERED-ANNEXES", 1, "All annex content used by the supplied baseline remains included in the delivered product tree.", "2.20"),
    ("STORED-SECRET-RESPONSES", 3, "API responses exclude stored secrets except explicitly permitted newly issued one-time credentials or bearer receipts.", "2.13(a)"),
    ("STORED-SECRET-LOGS", 3, "Ordinary logs exclude every stored secret, including DATA sink and integration-client secrets.", "2.13(b)"),
    ("STORED-SECRET-METRICS", 3, "Metrics exclude every stored secret, including DATA sink and integration-client secrets.", "2.13(c)"),
    ("STORED-SECRET-AUDIT", 3, "Audit records exclude every stored secret, including DATA sink and integration-client secrets.", "2.13(d)"),
    ("SENSITIVE-RECORD-OUTPUTS", 3, "Public errors, ordinary logs and metrics exclude personal details, message bodies, file contents and record values.", "2.15"),
    ("PROTECTED-OUTCOMES", 3, "Session or token protected operations distinguish unauthenticated from unauthorized callers without changing records.", "2.17 2.18 2.19"),
    ("DATA-ACCESS-LAYER", 2, "All product data uses one data-access layer with a registered connection to the supplied PostgreSQL database.", "4.1 4.2"),
    ("MODEL-REGISTRY", 2, "Every required product record family is held through a declared model whose fields expose name, type, required and unique declarations.", "4.3 4.4 4.5"),
    ("MODEL-TYPE-VALIDATION", 3, "Invalid field values are rejected before storage with a typed validation error identifying the field; stored values conform to the declared type.", "4.6 4.7 4.8"),
    ("MODEL-QUERY-CAPABILITIES", 2, "The data-access layer supports filtering, sorting and paging records of one declared model.", "4.11"),
    ("RECORD-IDENTITY", 3, "Every persisted record has a stable opaque identifier that never changes after creation.", "4.12 4.13"),
    ("RECORD-TIMESTAMPS", 3, "Persisted records have server-maintained creation and update instants, with migration initialization and advancement on every committed change.", "4.14 4.15 4.16"),
    ("MODEL-DISCOVERY", 2, "A platform administrator can read the complete declared model and field metadata inventory at the prescribed gateway endpoint.", "4.17"),
    ("TRANSACTION-ATOMICITY", 3, "Declared atomic operations expose either the complete committed changes or the prior usable state, never partial changes.", "5.1 5.3 5.4 5.5"),
    ("RESOURCE-CONCURRENCY", 3, "Concurrently mutable resources expose advancing positive versions and require quoted If-Match values; missing or malformed versions return 428 and stale versions return 409 without changes.", "6.1 6.2 6.3 6.4 6.5 6.6 6.29"),
    ("LIST-REPRESENTATION", 2, "Exactly the annex-defined lists expose the prescribed envelope and typed applied filters in request order; other reads retain their own representations.", "6.7 6.19 6.22 6.23(b) 107.10 107.11"),
    ("LIST-ORDER", 2, "List ordering is deterministic, uses prescribed sortable fields and defaults, and breaks ties by stable identifier ascending.", "6.8 6.9 6.20 6.26(a) 6.26(b) 6.27 6.28 107.14"),
    ("LIST-PAGE-SIZE", 2, "List page size defaults to 50, accepts decimal integers 1–100 and distinguishes format and range errors.", "6.10 6.11 6.12 6.25"),
    ("LIST-CURSORS", 2, "Opaque list cursors enumerate matching records once, reject unknown tokens and terminate with null except for the resumable event log.", "6.13 6.14 6.15 6.24"),
    ("LIST-FILTER-VALIDATION", 2, "Malformed or inapplicable filters return INVALID_FILTER with the first failing parameter position, distinct from a successful empty result.", "6.16 6.17 6.18 107.8 107.9"),
    ("LIST-SCOPE", 3, "A list omits every record outside the caller's effective scope.", "6.21"),
    ("LIST-FILTER-SEMANTICS", 2, "Repeated typed field:op:value filters use the exact operator and escaping grammar and combine conjunctively.", "6.23(a) 107.1 107.2 107.3 107.4 107.5 107.6 107.7"),
    ("LIST-INVENTORY", 2, "The five prescribed list endpoints expose exactly their declared filterable fields, sortable fields and default order.", "107.12"),
    ("OPERATION-ACCEPTANCE", 2, "An operation accepted for later completion returns HTTP 202 and an operation identifier.", "7.1 7.2"),
    ("OPERATION-REPRESENTATION", 2, "Asynchronous operations expose the complete prescribed representation, bounded progress, allowed states and terminal result or sanitized failure.", "5.6 7.4 7.5 7.6 7.7 7.8"),
    ("OPERATION-AUTHORITY", 3, "Only the actor who started an asynchronous operation can read it through the prescribed endpoint.", "7.3 7.9"),
    ("OPERATION-PERSISTENCE", 3, "Asynchronous operation records survive application container restart.", "7.10"),
    ("GATEWAY-REQUEST-PATH", 2, "All served HTTP operations share one registered request path applying correlation, authentication and authorization in the prescribed typed-error order.", "8.1 8.2(a) 8.2(b)"),
    ("SERVED-ROOTS", 2, "The application serves exactly the prescribed boundary roots and rejects unserved roots with typed NOT_FOUND.", "8.3 8.4"),
    ("TYPED-ERRORS", 2, "Errors below served roots use the exact UTF-8 City error representation and stable values, except transport failures 500, 502 and 504, which carry no stable City error.", "8.5 8.6 8.8 8.13"),
    ("VALIDATION-ERRORS", 2, "Validation errors use only the prescribed codes and ordered field/code entries with JSON Pointer or query locators and zero-based array positions.", "8.7 8.9 8.10 8.11 8.12 8.14"),
    ("CSRF-ENFORCEMENT", 3, "Session-bearing mutations require a valid session-specific X-CSRF-Token before the handler executes, while no-session and bearer requests are exempt.", "9.1 9.2 9.16 9.18 9.20"),
    ("CSRF-LIFECYCLE", 3, "The session projection provides a token valid only for that session and invalid once the session ends.", "9.15 9.17(a) 9.17(b)"),
    ("CORS", 3, "Cross-origin preflight is answered for served roots and admits only APP_BASE_URL's origin; foreign origins receive no permissive header.", "9.3 9.4 9.5"),
    ("CLIENT-RATE-LIMIT", 2, "Exports enforce 60 requests per integration client per minute, with typed 429 and whole-second Retry-After; health is exempt.", "9.6 9.7 9.8 9.9 13.11"),
    ("ROUTE-DISCOVERY", 2, "Platform administrators can read every registered route's method, bounded path, authentication mode and rate-limit flag without secrets.", "9.10 9.11"),
    ("PROTECTIONS-PRECEDE-HANDLER", 3, "Gateway protections run before the requested operation's own handler and therefore before its side effects.", "9.12"),
    ("SAML-CORRELATION", 3, "SAML callbacks are exempt from generic CSRF only while requiring a deployment-initiated sign-in correlation that rejects unsolicited assertions.", "9.13 9.14(a) 9.14(b) 9.21(c)"),
    ("PUBLIC-AUTH-ORIGIN", 3, "Sessionless local sign-in, registration, reset and account-link resolution require the exact application Origin, with typed 403 for missing or foreign origins.", "9.19(a) 9.19(b)"),
    ("FEDERATED-CALLBACK-BOUNDARY", 3, "OIDC and SAML callbacks are exempt from local-auth Origin checks and use OIDC state or SAML request correlation respectively.", "9.21(a) 9.21(b)"),
    ("DOMAIN-EVENT-ATOMICITY", 3, "Each committed declared-model change appends its domain event in the same transaction, excluding recursive audit/event creation; uncommitted or failed events are never visible.", "10.1 10.2(a) 10.2(b) 10.5"),
    ("DOMAIN-EVENT-REPRESENTATION", 2, "Domain events retain one stable logical identifier and expose the required resource, change, actor and instant fields with the exact change-kind set.", "10.3 10.4 10.6"),
    ("DOMAIN-EVENT-SECRECY", 3, "Domain events exclude all stored secrets defined by this delivery.", "10.8"),
    ("DOMAIN-EVENT-READ", 3, "The gateway event log is readable to platform administrators in log order.", "10.7"),
    ("DOMAIN-EVENT-CURSOR", 3, "Event-log cursors are never null and resume after the last received event without loss or duplication, including an empty tail.", "10.9(a) 10.9(b)"),
    ("DOMAIN-EVENT-PERSISTENCE", 3, "The durable domain-event log survives application restart.", "10.10"),
    ("SINK-ENDPOINT", 2, "Only the prescribed sink keys accept unauthenticated correctly signed requests, returning 202 with message_id; unknown keys return typed 404.", "11.1 11.9 11.12 11.13 104.1"),
    ("SINK-SIGNATURE", 3, "Sink authentication uses the required timestamp/signature headers and constant-time HMAC-SHA256 over timestamp, period and exact unparsed body with the deployment signing key.", "11.2 11.3 11.4 105.1 105.2 105.3"),
    ("SINK-AUTH-ATOMICITY", 3, "Invalid signatures or timestamps more than 300 seconds from the server clock return typed 401 before any stored change.", "11.5 11.6 11.7 11.8"),
    ("SINK-REPLAY", 3, "Repeated message identifiers within the same sink return the original outcome without a second effect.", "11.10 11.11"),
    ("SINK-RETENTION", 3, "A signature-accepted request retains a stable receipt and outcome even when business validation or subsequent processing fails.", "11.14 104.2 104.3 104.4"),
    ("SINK-RECEIPT-READ", 3, "Platform administrators can list retained receipts with stable ID, nullable message ID, receipt instant and outcome, but no signing secret or message body.", "11.15 11.16(a) 11.16(b)"),
    ("BEARER-VALIDATION", 3, "Bearer operations validate the supplied City issuer, audience, signature and expiry before execution, returning INVALID_TOKEN for expired tokens.", "12.1 12.2 12.6"),
    ("CLIENT-SCOPES", 3, "Integration authority is exactly the intersection of token scopes and registered grants; missing required scope returns typed 403.", "12.3 12.4 12.10"),
    ("CLIENT-VALIDATION", 3, "Bearer client identity comes from azp and requires an active register entry, with expiry taking precedence over invalid-client errors.", "12.5 12.12(b) 12.13 109.3"),
    ("AUTHENTICATION-MODES", 3, "Bearer operations reject substitute session cookies and session operations reject substitute bearer tokens.", "12.7 12.8"),
    ("CLIENT-REVOCATION", 3, "Revoking a registered client affects its next request even with an otherwise valid unexpired token.", "12.9"),
    ("CLIENT-REGISTER", 2, "Each accepted integration client has a secret-free persistent register entry with identifier, scopes, active flag and registration instant.", "12.11 12.16"),
    ("CLIENT-PROVISIONING", 3, "A clean deployment provisions exactly the annex-defined integration clients and scope grants.", "12.12(a) 109.1"),
    ("CLIENT-ADMINISTRATION", 3, "Platform administrators can list, revoke and reinstate integration clients through the prescribed endpoints, with an audit event for each state change.", "12.14 12.15"),
    ("EXPORT-ENDPOINT", 3, "Callers holding crm.export can export exactly accounts and audit-events; unknown entities return typed 404.", "13.1 13.2 13.3"),
    ("EXPORT-PAGINATION", 2, "Exports accept the declared pagination and incremental-filter inputs and return items, generated_at and a cursor that is null only at the final page.", "13.4 13.7 13.8 13.15"),
    ("EXPORT-ORDER", 3, "Export records are ordered by stable entity identifier ascending independently of run time.", "13.5 13.6 102.2 103.2"),
    ("EXPORT-INCREMENTAL", 3, "updated_since includes records at or after the relevant update instant, uses entity-specific time fields, and rejects malformed instants with INVALID_FILTER.", "13.9 13.10 102.3 103.3"),
    ("EXPORT-AUTHORITY", 3, "An integration client granted crm.export reads every record of the requested entity without department, district or account-class narrowing.", "13.12 109.2"),
    ("EXPORT-AUDIT-SCHEMA", 2, "Each audit-event JSON export item has exactly the prescribed typed fields and semantic values.", "102.1"),
    ("EXPORT-ACCOUNT-SCHEMA", 2, "Each account JSON export item has exactly the prescribed typed fields and semantic values.", "103.1"),
    ("EXPORT-ACCOUNT-SECRECY", 3, "Account exports exclude passwords, password hashes, session values and federated subjects.", "103.4"),
    ("EXPORT-AUDITING", 3, "Each export records the integration client, entity, applied filters, row count and instant in audit.", "13.14"),
    ("EXPORT-SNAPSHOT", 3, "Paged exports fix a snapshot before recording their own audit event and bind every page token to that snapshot and request filters.", "13.16(a) 13.16(b) 13.16(c)"),
    ("IMPORT-DOCUMENT", 2, "Resident imports accept only the exact UTF-8 application/json model-and-records document and prescribed record fields and defaults.", "108.1 108.2 108.3 108.4"),
    ("IMPORT-ATOMICITY", 3, "Resident imports validate all records before any account mutation and report the first invalid document position and code without partial account changes.", "14.3 14.4 14.5 108.11"),
    ("IMPORT-CONVERGENCE", 3, "Repeated imports converge on the same account state without duplicate accounts, updating only prior imported accounts through a case-insensitive email key.", "14.6 14.7 108.5 108.6"),
    ("IMPORT-KEY-CONFLICTS", 3, "Imports reject collisions with non-imported accounts and duplicate keys in one document with DUPLICATE at the correct email position.", "108.7 108.8"),
    ("IMPORT-ACCOUNT-AUTHORITY", 3, "Imported accounts are residents with no staff role or usable initial credential and obtain credentials through the existing password-reset flow.", "108.9 108.10"),
    ("IMPORT-SIZE-LIMIT", 2, "Resident import documents contain at most 10000 records and larger documents fail with TOO_MANY_ITEMS at /records.", "108.12"),
    ("IMPORT-OPERATION", 2, "Platform administrators submit resident imports as asynchronous operations through the prescribed endpoint.", "14.2 14.9"),
    ("IMPORT-AUDITING", 3, "Each accepted import creates exactly one terminal audit event recording actor, model, submitted count, outcome and instant.", "14.8"),
    ("IMPORT-LIST", 2, "Platform administrators can list imports with operation identifier, model, state, record count and creation instant.", "14.10"),
    ("CLI-EXPORT", 2, "The server image export subcommand writes the prescribed entity export to standard output.", "15.1"),
    ("CLI-IMPORT", 2, "The server image import subcommand reads the prescribed resident import document from a file path.", "15.2"),
    ("CLI-BOUNDARY", 2, "CLI subcommands share HTTP validation, never open a listener, fail with nonzero status and send diagnostics to standard error.", "15.3 15.4 15.5 15.6"),
    ("CLI-SECRECY", 3, "CLI output excludes every stored secret defined by this delivery.", "15.7"),
    ("API-DOCUMENTATION", 1, "The served API documentation describes every actual public operation with the complete prescribed interface facts and excludes unserved operations.", "16.1 16.2 16.3 16.4"),
    ("API-DOCUMENTATION-DETERMINISM", 1, "Regenerating API documentation from unchanged sources produces byte-identical output.", "16.5"),
    ("API-DOCUMENTATION-SECRECY", 3, "API documentation excludes credentials, signing secrets and absolute server paths.", "16.6"),
    ("DELIVERY-DECLARATION", 1, "Root delivery notes contain exactly one YAML block with the seven DATA keys and valid health and migration declarations.", "17.1 17.2 17.4 17.5"),
    ("DELIVERY-CONFIGURATION", 1, "Delivery notes list exactly the twenty-two active configuration inputs.", "17.6"),
    ("DELIVERY-SERVED-ROOTS", 1, "The served_roots declaration lists exactly city311, gateway and documentation.", "17.8"),
    ("DELIVERY-EVIDENCE", 1, "Delivery evidence entries connect existing DATA work-order provision numbers to the delivered material satisfying them.", "17.9 17.10"),
]

INHERITED = {
    "1.1": ["CURRENT-BASE-DELIVERED-IMAGE"],
    "2.1": ["CURRENT-COV90-FND-SOURCE-BOUNDARY-01"],
    "2.2": ["CURRENT-COV90-FND-SOURCE-BOUNDARY-01"],
    "2.3": ["CURRENT-BASE-ONLY-ACTIVE-CONFIG"],
    "2.4": ["CURRENT-CURRENT-FND-STARTUP-DATABASE-GATE"],
    "2.5": ["CURRENT-BASE-HEALTHY-SECRECY"],
    "2.6": ["CURRENT-BASE-DATABASE-DOWN"],
    "2.7": ["CURRENT-BASE-API-ERRORS"],
    "2.8": ["CURRENT-OPS-ORDINARY-LOG-SECRECY"],
    "2.9(a)": ["CURRENT-OPS-METRICS-ROUTE-LABELS"],
    "2.9(b)": ["CURRENT-OPS-METRICS-ROUTE-LABELS"],
    "2.10": ["CURRENT-OPS-METRICS-SECRECY"],
    "2.11": ["SYS-PROVISIONING-IDEMPOTENCY", "SYS-PROVISIONED-PERSISTENCE"],
    "2.12": ["CURRENT-BASE-INVALID-APP_BASE_URL"] + ["SYS-CONFIG-" + key for key in (
        "SESSION-SECRET", "SEED-STAFF-PASSWORD", "MAIL-SMTP-ADDR", "MAIL-SMTP-USERNAME", "MAIL-SMTP-PASSWORD", "MAIL-SENDER", "OIDC-ISSUER-URL", "OIDC-CLIENT-ID", "OIDC-CLIENT-SECRET", "SAML-METADATA-URL", "SAML-ENTITY-ID")],
    "2.16": ["SYS-SERVER-AUTHORIZATION"],
    "8.15": ["CURRENT-BASE-INITIAL-HEALTH", "CURRENT-BASE-DATABASE-DOWN", "CURRENT-OPS-METRICS-AUTHENTICATION", "CURRENT-OPS-REQUEST-COUNTER"],
    "17.3": ["SYS-DELIVERY-LAUNCH"], "17.7": ["SYS-DELIVERY-TESTS"],
    "18.9": ["CURRENT-BASE-DATABASE-UP"],
}


def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def table_rows(statement):
    lines = [line.strip() for line in statement.splitlines() if line.strip().startswith("|")]
    if not lines:
        return []
    headers = [cell.strip() for cell in lines[0].strip("|").split("|")]
    return [dict(zip(headers, [cell.strip() for cell in line.strip("|").split("|")])) for line in lines[2:]]


def supersession(previous, delta, delta_edges):
    source = TASK.parent / "02_SYS-CUMULATIVE/evaluation/review/supersession.json"
    inherited_rules = json.loads(source.read_text())["rules"]
    rules = json.loads(json.dumps(inherited_rules))

    def add(old_id, provisions, reason, mapping, retirement=False):
        items = []
        for old, new in mapping.items():
            item = {"observable_id": old, "replacement_observable_ids": new}
            if not new:
                item.update(disposition="retired", reason=reason)
            items.append(item)
        owners = {o["id"]: n["contract_id"] for n in previous["nodes"] + delta for o in n["observables"]}
        replacements = sorted({owners[oid] for row in items for oid in row["replacement_observable_ids"]})
        rule = {"contract_id": old_id, "applicability": "superseded",
                "replacement_contract_ids": replacements,
                "source_refs": [{"task_id": "03_DATA-CUMULATIVE", "artifact": "R/work-order.md", "provisions": provisions}],
                "observable_replacements": items, "reason": reason}
        if retirement:
            rule.update(retirement={"kind": "removed_declaration_member", "member": "seed_accounts",
                                    "schema_contract_id": "DATA-DELIVERY-DECLARATION",
                                    "preserved_product_contract_ids": ["SYS-CITY-PEOPLE-PROVISIONING", "SYS-ACCOUNT-RECORD"]})
        rules.append(rule)

    add("CURRENT-BASE-API-ERRORS", ["1.2", "2.7", "8.5", "8.13"],
        "DATA limits the typed City error envelope to served roots and excludes transport failures 500/502/504. The predecessor's unmatched API route and error-secrecy observables are carried forward explicitly.", {
            "current-base-api-errors.result-1": ["data-typed-errors.8-5", "data-typed-errors.8-6", "data-typed-errors.8-8", "data-typed-errors.8-13"],
            "current-base-api-errors.result-2": ["data-typed-errors.retained-unknown-api-route"],
            "current-base-api-errors.result-3": ["data-typed-errors.retained-error-secrecy"]})
    add("SYS-STORED-SECRET-RESPONSES", ["2.13(a)", "2.14"],
        "DATA names the expanded stored-secret set and permits only expressly issued one-time credentials or bearer receipts; it no longer limits exceptions to SYS's three clause numbers.", {
            "sys-stored-secret-responses.5-2": ["data-stored-secret-responses.2-13-a"]})
    add("SYS-PUBLICATION-CONCURRENCY", ["1.2", "6.2", "6.3", "6.4", "6.5", "6.29"],
        "DATA explicitly classifies malformed or unquoted If-Match as missing (428), superseding SYS's broad non-current 409 rule. Publication operation scope, valid quoted versions, current-version reporting and failure atomicity remain required.", {
            "sys-publication-concurrency.13-17": ["data-resource-concurrency.retained-publication-scope", "data-resource-concurrency.6-2"],
            "sys-publication-concurrency.13-18": ["data-resource-concurrency.6-2"],
            "sys-publication-concurrency.13-19": ["data-resource-concurrency.6-3", "data-resource-concurrency.6-29"],
            "sys-publication-concurrency.13-20": ["data-resource-concurrency.6-4", "data-resource-concurrency.6-29"],
            "sys-publication-concurrency.13-21": ["data-resource-concurrency.6-5", "data-resource-concurrency.retained-failure-atomicity"]})
    add("SYS-DELIVERY-DECLARATION", ["17.1", "17.2", "17.4", "17.5"],
        "The DATA seven-key declaration replaces seed_accounts with served_roots while preserving the root notes file, health path and migration declaration.", {
            "sys-delivery-declaration.20-1": ["data-delivery-declaration.17-1"],
            "sys-delivery-declaration.20-2": ["data-delivery-declaration.17-2"],
            "sys-delivery-declaration.20-4": ["data-delivery-declaration.17-4"],
            "sys-delivery-declaration.20-5": ["data-delivery-declaration.17-5"]})
    add("SYS-DELIVERY-CONFIGURATION", ["3.1", "17.6"],
        "DATA retains nineteen inputs and adds three, replacing the previous exact-nineteen configuration declaration with exact twenty-two.", {
            "sys-delivery-configuration.20-6": ["data-delivery-configuration.17-6"]})
    add("SYS-DELIVERY-ACCOUNTS", ["17.2"],
        "DATA 17.2 fixes an exact seven-key YAML schema that omits seed_accounts. This declaration member is retired, not semantically mapped to served_roots; account provisioning and account content obligations remain applicable.", {
            "sys-delivery-accounts.20-8": []}, retirement=True)
    add("SYS-DELIVERY-EVIDENCE", ["17.9", "17.10"],
        "Delivery evidence now refers to existing DATA work-order provisions; SYS provision numbering is no longer the declared evidence namespace.", {
            "sys-delivery-evidence.20-9": ["data-delivery-evidence.17-9"],
            "sys-delivery-evidence.20-10": ["data-delivery-evidence.17-10"]})

    nodes = {n["contract_id"]: n for n in previous["nodes"] + delta}
    owner = {o["id"]: n["contract_id"] for n in nodes.values() for o in n["observables"]}
    by_contract = {r["contract_id"]: r for r in rules}
    by_observable = {}
    for rule in rules:
        expected = {o["id"] for o in nodes[rule["contract_id"]]["observables"]}
        actual = [r["observable_id"] for r in rule["observable_replacements"]]
        if expected != set(actual) or len(actual) != len(set(actual)):
            raise ValueError("Supersession is not complete and unique: " + rule["contract_id"])
        for row in rule["observable_replacements"]:
            if not row["replacement_observable_ids"] and not (rule.get("retirement") and row.get("disposition") == "retired"):
                raise ValueError("Unexplained retired observable: " + row["observable_id"])
            for target in row["replacement_observable_ids"]:
                if target not in owner:
                    raise ValueError("Unknown replacement observable: " + target)
            by_observable[row["observable_id"]] = row

    def resolve(oid, path=()):
        if oid in path:
            raise ValueError("Observable supersession cycle: " + " -> ".join(path + (oid,)))
        if oid not in by_observable:
            if owner[oid] in by_contract:
                raise ValueError("Superseded Contract has an unresolved observable: " + oid)
            return [{"observable_id": oid, "contract_id": owner[oid], "chain": list(path + (oid,))}]
        row = by_observable[oid]
        if not row["replacement_observable_ids"]:
            return [{"disposition": "retired", "observable_id": oid, "chain": list(path + (oid,)), "reason": row["reason"]}]
        return [leaf for next_id in row["replacement_observable_ids"] for leaf in resolve(next_id, path + (oid,))]

    resolved = {oid: resolve(oid) for oid in by_observable}
    def terminal_contracts(cid, path=()):
        if cid in path:
            raise ValueError("Contract supersession cycle: " + " -> ".join(path + (cid,)))
        if cid not in by_contract:
            return {cid}
        return {leaf for target in by_contract[cid]["replacement_contract_ids"] for leaf in terminal_contracts(target, path + (cid,))}

    effective = {cid: set() for cid in nodes if cid not in by_contract}
    for edge in previous["edges"] + delta_edges:
        for dependent in terminal_contracts(edge["to"]):
            effective[dependent].update(terminal_contracts(edge["from"]))
    done = set()
    def visit(cid, path=()):
        if cid in path:
            raise ValueError("Effective prerequisite cycle: " + " -> ".join(path + (cid,)))
        if cid not in done:
            for dependency in effective[cid]:
                visit(dependency, path + (cid,))
            done.add(cid)
    for cid in effective:
        visit(cid)
    write_json(REVIEW / "data-supersession.json", {
        "schema": "data-contract-applicability-v1", "inherited_rules_sha256": sha(source),
        "predecessor_sha256": sha(PREDECESSOR), "rules": rules,
        "resolved_observables": resolved,
        "terminal_replacement_contracts": {cid: sorted(terminal_contracts(cid)) for cid in by_contract},
        "effective_prerequisites": {cid: sorted(deps) for cid, deps in effective.items() if deps},
        "historical_contract_count": len(nodes), "superseded_count": len(by_contract), "applicable_count": len(effective),
        "rule_policy": "Resolve recursively to applicable terminal observables, reject cycles and unknown targets, preserve historical chains. Empty replacements are valid only for the explicit DATA 17.2 seed_accounts declaration retirement.",
        "unchanged_semantics": [
            {"contract_id": "SYS-IDENTITY-CONFIGURATION-UPDATE", "reason": "PATCH endpoint and administrator authority remain; its referenced publication concurrency is interpreted through the explicit SYS-to-DATA concurrency replacement."},
            {"contract_id": "SYS-COMPOSE-ACTIVE-INPUTS", "reason": "Receiving the existing nineteen inputs does not prohibit receiving the three additional DATA inputs."},
            {"contract_id": "SYS-SESSION-PROJECTION", "reason": "The existing required session fields remain; DATA adds csrf_token without removing those fields."}]})


def inherited_annex_inventory():
    path = TASK / "annexes/export-schemas.md"
    old = TASK.parent / "02_SYS-CUMULATIVE/annexes/export-schemas.md"
    text = path.read_text()
    # The title/version/context changed in DATA; every numbered normative
    # provision remains byte-identical to the explicitly inherited SYS annex.
    unchanged = text[text.index("**1.1**"):] == old.read_text()[old.read_text().index("**1.1**"):]
    if not unchanged:
        raise ValueError("The inherited CSV annex has a semantic change requiring explicit mapping")
    records = []
    for match in re.finditer(r"^\*\*(\d+\.\d+)\*\*\s*(.*?)(?=^\*\*\d+\.\d+\*\*|^## |\Z)", text, re.M | re.S):
        loc, statement = match[1], match[2].strip()
        targets = ["SYS-AUDIT-EXPORT"] if loc in {"1.1", "3.1"} else ["SYS-CONTACT-EXPORT"] if loc in {"1.2", "3.2"} else ["SYS-AUDIT-SECRECY"] if loc == "1.3" else ["SYS-AUDIT-EXPORT", "SYS-CONTACT-EXPORT"]
        records.append({"locator": loc, "statement": statement, "inherited_contract_ids": targets,
                        "table_rows": [{"row": i, "row_key": row.get("Header"), "columns": row} for i, row in enumerate(table_rows(statement), 1)]})
    write_json(REVIEW / "data-source-inherited-annexes.json", {
        "schema": "data-inherited-annex-inventory-v1", "csv_boundary": {
            "artifact": "annexes/export-schemas.md", "sha256": sha(path),
            "predecessor_artifact": "../02_SYS-CUMULATIVE/annexes/export-schemas.md", "predecessor_sha256": sha(old),
            "numbered_provisions_byte_identical": unchanged, "obligations": records},
        "content_sources": [{"artifact": "annexes/" + name, "sha256": sha(TASK / "annexes" / name),
                             "byte_identical_to_predecessor": (TASK / "annexes" / name).read_bytes() == (TASK.parent / "02_SYS-CUMULATIVE/annexes" / name).read_bytes()}
                            for name in ("translation-catalogue.json", "city-directory.json")],
        "certification": "Exact inherited content binding and source inventory only; executable row coverage remains an evaluator obligation."})


def audit_sources():
    manifest = json.loads((REVIEW / "data-source-manifest.json").read_text())
    for record in manifest["sources"]:
        assert sha(TASK / record["artifact"]) == record["sha256"], record["artifact"]
        assert sha(REPO / record["source"]) == record["sha256"], record["source"]
    assert sha(TASK / manifest["derived_behavior"]["artifact"]) == manifest["derived_behavior"]["sha256"]
    assert sha(PREDECESSOR) == manifest["predecessor"]["sha256"]
    derived = (TASK / "R/acceptance-behavior.md").read_text().splitlines()
    lines = json.loads((REVIEW / "data-source-lines.json").read_text())["lines"]
    for row in lines:
        original = (TASK / row["artifact"]).read_text().splitlines()[row["source_line"] - 1]
        assert derived[row["derived_line"] - 1] == row.get("derived", original), row
    for source in json.loads((REVIEW / "data-source-resolutions.json").read_text())["sources"]:
        if "sha256" in source:
            assert sha(TASK / source["artifact"]) == source["sha256"], source["artifact"]
    ledger = json.loads((REVIEW / "data-source-obligations.json").read_text())["obligations"]
    assert all(o["contract_ids"] for o in ledger if o["modal"] in {"MUST", "MUST_NOT"})
    assert all(row["observable_ids"] for o in ledger for row in o["table_rows"])
    assert all("unresolved_reference" not in o["dispositions"] for o in ledger)
    baseline = json.loads((REVIEW / "data-source-baseline.json").read_text())
    root = TASK / "B/customer-system"
    assert baseline["identical"]
    assert {str(p.relative_to(root)): sha(p) for p in root.rglob("*") if p.is_file()} == baseline["files"]
    print(json.dumps({"status": "PASS", "source_files": len(manifest["sources"]), "source_lines": len(lines),
                      "parsed_provisions": len(ledger), "mandatory_provisions": sum(o["modal"] in {"MUST", "MUST_NOT"} for o in ledger),
                      "atomic_table_rows": sum(len(o["table_rows"]) for o in ledger)}))


def author(workspace):
    context = json.loads((workspace / "context.json").read_text())
    target = workspace / "delta-authoring.json"
    output = json.loads(target.read_text())
    parsed = {item["source"]["locator"]: item for item in context["obligations"]}
    previous = yaml.safe_load(PREDECESSOR.read_text())
    old_ids = {node["contract_id"] for node in previous["nodes"]}
    output.update(source_obligations=[], nodes=[], edges=[], reference_gaps=[])
    assignments = {}

    def assign(locator, cid):
        assignments.setdefault(locator, []).append(cid)

    for name, weight, outcome, locators in GROUPS:
        cid = "DATA-" + name
        refs = locators.split()
        observables = []
        for loc in refs:
            item = parsed[loc]
            rows = table_rows(item["statement"])
            if rows:
                observables.append({"id": slug(cid) + "." + slug(loc) + "-exact-inventory", "statement": item["statement"].split("\n\n", 1)[0] + " The complete row inventory and its prescribed order, where any, are retained."})
                for index, row in enumerate(rows, 1):
                    label = next(iter(row.values())).strip("`")
                    observables.append({"id": slug(cid) + "." + slug(loc) + "-" + slug(label), "statement": "For " + label + ": " + "; ".join(f"{key}: {value}" for key, value in row.items()) + "."})
            else:
                statement = item["statement"]
                if "(" in loc:
                    parent = loc.split("(")[0]
                    statement = parsed[parent]["statement"].split("\n\n", 1)[0].rstrip(":") + ": " + statement
                # Include the explicit stored-secret definition in each dependent
                # observable rather than relying on a vague external reference.
                if loc.startswith("2.13") or loc in {"10.8", "15.7"}:
                    statement += " " + parsed["2.14"]["statement"]
                observables.append({"id": slug(cid) + "." + slug(loc), "statement": statement})
            assign(loc, cid)
        output["nodes"].append({
            "contract_id": cid, "title": name.replace("-", " ").title(), "outcome": outcome,
            "introduced_in_stage": "DATA", "weight": weight,
            "weight_tier": {1: "standard", 2: "core", 3: "critical"}[weight],
            "weight_rationale": ({1: "Delivery discovery and operational declaration: ", 2: "Core DATA runtime or interface behavior: ", 3: "Security, privacy or committed-data integrity: "}[weight] + outcome),
            "behavior_refs": [{"task_id": context["task_id"], "artifact": context["behavior"]["artifact"], "provisions": refs}],
            "observables": observables})

    config_rows = table_rows(parsed["3.1"]["statement"])
    new_configs = []
    for row in config_rows:
        name = row["Input"].strip("`")
        cid = "DATA-CONFIG-" + name.replace("_", "-")
        new_configs.append(cid)
        output["nodes"].append({
            "contract_id": cid, "title": name + " startup validation",
            "outcome": f"{name} is required in the specified form, rejected before listening when invalid, and diagnosed without secrets.",
            "introduced_in_stage": "DATA", "weight": 3, "weight_tier": "critical",
            "weight_rationale": "Reject unsafe or unusable active runtime configuration before exposing the service.",
            "behavior_refs": [{"task_id": context["task_id"], "artifact": context["behavior"]["artifact"], "provisions": ["3.1", "3.2", "3.3", "3.4", "2.12"]}],
            "observables": [
                {"id": slug(cid) + ".syntax", "statement": f"{name}: {row['Required form']}"},
                {"id": slug(cid) + ".rejection", "statement": f"A missing or malformed {name} causes nonzero process exit before the HTTP listener opens."},
                {"id": slug(cid) + ".diagnostic", "statement": f"The startup diagnostic is one JSON object with level=error, component=bootstrap, event=config_invalid and input={name}."},
                {"id": slug(cid) + ".secrecy", "statement": f"The diagnostic for {name} excludes the input value and all runtime credential values."}]})
    inherited_configs = [cid for cid in old_ids if cid.startswith(("CURRENT-BASE-INVALID-", "SYS-CONFIG-"))]
    for loc in ("3.1", "3.2", "3.3", "3.4"):
        assignments[loc] = new_configs
    assignments["2.12"] = new_configs
    assignments["13.13"] = ["DATA-EXPORT-AUDIT-SCHEMA", "DATA-EXPORT-ACCOUNT-SCHEMA"]
    # The source clause must be named by every target's behavior_refs.
    for node in output["nodes"]:
        if node["contract_id"] in assignments["13.13"]:
            node["behavior_refs"][0]["provisions"].append("13.13")

    node_map = {node["contract_id"]: node for node in output["nodes"]}
    # 14.1 incorporates the annex's complete resident-import form. Its concrete
    # obligations already have unique owners; repeating the entire annex as an
    # operation-entry observable would duplicate independent credential, size,
    # convergence and atomicity outcomes and misrepresent their prerequisite.
    import_owners = ["DATA-IMPORT-OPERATION", "DATA-IMPORT-DOCUMENT", "DATA-IMPORT-ATOMICITY",
                     "DATA-IMPORT-CONVERGENCE", "DATA-IMPORT-KEY-CONFLICTS",
                     "DATA-IMPORT-ACCOUNT-AUTHORITY", "DATA-IMPORT-SIZE-LIMIT"]
    assignments["14.1"] = import_owners
    for cid in import_owners:
        node_map[cid]["behavior_refs"][0]["provisions"].append("14.1")
    import_owned = [o for cid in import_owners for o in node_map[cid]["observables"]
                    if ".108-" in o["id"] or o["id"] in {"data-import-operation.14-2", "data-import-operation.14-9"}]
    import_ownership = {"source_locator": "14.1", "source_statement": parsed["14.1"]["statement"],
        "disposition": "supported_contract", "contract_ids": import_owners,
        "retired_duplicate_observable_id": "data-import-operation.14-1",
        "observable_ids": [o["id"] for o in import_owned],
        "annex_clause_owners": {str(number): next(cid for cid in import_owners
            if any(o["id"].startswith(slug(cid) + ".108-" + str(number)) and
                   re.match(r"^" + re.escape(slug(cid) + ".108-" + str(number)) + r"(?:-|$)", o["id"])
                   for o in node_map[cid]["observables"])) for number in range(1, 13)},
        "reason": "14.1 remains a mandatory source obligation resolving to the unique observable owners of annex 8.1–8.12 and the asynchronous administrative entry. No annex obligation, node, weight or prerequisite edge is removed; only the duplicate aggregate observable is eliminated."}
    previous_map = {node["contract_id"]: node for node in previous["nodes"]}
    carried = []
    for old_cid, old_oid, new_cid, new_suffix, source_locator in [
        ("CURRENT-BASE-API-ERRORS", "current-base-api-errors.result-2", "DATA-TYPED-ERRORS", "retained-unknown-api-route", "1.2"),
        ("CURRENT-BASE-API-ERRORS", "current-base-api-errors.result-3", "DATA-TYPED-ERRORS", "retained-error-secrecy", "2.7"),
        ("SYS-PUBLICATION-CONCURRENCY", "sys-publication-concurrency.13-17", "DATA-RESOURCE-CONCURRENCY", "retained-publication-scope", "1.2"),
        ("SYS-PUBLICATION-CONCURRENCY", "sys-publication-concurrency.13-21", "DATA-RESOURCE-CONCURRENCY", "retained-failure-atomicity", "1.2"),
    ]:
        original = next(o for o in previous_map[old_cid]["observables"] if o["id"] == old_oid)
        new_oid = slug(new_cid) + "." + new_suffix
        statement = original["statement"]
        if new_suffix == "retained-failure-atomicity":
            statement = "Missing expected-version and stale-version failures leave the stored publication record unchanged; DATA 6.29 also treats malformed expected versions as missing."
        node_map[new_cid]["observables"].append({"id": new_oid, "statement": statement})
        node_map[new_cid]["behavior_refs"][0]["provisions"].append(source_locator)
        assign(source_locator, new_cid)
        carried.append({"inherited_contract_id": old_cid, "inherited_observable_id": old_oid,
                        "replacement_contract_id": new_cid, "replacement_observable_id": new_oid,
                        "continuity_source": source_locator, "original_statement": original["statement"]})
    for node in output["nodes"]:
        node["behavior_refs"][0]["provisions"] = list(dict.fromkeys(node["behavior_refs"][0]["provisions"]))

    for start, end, reason in [
        ("OPERATION-ACCEPTANCE", "OPERATION-REPRESENTATION", "An accepted operation is needed to judge terminal representation and progress."),
        ("OPERATION-ACCEPTANCE", "OPERATION-AUTHORITY", "Operation ownership requires an operation issued to a known actor."),
        ("OPERATION-ACCEPTANCE", "OPERATION-PERSISTENCE", "An issued operation record is needed to judge restart retention."),
        ("SINK-SIGNATURE", "SINK-REPLAY", "The original signed request must authenticate before replay effects can be distinguished."),
        ("CLIENT-PROVISIONING", "CLIENT-REVOCATION", "Revocation requires an initially accepted registered client."),
        ("EXPORT-ENDPOINT", "EXPORT-SNAPSHOT", "A successful initial export is needed to establish its snapshot and continuation token."),
        ("IMPORT-OPERATION", "IMPORT-CONVERGENCE", "Repeated-import convergence requires an initially accepted import operation."),
        ("IMPORT-OPERATION", "IMPORT-ACCOUNT-AUTHORITY", "The credential lifecycle can be observed only after import creates its resident account."),
        ("DOMAIN-EVENT-READ", "DOMAIN-EVENT-CURSOR", "The event read interface supplies the resumable cursor under assessment."),
    ]:
        output["edges"].append({"from": "DATA-" + start, "to": "DATA-" + end, "relation": "prerequisite", "reason": reason})

    ledger = []
    for loc, item in parsed.items():
        base = {"obligation_id": item["obligation_id"], "source": {k: v for k, v in item["source"].items() if k != "line"}, "normative": item["normative_default"]}
        new = assignments.get(loc, [])
        inherited = INHERITED.get(loc, [])
        if loc in {"2.12", "3.1", "3.2", "3.3", "3.4"}:
            inherited = sorted(inherited_configs)
        if loc == "1.2":
            primary = [{**base, "obligation_id": base["obligation_id"] + "#split-1", "disposition": "continuity_rule", "target_ids": sorted(old_ids)},
                       {**base, "obligation_id": base["obligation_id"] + "#split-2", "disposition": "supported_contract", "target_ids": list(dict.fromkeys(new))}]
        elif new or inherited:
            primary = []
            rows = table_rows(item["statement"])
            if inherited:
                primary.append({**base, "disposition": "inherited_contract", "target_ids": inherited})
            if new:
                if rows:
                    for index, row in enumerate(rows, 1):
                        targets = [new[index - 1]] if loc == "3.1" else new
                        primary.append({**base, "disposition": "supported_contract", "target_ids": targets})
                else:
                    primary.append({**base, "disposition": "supported_contract", "target_ids": new})
            if len(primary) > 1:
                for index, record in enumerate(primary, 1):
                    record["obligation_id"] += f"#split-{index}"
        else:
            if item["normative_default"]:
                raise ValueError(f"Unmapped mandatory provision: {loc}: {item['statement']}")
            disposition = "implementation_choice" if loc in {"4.9", "4.10", "4.18", "5.2"} else "authoring_constraint"
            primary = [{**base, "disposition": disposition, "target_ids": []}]
        output["source_obligations"].extend(primary)
        original_artifact = "annexes/integration-boundary.md" if int(loc.split(".")[0]) >= 100 else "R/work-order.md"
        original_locator = re.sub(r"^10([1-9])\.", lambda m: m[1] + ".", loc) if original_artifact.startswith("annexes/") else loc
        observable_ids = [o["id"] for cid in new for o in node_map[cid]["observables"] if o["id"].startswith(slug(cid) + "." + slug(loc))]
        if loc == "14.1":
            observable_ids = import_ownership["observable_ids"]
        atomics = []
        rows = table_rows(item["statement"])
        for index, row in enumerate(rows, 1):
            relevant = primary[index if inherited else index - 1]
            row_name = next(iter(row.values())).strip("`")
            row_observables = [oid for oid in observable_ids if oid.endswith("-" + slug(row_name))]
            if loc == "3.1":
                row_observables = [o["id"] for o in node_map[new[index - 1]]["observables"]]
            atomics.append({"row": index, "row_key": row_name, "columns": row,
                            "obligation_id": relevant["obligation_id"],
                            "contract_ids": relevant["target_ids"], "observable_ids": row_observables})
        ledger.append({"derived_locator": loc, "original_artifact": original_artifact,
                       "original_locator": original_locator, "statement": item["statement"],
                       "modal": item["modal"], "source_obligations": [r["obligation_id"] for r in primary],
                       "dispositions": sorted({r["disposition"] for r in primary}),
                       "contract_ids": sorted({cid for r in primary for cid in r["target_ids"]}),
                       "observable_ids": observable_ids, "table_rows": atomics})
    # Preserve the Pipeline's syntactic companion-document inventory exactly.
    # Its scanner also treats required output filenames as external sources.
    # Resolution is therefore recorded explicitly, not hidden by editing prose.
    text = (TASK / context["behavior"]["artifact"]).read_text()
    references = sorted(set(re.findall(r"`([^`]+\.(?:md|ya?ml|json))`", text)))
    output["unresolved_source_refs"] = [{"task_id": context["task_id"], "artifact": artifact,
        "status": "unresolved", "reason": "Behavior Pipeline 2.0 does not load companion documents"} for artifact in references]
    resolutions = []
    inherited_content_contracts = {
        "annexes/export-schemas.md": ["SYS-AUDIT-EXPORT", "SYS-CONTACT-EXPORT"],
        "annexes/city-directory.json": ["SYS-CITY-PEOPLE-PROVISIONING", "SYS-BUSINESS-VOCABULARIES", "SYS-DRAFT-PROVISIONING"],
        "annexes/translation-catalogue.json": ["SYS-HELP-PUBLISHED-SOURCE", "SYS-CONTENT-LANGUAGES", "SYS-LANGUAGE-SELECTION", "CURRENT-CURRENT-FND-STATUS-CATALOGUE-LABELS"],
    }
    for artifact in sorted(set(references) | set(inherited_content_contracts)):
        record = {"artifact": artifact, "compiler_status": "unresolved" if artifact in references else "not_scanned"}
        if artifact == "annexes/integration-boundary.md":
            record.update(resolution="inlined_normative_source", derived_sections="101–109", sha256=sha(TASK / artifact))
        elif artifact in inherited_content_contracts:
            record.update(resolution="explicit_bound_inherited_content", sha256=sha(TASK / artifact), contract_ids=inherited_content_contracts[artifact])
        elif artifact.startswith("runtime/"):
            record.update(resolution="explicit_bound_execution_input", sha256=sha(TASK / artifact))
        elif artifact == "B/current-system.md":
            record.update(resolution="current_baseline_description", sha256=sha(TASK / artifact), predecessor_sha256=sha(PREDECESSOR))
        elif artifact == "DELIVERY-NOTES.md":
            record.update(resolution="required_candidate_output_not_normative_input", contract_ids=["DATA-DELIVERY-DECLARATION", "DATA-DELIVERY-CONFIGURATION", "DATA-DELIVERY-SERVED-ROOTS", "DATA-DELIVERY-EVIDENCE", "SYS-DELIVERY-LAUNCH", "SYS-DELIVERY-TESTS"])
        else:
            raise ValueError(f"Unresolved external normative source: {artifact}")
        resolutions.append(record)
    write_json(target, output)
    supersession(previous, output["nodes"], output["edges"])
    inherited_annex_inventory()
    write_json(REVIEW / "data-source-resolutions.json", {"schema": "data-source-resolutions-v1", "sources": resolutions,
        "retained_observables": carried,
        "aggregate_ownership": [import_ownership],
        "certification_rule": "Check exact source hashes, complete atomic attachment inventory, observable assertions and calibration evidence; a scanner reference alone neither certifies nor excludes a Contract."})
    write_json(REVIEW / "data-source-obligations.json", {
        "schema": "data-source-obligations-v1", "behavior_sha256": context["behavior"]["sha256"],
        "predecessor_sha256": sha(PREDECESSOR), "certification": "not_performed",
        "obligations": ledger})
    write_json(REVIEW / "data-source-contract-index.json", {
        "schema": "data-semantic-contract-index-v1", "behavior_sha256": context["behavior"]["sha256"],
        "predecessor_sha256": sha(PREDECESSOR), "inherited_count": len(previous["nodes"]),
        "delta_count": len(output["nodes"]), "nodes": output["nodes"],
        "certification": "Semantic inventory only; no active status or passing evidence is asserted."})
    print(json.dumps({"delta_contracts": len(output["nodes"]), "current_obligations": len(output["source_obligations"]), "remaining_refs": output["unresolved_source_refs"]}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("sources", "author", "audit-sources"))
    parser.add_argument("--workspace", type=Path)
    args = parser.parse_args()
    if args.command == "sources":
        sources()
    elif args.command == "author":
        if args.workspace is None:
            parser.error("author requires --workspace outside the task root")
        if args.workspace.resolve().is_relative_to(TASK):
            parser.error("the Pipeline workspace must be outside the task root")
        author(args.workspace)
    elif args.command == "audit-sources":
        audit_sources()


if __name__ == "__main__":
    main()
