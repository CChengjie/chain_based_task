# Staged publication certification extension

This directory proposes evaluator changes only. It does not change shared runtime, cases, bindings, calibration or product sources, and does not certify any Contract by itself.

## Normative coverage

- SYS 13.1–5: fourteen brand/content/help records, exact five content keys, all ten brand fields, draft/published state and positive integer version, and last-update instants after PATCH, publish and rollback. Two distinct PATCHes are separated by at least 1.1 seconds so second-resolution implementations can expose genuine timestamp progression.
- SYS 13.13: versions are unique and newest first; the exact previously observed version inventory is retained alongside two new publications; publication instants are observed in each actual operation window and publishers match the authenticated account.
- SYS 13.32 and 8.3, inherited FND 6.1: all listed administration operations and content collection deny each nonadministrator role category with HTTP 403 and `error=FORBIDDEN`, preserve records, and include `error`, `message` and `retryable`. Empty message and true retryable remain allowed because these clauses do not fix their values.

## Timestamp observation

HTTP Date represents [D, D+1), not D+0.5. The probe derives the possible clock offset interval from the host request start/end, and allows a stored instant to be truncated to seconds. No-Date responses use the host operation window. An explicit Date more than five minutes away creates an observation gap rather than product PASS. The exact cross-second valid observation that failed the earlier probe has a regression test, with before/after logs preserved in staged-v2.

## Evidence and integration

The staged-v2 Docker calibration validates the new fields, update times, error envelopes and authority checks. The staged-v3 calibration adds complete older-history inventory observations. Keep both archives; their executed probes and each per-variant result are hash-bound. Earlier deliberately interrupted calibration is preserved and is not a final positive.

`integration-files/` contains proposed runtime/tools files with staging-only import paths removed. They must be merged only after the parent quick evaluation finishes. Preserve any concurrent CLI option fixes in shared runtime. Then regenerate publication cases from the final successful v3 positive receipts and execute the current shared candidate evaluator. Only after every current assertion passes may the proposed certifier assemble evidence. The certifier now requires detection for every named core fault, including all required timestamp/history/authority mutations.

Full candidate evaluation and prerequisite closure remain mandatory. This extension cannot claim whole SYS compliance.
