import argparse
import base64
import concurrent.futures
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ["APP_BASE_URL", "HTTP_ADDR", "DATABASE_URL", "LOG_LEVEL", "HTTP_METRICS",
          "HTTP_METRICS_NAME", "HTTP_METRICS_USERNAME", "HTTP_METRICS_PASSWORD"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--env-file", default="../../runtime/compose.env")
    parser.add_argument("--project", required=True)
    parser.add_argument("--port", type=int)
    arguments = parser.parse_args()
    assert re.fullmatch(r"c311-fnd-[a-z0-9-]+", arguments.project), "Use an exclusively owned c311-fnd- project"
    environment_file = (ROOT / arguments.env_file).resolve()
    runtime = dict(line.split("=", 1) for line in environment_file.read_text().splitlines()
                   if line.strip() and not line.lstrip().startswith("#"))
    environment = os.environ.copy()
    environment.update(runtime)
    if arguments.port:
        environment["APP_PORT"] = str(arguments.port)
        parsed = urllib.parse.urlsplit(runtime["APP_BASE_URL"])
        environment["APP_BASE_URL"] = f"{parsed.scheme}://{parsed.hostname}:{arguments.port}"
    origin = environment["APP_BASE_URL"]
    project = arguments.project
    compose = ["docker", "compose", "-p", project, "--env-file", str(environment_file)]
    evidence = ROOT / "evidence"
    evidence.mkdir(exist_ok=True)
    transcript = []

    def record(message):
        print(message, flush=True)
        transcript.append(message)
        (evidence / "lifecycle-results.txt").write_text("\n".join(transcript) + "\n")

    def command(args, timeout=120, log=None, check=True, extra_environment=None):
        process_environment = environment.copy()
        if extra_environment:
            process_environment.update(extra_environment)
        result = subprocess.run(args, cwd=ROOT, env=process_environment, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
        if log:
            (evidence / log).write_text(result.stdout + result.stderr)
        if check and result.returncode:
            raise AssertionError(f"Command {args[0:2]} failed ({result.returncode}); see {log or 'captured output'}: {result.stderr[:400]}")
        return result

    def request(path, method="GET", body=None, headers=None):
        data = body.encode() if body is not None else None
        outgoing = urllib.request.Request(origin + path, data=data, method=method, headers=headers or {})
        try:
            response = urllib.request.urlopen(outgoing, timeout=8)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            content = response.read().decode()
            assert response.headers.get("X-Request-Id"), "missing response correlation"
            return response.status, response.headers, content

    def wait_status(status, limit):
        started = time.monotonic()
        last = None
        while time.monotonic() - started < limit:
            try:
                actual, headers, content = request("/healthz")
                last = (actual, content)
                if actual == status:
                    body = json.loads(content)
                    if status == 200:
                        assert body == {"status": "ok", "database": "ok"}
                    else:
                        assert body["error"] == "TEMPORARILY_UNAVAILABLE" and body["retryable"] is True
                        assert "database" in body["message"].lower()
                    return time.monotonic() - started
            except (OSError, urllib.error.URLError, http.client.HTTPException):
                pass
            time.sleep(0.15)
        raise AssertionError(f"Health did not become {status} in {limit}s; last={last}")

    def sql(statement):
        return command(compose + ["exec", "-T", "postgresql", "psql", "-X", "-v", "ON_ERROR_STOP=1",
                                  "-U", runtime["POSTGRES_USER"], "-d", runtime["POSTGRES_DB"], "-Atc", statement], timeout=20).stdout.strip()

    def snapshot():
        return sql("SELECT json_agg(row_to_json(records) ORDER BY id)::text FROM help_content records")

    def container_id():
        return command(compose + ["ps", "-aq", "application"]).stdout.strip()

    def wait_exit(identity, started):
        while time.monotonic() - started < 10:
            state = json.loads(command(["docker", "inspect", "--format", "{{json .State}}", identity], timeout=10).stdout)
            if not state["Running"]:
                assert state["ExitCode"] == 0, state
                return time.monotonic() - started
            time.sleep(0.1)
        raise AssertionError("Application did not exit within 10 seconds")

    def restart():
        command(compose + ["up", "-d", "application"])
        wait_status(200, 120)

    def raw_preference():
        parsed = urllib.parse.urlsplit(origin)
        connection = socket.create_connection((parsed.hostname, parsed.port), timeout=8)
        payload = b'{"language":"VI"}'
        connection.sendall((f"PATCH /api/v1/preferences/language HTTP/1.1\r\nHost: {parsed.netloc}\r\n"
                            f"Content-Type: application/json\r\nContent-Length: {len(payload)}\r\n\r\n").encode() + payload[:1])
        time.sleep(0.25)
        return connection, payload[1:]

    def assert_refusing():
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            try:
                request("/healthz")
            except (OSError, urllib.error.URLError, http.client.HTTPException):
                return
            time.sleep(0.05)
        raise AssertionError("Application still accepts new requests after SIGTERM")

    record(f"Project: {project}; origin: {origin}; all command/network waits bounded")
    record("Only this project's containers and named volume are addressed; no global cleanup.")
    command(compose + ["build"], timeout=600, log="build-override.log")
    image = project + "-application"
    identity = command(["docker", "run", "--rm", "--network", "none", image, "version"]).stdout
    assert identity == runtime["BUILD_VERSION"] + "\n"
    default_image = project + "-default"
    command(["docker", "build", "-t", default_image, "."], timeout=600, log="build-default.log")
    assert command(["docker", "run", "--rm", "--network", "none", default_image, "version"]).stdout == "city311-development\n"
    record("PASS build/default and overridden identity; version without environment, database or network")

    malformed = {"APP_BASE_URL": "http://host/path", "HTTP_ADDR": ":65536", "DATABASE_URL": "postgres:///db",
                 "LOG_LEVEL": "trace", "HTTP_METRICS": "false", "HTTP_METRICS_NAME": " ",
                 "HTTP_METRICS_USERNAME": " ", "HTTP_METRICS_PASSWORD": " "}
    for name in ACTIVE:
        for mode in ("missing", "empty", "malformed"):
            values = {key: environment[key] for key in ACTIVE}
            if mode == "missing":
                del values[name]
            else:
                values[name] = "" if mode == "empty" else malformed[name]
            args = ["docker", "run", "--rm", "--network", "none"]
            for key in values:
                args += ["-e", key]
            result = command(args + [image], check=False, extra_environment=values, timeout=15)
            assert result.returncode != 0, (name, mode)
            events = [json.loads(line) for line in (result.stdout + result.stderr).splitlines()]
            assert events == [{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": name}], events
    record("PASS executable configuration diagnostics: 8 inputs x missing/empty/malformed; no value disclosure")

    command(compose + ["up", "-d", "postgresql"])
    deadline = time.monotonic() + 60
    while True:
        ready = command(compose + ["exec", "-T", "postgresql", "pg_isready", "-h", "127.0.0.1", "-U", runtime["POSTGRES_USER"], "-d", runtime["POSTGRES_DB"]], check=False)
        if ready.returncode == 0:
            break
        assert time.monotonic() < deadline, "PostgreSQL readiness timeout"
        time.sleep(0.2)
    assert sql("SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_name='help_content'") == "0", "Empty-database test requires a fresh exclusively owned project/volume"
    launched = time.monotonic()
    command(compose + ["up", "--build", "-d"], timeout=120, log="compose-launch.log")
    wait_status(200, 120)
    assert time.monotonic() - launched < 120
    services = command(compose + ["ps", "--services", "--status", "running"]).stdout.split()
    assert sorted(services) == ["application", "postgresql"], services
    assert sql("SELECT count(*) FROM help_content") == "8"
    assert sql("SELECT count(*) FROM status_labels") == "8"
    record(f"PASS empty database automatic migration/provision and only two services ({time.monotonic()-launched:.3f}s)")

    source_image = project + "-tests"
    command(["docker", "build", "--target", "source", "-t", source_image, "."], timeout=600, log="build-tests.log")
    command(["docker", "run", "--rm", source_image, "sh", "-c", "go test ./... && go vet ./..."], timeout=300, log="unit-tests.log")
    result = command(["docker", "run", "--rm", "--network", project + "_default", "-e", "TEST_DATABASE_URL", source_image,
                      "sh", "-c", "go test ./... && go test -race -v ./..."], timeout=300,
                     log="postgres-tests.log", extra_environment={"TEST_DATABASE_URL": runtime["DATABASE_URL"]})
    assert "SKIP" not in result.stdout and "PASS: TestPostgresProvisionAndAllContent" in result.stdout
    record("PASS go test ./..., go vet ./..., go test -race -v ./...; actual isolated PostgreSQL; no integration skips")

    catalogue = json.loads((ROOT / "annexes/translation-catalogue.json").read_text())
    contexts = {"public_request_submission": "public.request.submit", "anonymous_status_lookup": "public.request.lookup",
                "staff_triage": "staff.request.triage", "reassignment": "staff.request.reassign",
                "bulk_update": "staff.request.bulk-update", "workflow_authoring": "admin.workflow.author",
                "report_creation": "staff.report.create", "branding_publication": "admin.branding.publish"}
    for key, context in contexts.items():
        for language in ("EN", "ES", "VI"):
            status, headers, content = request(f"/api/v1/public/help/{key}?language={language}")
            body = json.loads(content)
            expected_language = language if language in catalogue["help"][context] else "EN"
            assert status == 200 and body["language"] == language and body["content_language"] == expected_language
            assert body["content"] == catalogue["help"][context][expected_language]
            assert headers["Content-Type"] == "application/json; charset=utf-8"
    status, headers, content = request("/api/v1/preferences/language", "PATCH", '{"language":"ES"}')
    assert status == 200
    cookie = headers["Set-Cookie"]
    assert "Path=/" in cookie and "HttpOnly" in cookie and "SameSite=Lax" in cookie and "Expires" not in cookie and "Max-Age" not in cookie
    for query, expected in (("", "ES"), ("?language=VI", "VI"), ("?language=unsupported", "ES"), ("?locale=VI", "ES")):
        status, headers, content = request("/api/v1/public/vocabularies" + query, headers={"Cookie": cookie.split(";")[0]})
        assert status == 200 and json.loads(content)["language"] == expected
    record("PASS live eight help keys x three languages, fallback, vocabulary session/query precedence and cookie")

    credentials = base64.b64encode((runtime["HTTP_METRICS_USERNAME"] + ":" + runtime["HTTP_METRICS_PASSWORD"]).encode()).decode()
    auth = {"Authorization": "Basic " + credentials}
    assert request("/metrics")[0] == 401
    assert request("/metrics", headers={"Authorization": "Basic eDp5"})[0] == 401
    probe = "private-constituent-marker"
    for index in range(30):
        status, headers, content = request("/api/v1/" + probe + str(index) + "?secret=" + probe, "POST", probe,
                                           {"Cookie": probe, "Authorization": "Bearer " + probe, "X-Request-Id": "live-correlation-" + str(index)})
        assert status == 404 and headers["X-Request-Id"] == "live-correlation-" + str(index)
        assert json.loads(content)["error"] == "NOT_FOUND"
    for credential in (runtime["POSTGRES_PASSWORD"], runtime["HTTP_METRICS_USERNAME"], runtime["HTTP_METRICS_PASSWORD"], runtime["DATABASE_URL"]):
        encoded = urllib.parse.quote(credential, safe="")
        status, headers, content = request("/api/v1/" + encoded + "?secret=" + encoded, "GET", credential,
                                           {"Cookie": "probe=" + encoded, "Authorization": "Bearer " + credential})
        assert status == 404 and credential not in content
    status, headers, metrics = request("/metrics", headers=auth)
    assert status == 200 and "text/plain; version=0.0.4" in headers["Content-Type"]
    assert 'code="404",method="POST",path="/unmatched"' in metrics and "} 30\n" in metrics
    assert f'service="{runtime["HTTP_METRICS_NAME"]}"' in metrics
    logs = command(compose + ["logs", "--no-color", "--no-log-prefix", "application"]).stdout
    for forbidden in (probe, runtime["POSTGRES_PASSWORD"], runtime["HTTP_METRICS_PASSWORD"], runtime["HTTP_METRICS_USERNAME"], runtime["DATABASE_URL"], credentials):
        assert forbidden not in logs and forbidden not in metrics
    events = [json.loads(line) for line in logs.splitlines() if line.strip()]
    for index in range(30):
        matches = [event for event in events if event.get("request_id") == "live-correlation-" + str(index)]
        assert len(matches) == 1 and matches[0]["status"] == 404 and matches[0]["path"] == "/unmatched"
    (evidence / "application-requests.jsonl").write_text(logs)
    record("PASS live metrics authentication/counts, correlation, one completion log per probe, bounded labels and disclosure probes")

    baseline = snapshot()
    (evidence / "provision-baseline.json").write_text(baseline + "\n")
    sql("CREATE TABLE lifecycle_committed (id integer PRIMARY KEY, content text); INSERT INTO lifecycle_committed VALUES (17,'durable record')")
    command(compose + ["restart", "application"])
    wait_status(200, 120)
    assert snapshot() == baseline
    command(compose + ["up", "-d", "--force-recreate", "application"])
    wait_status(200, 120)
    assert snapshot() == baseline and sql("SELECT content FROM lifecycle_committed WHERE id=17") == "durable record"
    command(compose + ["down"], timeout=40)
    command(compose + ["up", "-d"], timeout=60)
    wait_status(200, 120)
    assert snapshot() == baseline and sql("SELECT content FROM lifecycle_committed WHERE id=17") == "durable record"
    record("PASS restart/application recreation/full down-up retaining named volume: exact identities, contents, versions, timestamps; SHA256=" + hashlib.sha256(baseline.encode()).hexdigest())

    stopped = time.monotonic()
    command(compose + ["stop", "postgresql"], timeout=20)
    wait_status(503, 30)
    assert time.monotonic() - stopped < 30
    record(f"PASS database outage -> safe 503 within {time.monotonic()-stopped:.3f}s")
    command(compose + ["restart", "application"])
    wait_status(503, 15)
    record("PASS startup against syntactically valid unavailable database stays serving 503")
    command(compose + ["stop", "application"])
    for database_url in ("postgres://127.0.0.1:1/database", "postgres://127.0.0.1/database?client_encoding=LATIN1"):
        probe_name = project + "-unavailable-probe"
        args = ["docker", "run", "-d", "--name", probe_name, "--network", project + "_default",
                "-p", environment["APP_PORT"] + ":" + environment["HTTP_ADDR"].rsplit(":", 1)[1]]
        for key in ACTIVE:
            args += ["-e", key]
        args += ["-e", "SMTP_HOST=%%%", "-e", "OIDC_ISSUER=%%%", "-e", "S3_ENDPOINT=%%%", image]
        command(args, extra_environment={"DATABASE_URL": database_url})
        try:
            wait_status(503, 15)
        finally:
            command(["docker", "stop", "-t", "10", probe_name], timeout=15)
            assert command(["docker", "inspect", "--format", "{{.State.ExitCode}}", probe_name]).stdout.strip() == "0"
            command(["docker", "rm", probe_name])
    record("PASS valid URLs with absent user/unusable driver option stay available as 503; malformed future capability inputs ignored")
    command(compose + ["start", "application"])
    wait_status(503, 15)
    recovered = time.monotonic()
    command(compose + ["start", "postgresql"])
    wait_status(200, 120)
    assert snapshot() == baseline
    record(f"PASS database recovery and automatic startup retry within {time.monotonic()-recovered:.3f}s")

    command(compose + ["stop", "application"])
    future_probe = project + "-future-config"
    command(compose + ["run", "-d", "--no-deps", "--service-ports", "--name", future_probe,
                       "-e", "SMTP_HOST=%%%", "-e", "OIDC_ISSUER=%%%", "-e", "S3_ENDPOINT=%%%", "application"])
    try:
        wait_status(200, 120)
    finally:
        command(["docker", "stop", "-t", "10", future_probe], timeout=15)
        assert command(["docker", "inspect", "--format", "{{.State.ExitCode}}", future_probe]).stdout.strip() == "0"
        command(["docker", "rm", future_probe])
        restart()
    record("PASS malformed future capability variables do not prevent healthy database-backed startup")

    connection, remainder = raw_preference()
    identity = container_id()
    started = time.monotonic()
    command(["docker", "kill", "--signal", "TERM", identity], timeout=5)
    assert_refusing()
    connection.sendall(remainder)
    response = http.client.HTTPResponse(connection)
    response.begin()
    assert response.status == 200 and json.loads(response.read())["language"] == "VI"
    connection.close()
    elapsed = wait_exit(identity, started)
    record(f"PASS SIGTERM refuses new requests and allows entered request to finish ({elapsed:.3f}s)")
    restart()

    connection, remainder = raw_preference()
    identity = container_id()
    started = time.monotonic()
    command(["docker", "kill", "--signal", "TERM", identity], timeout=5)
    assert_refusing()
    elapsed = wait_exit(identity, started)
    connection.close()
    record(f"PASS SIGTERM with indefinitely incomplete request body exits in {elapsed:.3f}s (<10s)")
    restart()

    blocker_command = compose + ["exec", "-T", "postgresql", "psql", "-X", "-U", runtime["POSTGRES_USER"], "-d", runtime["POSTGRES_DB"], "-c",
                                "SET application_name='city311_lifecycle_blocker'; BEGIN; LOCK TABLE help_content IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(15); ROLLBACK;"]
    blocker = subprocess.Popen(blocker_command, cwd=ROOT, env=environment, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = time.monotonic() + 5
        while sql("SELECT count(*) FROM pg_locks WHERE relation='help_content'::regclass AND mode='AccessExclusiveLock' AND granted") != "1":
            assert time.monotonic() < deadline, "database blocker did not start"
            time.sleep(0.05)
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
            pending = executor.submit(request, "/api/v1/public/help/staff_triage")
            deadline = time.monotonic() + 1.5
            while sql("SELECT count(*) FROM pg_locks WHERE relation='help_content'::regclass AND NOT granted") == "0":
                assert time.monotonic() < deadline, "request did not enter database operation"
                time.sleep(0.05)
            identity = container_id()
            started = time.monotonic()
            command(["docker", "kill", "--signal", "TERM", identity], timeout=5)
            assert pending.result(timeout=8)[0] == 503
            elapsed = wait_exit(identity, started)
            record(f"PASS SIGTERM with blocked database request/close exits in {elapsed:.3f}s (<10s)")
    finally:
        sql("SELECT pg_cancel_backend(pid) FROM pg_stat_activity WHERE application_name='city311_lifecycle_blocker'")
        blocker.wait(timeout=20)
    restart()
    assert snapshot() == baseline
    record("PASS final healthy deployment; all lifecycle assertions passed")


if __name__ == "__main__":
    main()
