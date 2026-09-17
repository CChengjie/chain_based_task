# C311-10 check flow

## C31110-REPORT-01 — reports and exports
- **Source/status:** 7.10.1/7.10.4, 7.12.1/7.12.3, 9.7.1-9.7.3, 9.8.1-9.8.6, 11.7 DELTA.
- **Actor/seed:** manager/admin/integration client across two departments; verified opted-in, opted-out, unverified and scoped records.
- **Actions/oracle:** filter/build/save/run/export required reports, audit view/export, contact email CSV, API page traversal.
- **Oracle:** only authorized rows; exact fields, filters, order/page contract, UTF-8/RFC4180/CRLF CSV; audit immutable; errors/429 contract.
- **Atomicity/cleanup:** exports are read-only; isolated client rate counter. Final ref `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.

## C31110-MAIL-01 — rich email
- **Source/status:** 7.10.3, 8.2.1/8.2.3, 10.6, 11.5.1-11.5.8 DELTA.
- **Actor/seed:** authorized staff, safe HTML template, one fixture recipient; fixture response modes.
- **Actions/oracle:** preview/send; inspect captured message fields, sanitized HTML, attachments, stable delivery key; test retryable 421/451, permanent 550/553, exhaustion, uncertain replay.
- **Side effects:** exactly one capture under replay; terminal record after exhausted retry; cleanup messages. Final ref `Customer-system integrations`.

## C31110-REM-01 — reminder lifecycle
- **Source/status:** 7.8.4, 9.3.6-9.3.7, 10.4 DELTA.
- **Actions/oracle:** create, snooze, complete/cancel, repeat terminal action; fixed clock and mail/in-app fixture; verify history/time and exactly one due effect. Final ref `Staff request lifecycle`.
