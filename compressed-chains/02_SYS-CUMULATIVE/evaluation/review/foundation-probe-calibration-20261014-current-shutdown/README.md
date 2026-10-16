# Current shutdown probe calibration — 2026-10-14

The current `evaluation/runtime/sys_foundation_probe.py` was run against two
freshly recreated, isolated deployments. The exact executed source and SHA-256
are included. Positive and negative image IDs are recorded in the adjacent
files; these are the retained images from the original foundation calibration,
not a claim to represent subsequent combined reference changes.

- Positive: all five shutdown checks passed. An actual preference update reached
  a PostgreSQL lock wait before SIGTERM; after releasing the lock the request
  completed, and new connections were refused. A sustained database lock also
  exited within the ten-second budget.
- Negative: the same probe rejected `graceful.inflight_request_completed` when
  the source mutant immediately closed HTTP connections on SIGTERM. The other
  four shutdown checks passed. This is a two-fault reference mutant (the second
  fault regenerates seeded account identifiers); its source hashes and original
  calibration are in `../foundation-probe-calibration-20261014/`.

The shell helper returns a JSON observation even for product failure; the
`status` and individual checks, not its shell exit code, determine the result.
This confirms the shutdown behavior's positive/negative sensitivity. It does
not certify all persistence cases, an alternative complete implementation, or
any of the long-duration token/session requirements.
