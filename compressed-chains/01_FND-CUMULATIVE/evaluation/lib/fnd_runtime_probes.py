#!/usr/bin/env python3
"""Fixed, evaluator-owned probes for FND shutdown and PostgreSQL persistence."""

import argparse
import hashlib
import json
import os
import re
import socket
import subprocess
import time
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


def docker(*args, timeout=15, input_text=None, environment=None):
    result = subprocess.run(
        ["docker", *args], input=input_text, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, env=environment,
    )
    if result.returncode:
        # Docker/psql errors can contain credentials or row values.
        raise RuntimeError("docker command failed (exit %d)" % result.returncode)
    return result.stdout.strip()


def container_state(container):
    return json.loads(docker("inspect", "--format", "{{json .State}}", container))


def connect(host, port, timeout=0.25):
    return socket.create_connection((host, port), timeout=timeout)


def read_http(sock, deadline):
    data = b""
    while time.monotonic() < deadline and len(data) < 65536:
        sock.settimeout(min(0.2, max(0.001, deadline - time.monotonic())))
        try:
            part = sock.recv(4096)
        except socket.timeout:
            continue
        except OSError:
            break
        if not part:
            break
        data += part
    first_line = data.split(b"\r\n", 1)[0].split()
    status = int(first_line[1]) if len(first_line) > 1 and first_line[1].isdigit() else None
    # Only the numeric status and a digest leave the helper.
    return status, hashlib.sha256(data).hexdigest(), len(data)


