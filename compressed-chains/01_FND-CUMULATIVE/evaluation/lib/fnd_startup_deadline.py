#!/usr/bin/env python3
"""Observe initial public health within 120 seconds of Docker application launch."""

import argparse
import datetime
import json
import re
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path


DEADLINE_SECONDS = 120


def docker_json(*arguments):
    result = subprocess.run(["docker", *arguments], text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=10)
    if result.returncode:
        raise RuntimeError("Docker inspection failed")
    return json.loads(result.stdout)


def timestamp(value):
    normalized = re.sub(r"(\.\d{6})\d+", r"\1", value.replace("Z", "+00:00"))
    parsed = datetime.datetime.fromisoformat(normalized)
    if parsed.tzinfo is None or parsed.year < 2000:
        raise ValueError("Docker launch timestamp is unknown")
    return parsed.timestamp()


def health_status(port, timeout):
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/healthz" % port, timeout=timeout) as response:
            return response.status
    except urllib.error.HTTPError as error:
        error.close()
        return error.code
    except (OSError, urllib.error.URLError):
        return None


def empty_fixture(args, started_at):
    receipt = json.loads(Path(args.receipt).read_text())
    if (not receipt.get("project") or receipt.get("volume_absent_before_launch") is not True
            or not receipt.get("fresh_volume")
            or not 0 < receipt.get("volume_checked_at", 0) <= receipt.get("launch_requested_at", 0) <= started_at + 1):
        raise RuntimeError("initial empty database receipt is missing or out of order")
    database = docker_json("inspect", args.database_container)[0]
    if database.get("Config", {}).get("Labels", {}).get("com.docker.compose.project") != receipt["project"]:
        raise RuntimeError("empty database fixture does not belong to this evaluation project")
    volume = receipt["fresh_volume"]
    if not any(mount.get("Type") == "volume" and mount.get("Name") == volume for mount in database.get("Mounts", [])):
        raise RuntimeError("initial PostgreSQL volume binding cannot be verified")
    inspected = docker_json("volume", "inspect", volume)[0]
    if (not volume.startswith(receipt["project"] + "_")
            or inspected.get("Labels", {}).get("com.docker.compose.project") != receipt["project"]
            or timestamp(inspected["CreatedAt"]) < receipt["volume_checked_at"] - 1):
        raise RuntimeError("initial PostgreSQL volume is not fresh for this launch")
    return dict({key: receipt[key] for key in ("project", "fresh_volume", "volume_absent_before_launch",
                                              "volume_checked_at", "launch_requested_at")},
                database_container=database["Id"])


def observe(args):
    receipt = json.loads(Path(args.receipt).read_text())
    application = docker_json("inspect", args.app_container)[0]
    state = application["State"]
    started_at = timestamp(state["StartedAt"])
    now = time.time()
    if application.get("Config", {}).get("Labels", {}).get("com.docker.compose.project") != receipt.get("project"):
        raise RuntimeError("application is not bound to the evaluation project")
    if (application.get("RestartCount", 0) != 0 or started_at < receipt.get("launch_requested_at", 0) - 1
            or started_at > now + 1 or now - started_at >= DEADLINE_SECONDS):
        raise RuntimeError("initial launch is unknown, restarted, or timer started after its deadline")
    fixture = empty_fixture(args, started_at)
    observed_at = time.time()
    observed_monotonic = time.monotonic()
    elapsed_before_observation = observed_at - started_at
    if elapsed_before_observation >= DEADLINE_SECONDS:
        raise RuntimeError("timer started after the initial launch deadline")
    deadline = observed_monotonic + DEADLINE_SECONDS - elapsed_before_observation
    timeline = []
    healthy_elapsed = None
    healthy_at = None
    while time.monotonic() < deadline:
        status = health_status(args.port, min(0.5, max(0.001, deadline - time.monotonic())))
        elapsed = elapsed_before_observation + time.monotonic() - observed_monotonic
        if not timeline or timeline[-1]["http_status"] != status:
            timeline.append({"elapsed": round(elapsed, 6), "http_status": status})
        if status == 200 and elapsed <= DEADLINE_SECONDS:
            healthy_elapsed = elapsed
            healthy_at = started_at + elapsed
            break
        time.sleep(min(0.1, max(0, deadline - time.monotonic())))
    final = docker_json("inspect", args.app_container)[0]
    if final["State"]["StartedAt"] != state["StartedAt"] or final.get("RestartCount", 0) != 0:
        raise RuntimeError("application launch generation changed during observation")
    within = healthy_elapsed is not None
    return {"probe": "initial-startup-deadline", "status": "PASS" if within else "FAIL",
            "passed": within, "within120": within, "within_deadline": within,
            "healthy_elapsed": round(healthy_elapsed, 6) if within else None,
            "deadline_seconds": DEADLINE_SECONDS, "application_container": application["Id"],
            "times": {"launch_requested_at": receipt["launch_requested_at"], "docker_started_at": started_at,
                      "observation_started_at": observed_at, "deadline_at": started_at + DEADLINE_SECONDS,
                      "healthy_observed_at": healthy_at},
            "initial_empty_database": fixture, "health_timeline": timeline}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app-container", required=True)
    parser.add_argument("--database-container", required=True)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--receipt", required=True)
    parser.add_argument("--deadline", type=int, choices=[120], default=120)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("a valid localhost port is required")
    try:
        result = observe(args)
    except (RuntimeError, ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as error:
        result = {"probe": "initial-startup-deadline", "status": "PROBE_ERROR", "passed": False,
                  "probe_error": type(error).__name__}
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
    return 2 if result["status"] == "PROBE_ERROR" else 0


if __name__ == "__main__":
    raise SystemExit(main())
