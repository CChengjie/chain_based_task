# Passive network probe calibration — 2026-10-14

This is evaluator-probe calibration, not proof of reference compliance. Candidate observation must still execute the startup, normal-request and database-recovery window.

## Reproduced defects

- Actual Docker DNS requests to `127.0.0.11` were captured after DNAT at a random destination port. The former port-53-only classifier rejected allowed PostgreSQL DNS.
- The former TCP/UDP capture filter missed ICMP and other IP protocols. Source-address filtering could silently discard a newly assigned IPv6 address.
- Cooked loopback packets use HOST direction even for application-originated DNS. Ordinary incoming traffic and resolver replies must be excluded using packet direction and transport context.
- Immediate capture with the default large snapshot and small packet buffer dropped packets during a short local burst. Full IP snapshots of 65,535 bytes and a 16 MiB packet buffer eliminated drops in all six controlled variants. Missing or nonzero drop statistics remain an infrastructure error.

## Validation

`python3 -m unittest discover -s evaluation/tools -p test_network_probe.py`: 10 tests pass. Before repair, 6 failed and 1 raised an unsupported-IPv6 error. The suite includes split TCP DNS, translated UDP DNS, forbidden DNS redaction, IPv6 extension headers, unknown IPv6 source, ICMP initiation, invalid fragments and truncation.

`python3 evaluation/tools/calibrate_network_probe.py --output evaluation/review/network-probe-calibration-20261014.json`: real isolated Docker variants give allowed DNS + PostgreSQL `PASS`; forbidden TCP, UDP, ICMP, IPv6 and DNS each give `FAIL`. Connection attempts remain visible when the destination rejects the connection; no firewall result is used as proof. Every variant was checked for zero kernel drops by `finish`.

All calibration Compose projects, networks and volumes were removed. Raw pcaps remained in private temporary directories and were deleted. Candidate containers mount only the gate directory, never the capture directory. Public forbidden DNS observations contain a SHA-256 digest, not the queried label.

## Observation boundaries

Only an observer with Linux cooked direction metadata is supported. Truncated/fragmented packets, unsupported encapsulation, DNS reassembly gaps, observer exit, capture drops and an application restart without observer reattachment are explicit probe errors. They cannot produce product PASS. Replies to existing inbound TCP requests, resolver replies and kernel ICMP/IPv6 link-control messages are excluded from initiating-connection checks. Application restarts must open a separately attached observation window; the original namespace cannot certify later traffic.
