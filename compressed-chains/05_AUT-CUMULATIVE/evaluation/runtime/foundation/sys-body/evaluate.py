#!/usr/bin/env python3
"""Work-order-bound SYS evaluator pilot. The only supported entry point is run.sh."""

import argparse
import ast
import importlib
import hashlib
import http.cookiejar
import http.client
import json
import os
import re
import secrets
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
EPISODE = HERE.parent
WORK_ORDER = EPISODE / "R/work-order.md"
CASES = HERE / "cases.json"
VALID_CONTRACTS = {"exact", "invariant", "normalized", "alternative", "relational"}
IMPLEMENTED_CASES = {
    "SYS-PUBLIC-SESSION", "SYS-REGISTRATION-VALIDATION", "SYS-REGISTRATION-LOGIN",
    "SYS-COOKIE-SAMESITE", "SYS-INVALID-LOGIN", "SYS-PROTECTED-ACCESS",
    "SYS-PROFILE", "SYS-LANGUAGE", "SYS-PROFILE-SHAPE", "SYS-SIGNOUT",
}
EXTENSION_REGISTRIES = tuple(HERE / name for name in (
    "identity-cases.json", "service-cases.json", "external-cases.json", "ops-cases.json"))


def parse_rfc3339(value):
    """Validate an explicit-offset instant on Python 3.9, including long fractions.

    Fractional precision in the original string is retained by the caller. The
    returned datetime is a microsecond projection for calendar/offset checks;
    use rfc3339_instant for lossless temporal comparisons.
    """
    if not isinstance(value, str):
        raise ValueError("timestamp must be a string")
    match = re.fullmatch(
        r"(\d{4})-(\d{2})-(\d{2})[Tt](\d{2}):(\d{2}):(\d{2})(?:\.(\d+))?([Zz]|[+-]\d{2}:\d{2})", value)
    if not match:
        raise ValueError("timestamp must be RFC3339 with an explicit offset")
    year, month, day, hour, minute, second = map(int, match.group(1, 2, 3, 4, 5, 6))
    fraction = match.group(7) or ""
    offset = match.group(8)
    from datetime import timedelta
    if offset.upper() == "Z":
        zone = timezone.utc
    else:
        offset_hour, offset_minute = map(int, offset[1:].split(":"))
        if offset_hour > 23 or offset_minute > 59:
            raise ValueError("invalid timestamp offset")
        direction = 1 if offset[0] == "+" else -1
        zone = timezone(direction * timedelta(hours=offset_hour, minutes=offset_minute))
    return datetime(year, month, day, hour, minute, second,
                    int((fraction + "000000")[:6]), tzinfo=zone)


def rfc3339_instant(value):
    """Return exact rational seconds since epoch, retaining submicrosecond digits."""
    from fractions import Fraction
    parsed = parse_rfc3339(value).replace(microsecond=0).astimezone(timezone.utc)
    delta = parsed - datetime(1970, 1, 1, tzinfo=timezone.utc)
    fraction = re.search(r"\.(\d+)", value)
    subsecond = Fraction(int(fraction.group(1)), 10 ** len(fraction.group(1))) if fraction else Fraction(0)
    return Fraction(delta.days * 86400 + delta.seconds) + subsecond


def locators(text):
    result = {}
    current = None
    for line_no, line in enumerate(text.splitlines(), 1):
        provision = re.match(r"^\*\*(\d+\.\d+)\*\*", line)
        if provision:
            current = provision.group(1)
            result[current] = line_no
            continue
        sub = re.match(r"^\*\*\(([a-z])\)\*\*", line)
        if current and sub:
            result[f"{current}({sub.group(1)})"] = line_no
        if current in {"4.1", "7.1", "13.6", "19.4", "19.5"} and line.startswith("| "):
            first = line.split("|", 2)[1].strip().strip("`")
            if first and not first.startswith("---") and first not in {
                "Input", "Role key", "Family", "Vocabulary key", "District code"
            }:
                result[f"{current}[{first}]"] = line_no
    return result


