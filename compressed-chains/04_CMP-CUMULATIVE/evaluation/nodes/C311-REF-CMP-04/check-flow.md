# C311-REF-CMP-04 check flow

## CMP04-BEH-01 — attachment validation before request creation

- **Source/status:** 7.7.1, 9.4.1-9.4.3, 11.6.2/11.6.5 — DELTA allocation.
- **Actor/seed:** anonymous visitor and authorized integration client; unique request test run; generated harmless files per permitted MIME type.
- **Setup:** record the public count/snapshot of test requests in an isolated fixture; prepare boundary files: 5 attachments and a sixth; sizes exactly 10 MiB and greater; allowed and disallowed MIME; filename 1-120 chars after path removal and invalid boundary.
- **Actions:** in Playwright, submit permitted attachments through the public form; repeat API cases through exact source endpoint; submit invalid attachment cases and inspect request result/count.
- **Oracle:** at most five and <=10 MiB each; MIME/filename conditions match 9.4, including 1-120 original filename characters after path components are removed; validation occurs before request creation; invalid case leaves request count unchanged.
- **Negative/control:** zero-length/oversized/type mismatch behavior is tested only as source specifies; do not assert scanner internals or error wording not specified.
- **Cleanup/evidence:** delete only test requests/attachments; retain file metadata, public responses/screenshots, before/after count, and fixture byte hashes (no user data).
- **Final suite:** `FIN-04-ATTACHMENT-VALIDATION`.

## CMP04-BEH-02 — geocoding and pin behavior

- **Source/status:** 7.7.2-7.7.3, 9.5.1-9.5.3 — DELTA allocation.
- **Actor/fixture:** resident; deterministic map fixture addresses from Appendix 15.3; service types covering location-required and optional cases.
- **Actions:** enter a recognized address, wait for fixture coordinates, move marker, confirm and submit; separately make mapping fixture unavailable after entering valid form fields.
- **Oracle:** returned fixture coordinate appears, user-confirmed coordinates are authoritative and stored to four decimal places; entered address remains; required service types block submit without address+confirmed coordinates; GENERAL_INQUIRY location remains optional; geocode failure preserves form data, permits address correction, and permits/blocks address-only submission according to selected service type.
- **Negative/control:** out-of-range WGS84 coordinates are rejected; do not require a provider-specific visual map design.
- **Final suite:** `FIN-04-GEOCODING`.

## CMP04-BEH-03 — authorization and durable attachment access

- **Source/status:** 9.4.4, 13.3.1-13.3.2 — DELTA/INHERITED.
- **Actors:** actor with request-view access, actor without it; same request/attachment.
- **Actions:** download through supported request-detail control/API as authorized; attempt same through direct address as unauthorized; restart only app container keeping declared volume; download again as authorized.
- **Oracle:** download follows request-view access; persisted bytes and metadata survive app restart and match uploaded test file.
- **Negative/control:** guessed/previous URL does not bypass current authorization; unauthorized attempt has no attachment disclosure.
- **Final suite:** `FIN-04-ATTACHMENT-ACL`, `FIN-03-RESTART`.

## CMP04-BEH-04 — account deletion and retained references

- **Source/status:** 9.7.4-9.7.5 — DELTA plus SOURCE GAP.
- **Setup:** BLOCKED until the supported constituent-requested deletion operation/actor confirmation surface is identified from source/runtime product material. Seed one constituent with request, audit, and legal-retention reference.
- **Actions after resolution:** perform the user-requested delete through its supported public surface; then inspect account-facing data, request/audit access, and retention metadata as authorized roles.
- **Oracle:** credentials and current profile values are anonymized; request/audit/legal-retention references remain as a non-identifying tombstone. Closed requests/audit/history retain the seven-year obligation and metadata through the benchmark run; do not simulate seven elapsed years.
- **Negative/control:** do not delete the account by SQL or private admin override and claim compliance.
- **Final suite:** `FIN-04-PRIVACY-RETENTION`.

## CMP04-BEH-05/07 — reminder and email delivery

- **Source/status:** 9.3.4, 9.3.6-9.3.7, 10.4.1-10.4.3, 7.10.3, 10.6.1-10.6.3, 11.5.1-11.5.8 — INHERITED.
- **Actor/fixture:** authorized staff, linked constituent, deterministic clock/timezone, resettable mail fixture.
- **Actions:** create/snooze/complete/cancel reminder; run due email and in-app reminders. Separately compose, preview, and send rich email; simulate retryable 421/451, permanent 550/553, and uncertain response/retry.
- **Oracle:** reminder state/due/history follows clauses; exactly one notification per due reminder; mail retry timing attempts at immediate/1s/5s up to 3; permanent response stops; exhausted retry creates visible terminal failure; repeated user action after uncertain response captures one message; HTML/attachments meet allowed sets.
- **Negative/control:** opted-out/disabled notification recipients receive no inapplicable message as defined in relationship rules; secret/attachment bytes are not disclosed outside intended message.
- **Cleanup/evidence:** clear fixture messages and reminders by run ID; retain capture API records and sanitized UI history.
- **Final suite:** `FIN-04-REMINDER-NOTIFICATION`, `FIN-04-MAIL-DELIVERY`.

## CMP04-BEH-06 — workflow activation and execution evidence

- **Source/status:** 7.3.1-7.3.5 — INHERITED; generic Compose hook itself has no direct source clause.
- **Actor/fixture:** authorized workflow designer, request actor, deterministic OAuth workflow target fixture.
- **Actions:** create workflow triggered by request creation or status change; inspect behavior inactive; activate and trigger; deactivate and inspect existing execution history. If the implementation offers an authenticated HTTP action, configure and exercise it as an additional conditional check.
- **Oracle:** inactive workflow does not affect records; active execution records version, trigger, evaluated outcome, attempted actions, result/time/error; deactivation preserves history. If authenticated HTTP action is offered, it uses the configured OAuth client-credentials connection and exposes response status or connection failure.
- **Negative/control:** actor lacking workflow access cannot author/activate; denied record permissions are not elevated by workflow execution. Absence of optional condition/action variants is not a failure unless separately required by an approved task contract.
- **Final suite:** `FIN-04-WORKFLOW-EXECUTION`.
