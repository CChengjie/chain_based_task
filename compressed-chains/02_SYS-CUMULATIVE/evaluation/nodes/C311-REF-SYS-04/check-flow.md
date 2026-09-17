# C311-REF-SYS-04 Check Flow

## Deterministic setup

1. Pin candidate SHA, browser versions, public seed, mail/ICS fixture versions, and runtime. Seed synthetic users across Dept A/B with manager/admin/supervisor roles and requests in each scope.
2. Freeze clock at `BENCHMARK_NOW`; provide deterministic time advancement and an ICS fixture with a recurring UID, UTC event, local event, existing cancellation UID, and unknown cancellation UID.
3. Configure mail fixture to reset captures per scenario and support success, transient 421/451, permanent 550/553, and uncertain response. Never send real email.
4. Capture baseline audit/event and reminder counts through supported public views/APIs. Use fixture clock for retention cases; do not inspect private audit tables as primary oracle.

## Ordered checks

1. Create, snooze/pause, complete, and cancel reminders in separate cases; assert each state and corresponding append-only follow-up evidence (`7.8.4`, `9.3.6`-`9.3.7`).
2. Generate representative Chapter 9 events, then run UI audit search/export as department manager, platform admin, and supervisor; compare visibility and export scope. Attempt audit edit through app and API and verify unchanged result (`9.7.1`-`9.7.3`).
3. Import ICS fixture; assert required fields, UTC/local conventions, same-UID update to one existing reminder, existing UID cancellation, and ignored unknown UID reported in summary (`7.4`). Export and inspect ICS output.
4. Send a template email through actual UI fixture. Verify public captured message. Repeat retry sequences: transient at first attempt then success; permanent on first attempt; three transient failures; uncertain response then rerun same user operation. Assert attempt timing/count and exactly-one message where specified (`10.6`, `11.5`).
5. Verify department queue list/search boundaries and direct route access as Dept A/B managers (`4.1.1`, `4.2.2`-`4.2.3`, `12.2`).
6. Restart application only with DB/volumes retained and verify reminder/audit public state and retention metadata (`3.4.2`, `9.7.4`).
7. Restore fixtures and remove only run-created reminders/requests via supported operations when permitted. Do not delete immutable audit rows; isolate per-run tenant/database so evidence remains disposable as a unit.

## Evidence to retain

Candidate/fixture versions, actor scope pseudonyms, UI screenshots with redaction, public audit field summaries, export row counts/headers, ICS input/output with synthetic data, mail capture metadata and delivery keys (not secrets), fixture response/attempt timeline, before/after reminder/audit public states, restart result, cleanup status. Final suite IDs are all entries listed in `source-clauses.md`.