def validate():
    spec = WORK_ORDER.read_bytes()
    manifest = json.loads(CASES.read_text())
    actual = hashlib.sha256(spec).hexdigest()
    if actual != manifest["work_order_sha256"]:
        raise ValueError(f"work order changed: expected {manifest['work_order_sha256']}, actual {actual}")
    found = locators(spec.decode())
    extension_cases = []
    for registry_path in EXTENSION_REGISTRIES:
        registry = json.loads(registry_path.read_text())
        expected_hash = registry.get("work_order_sha256")
        if expected_hash != actual:
            raise ValueError(f"extension work-order hash is stale: {registry_path.name}")
        extension_cases.extend(registry.get("cases", []))
    manifest["cases"] = manifest["cases"] + extension_cases
    ids = set()
    for case in manifest["cases"]:
        if case["id"] in ids:
            raise ValueError(f"duplicate case: {case['id']}")
        ids.add(case["id"])
        if case["contract"] not in VALID_CONTRACTS or not case["expect"]:
            raise ValueError(f"invalid contract or expectation: {case['id']}")
        for provision, state in case["provisions"].items():
            if provision not in found:
                raise ValueError(f"{case['id']} references missing provision {provision}")
            if state not in ("tested", "partial", "deferred"):
                raise ValueError(f"invalid coverage: {case['id']} / {provision}")
    expected_ids = set(IMPLEMENTED_CASES)
    for registry_path in EXTENSION_REGISTRIES:
        module_name = registry_path.stem.replace("-", "_")
        module = importlib.import_module(module_name)
        declared = json.loads(registry_path.read_text())["cases"]
        tree = ast.parse((HERE / (module_name + ".py")).read_text())
        executable = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Compare) and isinstance(node.left, ast.Name) and node.left.id == "case_id":
                for value in node.comparators:
                    if isinstance(value, ast.Constant) and isinstance(value.value, str):
                        executable.add(value.value)
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id.endswith("FUNCTIONS") for t in node.targets) and isinstance(node.value, ast.Dict):
                executable.update(k.value for k in node.value.keys if isinstance(k, ast.Constant))
        if {case["id"] for case in declared} != executable:
            raise ValueError(f"{registry_path.name}: registry/executable mismatch")
        expected_ids.update(executable)
    if ids != expected_ids:
        raise ValueError(f"case registry differs from executable cases: {sorted(ids ^ expected_ids)}")
    dag_path = HERE / "contract-dag.json"
    dag = json.loads(dag_path.read_text())
    if dag["work_order_sha256"] != actual:
        raise ValueError("contract DAG work-order hash is stale")
    nodes = {n["locator"]: n for n in dag["nodes"]}
    if set(nodes) != set(found) or len(dag["nodes"]) != len(found):
        raise ValueError("contract DAG must contain every current locator exactly once")
    all_nodes = dag["nodes"] + dag["executable_nodes"]
    if len({n["node_id"] for n in all_nodes}) != len(all_nodes):
        raise ValueError("contract DAG contains duplicate node IDs")
    for registry_path in (CASES, *EXTENSION_REGISTRIES):
        if dag["registry_bindings"][registry_path.name]["sha256"] != hashlib.sha256(registry_path.read_bytes()).hexdigest():
            raise ValueError(f"contract DAG is stale for {registry_path.name}; rebuild ledger")
    from build_coverage_plan import node_id
    reverse = {locator: set() for locator in found}
    for case in manifest["cases"]:
        for locator in case["provisions"]:
            reverse[locator].add(case["id"])
    for locator, node in nodes.items():
        parent = re.split(r"[\[(]", locator)[0] if "[" in locator or "(" in locator else None
        children = {node_id(child) for child in found if child != locator and re.split(r"[\[(]", child)[0] == locator}
        if node["source"] != "R/work-order.md" or node["text"] != spec.decode().splitlines()[found[locator] - 1] or node["source_sha256"] != actual or node["line"] != found[locator] or node["node_id"] != node_id(locator):
            raise ValueError(f"DAG source binding differs: {locator}")
        if set(node["case_ids"]) != reverse[locator]:
            raise ValueError(f"DAG reverse links differ: {locator}")
        expected_claims = {case["id"]: (case["provisions"][locator], case["expect"]) for case in manifest["cases"] if locator in case["provisions"]}
        actual_claims = {link["case_id"]: (link["claim"], link["expect"]) for link in node["case_claims"]}
        if actual_claims != expected_claims or len(actual_claims) != len(node["case_claims"]):
            raise ValueError(f"DAG coverage claim differs: {locator}")
        if node["parent_node_id"] != (node_id(parent) if parent else None) or set(node["children_node_ids"]) != children:
            raise ValueError(f"DAG structure differs: {locator}")
    plan = json.loads((HERE / "coverage-plan.json").read_text())
    if plan["work_order_sha256"] != actual or set(plan["locators"]) != set(found) or plan["registry_bindings"] != dag["registry_bindings"]:
        raise ValueError("coverage ledger source bindings differ from DAG")
    for locator in found:
        if plan["locators"][locator] != {key: value for key, value in nodes[locator].items() if key not in {"kind", "locator"}}:
            raise ValueError(f"coverage ledger differs from DAG: {locator}")
    for node in dag["nodes"] + dag["executable_nodes"]:
        for supplement in node.get("supplement_ids", []):
            doc_id = "-".join(supplement.split("-")[:3])
            source = EPISODE.parents[2] / "docs/evaluation-supplements" / (doc_id + ".md")
            if not source.is_file() or supplement not in source.read_text():
                raise ValueError(f"missing supplemental index: {supplement}")
    dag_cases = {c["case_id"]: c for c in dag["executable_nodes"]}
    if len(dag_cases) != len(dag["executable_nodes"]):
        raise ValueError("duplicate DAG executable case IDs")
    if set(dag_cases) != ids:
        raise ValueError("DAG executable cases differ from registry")
    for case in manifest["cases"]:
        node = dag_cases[case["id"]]
        if node["contract"] != case["contract"] or node["expect"] != case["expect"] or node["provisions"] != case["provisions"] or set(node["requirement_node_ids"]) != {nodes[k]["node_id"] for k in case["provisions"]}:
            raise ValueError(f"DAG contract links differ: {case['id']}")
        for locator in case["provisions"]:
            if case["id"] not in nodes[locator]["case_ids"]:
                raise ValueError(f"DAG missing reciprocal link: {case['id']} / {locator}")
    return manifest, found, actual


