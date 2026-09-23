# Cumulative chain lineage and release verification

Audit date: 2026-09-23. Branch: `codex/code-workorder-coverage`.

The comparison is reproducible with `node tools/verify-chain-lineage.mjs`. It
compares relative paths and SHA-256 content for each `ref-answer/customer-system`
against the next stage's `B/customer-system`, and checks that each answer retains
the file paths in its own B. A retained path is **not** proof that its behavior
was preserved: changed files need functional review and release evaluation.

| Edge | Missing in next B | Extra in next B | Changed | Exact lineage |
| --- | ---: | ---: | ---: | --- |
| FND -> SYS | 8 | 1,034 | 8 | FAIL |
| SYS -> DATA | 11 | 0 | 8 | FAIL |
| DATA -> CMP | 6 | 2 | 3 | FAIL |
| CMP -> AUT | 9 | 2 | 3 | FAIL |
| AUT -> FED | 6 | 2 | 3 | FAIL |
| FED -> RPT | 3 | 3 | 2 | FAIL |
| RPT -> WEB | 8 | 1 | 2 | FAIL |
| WEB -> C311 | 6 | 2 | 2 | FAIL |
| C311 -> OPS | 9 | 0 | 2 | FAIL |
| OPS -> FIN | 3 | 2 | 2 | FAIL |

All 11 answers retain B paths except CMP (missing `cmd/app/11_cmp_ui.go`)
and FED (missing `app`). The `app` file in FED B is a checked-in Mach-O
executable, not source. FND -> SYS is the largest architectural break: FND
uses PostgreSQL, migrations, a translation catalogue, structured logging and
metrics, while SYS replaces the app state and startup with a JSON-file adapter;
the next SYS B also contains a separate 1,000+ file `reference-slice`.
Blindly copying either tree would remove required behavior. SYS -> DATA then
drops 11 SYS answer files, including identity/configuration handlers and
tests. These are functional gaps, not just filename differences.

Work-orders are available under `specification-first/episodes` for FND, SYS,
DATA, CMP and AUT. Stages FED through FIN have no corresponding R work-order
in this snapshot. The old FND evaluation additionally requires its pinned
`compressed-chains/01_FND-CUMULATIVE/R/work-order.md` input.

## Evaluation baseline

Ran each stage's `evaluation/run.sh --release` on the unmodified answers after
syncing `main`, `spec/fnd-consolidated-episode`, and `evaluation`:

| Stage | Gate | Ref overall | Ref inherited | Ref current | Assessment |
| --- | --- | ---: | ---: | ---: | --- |
| FND | PASS | 100/100 | n/a | 100/100 | 429/429 assertions passed; this does not establish next-B lineage. |
| SYS | RELEASE_FAIL | 83.04/100 | 22/37 active | 12/13 active | PostgreSQL migration and inherited FND behavior remain deficient. |
| DATA | RELEASE_FAIL | 60/100 | 48/410 assertions | 20/35 assertions | 12 partial checks failed; inherited FND/SYS and DATA gateway/documentation boundaries fail. |

Local raw reports are in each stage's untracked `evaluation/evidence/.release-*`
directory. They are deliberately not committed because they include machine-
specific paths and generated runtime evidence. The stable result and exact
reproduction command are recorded here.

The DATA report shows `GET /api/docs` and `GET /api/gateway/models` returning
404 rather than 200 and 401, respectively. It also shows typed-error-envelope
failures on several served routes and missing import endpoints. These are
implementation failures, not evaluator infrastructure failures. No PASS is
claimed for requirements marked partial, deferred, or not evaluated.
