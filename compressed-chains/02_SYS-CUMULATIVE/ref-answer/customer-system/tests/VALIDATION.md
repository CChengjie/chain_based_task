# Product validation record — 2026-10-14

The product's Go tests were run in Go 1.23 Docker containers. Integration tests
used a dedicated PostgreSQL 16 container and a fresh schema per test. They were
not skipped in the runs described below.

- `go test -race ./cmd/app`: PASS, 43.561 seconds, including actual PostgreSQL
  migration/import/restart and a real database constraint failure. The latter
  proves no success response/cookie or in-memory/database record survives a
  failed commit, and metrics record the final HTTP 503.
- A subsequent combined `go test -race ./cmd/app -count=1` passed in 53.572
  seconds with actual PostgreSQL, including the later SYS modules and additional
  persistence, error-envelope and export-scope regressions.
- A later combined `go test ./... -count=1` passed in 10.247 seconds with real
  PostgreSQL, including content publication audit before/after assertions and
  the following added regressions.
- Twelve public error paths verify the inherited error/message/retryable
  envelope. Ten first failed for missing fields; all pass after response
  normalization. The endpoint-specific error code and details are retained.
- A department-manager contact export first leaked other-department/unscoped
  accounts. The scope regression now passes; administrators retain deployment
  scope and opt-out accounts remain excluded.
- `TestSYSProvisionedRecordsKeepIdentityValuesAndTimes` compares every stored
  account, attachment, content/settings, session, reset token and audit row,
  including table timestamps, across two repeated startup migrations. Modified
  passwords, department/district data, drafts, publications and attachment
  ownership/expiry are retained. `TestSYSHealthWaitsForProvisioningCommit`
  blocks a real account INSERT with an advisory lock and verifies no healthy
  result before commit, then complete eight-account provisioning and HTTP 200.
  Both PostgreSQL tests passed (1.042 seconds together).
- Configuration regression tests first rejected the old implementation for a
  16-character multi-byte session secret, `http://:80`, and SMTP `:25`; all three
  passed after fixes. Wildcard HTTP listening (`:8080`) remains valid.
- `python3 tests/lifecycle.py ENV_FILE COMPOSE_PROJECT BASE_URL`: PASS against
  an isolated source-built deployment. Empty database startup and eight directory
  accounts succeeded while City services were unreachable. Stopping PostgreSQL
  produced 503, refused an attempted profile change, and recovered without that
  change (3.677 seconds). Application restart and recreation retained the account
  identity, session, and modified display name (3.235 seconds).
- SIGTERM refused new connections and let an entered preference request finish
  with HTTP 200 (0.516 seconds). With an unfinished body held open, total process
  exit took 8.279 seconds. These lifecycle measurements precede the subsequent
  identity module integration; final combined-image evaluation is separate.

Latest authorization/audit corrections:

- `TestLegacyManagementOperationsRequireAdministrator` first failed on 21
  anonymous/designer operations. Eleven legacy management routes now use the
  same current server-side administrator authority; public help/vocabulary and
  session entry remain available.
- `TestLegacyPermissionMapDoesNotGrantStaffRole` first failed for constituents
  and workflow-designer-only accounts. Legacy grants now require a separately
  held staff role; the explicit designer-plus-service-agent case still passes.
- Password-change/reset audits now identify the opaque account ID and omit both
  old and new secret values. Canonical and old password entry points share this
  invariant.
- The subsequent complete `go test ./... -count=1` run against real PostgreSQL
  passed (`cmd/app` 14.436 seconds). The first race command selected a container
  without cgo and did not execute tests. The next full race run reported no data
  race but hit the provisioning test's five-second entry-observation timeout;
  eight password hashes run more slowly under race instrumentation. That
  observation allowance is now 15 seconds under the original 20-second overall
  context. The actual no-early-health assertion is unchanged.

The final combined run after the legacy/audit fixes and accepted root-slash
origin correction passed against real isolated PostgreSQL:
`go test ./... -count=1` (`cmd/app` 10.667 seconds) and
`go test -race ./cmd/app -count=1` (58.311 seconds). The exact same source tree
was hashed before and after these runs; no source changed during execution.
Results and per-file hashes are retained in
`evaluation/review/sys-product-combined-tests-20261014-final` in the 02 experiment.
The PostgreSQL test container and its dedicated network were removed afterward.

