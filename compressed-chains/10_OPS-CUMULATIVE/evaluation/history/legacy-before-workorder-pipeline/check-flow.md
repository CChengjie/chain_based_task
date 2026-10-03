<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-01/check-flow.md -->
# OPS-01 Check Flow

1. Start an isolated clean database, declared persistent volumes, deterministic fixtures, `BENCHMARK_NOW`, and runtime-provided credential set.
2. Run the specified launch/seed path; observe health becoming ready within the source limit and verify that the run begins from the §15.2 public seed (§3.4.1(a)-(b), §13.3.3).
3. Through Playwright API and role-appropriate UI, collect all specified seed entities and controlled values; compare counts, public identifiers, request statuses, and audit presence with §15.2.
4. Run the seed/start action again without clearing the database; collect the same public observations.
5. Perform one valid request creation at the specified benchmark instant; record its returned/public request number. Verify the number uses the seeded next value and the displayed time follows America/New_York.
6. Save redacted requests, responses, fixture configuration identifier, visible values, and before/after entity summaries. Reuse the AUT-03/C311-02 13.4 regression evidence only when revision, seed, clock, and run inputs match; otherwise record the rerun as inherited regression, not a second delta score.
7. Tear down only the isolated run and its named volumes.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-02/check-flow.md -->
# OPS-02 Check Flow

1. Start from a known seeded run with PostgreSQL and persistent volumes identified by the isolated project name.
2. Through supported public product workflows, establish each §13.3.2 state type that has been introduced: account, request, draft, workflow definition, audit entry, file metadata plus uploaded bytes, and integration recovery state. Use only permitted operations and record public IDs. For a type not yet introduced at this snapshot, mark it `DEFERRED` with its introducing node; do not mark it N/A or passed.
3. Capture authorized UI/API reads for every established type, attachment metadata and downloaded-byte digest, and relevant fixture state before restart.
4. Restart only the application container. Do not remove/recreate PostgreSQL or its volume.
5. Wait for the specified health readiness, then repeat the same authorized reads and one denied read.
6. Compare IDs, values, relationships, workflow definition, history/audit, file metadata and bytes, integration recovery state, fixture state, and permission results.
7. Require all §13.3.2 state types by final assembly; carry deferred items forward to the final-suite ledger and do not count them as passes.
8. Stop and remove only this isolated test project.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-03/check-flow.md -->
# OPS-03 Check Flow

1. Restore the exact supplied already-migrated baseline fixture into an isolated environment; record a public-surface inventory of stable IDs, request numbers, ownership, departments/districts, workflow definitions, audit/history, and attachment metadata/access.
2. Run the documented non-interactive migration/startup. Do not edit baseline data to make migration pass.
3. Through Playwright/API, verify health, seeded staff sign-in/out, and authorized baseline constituent/request find/open/create/update using supported product operations. Exercise unchanged baseline API-client authentication and authorization on the supplied unchanged endpoints; do not invent endpoint paths or error behavior.
4. With separate seeded actors, test department and district boundaries independently: each out-of-scope actor must not find the record in list/search and must receive the specified denial on direct access. Keep allowed in-scope reads as controls.
5. Repeat migration/startup against the same database without reset.
6. Recollect the same public-surface inventory and compare stable identifiers, record set, workflow definitions, associations, file availability, history/audit, unchanged API auth outcomes, and scope outcomes.
7. Save the source fixture revision, before/after observations, redacted responses, and startup result. Clean only the isolated DB/volumes.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-04/check-flow.md -->
# OPS-04 Check Flow

1. Reset each deterministic external fixture to a named state; use a unique run ID, fixed benchmark clock, and synthetic accounts/data.
2. Initiate each operation through the real product UI/API using the appropriate role; record request ID and pre-state.
3. Apply one fault at a time: outage, retryable response, terminal response, invalid signature, duplicate event, stale version, invalid identity claim, or token failure as defined by the applicable source/companion contract.
4. Observe immediate user state and fixture state; invoke only the user-visible retry/resume action when available.
5. Verify final CRM status/history/audit, mail or CivicWorks record count, and whether the user’s input remains available.
6. Repeat duplicate/replay cases and assert no additional side effect.
7. Capture redacted UI/API, fixture, and domain-state evidence; reset only the isolated fixtures.


<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-05/check-flow.md -->
# OPS-05 Check Flow

1. Pin candidate ref commit, runtime image versions, browser versions, locale, viewport, fixtures, seed, and benchmark time.
2. Start a clean runtime and reset fixtures for each browser/client run.
3. Execute the same four §6.4.1 journeys with equivalent actors/data on each required client; collect server-visible outcome IDs/statuses.
4. Execute keyboard/focus and viewport assertions. Run automated accessibility checks, then conduct documented manual keyboard/screen-reader review for criteria automation cannot establish.
5. For each minimum supported client, test the 6.2.1 class endpoints and relevant responsive breakpoints (360/767, 768/1023, 1024/1920 CSS px), with at least one representative width per class; record tested widths rather than claiming untested widths. Verify no overflow and primary controls remain operable during the named journeys.
6. Reuse the §6.2.4 cross-device state-continuity result from its owning C311-11/CMP-03 contract when revision/seed match; otherwise rerun that owner scenario and record it here as inherited regression evidence, not a second OPS-05 score.
7. Compare outputs across clients; visual differences are acceptable only if required task behavior, server outcomes, and layout expectations hold. Run the migrated-database/app-restart regression subset only where it adds state coverage not already present in the assigned baseline/persistence scenario; attribute that result to its source contract, not as a second OPS-05 point.
8. Retain redacted Playwright traces/screenshots and a structured results manifest. Mark unrun browser families/versions and untested widths as not tested; browser-engine emulation does not establish a different named client family.

