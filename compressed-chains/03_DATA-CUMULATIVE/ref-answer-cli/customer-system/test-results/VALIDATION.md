# Executed validation

All Go commands ran inside Docker, one test process at a time. Only the named
`data-cli-1022134602-*` resources were managed. Inputs outside the product tree
were not changed.

- `go test -count=1 ./...` with `SYS_TEST_DATABASE_URL` set to the isolated running
  PostgreSQL database: PASS (`go-postgres.log`). Tests create and drop their own
  schemas. Includes inherited SYS tests, SQL constraint rollback, migration and
  provisioning preservation, new DATA tests, signed bearer claim validation,
  live-writer refresh, 10,000-row durable import and 10,001-row rejection.
- `python3 tests/data_live.py --env ../../local-test/compose.env`: PASS, 99 checks
  on the latest completed run (`live.log`); count can increase as additional test
  accounts are present. The tests check expected values, not a fixed item count.
  Includes actual imported-resident STARTTLS mail/reset/login and real City tokens, all-account export, revocation with a pre-issued
  token, 60/min rate, CSRF, CORS, import convergence, concurrency, replay, event
  tailing, CSV header/CRLF and retained public help.
- `python3 tests/data_cli_live.py --env ../../local-test/compose.env --project
  data-cli-1022134602-product`: PASS (`cli-live.log`), actual image import and
  repeat, live HTTP visibility, failed import with nonzero exit and stderr.
- `python3 tests/data_lifecycle.py --env ../../local-test/compose.env --project
  data-cli-1022134602-product`: PASS (`lifecycle.log`). Database outage mutation
  rejection/rollback, recovery within the unmodified 120-second budget, restart,
  container recreation, durable operation and cursor, actual CLI export.
- `python3 tests/data_config.py --env ../../local-test/compose.env --image
  data-cli-1022134602-product-application`: PASS (`config.log`), 26 actual process
  checks. Empty each of 22 required inputs; invalid new-secret length and export
  bounds/format. Exactly one sanitized JSON diagnostic and nonzero exit.
- API documentation regeneration: byte-identical (`docs.log`). Delivery YAML
  structure, provision references and exact supplied annex/certificate bytes:
  checked (`delivery-review.log`).

During development the tests caught malformed If-Match legacy expectations,
resident empty-role rejection, and repeat-migration timestamp backfill changes.
These were fixed and their relevant tests rerun. A compile-time variable-name
collision introduced during lock integration was also fixed before the passing
runs. Unexecuted conditions and source-only checks are identified per clause in
`REQUIREMENTS.md`; no real browser OIDC/SAML callback or natural 300-second City
access-token expiry wait is claimed.

- `go test -race -count=1 ./cmd/app -run "TestData(Sink|Gateway|List|ImportAtomic|ExportSnapshot|Bearer|OnlineCLI)"`: PASS (`race.log`), no data race reported.
- Application log and authenticated metrics leak checks: PASS (`log-safety.log`, `metrics-safety.log`).

- Declared delivery command `sh tests/run.sh`: PASS (`delivered-test-command.log`). Initial dependency download encountered a transient proxy EOF; retry used the declared Go module cache and passed.
- Final lifecycle rerun recovered healthy status in 0.332 seconds after PostgreSQL start (budget remains 120 seconds).

- Actual image `version` command: PASS, `C311-REF-DATA` without opening a listener (`version.log`). Own runtime resource cleanup verified (`cleanup.log`).
