# DATA implementation and verification checkpoint

Checkpoint: 2026-10-16, after current-source product validation. This records implementation and actual selftests; it does not certify every work-order obligation.

The acceptance source is the supplied DATA work-order and its original integration annex. The reference was rebuilt from the current SYS baseline in `03_DATA-CUMULATIVE/B/customer-system/`, then extended with DATA. B and the work-order were not changed. Historical source slices outside the build are not implementation evidence.

## Current validated delivery

- Product: `ref-answer/customer-system/`
- Tree SHA-256: `0f5a56ccb887699869734963b338cf15ec06963db312d19477a55242576c8eb1` (1,146 files, excluding `__pycache__`).
- Per-file hashes, source archive, commands, results and cleanup: `evaluation/evidence/data-upgrade-20261016T131713+0800/product-validation/record-reuse-product-validation/`.
- Real SMTP results and matching source binding: `evaluation/evidence/data-upgrade-20261016T131713+0800/product-validation/verified-smtp-validation/`.
- Detailed implementation checklist: `customer-system/REQUIREMENT-CHECKLIST.md`.
- The internal checklist and `customer-system/tests/VALIDATION.md` describe the earlier 2026-10-16 06:52:15 UTC checkpoint. Later fixes and their source-bound results are recorded here and in external evidence, not retroactively attributed to that checkpoint.

## Actual current-source validation

| Validation | Observed result | Boundary |
| --- | --- | --- |
| Complete Go/PostgreSQL suite | PASS; 361 tests and subtests, 43.806 seconds. | Three SMTP integration tests explicitly skipped in this PostgreSQL-only group; they were subsequently executed in the separate same-source SMTP group below. Package entries with no tests are not test successes. |
| Related race suite | PASS; 24 tests and subtests, 134.946 seconds; no skips or race reports. | Includes real 10,000-record import followed by paged export (55.82 seconds), failed commit and retry, cross-process reload, cursor persistence, shutdown cancellation, legacy versions and queue persistence. |
| Real City SMTP | PASS; all three integration tests plus three quoted-sender subtests, 1.339 seconds; no skips. | Actual authenticated STARTTLS against isolated City Mailpit, using the supplied certificate with SHA-256 `1d1de800c2ca3ef40f776f22a89ab4d4cd0dc145a8c4473b99275f281db00beb`. Covers accepted SMTP followed by terminal database failure without duplicate delivery. |
| B-to-DATA upgrade and live CLI | PASS; all five checks. | Preserved 8 accounts, 17 SYS records, one session and 15 audit records; preserved changed password, permissions and published content; proved HTTP/CLI visibility, restart/recreation persistence and database outage recovery. |
| Source and resources | Reference and B unchanged during the completed validations; owned resource cleanup succeeded. | Every attempt, including failed and incomplete attempts, remains in evidence. No benchmark score or Contract certification is inferred from product selftests. |

## Implemented surfaces and later corrections

| Work-order area | Current implementation and corrections | Remaining independent validation boundary |
| --- | --- | --- |
| DAL, identity, versions and atomic persistence | Ten required typed models plus persisted legacy `reminder` and `queue` models; stable opaque IDs, creation/update instants and versions; PostgreSQL transaction and advisory lock. Commit comparisons use a separate committed record baseline, advanced only after successful commit or complete database reload. Startup reconciles the typed tables. | Independent observable-by-observable positive and mutation evidence is still required. Operational diagnostic tables retain the separately documented source-audit boundary. |
| Transaction failure and performance | Real regressions proved an acknowledged reminder update could leave the typed table stale. Fixed baseline tracking; deferred PostgreSQL commit failure now preserves state and a successful retry writes both representations and one event. Startup repairs deliberately stale typed rows without changing identity or duplicating events. Unchanged account and immutable event records reuse their validated representations, reducing repeated JSON conversion. | Earlier race timeout failures remain recorded. The final related race suite passes with the original 15-second transaction budget; no product timeout was increased. |
| Public gateway and legacy mutation routes | Generated declarations describe actual mounted FND/SYS/DATA response bodies, nested structures, alternate media and actual errors. Password aliases share the account version. Reminder and existing-UID calendar mutations enforce the same current version. | Documentation regressions do not establish every authorization, identity, outbound or lifetime obligation. |
| Lists, exports and domain events | Shared field/operator typing, stable cursors, five declared collection surfaces, durable events, immutable export snapshots, sorted projections and client-specific rate limits. | Earlier list, integration and CLI development checks and mutants are not certification of the current source. Full same-source external calibration remains pending. |
| Async resident imports | Atomic asynchronous imports up to 10,000 rows; strict format/field validation and convergence. Accepted failed imports preserve their submitted row count in operation state, the public list and the terminal audit, including wrong-model, missing-model and extra-envelope failures. | The earlier bulk development attempt completed the full first export but was deliberately stopped during repeat observation. Its incomplete repeat/restart result remains explicit; final external bulk observation must use the current source. |
| Signed sink and integration clients | Exact-body HMAC, timestamp and replay checks, durable receipts; JWT signature/issuer/audience/expiry/client/scope checks. | Prior City and source-mutation cohorts are development evidence. Current-source grant/source, token-lifetime and outbound observations require their own receipts. |
| CLI, health and shutdown | HTTP and CLI share the committed DAL; readiness synchronization, cancellable work and bounded shutdown remain active. | The earlier listener probe was UNSUPPORTED because its sampling bound was exceeded. The source-specific B upgrade does not replace independent CLI listener/network certification. |

## Evidence history and unresolved acceptance

All evidence is under `evaluation/evidence/data-upgrade-20261016T131713+0800/product-validation/`. Relevant retained diagnostics include `docs-response-regression/`, `red-typed-version-commit/`, `race-bulk-diagnostic-retry/`, `race-performance-attempts.json`, and `import-submitted-count/`. The failed initial SMTP readiness observer and the regression SQL field-name error each have an explicit controller classification; their original logs were not rewritten as successes.

Final independent candidate evaluations, full same-source source-mutation calibration, inherited SYS long-duration expiry groups, complete outbound-attempt monitoring and the per-observable certification gates remain pending at this checkpoint. No active count or official score is claimed here. A passing certified subset cannot establish completion of every applicable MUST.

The original superseded coverage report is preserved byte-for-byte in `evaluation/evidence/data-upgrade-20261016T131713+0800/ref-answer-before/WORK-ORDER-COVERAGE.md`; the preceding implementation checkpoint is retained beside it as `WORK-ORDER-COVERAGE.checkpoint-ce69fc.md`. Their historical scores and source hashes do not describe the current delivery.