class Client:
    def __init__(self, url):
        self.url = url.rstrip("/")
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), AliasHTTPHandler(),
                                                  urllib.request.HTTPCookieProcessor(self.jar))
        self.csrf_token = None

    def request(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        headers = {"Content-Type": "application/json"} if body is not None else {}
        # The product requires a genuine session CSRF token for unsafe
        # requests. Capture it from the real session projection and attach it
        # only to this client session; anonymous and explicit negative calls
        # remain unchanged.
        if method.upper() in {"POST", "PUT", "PATCH", "DELETE"} and self.csrf_token:
            headers["X-CSRF-Token"] = self.csrf_token
        request = urllib.request.Request(self.url + path, data=data, headers=headers, method=method)
        try:
            response = self.opener.open(request, timeout=10)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            raw = response.read()
            try:
                parsed = json.loads(raw)
            except (ValueError, UnicodeDecodeError):
                parsed = None
            if isinstance(parsed, dict) and isinstance(parsed.get("csrf_token"), str) and parsed.get("csrf_token"):
                self.csrf_token = parsed["csrf_token"]
            return response.status, parsed, response.headers


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def exact_error(response, status, code):
    actual_status, body, _ = response
    check(actual_status == status, f"expected HTTP {status}, got {actual_status}")
    check(isinstance(body, dict) and body.get("error") == code, f"expected {code}, got {body}")


def field_code(response, field, code):
    body = response[1]
    check(any(item.get("field") == field and item.get("code") == code for item in body.get("errors", [])),
          f"expected {field}/{code} field error, got {body}")


def run_case(case_id, context):
    c = context["client"]
    if case_id == "SYS-PUBLIC-SESSION":
        status, body, _ = c.request("GET", "/api/v1/session")
        check(status == 200 and isinstance(body, dict) and body.get("actor_id") is None,
              f"public session: {status}, {body}")
        check(body.get("application_roles") == ["public_visitor"], f"public role: {body}")
        check(body.get("department_codes") == [] and body.get("district_codes") == [], f"public scopes: {body}")
        check(isinstance(body.get("display_name"), str) and body["display_name"], f"public display name: {body}")
        check(isinstance(body.get("capabilities"), list), f"public capabilities: {body}")
    elif case_id == "SYS-REGISTRATION-VALIDATION":
        response = c.request("POST", "/api/v1/accounts", {
            "email": "pilot.invalid@resident.example", "login_identifier": "pilot.invalid",
            "display_name": "Pilot Invalid", "password": "short"})
        exact_error(response, 422, "VALIDATION_ERROR")
        field_code(response, "/password", "TOO_SHORT")
    elif case_id == "SYS-REGISTRATION-LOGIN":
        identifier = "pilot." + secrets.token_hex(5)
        password = "Pilot-Registration-2026!"
        body = {"email": identifier + "@resident.example", "login_identifier": identifier,
                "display_name": "Pilot Resident", "password": password}
        status, _, _ = c.request("POST", "/api/v1/accounts", body)
        check(status == 202, f"registration expected 202, got {status}")
        status, projection, headers = c.request("POST", "/api/v1/session", {
            "login_identifier": identifier, "password": password})
        check(status == 200 and isinstance(projection, dict), f"login: {status}, {projection}")
        check(isinstance(projection.get("actor_id"), str) and projection["actor_id"], f"actor: {projection}")
        cookie = headers.get("Set-Cookie", "")
        check("city311_session=" in cookie and "Path=/" in cookie and "HttpOnly" in cookie and
              any(value in cookie for value in ("SameSite=Lax", "SameSite=Strict")),
              "session cookie attributes missing")
        context.update(identifier=identifier, password=password, actor_id=projection["actor_id"], session_cookie_header=cookie)
    elif case_id == "SYS-COOKIE-SAMESITE":
        require_account(context)
        cookie = context["session_cookie_header"]
        check("city311_session=" in cookie and "Path=/" in cookie and "HttpOnly" in cookie,
              "session cookie name, path, or HttpOnly missing")
        check(any(value in cookie for value in ("SameSite=Lax", "SameSite=Strict")),
              "session cookie SameSite is neither Lax nor Strict")
    elif case_id == "SYS-INVALID-LOGIN":
        known = context.get("identifier", "rosa.alvarez")
        wrong = c.request("POST", "/api/v1/session", {"login_identifier": known, "password": "Wrong-Password-2026!"})
        unknown = c.request("POST", "/api/v1/session", {"login_identifier": "unknown." + secrets.token_hex(5), "password": "Wrong-Password-2026!"})
        exact_error(wrong, 401, "UNAUTHENTICATED")
        exact_error(unknown, 401, "UNAUTHENTICATED")
        check(json.dumps(wrong[1], sort_keys=True) == json.dumps(unknown[1], sort_keys=True), "login failure bodies differ")
    elif case_id == "SYS-PROTECTED-ACCESS":
        anonymous = Client(c.url)
        exact_error(anonymous.request("GET", "/api/v1/account/profile"), 401, "UNAUTHENTICATED")
        require_account(context)
        exact_error(c.request("GET", "/api/v1/admin/identity"), 403, "FORBIDDEN")
        exact_error(c.request("GET", "/api/v1/admin/branding"), 403, "FORBIDDEN")
    elif case_id == "SYS-PROFILE":
        require_account(context)
        status, before, _ = c.request("GET", "/api/v1/account/profile")
        check(status == 200 and isinstance(before, dict), f"profile read: {status}, {before}")
        expected = {"display_name", "verified_email", "preferred_language", "actor_type", "login_identifier", "contact_category", "email_opt_out"}
        check(expected <= before.keys(), f"missing profile fields: {expected - before.keys()}")
        new_name = "Pilot Updated"
        status, _, _ = c.request("PATCH", "/api/v1/account/profile", {"display_name": new_name})
        check(status == 200, f"profile patch: {status}")
        status, after, _ = c.request("GET", "/api/v1/account/profile")
        check(status == 200 and after.get("display_name") == new_name, f"profile change: {after}")
        for key in expected - {"display_name"}:
            check(after.get(key) == before.get(key), f"omitted field changed: {key}")
    elif case_id == "SYS-LANGUAGE":
        require_account(context)
        status, body, headers = c.request("PATCH", "/api/v1/preferences/language", {"language": "ES"})
        check(status == 200 and body.get("language") == "ES", f"language patch: {status}, {body}")
        cookie = headers.get("Set-Cookie", "")
        check("city311_language=ES" in cookie and "Path=/" in cookie and "HttpOnly" in cookie and "SameSite=Lax" in cookie,
              "language cookie attributes missing")
        check("Max-Age=" not in cookie and "Expires=" not in cookie, "language cookie is persistent")
        status, profile, _ = c.request("GET", "/api/v1/account/profile")
        check(status == 200 and profile.get("preferred_language") == "ES", f"preferred language: {profile}")
        status, localized, _ = c.request("GET", "/api/v1/public/vocabularies")
        check(status == 200 and localized.get("language") == "ES", f"cookie language: {localized}")
        status, overridden, _ = c.request("GET", "/api/v1/public/vocabularies?language=VI")
        check(status == 200 and overridden.get("language") == "VI", f"query precedence: {overridden}")
        response = c.request("PATCH", "/api/v1/preferences/language", {"language": "ZZ"})
        exact_error(response, 422, "VALIDATION_ERROR")
        field_code(response, "/language", "INVALID_VALUE")
        status, profile, _ = c.request("GET", "/api/v1/account/profile")
        check(status == 200 and profile.get("preferred_language") == "ES", "invalid language changed preference")
    elif case_id == "SYS-SIGNOUT":
        require_account(context)
        status, _, _ = c.request("DELETE", "/api/v1/session")
        check(status == 200, f"sign out: {status}")
        exact_error(c.request("GET", "/api/v1/account/profile"), 401, "UNAUTHENTICATED")
    elif case_id == "SYS-PROFILE-SHAPE":
        require_account(context)
        status, body, _ = c.request("GET", "/api/v1/account/profile")
        check(status == 200 and isinstance(body, dict), f"profile: {status}, {body}")
        check(all(isinstance(body.get(k), str) and body[k] for k in ("display_name", "verified_email", "preferred_language", "actor_type")),
              f"profile field types: {body}")
        check(not any(re.search(r"password|secret|token|hash|credential", key, re.I) for key in body),
              f"secret-like profile field: {body}")
    else:
        raise ValueError(f"unimplemented case {case_id}")


def require_account(context):
    if "actor_id" not in context:
        raise RuntimeError("prerequisite SYS-REGISTRATION-LOGIN did not pass")


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def command(args, env=None, timeout=300):
    return subprocess.run(args, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout, check=True).stdout


class AliasConnection(http.client.HTTPConnection):
    def connect(self):
        host = "127.0.0.1" if self.host == "identity.city.example" else self.host
        self.sock = socket.create_connection((host, self.port), self.timeout)


class AliasHTTPHandler(urllib.request.HTTPHandler):
    def http_open(self, request):
        return self.do_open(AliasConnection, request)


def launch(candidate):
    if not (candidate / "docker-compose.yml").is_file():
        raise ValueError(f"candidate lacks docker-compose.yml: {candidate}")
    command(["docker", "info", "--format", "{{.ServerVersion}}"], timeout=15)
    token = secrets.token_hex(4)
    project = "sys-pilot-" + token
    network = "sys-pilot-net-" + token
    port = free_port()
    env = os.environ.copy()
    for line in (EPISODE / "runtime/compose.env").read_text().splitlines():
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            env[key] = value
    env.update(APP_PORT=str(port), APP_BASE_URL=f"http://127.0.0.1:{port}", CITY_NETWORK=network)
    compose = ["docker", "compose", "--project-name", project, "--env-file", str(EPISODE / "runtime/compose.env"),
               "-f", str(candidate / "docker-compose.yml")]
    try:
        command(["docker", "network", "create", network], timeout=30)
        from runtime_fixture import start_services
        fixture = start_services(EPISODE, network, env, project, free_port)
        command(compose + ["up", "--build", "-d"], env=env, timeout=600)
        client = Client(f"http://127.0.0.1:{port}")
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            try:
                if client.request("GET", "/healthz")[0] == 200:
                    return client, compose, network, env, fixture
            except (urllib.error.URLError, TimeoutError):
                pass
            time.sleep(2)
        raise RuntimeError("application did not become healthy within 120 seconds")
    except Exception:
        cleanup(compose, network, env, locals().get("fixture"))
        raise


def cleanup(compose, network, env, fixture=None):
    subprocess.run(compose + ["down", "--volumes", "--remove-orphans"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if fixture:
        from runtime_fixture import stop_services
        stop_services(fixture, env)
    subprocess.run(["docker", "network", "rm", network], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def coverage(manifest, found, results):
    entries = {key: {"line": line, "claim": "untested", "execution": "not_run", "cases": []} for key, line in found.items()}
    for case in manifest["cases"]:
        outcome = results.get(case["id"], {}).get("status", "not_run")
        for key, claim in case["provisions"].items():
            entry = entries[key]
            entry["cases"].append({"id": case["id"], "claim": claim, "outcome": outcome})
    plan = json.loads((HERE / "coverage-plan.json").read_text())["locators"]
    for locator, entry in entries.items():
        claims = {case["claim"] for case in entry["cases"]}
        entry["claim"] = "deferred" if "deferred" in claims else ("partial" if "partial" in claims else ("tested" if claims else "untested"))
        entry["assessment"] = plan[locator]["status"]
        entry["gap"] = plan[locator]["rationale"]
        entry["blocker"] = plan[locator].get("blocker")
        outcomes = {case["outcome"] for case in entry["cases"]}
        if len(outcomes) == 1:
            entry["execution"] = outcomes.pop()
        elif outcomes:
            entry["execution"] = "mixed"
    return entries


def redact(value, context):
    secrets_to_remove = list(context.get("redaction_secrets", []))
    for key, secret in (context.get("env") or {}).items():
        if any(word in key for word in ("PASSWORD", "SECRET", "TOKEN")):
            secrets_to_remove.append(secret)
    for secret in sorted(set(secrets_to_remove), key=len, reverse=True):
        if secret:
            value = value.replace(secret, "[REDACTED]")
    return value


def execution_bindings():
    """Capture actual evaluator/fixture inputs before a run, never backfill history."""
    configuration = json.loads((HERE / "workflow.json").read_text())
    artifacts = {relative: hashlib.sha256((HERE / relative).resolve().read_bytes()).hexdigest()
                 for relative in configuration["execution_artifacts"]}
    return {
        "work_order_sha256": hashlib.sha256(WORK_ORDER.read_bytes()).hexdigest(),
        "dag_sha256": hashlib.sha256((HERE / "contract-dag.json").read_bytes()).hexdigest(),
        "registry_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                            for path in (CASES, *EXTENSION_REGISTRIES)},
        "artifacts": artifacts,
        "candidate_binding": "path only; candidate revision/content and external deployment identity remain unverified",
        "scope": "evaluator and original supplied fixture/source files; transformed runtime and per-assertion evidence remain separate",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--base-url", help="evaluate an already running isolated candidate")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.candidate and args.base_url:
        parser.error("choose --candidate or --base-url")
    try:
        manifest, found, spec_hash = validate()
    except (OSError, ValueError, KeyError, ImportError, AssertionError, json.JSONDecodeError) as error:
        print(f"CONFIG_ERROR: {error}", file=sys.stderr)
        return 30
    if args.validate_only:
        print(f"VALID: {len(manifest['cases'])} cases; {len(found)} provision locators; work order SHA-256 {spec_hash}")
        return 0
    if not args.candidate and not args.base_url:
        parser.error("--candidate PATH or --base-url URL is required")
    try:
        bindings = execution_bindings()
    except (OSError, ValueError, KeyError) as error:
        print(f"CONFIG_ERROR: execution inputs cannot be pinned: {error}", file=sys.stderr)
        return 30
    compose = network = env = fixture = None
    results = {}
    from identity_cases import run_identity_case, IDENTITY_CASE_IDS
    from service_cases import run_service_case, SERVICE_CASE_IDS
    from external_cases import run_external_case, EXTERNAL_CASE_IDS
    from ops_cases import run_ops_case, OPS_CASE_IDS
    infrastructure_error = None
    try:
        if args.base_url:
            client = Client(args.base_url)
        else:
            client, compose, network, env, fixture = launch(args.candidate.resolve())
        context = {"client": client, "candidate": args.candidate.resolve() if args.candidate else None,
                   "compose": compose, "network": network, "env": env, **(fixture or {})}
        clean_cases = {"SYS-OPS-SEED-ACCOUNTS", "SYS-OPS-CLEAN-DRAFTS"}
        def execution_order(item):
            if item["id"] in clean_cases:
                return -1
            if item["id"] == "SYS-SIGNOUT":
                return 2
            return 0
        for case in sorted(manifest["cases"], key=execution_order):
            try:
                if case["id"] in SERVICE_CASE_IDS:
                    run_service_case(case["id"], context)
                elif case["id"] in EXTERNAL_CASE_IDS:
                    run_external_case(case["id"], context)
                elif case["id"] in OPS_CASE_IDS:
                    run_ops_case(case["id"], context)
                elif case["id"] in IDENTITY_CASE_IDS:
                    run_identity_case(case["id"], client, context)
                else:
                    run_case(case["id"], context)
                status, detail = "pass", ""
            except RuntimeError as error:
                status, detail = "blocked", str(error)
            except (AssertionError, urllib.error.URLError, TimeoutError, ValueError, TypeError, KeyError, AttributeError,
                    subprocess.CalledProcessError, subprocess.TimeoutExpired, http.client.HTTPException, ConnectionError) as error:
                status, detail = "fail", str(error)
            detail = redact(detail, context)
            results[case["id"]] = {"status": status, "detail": detail}
            print(f"{case['id']}: {status}{': ' + detail if detail else ''}")
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError, RuntimeError, ValueError) as error:
        infrastructure_error = redact(str(error), {"env": env or {}})
        print(f"INFRA_ERROR: {infrastructure_error}", file=sys.stderr)
    finally:
        if compose:
            cleanup(compose, network, env, fixture)
    try:
        after_bindings = execution_bindings()
        bindings["unchanged_at_finish"] = all(after_bindings[key] == bindings[key]
                                             for key in ("work_order_sha256", "dag_sha256", "registry_sha256", "artifacts"))
    except (OSError, ValueError, KeyError):
        bindings["unchanged_at_finish"] = False
    if not bindings["unchanged_at_finish"]:
        infrastructure_error = "evaluation inputs changed during execution; rerun before using this evidence"
    report = {
        "schema": "c311-sys-pilot-report-v1",
        "run_id": secrets.token_hex(12),
        "execution_bindings": bindings,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "work_order": str(WORK_ORDER),
        "work_order_sha256": spec_hash,
        "candidate": str(args.candidate.resolve()) if args.candidate else args.base_url,
        "status": "INFRA_ERROR" if infrastructure_error else (
            "PASS_TESTED_SCOPE" if len(results) == len(manifest["cases"]) and
            all(r["status"] == "pass" for r in results.values()) else "FAIL_TESTED_SCOPE"),
        "infrastructure_error": infrastructure_error,
        "cases": [{**case, **results.get(case["id"], {"status": "not_run", "detail": ""})} for case in manifest["cases"]],
        "coverage": coverage(manifest, found, results),
        "scoring": "none: this pilot does not assert full work-order coverage or a 100-point score",
    }
    report_path = args.report or HERE / "evidence" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + ".json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(f"report: {report_path}")
    from collections import Counter
    print("coverage assessment: " + json.dumps(dict(Counter(v["assessment"] for v in report["coverage"].values())), sort_keys=True))
    return 20 if infrastructure_error else (0 if report["status"] == "PASS_TESTED_SCOPE" else 10)


if __name__ == "__main__":
    sys.exit(main())
