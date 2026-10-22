# DATA product validation (2026-10-16)

Evidence checkpoint: **2026-10-16 06:52:15 UTC**. Statements about completed, pending, or unverified work below describe this checkpoint only. Later results are recorded in the external evaluation evidence ledger with their own source bindings; this frozen delivery document is not updated to accumulate scores.

The product is derived from the current 03 B tree, which carries the accepted SYS
reference. Earlier SYS reports are historical evidence only. The old 03 reference
was archived by the parent task before replacement.

Executed so far:

- Ordinary `go test ./... -timeout 120s -count=1` with a dedicated PostgreSQL 16
  database: PASS (14.003 seconds). Tests create unique schemas and clean them up.
- Regression tests first exposed missing DATA models, missing resource versions,
  unchecked legacy permission mutations, process-local snapshots overwriting each
  other, and incomplete filter escaping. Each was then made to pass after a
  corresponding implementation fix.
- New tests exercise atomic rollback of business records and domain events,
  stable record identity/time/revision, resumed event cursors, import convergence
  and first-invalid document order, signed sink replay, export snapshot fields,
  cross-client cursor rejection, inclusive time filters and per-client rate limits.
- Default source image and unchanged B source image built successfully. Builds use
  only their respective delivery trees.
- One race attempt exposed startup provisioning sharing an overly short database
  operation timeout; the startup transaction now has a cancellable 60-second
  budget. That failed attempt is not a passing race result. The initial ordinary request commit timeout was 3 seconds; the maximum-size
  DATA import validation below motivated a separate cancellable 15-second budget.

Final executed results:

- Full `go test ./... -race -timeout 180s -count=1` against isolated PostgreSQL:
  PASS (83.860 seconds), then PASS again with the final documentation changes
  (82.309 seconds), no data race reported. The final stdout/stderr is preserved in
  the parent evaluation evidence directory as product-validation/go-race-final.log.
- `tests/data_upgrade.py`: PASS for original B business record preservation,
  changed password/account authority/published content, live CLI import visible
  to HTTP and HTTP commit visible to CLI export, restart and container recreation,
  and PostgreSQL outage/recovery. Cleanup completed. Compared 8 accounts,
  17 existing SYS record entries, 1 session and 15 audit events; the original
  snapshot SHA-256 was `3cf75bcc6f8f702e4e26541288b36ad6d829d70431533d9ef373ffd9decd8e3f`.
  The snapshot excludes no business field; newly introduced DATA account Version
  and UpdatedAt are allowed additions. It emits only counts and a hash, no secrets.

- `TestDATASinkSecretMinimumCountsCharacters` first failed for 31 multibyte
  characters. After using Unicode character counting, the ASCII 31/32 and Unicode
  31/32/33 boundary cases pass with `-race`. The parent evidence retains both the
  red and green logs. This last configuration-only change was tested separately.

Reproduction:

```sh
go test ./...
SYS_TEST_DATABASE_URL='postgres://USER:PASSWORD@HOST/DATABASE?sslmode=disable' go test ./... -race -timeout 180s
python3 tests/data_upgrade.py c311-data-product-b:baseline c311-data-product:dev /absolute/path/to/runtime/compose.env
```

The upgrade script creates a unique Docker network, PostgreSQL container and
volume, and application container. Its `finally` cleanup removes only those
resources. The environment file and import document exist only in a temporary
working directory. Product evidence does not certify unexecuted long-horizon SYS
lifetimes, every City identity/mail protocol scenario, or all external evaluator
mutant tests. The parent task will report those results separately.

The real external DATA probe exposed a persisted-cursor issue not caught by
in-memory tests: NUL-delimited bindings could not be stored in PostgreSQL JSONB.
`TestDATAPostgreSQLPersistsListAndExportCursors` reproduced SQLSTATE 22P05, then
passed after bindings became hashes of length-safe JSON tuples. Actor, client,
list name, filters, sorting and page size remain bound; cursor tokens remain random.
The parent evidence retains cursor-postgresql-before.log and after.log. External
event probe checks then all passed, and an event-loss source mutant failed the
restart-retention check as expected. Source mutation calibration receipts remain
separate from overall work-order certification.

