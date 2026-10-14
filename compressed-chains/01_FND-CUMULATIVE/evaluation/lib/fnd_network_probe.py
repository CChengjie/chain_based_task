#!/usr/bin/env python3
"""Passive, metadata-only Docker network observation over an explicit test window."""

import argparse
import hashlib
import ipaddress
import json
import os
import re
import signal
import struct
import subprocess
import tempfile
import threading
import time
import uuid
from pathlib import Path

EMIT_LOCK = threading.Lock()


def docker(*args, timeout=30, input_text=None):
    result = subprocess.run(["docker", *args], input=input_text, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    if result.returncode:
        raise RuntimeError("Docker operation failed (exit %d)" % result.returncode)
    return result.stdout.strip()


def emit(event):
    with EMIT_LOCK:
        print(json.dumps(event, separators=(",", ":")), flush=True)


def read_exact(stream, size):
    value = b""
    while len(value) < size:
        part = stream.read(size - len(value))
        if not part:
            return None if not value else value
        value += part
    return value


def pcap_packets(stream):
    header = read_exact(stream, 24)
    if header is None or len(header) != 24:
        raise ValueError("missing pcap header")
    magic = header[:4]
    endian = "<" if magic in (b"\xd4\xc3\xb2\xa1", b"\x4d\x3c\xb2\xa1") else ">"
    if magic not in (b"\xd4\xc3\xb2\xa1", b"\xa1\xb2\xc3\xd4", b"\x4d\x3c\xb2\xa1", b"\xa1\xb2\x3c\x4d"):
        raise ValueError("unsupported pcap encoding")
    scale = 1_000_000_000 if magic in (b"\x4d\x3c\xb2\xa1", b"\xa1\xb2\x3c\x4d") else 1_000_000
    link_type = struct.unpack(endian + "I", header[20:24])[0]
    while True:
        record = read_exact(stream, 16)
        if record is None:
            return
        if len(record) != 16:
            raise ValueError("truncated pcap record")
        seconds, fraction, captured, original = struct.unpack(endian + "IIII", record)
        if captured > 65535:
            raise ValueError("unexpected capture size")
        packet = read_exact(stream, captured)
        if packet is None or len(packet) != captured:
            raise ValueError("truncated pcap packet")
        yield seconds + fraction / scale, link_type, packet, original


def decode_packet(link_type, packet):
    if link_type == 276:  # Linux cooked v2, used by tcpdump -i any.
        offset, ether_type = 20, struct.unpack("!H", packet[:2])[0]
    elif link_type == 113:
        offset, ether_type = 16, struct.unpack("!H", packet[14:16])[0]
    elif link_type == 1:
        offset, ether_type = 14, struct.unpack("!H", packet[12:14])[0]
    elif link_type == 101:
        offset, ether_type = 0, 0x0800 if packet[0] >> 4 == 4 else 0x86DD
    else:
        raise ValueError("unsupported capture link type")
    if ether_type not in (0x0800, 0x86DD):
        return None
    network = packet[offset:]
    if ether_type == 0x0800:
        if len(network) < 20 or network[0] >> 4 != 4:
            raise ValueError("invalid IPv4 packet")
        length = (network[0] & 15) * 4
        if length < 20 or len(network) < length:
            raise ValueError("truncated IPv4 header")
        if struct.unpack("!H", network[6:8])[0] & 0x1FFF:
            raise ValueError("noninitial IPv4 fragment")
        protocol = network[9]
        source_ip = str(ipaddress.IPv4Address(network[12:16]))
        destination_ip = str(ipaddress.IPv4Address(network[16:20]))
    else:
        if len(network) < 40 or network[0] >> 4 != 6:
            raise ValueError("invalid IPv6 packet")
        length, protocol = 40, network[6]
        source_ip = str(ipaddress.IPv6Address(network[8:24]))
        destination_ip = str(ipaddress.IPv6Address(network[24:40]))
        if protocol not in (6, 17):
            raise ValueError("unhandled IPv6 extension header")
    transport = network[length:]
    if protocol not in (6, 17) or len(transport) < 8:
        return None
    source_port, destination_port = struct.unpack("!HH", transport[:4])
    event = {"source_ip": source_ip, "destination_ip": destination_ip,
             "source_port": source_port, "destination_port": destination_port,
             "protocol": "tcp" if protocol == 6 else "udp"}
    if protocol == 6:
        if len(transport) < 20:
            raise ValueError("truncated TCP header")
        event["tcp_flags"] = transport[13]
        payload_offset = (transport[12] >> 4) * 4
    else:
        payload_offset = 8
    return event, transport[payload_offset:]


def dns_name(message, offset, depth=0):
    if depth > 16:
        raise ValueError("DNS compression cycle")
    labels = []
    while True:
        if offset >= len(message):
            raise ValueError("truncated DNS name")
        size = message[offset]
        offset += 1
        if size == 0:
            return ".".join(labels).lower(), offset
        if size & 0xC0 == 0xC0:
            if offset >= len(message):
                raise ValueError("truncated DNS pointer")
            name, _ = dns_name(message, ((size & 63) << 8) | message[offset], depth + 1)
            labels.append(name)
            return ".".join(labels).lower(), offset + 1
        if size > 63 or offset + size > len(message):
            raise ValueError("invalid DNS label")
        labels.append(message[offset:offset + size].decode("ascii"))
        offset += size


def dns_questions(payload):
    if len(payload) < 12:
        raise ValueError("truncated DNS message")
    _, flags, count, _, _, _ = struct.unpack("!HHHHHH", payload[:12])
    if flags & 0x8000:
        return []  # Replies do not initiate a lookup.
    if not 1 <= count <= 8:
        raise ValueError("unexpected DNS question count")
    offset = 12
    questions = []
    for _ in range(count):
        name, offset = dns_name(payload, offset)
        if offset + 4 > len(payload):
            raise ValueError("truncated DNS question")
        kind, query_class = struct.unpack("!HH", payload[offset:offset + 4])
        questions.append((name.rstrip("."), kind, query_class))
        offset += 4
    return questions


def observer():
    config = json.loads(os.environ["FND_CAPTURE_CONFIG"])
    processes = []
    threads = []
    stopping = threading.Event()

    def stop(_signum=None, _frame=None):
        stopping.set()
        for process in processes:
            if process.poll() is None:
                process.send_signal(signal.SIGINT)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    def stderr_reader(process, capture):
        for raw in process.stderr:
            line = raw.decode("ascii", errors="replace").strip()
            if "listening on" in line:
                emit({"event": "capture_ready", "capture": capture})
            match = re.match(r"(\d+) packets? (captured|received by filter|dropped by kernel)", line)
            if match:
                emit({"event": "capture_stat", "capture": capture, "stat": match[2], "count": int(match[1])})

    def packet_reader(process, capture):
        try:
            for stamp, link_type, raw, original in pcap_packets(process.stdout):
                try:
                    decoded = decode_packet(link_type, raw)
                    if decoded is None:
                        emit({"event": "capture_gap", "capture": capture, "reason": "unhandled_network_protocol"})
                        continue
                    metadata, payload = decoded
                    metadata.update({"event": "traffic" if capture == "traffic" else "dns", "timestamp": stamp})
                    if config.get("app_container"):
                        metadata["app_namespace"] = config["app_container"]
                    if capture == "dns":
                        if metadata["protocol"] == "tcp":
                            if not payload:
                                continue
                            if len(payload) < 2 or len(payload) - 2 < struct.unpack("!H", payload[:2])[0]:
                                raise ValueError("segmented TCP DNS query")
                            payload = payload[2:]
                        questions = dns_questions(payload)
                        if not questions:
                            continue
                        metadata["questions"] = [{
                            "name_sha256": hashlib.sha256(name.encode("ascii")).hexdigest(),
                            "database_name_match": name in config["database_hosts"],
                            "query_type": kind, "query_class": query_class,
                        } for name, kind, query_class in questions]
                    else:
                        # No TCP or UDP payload is ever emitted, including for failed SYNs.
                        if metadata["protocol"] == "tcp" and metadata["tcp_flags"] & 0x12 != 0x02:
                            continue
                    emit(metadata)
                except (ValueError, UnicodeError, IndexError, struct.error):
                    emit({"event": "capture_gap", "capture": capture, "reason": "packet_or_dns_decode_failed"})
        except (ValueError, OSError):
            emit({"event": "capture_error", "capture": capture, "reason": "pcap_stream_failed"})

    if config["mode"] == "host":
        source = " or ".join("src host " + address for address in config["app_ips"])
        packet_filter = "(%s) and ((tcp[13] & 18 = 2) or udp)" % source
        captures = [("traffic", packet_filter, "128")]
    else:
        resolvers = " or ".join("dst host " + address for address in config["dns_ips"])
        owned_source = " or ".join("src host " + address for address in config["app_ips"] + ["127.0.0.1", "::1"])
        captures = [("traffic", "(%s) and ((tcp[13] & 18 = 2) or (ip6 and tcp) or udp)" % owned_source, "128"),
                    ("dns", "(udp or tcp) and (dst port 53 or (%s))" % resolvers, "512")]
    for capture, packet_filter, snap_length in captures:
        command = ["tcpdump", "-i", "any", "--immediate-mode", "-n", "-U", "-w", "-", "-s", snap_length]
        # Loopback is reported as incoming on some Linux cooked captures; source
        # addresses select application traffic instead of dropping it with -Q out.
        process = subprocess.Popen([*command, packet_filter],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        processes.append(process)
        for target in (stderr_reader, packet_reader):
            thread = threading.Thread(target=target, args=(process, capture), daemon=True)
            thread.start()
            threads.append(thread)
    while not stopping.wait(0.1):
        if any(process.poll() is not None for process in processes):
            emit({"event": "capture_error", "reason": "tcpdump_exited_before_stop"})
            stop()
    for process in processes:
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            emit({"event": "capture_error", "reason": "tcpdump_did_not_stop"})
            process.kill()
    for thread in threads:
        thread.join(timeout=2)
    emit({"event": "capture_finished"})
    return 0


def observer_image():
    source = Path(__file__).read_bytes()
    image = "fnd-passive-network-observer:" + hashlib.sha256(source).hexdigest()[:12]
    try:
        docker("image", "inspect", image)
        return image
    except RuntimeError:
        pass
    with tempfile.TemporaryDirectory(prefix="fnd-network-observer-") as directory:
        root = Path(directory)
        (root / "fnd_network_probe.py").write_bytes(source)
        (root / "Dockerfile").write_text("FROM alpine:3.21\nRUN apk add --no-cache python3 tcpdump\nCOPY fnd_network_probe.py /observer.py\nENTRYPOINT [\"python3\",\"/observer.py\",\"observe\"]\n")
        docker("build", "--tag", image, str(root), timeout=180)
    return image


def start_probe(args):
    subnet = ipaddress.IPv4Network(args.subnet, strict=False)
    app_ips = sorted({str(ipaddress.IPv4Address(value)) for value in args.app_ip})
    database_ips = sorted({str(ipaddress.IPv4Address(value)) for value in args.database_ip})
    dns_ips = sorted({str(ipaddress.IPv4Address(value)) for value in args.dns_ip})
    names = sorted({value.lower().rstrip(".") for value in args.database_host})
    if any(not re.fullmatch(r"[a-z0-9_][a-z0-9_.-]{0,252}", name) for name in names):
        raise ValueError("invalid database hostname")
    covered_ips = set()
    namespace_ipv4 = set()
    ipv6_present = False
    namespaces = []
    for container in args.app_container:
        document = json.loads(docker("inspect", container))[0]
        if not document["State"]["Running"]:
            raise RuntimeError("application namespace is not running")
        for network in document["NetworkSettings"]["Networks"].values():
            if network.get("IPAddress"):
                namespace_ipv4.add(network["IPAddress"])
            if network.get("IPAddress") in app_ips:
                covered_ips.add(network["IPAddress"])
            ipv6_present |= bool(network.get("GlobalIPv6Address"))
        namespaces.append(document["Id"])
    if namespaces and not set(app_ips).issubset(namespace_ipv4):
        raise ValueError("supplied application IP is not owned by an inspected application namespace")
    config = {"subnet": str(subnet), "app_ips": app_ips, "database_ips": database_ips,
              "database_port": args.database_port, "database_hosts": names, "dns_ips": dns_ips}
    image = observer_image()
    observers = []
    try:
        modes = [("host", None)] + [("namespace-dns", container) for container in namespaces]
        for mode, app_container in modes:
            name = "fnd-network-observer-" + uuid.uuid4().hex[:16]
            runtime = dict(config, mode=mode, app_container=app_container)
            docker("run", "-d", "--name", name, "--network", "host" if mode == "host" else "container:" + app_container,
                   "--cap-add", "NET_RAW", "--cap-add", "NET_ADMIN", "--read-only", "--tmpfs", "/tmp",
                   "-e", "FND_CAPTURE_CONFIG=" + json.dumps(runtime), image)
            observers.append({"container": name, "mode": mode, "app_container": app_container})
            deadline = time.monotonic() + 10
            expected_captures = 1 if mode == "host" else 2
            while docker("logs", name).count('"event":"capture_ready"') < expected_captures:
                if time.monotonic() >= deadline:
                    raise RuntimeError("passive capture did not become ready")
                time.sleep(0.05)
        result = {"schema": "fnd-network-observer-v1", "started_at": time.time(), "config": config,
                  "observers": observers, "dns_namespace_coverage": set(app_ips).issubset(covered_ips),
                  "ipv6_absence_checked": set(app_ips).issubset(covered_ips) and not ipv6_present,
                  "namespace_traffic_coverage": set(app_ips).issubset(covered_ips),
                  "application_address_coverage": bool(namespaces) and namespace_ipv4.issubset(app_ips)}
        path = Path(args.output_dir) / "network-observer-state.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result, indent=2) + "\n")
        return {"state_file": str(path.resolve()), "observer_count": len(observers),
                "dns_namespace_coverage": result["dns_namespace_coverage"], "capture_ready": True}
    except Exception:
        for item in observers:
            subprocess.run(["docker", "rm", "-f", item["container"]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        raise


def assess_events(state, events):
    config = state["config"]
    violations = []
    gaps = []
    outbound = []
    dns = []
    decoded_dns_flows = {(event.get("app_namespace"), event.get("source_ip"), event.get("source_port"), event.get("destination_ip"), event.get("destination_port"), event.get("protocol"))
                         for event in events if event.get("event") == "dns"}
    for event in events:
        kind = event.get("event")
        if kind in ("capture_gap", "capture_error"):
            gaps.append(event)
        elif kind == "capture_stat" and event.get("stat") == "dropped by kernel" and event.get("count"):
            gaps.append(event)
        elif kind == "traffic":
            if event["source_ip"] not in config["app_ips"] and not event.get("app_namespace"):
                continue
            if event.get("app_namespace") and event["source_ip"] in config["dns_ips"]:
                continue  # Embedded resolver replies are not application attempts.
            outbound.append(event)
            destination = event["destination_ip"]
            port = event["destination_port"]
            database = event["protocol"] == "tcp" and destination in config["database_ips"] and port == config["database_port"]
            flow = (event.get("app_namespace"), event["source_ip"], event["source_port"], destination, port, event["protocol"])
            matched_dns = flow in decoded_dns_flows or (not event.get("app_namespace") and any(flow[1:] == known[1:] for known in decoded_dns_flows))
            resolver = destination in config["dns_ips"] and (port == 53 or matched_dns)
            if resolver and not matched_dns:
                gaps.append({"event": "capture_gap", "reason": "DNS_attempt_without_decoded_question", "observer": event.get("observer")})
            if not database and not resolver:
                violations.append(dict(event, violation="non_database_connection_attempt"))
        elif kind == "dns":
            dns.append(event)
            if event["destination_ip"] not in config["dns_ips"]:
                violations.append(dict(event, violation="unapproved_dns_resolver"))
            if any(not question["database_name_match"] or question["query_type"] not in (1, 28) or question["query_class"] != 1 for question in event["questions"]):
                violations.append(dict(event, violation="non_database_dns_lookup"))
    for item in state["observers"]:
        own = [event for event in events if event.get("observer") == item["container"]]
        if not any(event.get("event") == "capture_ready" for event in own) or not any(event.get("event") == "capture_finished" for event in own):
            gaps.append({"event": "capture_gap", "reason": "observer_window_incomplete", "observer": item["container"]})
        if not any(event.get("event") == "capture_stat" and event.get("stat") == "dropped by kernel" for event in own):
            gaps.append({"event": "capture_gap", "reason": "capture_drop_counter_unavailable", "observer": item["container"]})
        for capture in ("traffic",) if item["mode"] == "host" else ("traffic", "dns"):
            counters = {event["stat"]: event["count"] for event in own if event.get("event") == "capture_stat" and event.get("capture") == capture}
            if counters.get("received by filter", 0) and not counters.get("captured", 0):
                gaps.append({"event": "capture_gap", "reason": "packets_received_but_not_delivered", "capture": capture, "observer": item["container"]})
    if not state["dns_namespace_coverage"]:
        gaps.append({"event": "capture_gap", "reason": "application_loopback_dns_not_fully_observed"})
    if not state.get("namespace_traffic_coverage"):
        gaps.append({"event": "capture_gap", "reason": "application_loopback_and_IPv6_not_fully_observed"})
    if not state.get("application_address_coverage"):
        gaps.append({"event": "capture_gap", "reason": "application_network_addresses_not_fully_supplied"})
    if not state.get("ipv6_absence_checked"):
        gaps.append({"event": "capture_gap", "reason": "global_IPv6_coverage_not_established"})
    return {"probe": "passive-network", "started_at": state["started_at"], "completed_at": time.time(),
            "outbound_attempt_count": len(outbound), "dns_question_packet_count": len(dns),
            "violations": violations, "capture_gaps": gaps,
            "status": "FAIL" if violations else "PARTIAL" if gaps else "OBSERVED_WINDOW_PASS",
            "passed": not violations and not gaps, "metadata_events": events,
            "limitations": ["Result covers this capture window and explicitly supplied application addresses/namespaces only.",
                            "No packet payload or DNS question text is persisted; DNS names are checked in memory and hashed.",
                            "Segmented TCP DNS, IPv6 extension headers and undecodable packets produce PARTIAL coverage, not PASS."]}


def stop_probe(args):
    state = json.loads(Path(args.state_file).read_text())
    if state.get("schema") != "fnd-network-observer-v1" or any(not re.fullmatch(r"fnd-network-observer-[0-9a-f]{16}", item["container"]) for item in state["observers"]):
        raise ValueError("invalid evaluator-owned observer state")
    events = []
    for item in state["observers"]:
        container = item["container"]
        try:
            docker("kill", "--signal", "TERM", container)
            docker("wait", container, timeout=10)
            for line in docker("logs", container).splitlines():
                event = json.loads(line)
                event["observer"] = container
                events.append(event)
        except (RuntimeError, ValueError, subprocess.SubprocessError):
            events.append({"event": "capture_error", "reason": "observer_stop_or_read_failed", "observer": container})
        finally:
            subprocess.run(["docker", "rm", "-f", container], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for item in state["observers"]:
        if item.get("app_container"):
            try:
                running = json.loads(docker("inspect", item["app_container"]))[0]["State"]["Running"]
            except (RuntimeError, ValueError):
                running = False
            if not running:
                events.append({"event": "capture_gap", "reason": "application_namespace_stopped_or_replaced", "observer": item["container"]})
    return assess_events(state, events)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("observe", help=argparse.SUPPRESS)
    start = commands.add_parser("start")
    start.add_argument("--subnet", required=True)
    start.add_argument("--app-ip", action="append", required=True)
    start.add_argument("--database-ip", action="append", required=True)
    start.add_argument("--database-port", type=int, default=5432)
    start.add_argument("--database-host", action="append", required=True)
    start.add_argument("--dns-ip", action="append", default=["127.0.0.11"])
    start.add_argument("--app-container", action="append", default=[])
    start.add_argument("--output-dir", required=True)
    stop = commands.add_parser("stop")
    stop.add_argument("--state-file", required=True)
    stop.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.command == "observe":
        return observer()
    try:
        result = start_probe(args) if args.command == "start" else stop_probe(args)
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError):
        result = {"probe": "passive-network", "status": "PROBE_ERROR", "passed": False}
    if args.command == "stop":
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
    return 2 if result.get("status") == "PROBE_ERROR" else 0


if __name__ == "__main__":
    raise SystemExit(main())
