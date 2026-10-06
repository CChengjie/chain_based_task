#!/usr/bin/env python3
"""Verify a real application-container restart while PostgreSQL/volumes survive.

Run from the delivered product: python3 verification/fed_retained_restart.py --run
Requires local Go and Docker; builds this delivery's source, never a prebuilt City
product. This slice proves local account/session, CMP definitions/FILE record and
attachment bytes, not every FED 4.2 entity or identity-provider session policy.
"""
import argparse
import base64
import hashlib
import http.client
import http.cookiejar
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

LABEL = "io.srs-bench.fed-retained-restart"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def command(args, timeout=30, check=True, env=None, cwd=None):
    try:
        result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, timeout=timeout, env=env, cwd=cwd)
    except subprocess.TimeoutExpired:
        raise RuntimeError("owned resource operation exceeded bounded timeout") from None
    if check and result.returncode:
        # Docker arguments can contain credentials. Never echo command/env/error.
        raise RuntimeError("owned resource operation failed with exit " + str(result.returncode))
    return result


class OwnedResources:
    def __init__(self, owner):
        self.owner, self.resources = owner, []

    def create(self, kind, name, args, timeout=30):
        self.resources.append((kind, name))
        return command(args, timeout)

    def cleanup(self):
        failures = []
        for kind, name in reversed(self.resources):
            try:
                field = "{{json .Config.Labels}}" if kind == "container" else "{{json .Labels}}"
                result = command(["docker", kind, "inspect", "--format", field, name], check=False)
                if result.returncode:
                    continue
                try:
                    labels = json.loads(result.stdout)
                except ValueError:
                    labels = {}
                if not isinstance(labels, dict) or labels.get(LABEL) != self.owner:
                    failures.append("resource ownership could not be verified: " + kind)
                    continue
                remove = ["docker", kind, "rm"] + (["-f"] if kind == "container" else []) + [name]
                if command(remove, check=False).returncode:
                    failures.append("owned " + kind + " removal failed")
            except Exception:
                failures.append("bounded owned " + kind + " cleanup operation failed")
        if failures:
            raise RuntimeError("; ".join(failures))


class PublicClient:
    def __init__(self, base):
        self.base, self.csrf = base, None
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(self.jar))

    def call(self, method, path, body=None, expected=200):
        headers = {"Origin": self.base}
        if body is not None:
            headers["Content-Type"] = "application/json"
        if method in {"POST", "PUT", "PATCH", "DELETE"} and self.csrf:
            headers["X-CSRF-Token"] = self.csrf
        request = urllib.request.Request(self.base + path, method=method, headers=headers,
                                         data=json.dumps(body).encode() if body is not None else None)
        try:
            response = self.opener.open(request, timeout=5)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            status, raw = response.status, response.read(4 << 20)
        require(status == expected, "public operation " + method + " " + path + " returned HTTP " + str(status))
        result = json.loads(raw)
        if isinstance(result, dict) and result.get("csrf_token"):
            self.csrf = result["csrf_token"]
        return result

    def ready(self, timeout=60):
        deadline = time.monotonic() + timeout
        while True:
            try:
                self.call("GET", "/readyz")
                return
            except (RuntimeError, urllib.error.URLError, OSError, ValueError, http.client.HTTPException):
                if time.monotonic() >= deadline:
                    raise RuntimeError("actual readyz200 unavailable within readiness budget")
                time.sleep(0.5)


