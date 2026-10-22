# IPv4 TCP filtering without dropping rejection evidence

The final v3 draft captures every IP packet except a complete, nonfragmented, ordinary IPv4 TCP packet with a valid IPv4 header, a valid TCP data offset, no SYN flag and a destination other than Docker DNS. A top-level short-packet and cooked packet-type guard preserves parser errors. IPv6, UDP, ICMP, other IP protocols, fragments, TCP SYN and the entire translated-port Docker DNS TCP stream remain captured.

The filter intentionally omits well-formed GRO ACK data even when its captured wire length exceeds 65535. The old snaplen would truncate such otherwise valid payload and produce an artificial observation error. A full-wire parse produces no connection-attempt event, equal to the filtered result. Malformed large packets, large SYN and DNS traffic remain captured; dropped-packet statistics are still strict and unchanged.

The 6,092 optimized-libpcap comparisons across SLL2 and SLL1 have no changed behavior assessment or lost parser rejection. One explicitly reported difference is the legitimate SLL2 GRO snaplen artifact, checked against the complete-wire parser outcome. Tests include all cooked type values 0–255, physical truncation, IPv4 version/IHL/total/data-offset boundaries, fragments, IPv6 extension chains, and segmented DNS TCP using a translated port. SLL1 remains conservative and can capture extra bulk rather than omit observations.

Earlier attempts are preserved: v2's unknown cooked-direction gap, the nested positive-guard filter's libpcap optimizer bulk retention, and an outer guard that attempted an out-of-bounds short-link read before the fallback. The final negative form passes all corresponding regressions.

Reproduce offline with `python3 check_filter.py`. Source and script hashes are in results.json. The source draft is also `/tmp/sys_network_probe_candidate_v3.py`.

Permanent regressions are in ../../tools/test_network_capture_filter.py. They use real optimized libpcap and explicitly skip with a reason if libpcap is unavailable; that skip does not certify capture behavior. The eight tests fail against the existing unfiltered formal runtime (the bulk test has two subtest failures), and pass against the v3 draft. Logs: formal-tests-before.log and formal-tests-draft.log. Docker calibration using the deployed Alpine tcpdump/libpcap is still required before integration. Formal runtime, configuration and product files were not edited here.