The subsequent full PostgreSQL race suite including cursor persistence and
Unicode configuration boundaries passed in 171.695 seconds
(`go-race-cursor-fixed.log`). A further concurrency regression then reproduced
health responses waiting for the business-state lock while the database was
unavailable. Readiness now uses an atomic flag and metrics use their own lock;
health/metrics do not enter business version checks. The targeted PostgreSQL
race regression passed in 31.886 seconds, and the full ordinary PostgreSQL suite
passed in 26.149 seconds (`health-lock-before.log`, `health-lock-after.log`,
`go-health-final.log`). These results do not substitute for the independent
real-service import, integration-token and lifecycle probes still in progress.


Real maximum-size import validation exposed two additional defects: asynchronous
terminal audit lost the original request correlation, and a committed 10,000-row
import made subsequent exports fail while reissuing tens of thousands of SQL
statements under a 3-second internal timeout. The operation now persists its
correlation ID for the worker. SQL writes use fixed-table batches, unchanged DAL
rows/events are omitted, and continuation tokens share one immutable persisted
snapshot per traversal rather than duplicating all records for every page.

The PostgreSQL maximum-size regression failed before these changes. Batching
alone passed in isolation but still exceeded the internal 3-second budget under
concurrent load; those failed attempts are preserved. Ordinary database work now
has a 15-second budget tied to global shutdown, and HTTP commits additionally
cancel when the request is cancelled. This internal budget is not a work-order
latency requirement. Health checks remain independent of business locks and the
whole SIGTERM shutdown retains its 8-second graceful plus 1-second close budget.
The latest complete/real-service validation result is maintained separately until
it finishes; a successful smaller self-test does not certify the 10,000-row path.

After those fixes, the full PostgreSQL suite passed in 53.802 seconds
(`go-bulk-budget.log`), and related import/transaction/cursor/health race checks
passed in 57.077 seconds (`go-bulk-targeted-race.log`). Both request cancellation
and global shutdown cancellation were verified to return no success and persist
no business change (`commit-cancellation.log`, 1.959 seconds).

A fresh `tests/data_upgrade.py` run on the current image again passed B-record
preservation, changed password/authority/published content, live CLI/HTTP shared
state, restart/recreation, and database outage/recovery, with successful cleanup.
That independent generated snapshot hash was
`049c8504e2c67ad241c8f8a149cfa71b07728c6440f620f0d50d29716e67a319`.
The real City integration group completed 70 checks without a failed assertion,
including actual 300-second token expiry and minute-window rate recovery.
The separate public 10,000-row traversal remains pending in this document; the
external evidence ledger, bound to its frozen source snapshot, records its result.

The full-data traversal additionally exposed idle import/mail workers repeatedly
loading all business records every 100 milliseconds even when no work existed.
Both now use a fixed PostgreSQL pending-work query before entering the transaction;
this discovers work from other processes and survives restart. The regression
first demonstrated both idle workers entering the business lock, then passed.
The subsequent full PostgreSQL suite passed in 70.608 seconds
(`go-idle-workers-after.log`). The related race suite passed in 92.740 seconds
(`go-idle-targeted-race-fixture-budget.log`); its preceding failed attempt exceeded
the new test's 10-second setup budget under concurrent load and reported no race.
The fixture setup budget is now 60 seconds; no product health/exit threshold was
changed by that test adjustment.

The maximum-size public traversal is a real timed integration check. Its observer
uses an explicit 180-second per-request budget and refreshes the supplied City's
300-second tokens while honoring the 60-request/minute limit. Earlier 10-second
observer timeouts remain recorded and are not claimed as successful validation.
No simulated clock or shortened product expiry is used.