def run():
    root = Path(__file__).resolve().parents[1]
    require((root / "go.mod").is_file() and (root / "cmd/app/main.go").is_file(), "delivered Go source unavailable")
    owner = "fed-restart-" + secrets.token_hex(12)
    resources = OwnedResources(owner)
    result, failure = None, None
    with tempfile.TemporaryDirectory(prefix=owner + "-") as directory:
        delivery = Path(directory)
        try:
            architecture = command(["docker", "info", "--format", "{{.Architecture}}"], 15).stdout.strip()
            require(architecture in {"aarch64", "arm64", "x86_64", "amd64"}, "unsupported owned Docker architecture")
            build_env = {**os.environ, "CGO_ENABLED": "0", "GOOS": "linux", "GOARCH": "arm64" if architecture in {"aarch64", "arm64"} else "amd64"}
            command(["go", "build", "-o", str(delivery / "application"), "./cmd/app"], 180, env=build_env, cwd=root)
            (delivery / "application").chmod(0o755)
            if (root / "annexes").is_dir():
                shutil.copytree(root / "annexes", delivery / "annexes")
            label = LABEL + "=" + owner
            network = owner + "-network"
            resources.create("network", network, ["docker", "network", "create", "--label", label, network])
            volumes = {role: owner + "-" + role for role in ("postgres", "data", "attachments")}
            for volume in volumes.values():
                resources.create("volume", volume, ["docker", "volume", "create", "--label", label, volume])
            postgres, app = owner + "-postgres", owner + "-app"
            db_password, staff_password = secrets.token_hex(24), "Restart-Verified-" + secrets.token_hex(16) + "Aa1!"
            resources.create("container", postgres, ["docker", "run", "-d", "--name", postgres, "--label", label, "--network", network, "--network-alias", "postgresql", "-e", "POSTGRES_DB=city311", "-e", "POSTGRES_USER=city311", "-e", "POSTGRES_PASSWORD=" + db_password, "-v", volumes["postgres"] + ":/var/lib/postgresql/data", "postgres:16-alpine"], 90)
            deadline = time.monotonic() + 60
            while command(["docker", "exec", postgres, "pg_isready", "-U", "city311", "-d", "city311"], 5, check=False).returncode:
                require(time.monotonic() < deadline, "owned PostgreSQL readiness exceeded budget")
                time.sleep(0.5)
            with socket.socket() as listener:
                listener.bind(("127.0.0.1", 0))
                port = listener.getsockname()[1]
            base = "http://127.0.0.1:" + str(port)
            env = {"APP_BASE_URL": base, "HTTP_ADDR": ":8080", "DATABASE_URL": "postgres://city311:" + db_password + "@postgresql:5432/city311?sslmode=disable", "LOG_LEVEL": "info", "HTTP_METRICS": "true", "HTTP_METRICS_NAME": "city311", "HTTP_METRICS_USERNAME": "metrics", "HTTP_METRICS_PASSWORD": secrets.token_hex(24), "SESSION_SECRET": secrets.token_hex(32), "SEED_STAFF_PASSWORD": staff_password, "MAIL_SMTP_ADDR": "mail:1025", "MAIL_SMTP_USERNAME": "city311", "MAIL_SMTP_PASSWORD": secrets.token_hex(24), "MAIL_SENDER": "city311@city.example", "OIDC_ISSUER_URL": "http://identity:8080/identity", "OIDC_CLIENT_ID": "city311-staff", "OIDC_CLIENT_SECRET": secrets.token_hex(24), "SAML_METADATA_URL": "http://identity:8080/saml/metadata", "SAML_ENTITY_ID": "city311", "GATEWAY_SINK_SECRET": secrets.token_hex(32), "OAUTH_AUDIENCE": "city-311-crm", "EXPORT_PAGE_SIZE_DEFAULT": "50", "ATTACHMENT_STORE_PATH": "/srv/attachments", "ATTACHMENT_MAX_BYTES": "26214400", "OBJECT_API_BASE_URL": "http://object:8080", "OBJECT_API_TOKEN": secrets.token_hex(24), "WORKFLOW_OAUTH_TOKEN_URL": "http://object:8080/oauth/token", "WORKFLOW_API_BASE_URL": "http://object:8080", "WORKFLOW_CLIENT_ID": "city311-workflows", "WORKFLOW_CLIENT_SECRET": secrets.token_hex(24), "SCHEDULER_TICK_SECONDS": "60", "DATA_PATH": "/data"}
            # BENCHMARK_NOW is intentionally absent: use the host's actual clock.
            args = ["docker", "run", "-d", "--name", app, "--label", label, "--network", network, "-p", "127.0.0.1:" + str(port) + ":8080", "-w", "/delivery", "-v", str(delivery) + ":/delivery:ro", "-v", volumes["data"] + ":/data", "-v", volumes["attachments"] + ":/srv/attachments"]
            for key, value in env.items():
                args += ["-e", key + "=" + value]
            args += ["alpine:3.20", "/delivery/application"]
            resources.create("container", app, args, 90)
            client = PublicClient(base)
            client.ready()
            login = client.call("POST", "/api/v1/session", {"login_identifier": "platform.admin", "password": staff_password})
            require(login.get("actor_id") and client.csrf and any(c.name == "city311_session" for c in client.jar), "real local account/session/CSRF missing")
            account_before = client.call("GET", "/api/v1/account/profile")
            namespace = client.call("POST", "/api/compose/namespaces", {"slug": owner, "name": "Owned retained restart slice"}, expected=201)
            ns = namespace["namespace_id"]
            module = client.call("POST", "/api/compose/namespaces/" + ns + "/modules", {"handle": "retained-file", "name": "Retained file", "fields": [{"handle": "files", "label": "Files", "type": "FILE", "required": False, "unique": False, "multi_value": True, "active": True}]}, expected=201)
            route = "/api/compose/namespaces/" + ns + "/modules/" + module["module_id"]
            file_bytes = ("Real retained attachment bytes — 数据\r\n" + secrets.token_hex(32)).encode("utf-8")
            record = client.call("POST", route + "/records", {"values": {"files": [{"filename": "retained.txt", "media_type": "text/plain", "sensitivity": "INTERNAL", "content_base64": base64.b64encode(file_bytes).decode()}]}}, expected=201)
            record_path = route + "/records/" + record["record_id"]
            attachment_path = "/api/compose/attachments/" + record["values"]["files"][0]["attachment_id"]
            before = {path: client.call("GET", path) for path in ("/api/compose/namespaces/" + ns, route, record_path, attachment_path)}
            require(before[attachment_path].get("body_encoding") == "base64" and base64.b64decode(before[attachment_path]["body"], validate=True) == file_bytes, "uploaded attachment bytes were not actually readable")
            postgres_id = command(["docker", "container", "inspect", "--format", "{{.Id}}", postgres]).stdout.strip()
            command(["docker", "container", "restart", "--time", "10", app], 35)
            client.ready()
            session_after = client.call("GET", "/api/v1/session")
            require(session_after.get("actor_id") == login["actor_id"] and session_after.get("csrf_token") == login["csrf_token"], "original real session/account not retained across restart")
            require(client.call("GET", "/api/v1/account/profile") == account_before, "account metadata changed across restart")
            for path, expected in before.items():
                require(client.call("GET", path) == expected, "stored public metadata/bytes changed after application restart: " + path)
            require(command(["docker", "container", "inspect", "--format", "{{.Id}}", postgres]).stdout.strip() == postgres_id, "PostgreSQL container was replaced")
            result = {"status": "PASS", "slice": "application-only retained PostgreSQL/volumes: original local session/account, namespace/module/FILE record and actual attachment bytes", "attachment_sha256": hashlib.sha256(file_bytes).hexdigest(), "persistent_volumes": 3, "clock": "actual host time; BENCHMARK_NOW absent"}
        except Exception as error:
            failure = str(error)
        finally:
            try:
                resources.cleanup()
            except Exception as error:
                failure = (failure + "; " if failure else "") + "cleanup failed: " + str(error)
        if failure:
            print(json.dumps({"status": "FAIL", "reason": failure, "cleanup_attempted": True}))
            return 1
        result["cleanup"] = "owned containers/network/3 volumes removed"
        print(json.dumps(result))
        return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", required=True)
    parser.parse_args()
    raise SystemExit(run())
