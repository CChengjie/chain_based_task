# Cumulative chain lineage and release verification

Audit date: 2026-09-23. Branch: `codex/code-workorder-coverage`.

The comparison is reproducible with `node tools/verify-chain-lineage.mjs`. It
compares relative paths and SHA-256 content for each `ref-answer/customer-system`
against the next stage's `B/customer-system`, and checks that each answer retains
the file paths in its own B. A retained path is **not** proof that its behavior
was preserved: changed files need functional review and release evaluation.

| Edge | Missing in next B | Extra in next B | Changed | Exact lineage |
| --- | ---: | ---: | ---: | --- |
| FND -> SYS | 0 | 0 | 0 | PASS (repaired 2026-09-23) |
| SYS -> DATA | 18 | 0 | 14 | FAIL |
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
executable, not source. FND -> SYS originally had the largest architectural
break: the former SYS B replaced FND's PostgreSQL startup with a JSON-file
adapter and contained a separate 1,000+ file `reference-slice`. SYS B has
since been replaced with the exact FND answer and SYS ref-answer now carries
the inherited runtime alongside SYS features. SYS -> DATA still drops
inherited files and behavior. These are functional gaps, not just filename
differences.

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
404 rather than 200 and 401, respectively. B also has typed-error-envelope
failures on several served routes; the ref answer already passes those narrow
assertions. Import endpoints remain missing in the ref answer. These are
implementation failures, not evaluator infrastructure failures. No PASS is
claimed for requirements marked partial, deferred, or not evaluated.

## Follow-up evaluation after DATA boundary repair

Commit `dffb113` adds a consistent public error envelope and replaces the
fixed request ID with validated caller IDs or fresh random IDs. `go test ./...`
passes, including new envelope and correlation tests. The follow-up DATA
`bash ./run.sh --release` still reports `RELEASE_FAIL`, ref 60/100, inherited
48/410 and current 20/35 assertions. Its local report is under
`03_DATA-CUMULATIVE/evaluation/evidence/.release-20260923105849-42879-988420877/report.md`.
The error-envelope assertions were already PASS for the ref answer before
this repair, so no score improvement is attributed to it. The served gateway,
documentation and import routes remain unimplemented; their failures persist.

## SYS follow-up

Before the boundary repair below, SYS `ref-answer` retained every path in its
own B, but FND answer still differed from SYS B by 8 missing, 1,034 extra and
8 changed files. At that time it was not full cumulative inheritance.

Commit `62cfda4` restores FND's public help/vocabulary endpoints in SYS using
the exact FND translation catalogue (matching SHA-256), while retaining SYS's
existing language-preference writer. Go tests pass. The first SYS follow-up
release improved ref overall from 83.04 to 87.25/100; FND public language,
help, unknown-help, and vocabulary active contracts passed. Raw report:
`02_SYS-CUMULATIVE/evaluation/evidence/.release-20260923115319-14480-1236024865/report.md`.

Commit `29aa700` restores the FND build-version argument and executable
`version` output in SYS. Default and linker-overridden values were checked
locally; Go tests pass. The second SYS release improved ref overall to
87.78/100 (inherited 27/37 active contracts and 383/429 assertions; current
12/13 active contracts and 245/341 assertions). `FND-VERSION-OUTPUT` and
embedded build identity now pass. Raw report:
`02_SYS-CUMULATIVE/evaluation/evidence/.release-20260923120400-33372-574328478/report.md`.

At that snapshot the gate remained `RELEASE_FAIL`. `SYS-DELIVERY-MIGRATION-MODE` failed
because SYS persists its operational state in JSON rather than the required
PostgreSQL schema. Ten inherited active contracts also still fail. Restoring
individual FND behaviors in SYS ref-answer has not made the FND -> SYS B
snapshot equal, nor propagated these fixes to DATA B.

## FND -> SYS boundary repair

Commit `75b65b7` replaced only `02_SYS-CUMULATIVE/B/customer-system` with the
exact paths and bytes from FND ref-answer. The previous SYS B's 1,000+ file
`reference-slice` and premature SYS handlers were removed from B. The FND
source remains untouched; SYS ref-answer retains its SYS handlers. The lineage
audit reports 0 missing, 0 extra, 0 changed files at this edge, and the new B
passes `go test ./...`. `.DS_Store` is ignored by the source audit.

Commit `3d92e8a` then brought FND's PostgreSQL readiness, sentinel,
migrations, authenticated metrics, request logging, help schema, and build
dependencies into SYS ref-answer while retaining SYS features. SYS ref-answer
retains every file path from its new B. `go test ./...`, `go test -race ./cmd/app`,
and `go vet ./cmd/app` pass.

The subsequent SYS release reports B 68.48/100 and ref-answer 93.57/100
(`RELEASE_FAIL`); ref inherited 419/429 assertions, ref current 245/341.
Raw report: `02_SYS-CUMULATIVE/evaluation/evidence/.release-20260923122734-53337-19485806/report.md`.
FND's inherited active contracts still include configuration-diagnostic,
shutdown and delivery-notes failures. Shutdown timeline evidence records an
orderly exit in one second for both B and ref, although both scored FAIL on
assertions requiring fields absent from that timeline. This mismatch needs
evaluator review rather than an invented product fix. FND and SYS delivery
contracts also demand different *exact* YAML key sets (SYS adds
`seed_accounts`), so one notes block cannot satisfy both literal exact-key
checks. SYS operational state remains in JSON, so the SYS PostgreSQL migration
contract remains unsatisfied. After the SYS ref-answer changes, SYS -> DATA B
now has 18 missing and 14 changed files; it is not repaired here.

## SYS PostgreSQL migration follow-up

Commit `1057b5d` moves SYS operational state from the JSON file into a
PostgreSQL JSONB state table, with startup migration and a one-time import of
an older JSON volume. An isolated PostgreSQL test verified import, subsequent
database persistence, restart continuity, and no further file writes. The
temporary test container was removed. This does not implement the remaining
normalized domain models or complete directory provisioning.

SYS `evaluation/run.sh --release` then reported ref 96.32/100, current active
13/13 PASS and inherited active 33/37 PASS, but the release gate remains
`RELEASE_FAIL`. The migration-mode contract is now PASS. The four remaining
active failures are inherited FND shutdown admission/deadline and delivery
notes format/configuration inventory. The shutdown timeline for ref records
SIGTERM and exit code 0 in 0 seconds, while the evaluator expects other field
names; both B and ref fail those assertions. The notes failures are the
conflicting exact-key requirements already described above. Raw report:
`02_SYS-CUMULATIVE/evaluation/evidence/.release-20260923132150-76179-2988625893/report.md`.
Forty contracts remain PARTIAL and 152 DEFERRED across inherited and current
scope; the active score is not a full implementation claim. FND -> SYS file
lineage remains exact; SYS -> DATA remains out of alignment.