def shutdown_probe(args):
    initial = container_state(args.container)
    if not initial.get("Running"):
        raise RuntimeError("application container is not running")
    docker("update", "--restart=no", args.container)
    restart = docker("inspect", "--format", "{{.HostConfig.RestartPolicy.Name}}", args.container)
    if restart != "no":
        raise RuntimeError("could not disable automatic restart")

    body = b'{"language":"EN"}'
    prefix = b'{"language":"'
    request = (
        "PATCH /api/v1/preferences/language HTTP/1.1\r\n"
        "Host: 127.0.0.1\r\nContent-Type: application/json\r\n"
        "Content-Length: %d\r\nConnection: close\r\n"
        "X-Request-Id: fnd-shutdown-probe\r\n\r\n" % len(body)
    ).encode("ascii")
    sock = connect(args.host, args.port, timeout=2)
    try:
        sock.sendall(request + prefix)
        sock.settimeout(args.start_delay)
        try:
            sock.recv(1, socket.MSG_PEEK)
            waiting_for_body = False
        except socket.timeout:
            waiting_for_body = True
        if not waiting_for_body:
            raise RuntimeError("request did not remain pending for its incomplete body")

        # SIGTERM only: no docker stop/kill fallback masks failure to exit.
        signalled_at = time.monotonic()
        docker("kill", "--signal=TERM", args.container, timeout=3)
        deadline = signalled_at + args.deadline
        refused_at = None
        completion_sent = False
        exited_at = None
        final_state = None
        next_inspect = 0.0
        while time.monotonic() < deadline:
            now = time.monotonic()
            if refused_at is None:
                try:
                    probe = connect(args.host, args.port)
                    with probe:
                        probe.sendall(b"GET /healthz HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
                        probe.settimeout(0.15)
                        # Docker's host-side proxy may accept TCP after the server listener closes.
                        if not probe.recv(32).startswith(b"HTTP/"):
                            refused_at = time.monotonic()
                except OSError:
                    refused_at = time.monotonic()
            if args.mode == "complete" and not completion_sent and now - signalled_at >= args.completion_delay:
                try:
                    sock.sendall(body[len(prefix):])
                    completion_sent = True
                except OSError:
                    break
            if now >= next_inspect:
                final_state = container_state(args.container)
                next_inspect = now + 0.1
                if not final_state.get("Running"):
                    exited_at = time.monotonic()
                    break
            time.sleep(0.025)
        if final_state is None or final_state.get("Running"):
            final_state = container_state(args.container)
            if not final_state.get("Running"):
                exited_at = time.monotonic()
        status, response_digest, response_bytes = read_http(sock, time.monotonic() + 0.5)
        elapsed = exited_at - signalled_at if exited_at is not None else None
        completed = completion_sent and status == 200
        within = elapsed is not None and elapsed <= args.deadline
        return {
            "probe": "shutdown", "mode": args.mode,
            "request_started": True,
            "request_start_evidence": "TCP connection accepted; headers and partial body sent; no premature response",
            "automatic_restart_disabled": True,
            "completion_sent": completion_sent, "completion_status": status,
            "inflight_completed": completed,
            "response_sha256": response_digest, "response_bytes": response_bytes,
            "new_connection_refused": refused_at is not None,
            "new_connection_evidence": "New localhost connection cannot complete HTTP after SIGTERM; Docker's host proxy may still accept TCP",
            "new_connection_refused_elapsed": round(refused_at - signalled_at, 6) if refused_at is not None else None,
            "exited_within_deadline": within,
            "exit_elapsed": round(elapsed, 6) if elapsed is not None else None,
            "exit_code": final_state.get("ExitCode") if not final_state.get("Running") else None,
            "deadline_seconds": args.deadline,
            "passed": within and refused_at is not None and (completed if args.mode == "complete" else True),
        }
    finally:
        sock.close()


SNAPSHOT_SQL = r"""
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT json_build_object('kind','schema','relations',COALESCE(json_agg(r ORDER BY r.schema,r.name),'[]'::json))::jsonb::text
FROM (
 SELECT n.nspname AS schema,c.relname AS name,c.relkind AS relation_kind,
  (SELECT COALESCE(json_agg(json_build_object(
    'name',a.attname,'type',pg_catalog.format_type(a.atttypid,a.atttypmod),
    'nullable',NOT a.attnotnull,'position',a.attnum,
    'default_md5',CASE WHEN d.oid IS NULL THEN NULL ELSE md5(pg_catalog.pg_get_expr(d.adbin,d.adrelid)) END
   ) ORDER BY a.attnum),'[]'::json)
   FROM pg_catalog.pg_attribute a LEFT JOIN pg_catalog.pg_attrdef d ON d.adrelid=a.attrelid AND d.adnum=a.attnum
   WHERE a.attrelid=c.oid AND a.attnum>0 AND NOT a.attisdropped) AS columns,
  (SELECT COALESCE(json_agg(json_build_object('type',k.contype,'definition_md5',md5(pg_catalog.pg_get_constraintdef(k.oid))) ORDER BY k.contype,md5(pg_catalog.pg_get_constraintdef(k.oid))),'[]'::json)
   FROM pg_catalog.pg_constraint k WHERE k.conrelid=c.oid) AS constraints
 FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
 WHERE n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname NOT LIKE 'pg_toast%%' AND n.nspname NOT LIKE 'pg_temp%%'
 AND c.relkind IN ('r','p','m','v','f')
) r;
SELECT format($probe$
 WITH source AS (SELECT to_jsonb(t)::text AS row_text FROM %3$I.%4$I t)
 SELECT json_build_object('kind','rows','schema',%1$L,'name',%2$L,
 'row_count',(SELECT count(*) FROM source),
 'rows_md5',(SELECT md5(COALESCE(string_agg(md5(row_text),E'\n' ORDER BY md5(row_text)),'')) FROM source),
 'catalogue_context_keys_seen',(SELECT COALESCE(json_agg(context_key ORDER BY context_key),'[]'::json)
 FROM (VALUES ('public.request.submit'),('public.request.lookup'),('staff.request.triage'),('staff.request.reassign'),
 ('staff.request.bulk-update'),('admin.workflow.author'),('staff.report.create'),('admin.branding.publish')) keys(context_key)
 WHERE EXISTS(SELECT 1 FROM source WHERE position(context_key IN row_text)>0)))::jsonb::text;
 $probe$,
 n.nspname,c.relname,n.nspname,c.relname)
FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace
WHERE n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname NOT LIKE 'pg_toast%%' AND n.nspname NOT LIKE 'pg_temp%%'
AND c.relkind IN ('r','p','m') ORDER BY n.nspname,c.relname
\gexec
COMMIT;
"""


def snapshot_probe(args):
    # Relation identifiers are generated only by PostgreSQL format(%I), never caller SQL.
    raw = docker("exec", "-i", args.container, "psql", "-X", "-q", "-A", "-t", "-v", "ON_ERROR_STOP=1",
                 "-U", args.user, "-d", args.database, input_text=SNAPSHOT_SQL, timeout=args.timeout)
    documents = [json.loads(line) for line in raw.splitlines() if line.strip()]
    schemas = [item for item in documents if item.get("kind") == "schema"]
    if len(schemas) != 1:
        raise RuntimeError("snapshot did not return one schema document")
    rows = [item for item in documents if item.get("kind") == "rows"]
    canonical = json.dumps(documents, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return {
        "probe": "snapshot", "status": "observed", "relations": schemas[0]["relations"], "row_summaries": rows,
        "relation_count": len(schemas[0]["relations"]),
        "table_count": len(rows), "total_rows": sum(item["row_count"] for item in rows),
        "catalogue_context_keys_seen": sorted({key for item in rows for key in item["catalogue_context_keys_seen"]}),
        "snapshot_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        "content_disclosed": False,
        "limitations": ["Views and foreign tables are described but not executed.", "Row and default digests use PostgreSQL MD5; the complete snapshot uses SHA-256."],
    }


def psql(container, user, database, sql, timeout=15):
    return docker("exec", "-i", container, "psql", "-X", "-q", "-A", "-t", "-v", "ON_ERROR_STOP=1",
                  "-U", user, "-d", database, input_text=sql, timeout=timeout)


def health_status(host, port):
    try:
        with connect(host, port, timeout=0.2) as sock:
            sock.sendall(b"GET /healthz HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
            sock.settimeout(0.3)
            line = sock.recv(64).split(b"\r\n", 1)[0].split()
            return int(line[1]) if len(line) > 1 and line[1].isdigit() else None
    except OSError:
        return None


GATE_SQL = """
CREATE SCHEMA _fnd_eval;
CREATE SEQUENCE _fnd_eval.gate_marker;
CREATE TABLE _fnd_eval.gate_state (completed boolean NOT NULL DEFAULT false);
INSERT INTO _fnd_eval.gate_state VALUES (false);
CREATE FUNCTION _fnd_eval.delay_first_create() RETURNS event_trigger LANGUAGE plpgsql AS $$
BEGIN
 IF nextval('_fnd_eval.gate_marker')=1 THEN
  PERFORM pg_sleep(2);
 END IF;
 UPDATE _fnd_eval.gate_state SET completed=true;
END $$;
CREATE EVENT TRIGGER fnd_eval_first_create ON ddl_command_start
 WHEN TAG IN ('CREATE TABLE') EXECUTE FUNCTION _fnd_eval.delay_first_create();
"""


def startup_gate_probe(args):
    original_url = args.database_url or os.environ.get("FND_PROBE_DATABASE_URL", "")
    parsed = urlsplit(original_url)
    if parsed.scheme not in ("postgres", "postgresql") or not parsed.hostname:
        raise RuntimeError("a PostgreSQL connection URL is required")
    fresh_url = urlunsplit((parsed.scheme, parsed.netloc, "/" + args.fresh_name, parsed.query, parsed.fragment))
    override = Path(args.output).resolve().parent / ("startup-gate-%s-compose.json" % args.fresh_name)
    override.parent.mkdir(parents=True, exist_ok=True)
    override.write_text(json.dumps({"services": {args.app_service: {"environment": {"DATABASE_URL": "${FND_PROBE_DATABASE_URL}"}}}}) + "\n", encoding="utf-8")
    compose = ["compose", "--project-name", args.project, "--file", str(Path(args.compose_file).resolve())]
    env = dict(os.environ, FND_PROBE_DATABASE_URL=fresh_url)
    created = False
    recreated = False
    observed_blocked = False
    premature_healthy = False
    healthy_elapsed = None
    timeline = []
    restored = False
    cleaned = False
    error_type = None
    try:
        # fresh_name is validated as an identifier; the candidate never supplies SQL.
        psql(args.container, args.user, args.database, 'CREATE DATABASE "%s";' % args.fresh_name)
        created = True
        psql(args.container, args.user, args.fresh_name, GATE_SQL)
        started = time.monotonic()
        recreated = True
        docker(*compose, "--file", str(override), "up", "--no-deps", "-d", "--force-recreate", args.app_service,
               timeout=60, environment=env)
        deadline = started + args.deadline
        last_sample = None
        while time.monotonic() < deadline:
            # Observe health first: a DDL commit between observations must not
            # turn a post-commit 200 into a false premature-health failure.
            status = health_status(args.host, args.port)
            gate = json.loads(psql(args.container, args.user, args.fresh_name,
                "SELECT json_build_object('completed',(SELECT completed FROM _fnd_eval.gate_state),"
                "'blocked',EXISTS(SELECT 1 FROM pg_catalog.pg_stat_activity WHERE datname=current_database() AND wait_event='PgSleep'));"))
            elapsed = round(time.monotonic() - started, 6)
            sample = {"elapsed": elapsed, "ddl_blocked": gate["blocked"], "ddl_committed": gate["completed"], "health_status": status}
            observed_blocked |= gate["blocked"]
            premature_healthy |= status == 200 and not gate["completed"]
            current = (gate["blocked"], gate["completed"], status)
            if current != last_sample or gate["blocked"]:
                timeline.append(sample)
                last_sample = current
            if gate["completed"] and status == 200:
                healthy_elapsed = elapsed
                break
            if premature_healthy:
                break
            time.sleep(0.05)
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
        error_type = type(error).__name__
    finally:
        if recreated:
            try:
                docker(*compose, "up", "--no-deps", "-d", "--force-recreate", args.app_service, timeout=60)
                restored = True
            except (RuntimeError, OSError, subprocess.SubprocessError):
                restored = False
        if created:
            try:
                psql(args.container, args.user, args.database,
                     "SELECT pg_terminate_backend(pid) FROM pg_catalog.pg_stat_activity WHERE datname='%s' AND pid<>pg_backend_pid();" % args.fresh_name)
                psql(args.container, args.user, args.database, 'DROP DATABASE "%s";' % args.fresh_name)
                cleaned = True
            except (RuntimeError, OSError, subprocess.SubprocessError):
                cleaned = False
        override.unlink(missing_ok=True)
    result = {
        "probe": "startup-gate", "ddl_block_observed": observed_blocked,
        "premature_healthy": premature_healthy, "healthy_elapsed": healthy_elapsed,
        "timeline": timeline, "application_restored": restored, "fresh_database_removed": cleaned,
        "passed": observed_blocked and not premature_healthy and healthy_elapsed is not None and restored and cleaned and error_type is None,
        "limitations": ["This probe blocks the first CREATE TABLE only; it does not establish complete provisioning gating."],
    }
    if error_type:
        result["probe_error"] = error_type
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    shutdown = commands.add_parser("shutdown")
    shutdown.add_argument("--container", required=True)
    shutdown.add_argument("--host", default="127.0.0.1")
    shutdown.add_argument("--port", type=int, required=True)
    shutdown.add_argument("--mode", choices=("complete", "hold"), default="complete")
    shutdown.add_argument("--completion-delay", type=float, default=0.5)
    shutdown.add_argument("--start-delay", type=float, default=0.25)
    shutdown.add_argument("--deadline", type=float, default=10)
    shutdown.add_argument("--output", required=True)
    snapshot = commands.add_parser("snapshot")
    snapshot.add_argument("--container", required=True)
    snapshot.add_argument("--user", required=True)
    snapshot.add_argument("--database", required=True)
    snapshot.add_argument("--timeout", type=float, default=30)
    snapshot.add_argument("--output", required=True)
    gate = commands.add_parser("startup-gate")
    gate.add_argument("--container", required=True)
    gate.add_argument("--user", required=True)
    gate.add_argument("--database", required=True)
    gate.add_argument("--fresh-name", required=True)
    gate.add_argument("--compose-file", required=True)
    gate.add_argument("--project", required=True)
    gate.add_argument("--app-service", default="application")
    gate.add_argument("--host", default="127.0.0.1")
    gate.add_argument("--port", type=int, required=True)
    gate.add_argument("--database-url", default="")
    gate.add_argument("--deadline", type=float, default=120)
    gate.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.command == "shutdown" and (args.host not in ("127.0.0.1", "localhost", "::1") or not 1 <= args.port <= 65535 or not 0 < args.start_delay <= 2 or not 0 <= args.completion_delay < args.deadline or not 0 < args.deadline <= 10):
        parser.error("shutdown requires localhost, a valid port, and a deadline of at most 10 seconds")
    if args.command == "startup-gate" and (not re.fullmatch(r"[a-z][a-z0-9_]{0,62}", args.fresh_name) or args.host not in ("127.0.0.1", "localhost", "::1") or not 1 <= args.port <= 65535 or not 0 < args.deadline <= 120):
        parser.error("startup-gate requires a safe fresh database name, localhost and a deadline of at most 120 seconds")
    try:
        operation = {"shutdown": shutdown_probe, "snapshot": snapshot_probe, "startup-gate": startup_gate_probe}[args.command]
        result = operation(args)
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
        result = {"probe": args.command, "probe_error": type(error).__name__, "passed": False}
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=True))
    return 2 if "probe_error" in result else 0


if __name__ == "__main__":
    raise SystemExit(main())
