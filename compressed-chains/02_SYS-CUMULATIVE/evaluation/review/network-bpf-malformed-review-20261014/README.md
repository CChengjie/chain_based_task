# IPv4 TCP capture filter differential review

The initial proposed filter removed valid established IPv4 TCP data, but also hid malformed non-SYN IPv4 TCP packets that the original parser rejected. In-memory libpcap observations found this for TCP offsets below 20 bytes, an eight-byte TCP segment, IPv4 total length below its header, and IHL below five. This concealed an observation error, not an existing product-FAIL event.

`executed-candidate.py` preserves those rejection paths with bounded length/header guards before retaining IPv4 fragments, non-TCP, SYN and complete Docker DNS streams. It retains every IPv6 packet. `len > 65535` retains the original snaplen truncation error. Linux cooked v2 headers are 20 bytes; SLL1 is deliberately conservative (extra captures) and may not receive the bulk reduction.

`check_filter.py` compiles the original and proposed filters through the system libpcap with optimization enabled, applies both to the same packets, then runs the actual archived original `packets()` and `assess()` over captures. 5,574 SLL1/SLL2 comparisons passed with no changed assessment or parser error. The 48 named cases include TCP options, malformed/truncated headers, IPv4 fragments, IPv6 extensions/fragments, Docker DNS TCP using a translated non-53 port and segmented DNS payload, plus normal bulk ACK traffic. Valid SLL2 bulk is filtered out.

Reproduce with `python3 check_filter.py` from this directory (Python 3 and libpcap required). This experiment performs no Docker operations or file writes; it prints a JSON report. Source snapshots and hashes bind the result. The draft was also saved at `/tmp/sys_network_probe_candidate_v2.py`.

This offline result does not replace real capture/drop and forbidden-traffic calibration. The root task will perform those tests before changing the formal runtime. No formal runtime, config, DAG or product file was changed by this review.
