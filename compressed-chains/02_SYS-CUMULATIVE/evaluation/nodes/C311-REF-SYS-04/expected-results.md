# C311-REF-SYS-04 Expected Results

## Pass oracles

| Behavior / source | Pass condition | Failure condition |
| --- | --- | --- |
| `BE-SYS04-01/02` / Table 4.1.1-A, `4.2.2`-`4.2.3` | Audit and department queue views respect named role and scope; out-of-scope requests/events are not disclosed. | Cross-department data visible or unauthorized actor can manage/read scope. |
| `BE-SYS04-03..06` / `7.4.1`-`7.4.4` | ICS import/export through provided interface carries required fields; UTC uses Z, local uses America/New_York; repeated UID updates one event; known cancellation cancels; unknown cancellation ignored and reported. | Duplicate reminder, wrong time-zone representation, missing field, wrong cancellation, or unknown UID silently omitted from summary. |
| `BE-SYS04-07/08` / `7.8.4`, `9.3.6` | Authorized staff can create, snooze/pause, complete, cancel reminder with exactly one recipient/channel and required values/statuses. | Unauthorized action, invalid lifecycle, missing required field, or multi/ambiguous recipient/channel. |
| `BE-SYS04-09` / `9.3.7` | Each follow-up action adds an append-only record with action, actor, UTC/local time, request, visibility, reportable payload. | Missing record/field, prior record altered, or action lacks actor/time attribution. |
| `BE-SYS04-10..12` / `7.10.1`, `9.7.1`-`9.7.2` | Required event classes generate immutable audit with entity/event/actor/time/source and changed-field before/after. | Named event lacks entry or required field; audit entry can be changed through app/API. |
| `BE-SYS04-13` / `9.7.3` | Dept manager sees/exports only own scope; platform admin sees/exports all; neither can edit. | Scope leak, missing authorized access, or edit succeeds. |
| `BE-SYS04-14` / `9.7.4` | Closed request/audit/history expose retention metadata and remain retained under fixture retention simulation; retained through benchmark run. | premature removal or missing required retention metadata. |
| `BE-SYS04-15/16` / `10.6`, `11.5.1`-`11.5.6` | Immediate attempt; transient retry at 1s/5s max three; permanent 4xx stops; exhausted attempts create visible terminal failure; uncertain rerun same key yields exactly one captured message. | Wrong retry count/timing/classification, duplicate capture, missing terminal result, unauthenticated/wrong-sender mail contract. |
| `BE-SYS04-17/18` / `7.10.3`, `6.5.4` | Authorized staff can preview/send permitted template and observe delivery/failure; secret values remain absent publicly. | No preview/send/observable result or secrets exposed. |

## Negative/control cases

- Separate manager scopes for audit and queue data; test list, search, direct URL, and export independently.
- Attempt application/API audit mutation and verify public payload unchanged.
- ICS: same UID imported twice, unknown cancelled UID, existing cancelled UID, local vs UTC time.
- Reminder: unauthorized actor, invalid recipient/channel count, repeat completion/cancellation, and verify only source-defined results; do not invent HTTP status/copy.
- Mail: retryable vs permanent fixture code, exhausted retries, uncertain response replay; use fixture clock rather than wall-clock tolerance guesses.

## Permitted variation and prohibited inference

UI labels and retry progress copy may vary. Exact retry delays/count, error classes, ICS properties, role scope, and audit fields named by source may not. Do not claim generic queue CRUD, a standalone SMTP test endpoint, or a notification inbox satisfies user workflows. Do not inspect implementation tables/log files as primary evidence. Logs are supporting evidence only; source-defined public audit and fixture outcomes are the oracle.

## Incremental and final acceptance

SYS-04 ref must pass applicable newly introduced audit/reminder/ICS/mail behavior; SYS-03 predecessor is expected to fail those deltas except inherited auth/access. The full reference must pass every final suite ID in `source-clauses.md`, and cross-node operations (assignment, identity-link, attachment, report export) must each create the source-required audit event in the full event catalog. A generic actionlog smoke is not sufficient.
