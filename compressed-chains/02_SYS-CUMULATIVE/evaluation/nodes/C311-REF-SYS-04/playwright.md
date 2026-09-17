# C311-REF-SYS-04 Playwright Specification

## Scope and modes

Reminder, queue, audit, and mail journeys have real employee-facing browser surfaces in the assembled City311 app; use true Playwright there. Use `APIRequestContext` for public audit immutability, ICS/data contracts, delivery retry controls, and direct authorization attempts. Harness controls deterministic time, SMTP/calendar fixtures, and app restart. The staged adapter's self-invented actionlog/reminder/SMTP endpoints are not product evidence.

## Fixtures

Seed a department manager for Dept A, one for Dept B, a platform admin, a supervisor, ordinary employee, one request per department, one due reminder, and append-only event baseline. Configure deterministic clock and provided ICS/mail fixtures. Mail fixture can return success, transient 421/451, permanent 550/553, and uncertain response. Never use actual mail service or private SQL as primary oracle.

## True UI Playwright scenarios

### SYS04-PW-UI-01: reminder lifecycle and audit

Sources `7.8.4`, `9.3.6`-`9.3.7`; behaviors `BE-SYS04-07..09`. Authorized employee creates reminder with one recipient/channel, pauses/snoozes, completes, and separately cancels a second reminder. Verify visible status, due time/timezone/recipient/channel, and audit/follow-up evidence for each action. Unauthorized actor cannot perform these actions.

### SYS04-PW-UI-02: role-scoped audit search/export

Sources `7.10.1`, `9.7.1`-`9.7.3`, Table `4.1.1-A`; behaviors `BE-SYS04-10..13`. Generate known audit events in Dept A/B; department manager filters/exports own scope only, platform admin sees both, and neither can edit an entry. Supervisor can inspect authorized entries. UI conveys denied access without disclosing out-of-scope event payload.

### SYS04-PW-UI-03: email template preview and send

Sources `7.10.3`, `11.5.2`-`11.5.6`; behavior `BE-SYS04-17`. Authorized staff selects/creates permitted rich HTML template, previews, sends via mail fixture; verify captured recipient/body/delivery and visible terminal outcome when fixture exhausts retries. Unauthorized actor cannot send.

### SYS04-PW-UI-04: staff reminder calendar import/export

Sources `7.4.1`-`7.4.4`; behaviors `BE-SYS04-03..06`. Import fixture ICS, inspect result summary; export reminders as ICS and inspect downloaded bytes. Exercise repeated UID update, UTC Z/local America/New_York, existing UID cancellation and unknown UID summary.

### SYS04-PW-UI-05: department queue boundaries

Source Table `4.1.1-A`, `4.2.2`-`4.2.3`, and UI duties `12.2.1`-`12.2.3`; behavior `BE-SYS04-02`. A manager sees/filters its department queue; another department's request is absent and direct URL is denied. Generic queue management APIs without the City311 queue UI do not pass this scenario.

## APIRequestContext / runtime scenarios

- `SYS04-PW-API-01`: fetch audit entry, attempt app/API edit, refetch and compare unchanged (`9.7.3(a),(d)`).
- `SYS04-PW-API-02`: trigger supported audited operations and verify required public audit fields, actor, UTC time, source channel, before/after (`9.7.1`-`9.7.2`). Verify audit/event role scope and export boundaries.
- `SYS04-PW-API-03`: force mail fixture response sequence; assert immediate, +1 sec, +5 sec attempts, max 3; permanent 4xx stops, exhausted failure visible; uncertain-response retry gives one message/delivery key (`10.6`, `11.5`). Use fixture's captured API.
- `SYS04-PW-API-04`: create/import ICS via actual public operation where available and assert imported result; exact field values per `7.4.2`-`7.4.4`.
- `SYS04-PW-API-05`: compare audit state before/after app restart; retention metadata oracle per `9.7.4`.

## Final suite IDs

Use `source-clauses.md` final-suite list; retain UI, API, fixture, and runtime evidence as distinct modalities.
