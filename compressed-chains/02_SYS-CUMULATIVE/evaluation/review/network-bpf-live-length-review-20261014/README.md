# Linux live length correction

Draft: `executed-candidate.py`; SHA-256 `0af60ff0bbe48ebb14b029d98af67267e900d5043d811205ba85f049381eb0d2`. Formal runtime is owned by the parent task.

The previous filter added 20 to IPv4 total length when comparing BPF len. The parent's independent live experiment in `../network-live-cooked-length-20261014/` proved that Linux kernel cooked capture BPF len excludes the synthetic SLL2 header, while exported PCAP original length includes it. Valid GRO records have IPv4 total 65535 and exported PCAP original 65555; this is not a malformed product packet.

The revised filter uses network-only length guards, and capture explicitly requires `-y LINUX_SLL2`. It preserves malformed/truncated IPv4/TCP, unknown SLL2 packet direction, fragments, IPv6, non-TCP, SYN, and Docker DNS packets. Only valid established IPv4 TCP without SYN outside Docker DNS is omitted. The existing parser can still read SLL1, but this live filter does not claim to support SLL1. Initial dual-DLT simulation failures are retained in `attempt-initial-sll1-results.json`.

- `results.json`: 3,048 SLL2 comparisons using macOS libpcap optimized compiler, simulated Linux network-only BPF len, and original production packets()/assess(); PASS, no unexpected differences.
- `alpine-results.json`: same 3,048 comparisons using the actual Alpine probe image tcpdump compiler; PASS. This isolates compiler behavior from live kernel length behavior.
- Both reports explicitly retain one exception for the old 65535-snaplen artifact on a valid GRO ordinary ACK; the full packet's original parser result equals the filtered result.
- `live-results.json`: controlled real Docker 1 MiB loopback transfer; 4 captured packets, 6 received by filter, 0 kernel drops; IPv4 records are only SYN/SYN-ACK. The receipt binds the final draft and experiment hashes; earlier equivalent-filter runs are retained separately. Raw packets removed; resources cleaned.
- `formal-tests-draft.log`: 9 permanent regression tests passed against this draft. Tests simulate live BPF len while keeping complete cooked bytes; an explicit counterexample proves ordinary offline length is not equivalent. A mock attach test verifies explicit SLL2 selection.

A complete seven-scenario real Docker calibration and final runtime integration remain the parent task's responsibility. These results do not independently certify the network Contract.
