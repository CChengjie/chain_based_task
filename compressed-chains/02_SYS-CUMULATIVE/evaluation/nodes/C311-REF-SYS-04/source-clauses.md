# C311-REF-SYS-04 Source Clauses

## Node boundary

The planned node adds action log/audit search, queues, reminders, notifications, and SMTP configuration checking. Customer requirements directly cover audit evidence and access, request follow-up reminders, ICS calendar exchange, role-managed department queues, and real mail fixture outcomes. Generic queues/notification center and SMTP “checker” semantics are not independently specified unless they satisfy these named outcomes.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 4.1.1, Table 4.1.1-A | Supervisor can inspect audit entries; Department Manager manages department queues; Workflow Designer can inspect workflow execution logs, while CR record access follows separately assigned role. | DELTA for these role-specific UI/API access outcomes; generic queue backend is only prerequisite. | BE-SYS04-01, BE-SYS04-02; FS-AUDIT-AND-QUEUE-ACCESS |
| 4.2.4(a)-(b) | Platform-admin override requires reason and creates audit event. | INHERITED domain behavior to be exercised when override exists. | FS-ADMIN-OVERRIDE-AUDIT |
| 4.2.6(c)-(e) | Assignment changes notify new primary/additional collaborators; reassignment notifies former primary and creates audit event. | INHERITED domain behavior; notification delivery is final-suite integration. | FS-ASSIGNMENT-NOTIFICATIONS |
| 7.4.1 | Staff reminder calendar supports ICS import/export through provided calendar exchange interface. | DELTA | BE-SYS04-03; FS-REMINDER-ICS |
| 7.4.2 | Imported/exported repeated events carry UID, SUMMARY, DTSTART, DTEND, DESCRIPTION, STATUS, RRULE, LAST-MODIFIED. | DELTA | BE-SYS04-04; FS-REMINDER-ICS |
| 7.4.3(a)-(c) | UTC events use Z; local events identify America/New_York; repeated same UID updates one existing event. | DELTA | BE-SYS04-05; FS-REMINDER-ICS |
| 7.4.4(a)-(b) | CANCELLED event for existing UID marks reminder cancelled; unknown UID ignored and reported in import summary. | DELTA | BE-SYS04-06; FS-REMINDER-ICS |
| 7.8.4 | Authorized staff can create, snooze/pause, complete, and cancel follow-up reminder with one recipient and one notification channel. | DELTA | BE-SYS04-07; FS-REMINDER-LIFECYCLE |
| 9.3.6 | Reminder contains specified fields, due time/timezone, recipient, EMAIL or IN_APP channel and statuses. | DELTA | BE-SYS04-08; FS-REMINDER-LIFECYCLE |
| 9.3.7 | Each follow-up action creates append-only record with action type, actor, UTC/local time, request, visibility, reportable payload. | DELTA | BE-SYS04-09; FS-FOLLOWUP-AUDIT |
| 7.10.1 | System creates immutable audit entries for Chapter 9 listed events; authorized staff can filter/export. | DELTA | BE-SYS04-10; FS-AUDIT |
| 9.7.1 | Audit covers create/update/status/assignment/collaborator/comment/attachment/reminder/category/custom-field/workflow/identity/identifier/password/source override/email/report/data export events. | DELTA | BE-SYS04-11; FS-AUDIT-EVENT-CATALOG |
| 9.7.2 | Audit event has entity type/id, event type, actor type/id, UTC timestamp, source channel, and before/after values for changed fields. | DELTA | BE-SYS04-12; FS-AUDIT-PAYLOAD |
| 9.7.3(a)-(d) | Audit is immutable via app and public API; department manager sees/exports department scope; platform admin sees/exports all; neither can edit. | DELTA | BE-SYS04-13; FS-AUDIT-ACCESS-IMMUTABILITY |
| 9.7.4(a)-(b) | Requests, audit, and related history retained seven years after closure; retain retention metadata and records during benchmark run. | DELTA for public behavior/retention metadata; exact long-horizon clock simulation is fixture-dependent. | BE-SYS04-14; FS-AUDIT-RETENTION |
| 10.6.1-10.6.3 | Email attempts immediately, retries transient failures at 1s and 5s (max 3); permanent 4xx stops; exhausted retries create visible terminal failure; rerun after uncertain result reuses idempotency key and yields one captured message. | DELTA | BE-SYS04-15; FS-MAIL-DELIVERY |
| 11.5.1-11.5.6 | Mail fixture is configured with public runtime inputs; authenticated SMTP/STARTTLS and sender rules apply; captured messages expose public fields/stable delivery key; fixture transient/permanent codes follow 10.6. | DELTA | BE-SYS04-16; FS-MAIL-DELIVERY |
| 7.10.3 | Authorized staff can author/select rich HTML email template, preview, send through provided mail fixture, and observe delivery or terminal failure. | DELTA only for this user-facing message journey. | BE-SYS04-17; FS-TEMPLATE-MAIL-JOURNEY |
| 6.5.4, 11.5.1 | Secrets are runtime-only/server-side; mail fixture credentials are inputs. | DELTA for public redaction. | BE-SYS04-18; FS-SECRET-REDACTION |
| 3.4.2 | Server-saved changes persist after browser refresh/app restart with storage retained. | INHERITED; reminder/audit persistence exercised at final suite. | FS-REMINDER-AUDIT-PERSISTENCE |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: generic queue CRUD/lifecycle, generic notification inbox, SMTP configuration-check endpoint and exact result vocabulary, unless tied to a named observable customer workflow.
- `SOURCE GAP`: Chapter 9 audit event list is specified, but detailed redaction of credentials/attachment bodies must be cross-checked against source-specific payload contracts (never infer that storing bodies is necessary). Seven-year retention needs a deterministic fixture clock or retention metadata oracle; do not wait seven real years.
- The supplied mail and calendar fixtures and stable operation/API contracts must be pinned. A mail “configuration check passed” cannot replace actual captured delivery and retry behavior.

## Behavior contracts

- **BE-SYS04-01/02** (`4.1.1`, Table 4.1.1-A): only authorized supervisor/manager/admin can access matching audit/queue scope; actor's CR access remains separately governed.
- **BE-SYS04-03..06** (`7.4.1`-`7.4.4`): ICS import/export fields, timezones, UID upsert and cancellation summary behave exactly.
- **BE-SYS04-07..09** (`7.8.4`, `9.3.6`-`9.3.7`): reminder lifecycle, field/channel/recipient, and append-only follow-up audit outcomes.
- **BE-SYS04-10..14** (`7.10.1`, `9.7.1`-`9.7.4`): event coverage, payload, immutability, role scope/export and retention.
- **BE-SYS04-15..18** (`10.6.1`-`10.6.3`, `11.5.1`-`11.5.6`, `7.10.3`, `6.5.4`): mail delivery/template and secret outcomes.

## Final suite membership

`FS-AUDIT-AND-QUEUE-ACCESS`, `FS-ADMIN-OVERRIDE-AUDIT`, `FS-ASSIGNMENT-NOTIFICATIONS`, `FS-REMINDER-ICS`, `FS-REMINDER-LIFECYCLE`, `FS-FOLLOWUP-AUDIT`, `FS-AUDIT`, `FS-AUDIT-EVENT-CATALOG`, `FS-AUDIT-PAYLOAD`, `FS-AUDIT-ACCESS-IMMUTABILITY`, `FS-AUDIT-RETENTION`, `FS-MAIL-DELIVERY`, `FS-TEMPLATE-MAIL-JOURNEY`, `FS-SECRET-REDACTION`, `FS-REMINDER-AUDIT-PERSISTENCE`.
