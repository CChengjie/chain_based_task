#!/usr/bin/env python3
"""Fixed FND HTTP/database recovery workload inside a passive capture window."""

import argparse
import json
import os
import signal
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlsplit

import fnd_network_probe as capture


HELP_KEYS = (
    "public_request_submission", "anonymous_status_lookup", "staff_triage", "reassignment",
    "bulk_update", "workflow_authoring", "report_creation", "branding_publication",
)


def compose(args, *operation):
    return capture.docker("compose", "--project-name", args.project, "--file", str(Path(args.compose_file).resolve()),
                          *operation, timeout=45)


def bindings(args):
    apps = compose(args, "ps", "-q", args.app_service).splitlines()
    databases = compose(args, "ps", "-q", args.database_service).splitlines()
    if not apps or not databases:
        raise RuntimeError("running application and PostgreSQL containers are required")
    app_documents = json.loads(capture.docker("inspect", *apps))
    database_documents = json.loads(capture.docker("inspect", *databases))
    app_networks = set().union(*(set(item["NetworkSettings"]["Networks"]) for item in app_documents))
    database_networks = set().union(*(set(item["NetworkSettings"]["Networks"]) for item in database_documents))
    shared = app_networks & database_networks
    choices = sorted(shared, key=lambda name: (not name.endswith("_default") and not name.endswith("-default"), name))
    if not choices:
        raise RuntimeError("application and PostgreSQL do not share an observed network")
    selected = choices[0]
    inspected = json.loads(capture.docker("network", "inspect", selected))[0]
    subnets = [item["Subnet"] for item in inspected["IPAM"]["Config"] if item.get("Subnet") and ":" not in item["Subnet"]]
    if len(subnets) != 1:
        raise RuntimeError("one controlled IPv4 subnet is required")
    app_ips = sorted({network["IPAddress"] for document in app_documents
                      for network in document["NetworkSettings"]["Networks"].values() if network.get("IPAddress")})
    database_ips = sorted({network["IPAddress"] for document in database_documents
                           for network in document["NetworkSettings"]["Networks"].values() if network.get("IPAddress")})
    supplied = urlsplit(os.environ.get("FND_PROBE_DATABASE_URL", ""))
    if supplied.scheme not in ("postgres", "postgresql") or not supplied.hostname or not app_ips or not database_ips:
        raise RuntimeError("PostgreSQL deployment bindings are incomplete")
    return {"app_containers": apps, "database_containers": databases, "app_ips": app_ips,
            "database_ips": database_ips, "subnet": subnets[0], "network": selected,
            "database_host": supplied.hostname, "database_port": supplied.port or 5432}


def request(port, path):
    url = "http://127.0.0.1:%d%s" % (port, path)
    try:
        with urllib.request.urlopen(url, timeout=2) as response:
            response.read(1_048_577)
            return response.status
    except urllib.error.HTTPError as error:
        error.close()
        return error.code
    except (OSError, urllib.error.URLError):
        return None


def wait_health(args, expected, deadline, phase, timeline, began):
    last_status = object()
    while time.monotonic() < deadline:
        status = request(args.port, "/healthz")
        if status != last_status:
            timeline.append({"phase": phase, "elapsed": round(time.monotonic() - began, 6), "status": status})
            last_status = status
        if status == expected:
            return True
        time.sleep(0.1)
    return False


def run_window(args):
    selected = bindings(args)
    output_dir = Path(args.output).resolve().parent / (Path(args.output).stem + "-capture")
    started = capture.start_probe(SimpleNamespace(subnet=selected["subnet"], app_ip=selected["app_ips"],
        database_ip=selected["database_ips"], database_port=selected["database_port"],
        database_host=[selected["database_host"]], dns_ip=["127.0.0.11"],
        app_container=selected["app_containers"], output_dir=str(output_dir)))
    began = time.monotonic()
    timeline = []
    receipts = []
    initial_healthy = False
    outage_observed = False
    recovered = False
    database_touched = False
    database_restored = True
    window_error = None
    observed = None
    try:
        initial_healthy = wait_health(args, 200, began + 10, "normal", timeline, began)
        if not initial_healthy:
            raise RuntimeError("normal health could not be observed")
        for language in ("EN", "ES", "VI"):
            for key in HELP_KEYS:
                path = "/api/v1/public/help/%s?language=%s" % (key, language)
                receipts.append({"path": path, "status": request(args.port, path)})
            path = "/api/v1/public/vocabularies?language=" + language
            receipts.append({"path": path, "status": request(args.port, path)})
        database_touched = True
        database_restored = False
        compose(args, "stop", "--timeout", "10", args.database_service)
        outage_observed = wait_health(args, 503, time.monotonic() + 30, "database_stopped", timeline, began)
        compose(args, "start", args.database_service)
        database_restored = True
        # A restarted PostgreSQL container can receive a new address. Only its
        # independently inspected addresses become allowed, never candidate data.
        documents = json.loads(capture.docker("inspect", *selected["database_containers"]))
        current_ips = {network["IPAddress"] for document in documents
                       for network in document["NetworkSettings"]["Networks"].values() if network.get("IPAddress")}
        state_path = Path(started["state_file"])
        state = json.loads(state_path.read_text())
        state["config"]["database_ips"] = sorted(set(state["config"]["database_ips"]) | current_ips)
        state_path.write_text(json.dumps(state, indent=2) + "\n")
        recovered = wait_health(args, 200, time.monotonic() + 120, "database_restarted", timeline, began)
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
        window_error = type(error).__name__
    finally:
        if database_touched and not database_restored:
            try:
                compose(args, "start", args.database_service)
                database_restored = True
            except (RuntimeError, OSError, subprocess.SubprocessError):
                database_restored = False
        observed = capture.stop_probe(SimpleNamespace(state_file=started["state_file"], output=args.output))
    complete = initial_healthy and outage_observed and recovered and database_restored and window_error is None
    observed.update({"probe": "network-window", "deployment_network": selected["network"],
        "normal_window_complete": complete, "database_restored": database_restored,
        "initial_healthy": initial_healthy, "outage_503_observed": outage_observed,
        "recovery_200_observed": recovered, "workload_receipts": receipts, "health_timeline": timeline})
    observed["limitations"].append("Application startup before this capture window is not observed.")
    if not complete and observed["status"] != "FAIL":
        observed["status"] = "PARTIAL"
        observed["passed"] = False
        observed["capture_gaps"].append({"reason": "controlled_normal_and_recovery_window_incomplete"})
    if window_error:
        observed["window_error"] = window_error
    return observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compose-file", required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--app-service", default="application")
    parser.add_argument("--database-service", default="postgresql")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("a valid localhost port is required")
    def interrupted(_signum, _frame):
        raise InterruptedError("controlled capture interrupted")
    signal.signal(signal.SIGTERM, interrupted)
    try:
        result = run_window(args)
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
        result = {"probe": "network-window", "status": "PROBE_ERROR", "passed": False,
                  "probe_error": type(error).__name__}
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
    return 2 if result["status"] in ("PROBE_ERROR", "PARTIAL") else 0


if __name__ == "__main__":
    raise SystemExit(main())