`APP_BASE_URL` regression coverage accepts HTTP/HTTPS/IPv6 origins with an optional
root slash and normalizes the loaded origin, while rejecting a non-root or
encoded path, query, and fragment. Root-slash cases first failed before the fix.

External foundation calibration (a source snapshot before those latest legacy
and audit fixes) passed 7 initialization, 104 full-record preservation, and 5
shutdown checks. Real one-defect builds advertising readiness early, resetting
content on startup, and omitting startup migrations were rejected. See
`evaluation/review/foundation-probe-calibration-20261014-expanded-final` in the
02 experiment for helper/source hashes and exact check identities. These results
do not replace final combined-image acceptance.

SAML metadata URL compatibility was then corrected with failing regressions
first: valid query/fragment/userinfo inputs were rejected, a real Basic Auth
metadata request was blocked, and public configuration exposed URL credentials.
SAML now preserves the configured URL for actual HTTP retrieval, including its
query and Basic Auth; public identity/integration reads and audit projections
remove userinfo and expose only a configured indicator. Cross-origin direct
requests and redirects remain blocked. OIDC issuer syntax remains strict at both
startup and administration updates (query/fragment updates previously succeeded).

After this final compatibility change, real-PostgreSQL `go test ./... -count=1`
passed (`cmd/app` 15.065 seconds) and `go test -race ./cmd/app -count=1` passed
(63.614 seconds). Source hashes were identical before and after both commands.
The isolated database container/network were cleaned. Exact logs and hashes are
in `evaluation/review/sys-product-combined-tests-20261014-saml-final`.

The subsequent OIDC trailing-slash regression first failed on discovery (HTTP
503) for a canonical issuer ending in `/`. The configuration now preserves the
issuer exactly. The signed protocol test covers both issuer forms and retains its
wrong issuer/audience/signature/expiry/nonce/state/replay/claim rejection cases.
The focused OIDC plus receipt-authority run passed (0.317 seconds).

Reproduction:

```console
go test ./...
SYS_TEST_DATABASE_URL=postgres://... go test -race ./cmd/app
python3 tests/lifecycle.py /path/to/isolated.env unique-project http://127.0.0.1:PORT
```

The lifecycle script operates only on the explicitly supplied Compose project.
Start that isolated deployment first and remove its containers and volumes after
use. No ordinary `go test` command silently creates external Docker resources.
Tests requiring external resources explicitly skip when their environment is
absent; a skipped test is not a pass.

Real 15-minute token, 30-minute idle, one-hour attachment, and eight-hour absolute
session observations are not established by these shorter runs. SMTP and signed
identity protocol tests have their own evidence; full evaluator coverage and
negative calibration are reported by evaluation, not inferred from this file.

Attachment staging now has a normal receipt-resolution API, documented in
`DELIVERY-NOTES.md` and `API-CAPABILITIES.json`. Its regression first failed because
that operation was absent. It verifies anonymous bearer resolution, owning-account
authority, other-account and disabled-session denial, unknown/expired token denial,
metadata-only success and unchanged download boundaries. Unit expiry fixtures
exercise the expiry branch without claiming to establish the real one-hour
boundary; that acceptance observation is performed separately by evaluation.
The PostgreSQL regression checks usable owner and anonymous receipts after a fresh
application state reload, including unchanged identifier, digest, ownership and
expiry.

A further receipt boundary regression first demonstrated that the legacy metadata
write could supply an internal token digest and a 48-hour expiry. That route now
ignores those internal receipt fields while preserving its owned metadata write;
only server-issued staging receipts resolve. The regression checks the actual
legacy POST followed by receipt resolution, not just an internal field.

The final combined run including canonical OIDC issuer preservation, receipt
resolution and the legacy-receipt boundary passed against real isolated
PostgreSQL: `go test ./... -count=1` (`cmd/app` 11.224 seconds) and
`go test -race ./cmd/app -count=1` (62.154 seconds). All code and documents were
unchanged during those commands. The owned PostgreSQL container/network were
removed successfully. Logs and per-file hashes are in
`evaluation/review/sys-product-combined-tests-20261014-receipt-boundary-final`.
This paragraph is the only product-tree update after those runs; the final frozen
tree and the tested-tree difference are recorded in that evidence directory.
