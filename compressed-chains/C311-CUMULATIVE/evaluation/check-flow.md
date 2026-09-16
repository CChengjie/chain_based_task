<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-01/check-flow.md -->
# C311-01 check flow

## C31101-API-01 — service-request public contract
- **Source/status:** 11.6.1-11.6.6, 9.2.1, 15.1.1 DELTA.
- **Actor/seed:** authorized integration client with `service_requests.write`; disposable run, unique `Idempotency-Key`, valid service type and controlled clock.
- **Precondition/actions:** send valid JSON to the exact specified POST; replay identical body, then reuse key with changed body. Send malformed body, no token, and token without scope as separate requests.
- **Oracle:** success 201 with required fields/status/links; equivalent replay 200 original body; changed body 409 `IDEMPOTENCY_CONFLICT`; malformed 422 `VALIDATION_ERROR`; auth 401; scope 403; error object follows 11.6.6.
- **Side effects/atomicity:** exactly one request for new+equivalent replay; invalid/auth failures create none. Cleanup via supported operation or reset isolated seed.
- **Final ref:** `Resident request lifecycle`, `Resident request lifecycle`.

## C31101-VOC-01 — fixed vocabularies
- **Source/status:** 15.1.1/table DELTA. Exercise values via public request/status/relationship/reminder/language/custom-field surfaces as they are introduced; unknown values must not be treated as valid. Source defines legal values but not a universal error code.
- **Final ref:** `Seed and vocabulary`.

## C31101-PREREQ-01 — generated projection/mocks
OpenAPI generation, DTO symbols, deterministic mock implementation are AUTHOR-DERIVED tooling. Do not score artifact existence as a customer MUST.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-02/check-flow.md -->
# C311-02 check flow

## C31102-PORTAL-01 — submit and stable number
- **Source/status:** 7.6.1-7.6.2, 8.3.2, 9.2.1-9.2.3, 13.4.2-13.4.3, 15.2.3, 12.1.2 DELTA.
- **Actor/seed:** anonymous constituent, plus authenticated constituent control; deterministic 2026 run seed whose next number is `SR-2026-00041`; mail fixture.
- **Actions:** submit one valid request from each channel; observe confirmation/captured message; repeat concurrent API requests only in the API contract scenario.
- **Oracle:** one request per successful action, generated unique stable number, status `SUBMITTED`, correct source channel/origin default and confirmation email. First seeded next number matches 15.2.3.
- **Negative/atomicity:** invalid input leaves no partial request; cleanup test requests/mail via isolated reset.
- **Final ref:** `Resident request lifecycle`, `Runtime and preservation`.

## C31102-DRAFT-01 — saved draft lifecycle
- **Source/status:** 7.9.2, 3.4.2, 13.3.2 DELTA; 12.1.2 UI.
- **Actor/seed:** authenticated constituent, one disposable saved draft.
- **Actions/oracle:** save, refresh, reopen; verify owner and authorized staff visibility, edit then submit and verify draft obtains request number; verify draft still accessible before edit/submit/delete.
- **Negative:** anonymous user cannot create the authenticated save-draft behavior; unauthorized staff cannot inspect; no number while still DRAFT (9.2.1). Cleanup via supported delete/reset.
- **Final ref:** `Resident request lifecycle`, `Runtime and preservation`.

## C31102-LOOKUP-01 — privacy-safe status inquiry
- **Source/status:** 7.9.3-7.9.4, 12.1.3, 12.3.3 DELTA.
- **Actor/seed:** anonymous; one request with public history and fixed email.
- **Actions/oracle:** exact credential pair shows public status/history/action/time/department; wrong ID and wrong email both return same generic not-found with empty detail.
- **Side effects/cleanup:** read-only; final ref `Resident request lifecycle`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-03/check-flow.md -->
# C311-03 check flow

## C31103-ATT-01 — validation before request creation
- **Source/status:** 7.7.1, 9.4.1-9.4.3, 11.6.2/11.6.5(c), 14.1.1 upload DELTA.
- **Actor/seed:** anonymous resident plus authorized API client; isolated run; valid and invalid test files; initial request count known.
- **Actions:** submit 0, 1, 5 valid attachments; boundary 10 MiB and 120-char path-stripped name; negative 6 files, oversized, disallowed MIME and bad filename; exercise malformed API attachment.
- **Oracle:** allowed media list and limits hold; rejected attachment does not create request (count unchanged); successful submission associates files; UI gives field-level validation while preserving other valid values.
- **Atomicity/side effects:** no partially submitted request or accessible invalid attachment; no assertion about internal staging artifacts. Cleanup only isolated run; remove test files through supported user operation or reset.
- **Final ref:** `Resident request lifecycle`.

## C31103-ATT-02 — authorized download and persistence
- **Source/status:** 9.4.4(a), 13.3.1-13.3.2 INHERITED.
- **Actor/seed:** request viewer inside scope and non-viewer outside scope.
- **Actions/oracle:** download via supported product control; compare content bytes/metadata; restart only app container and download again.
- **Negative:** out-of-scope actor cannot download by direct address; no byte leak. Cleanup disposable request/volume.
- **Final ref:** `Resident request lifecycle`, `Runtime and preservation`, `Authentication and role scope`.

## C31103-SOURCE-GAP-01 — staged receipt lifecycle
Receipt expiry and orphan cleanup have no numeric/source oracle. Log as unresolved source gap; exclude receipt IDs/GC timing from customer score.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-04/check-flow.md -->
# C311-04 check flow

## C31104-ID-01 — federation, linking and session
- **Source/status:** 7.5.1-7.5.4, 11.3.2-11.3.9 DELTA; authZ 4.3.3/6.5.1 inherited.
- **Actor/seed:** provider fixtures and task-supplied dummy identities; local account with verified matching email; fixed clock.
- **Actions/oracle:** OIDC member/staff and SAML staff login; confirm no account link before explicit user confirmation; test missing claims, invalid signature/audience/expired assertion/disallowed actor; logout IdP.
- **Oracle:** claims/roles map as specified; invalid identity fails and persisted account set stays unchanged; explicit link associates only after confirmation; session expires after 30m inactivity or 8h issuance, whichever first; logout invalidates immediately.
- **Negative/side effects:** use disposable identities; never log tokens/assertions/PII. Reset fixture/local users.
- **Final ref:** `Authentication and role scope`, `Authentication and role scope`.

## C31104-ACCT-01 — password and identifier lifecycle
- **Source/status:** 9.1.1-9.1.2, 10.5.1-10.5.6 DELTA.
- **Actor/seed:** test constituent with at least two sessions and verified mailbox; deterministic clock.
- **Actions/oracle:** compare forgot responses across known/unknown emails; consume reset token twice, test expired/newer token, policy boundaries; verify sessions/mail/audit; reauthenticate and change identifier, then collision.
- **Atomicity:** collision preserves identifier and sessions; reset failure does not alter credential; successful action revokes required sessions.
- **Cleanup:** revoke fixture messages/sessions and restore disposable account. Final ref `Authentication and role scope`, `Reports, exports, audit and privacy`.

## C31104-LOCALE-01
Change preference before/after sign-in; verify session/account retention and preserve valid form state per 6.7.2/8.4.1. Final ref `Browser compatibility`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-05/check-flow.md -->
# C311-05 check flow

## C31105-STAFF-01 — scoped request operations
- **Source/status:** 4.1/Table, 4.2, 4.3, 7.8.2-7.8.4, 7.9.1, 10.1-10.2.6, 12.2.1-12.2.3 DELTA.
- **Actor/seed:** service agent, supervisor, manager and platform admin with different dept/district memberships; requests across scopes/statuses; mail fixture.
- **Actions:** exercise each 12.2.2 queue filter; agent performs permitted triage/valid state transitions; attempt invalid edge; manager reassigns to authorized staff.
- **Oracle:** boundary row omitted from lists/search and direct access denied; allowed actions update state; invalid transition leaves record unchanged with `INVALID_STATUS_TRANSITION`; reassignment keeps status/collaborators and audit records actors/reason/time; notifications reach specified recipients.
- **Atomicity/cleanup:** each transition/audit unit consistent; clean isolated request and mail captures.
- **Final ref:** `Staff request lifecycle`, `Authentication and role scope`, `Customer-system integrations` if external order changes.

## C31105-STAFF-02 — notes, reminders, duplicates/bulk
- **Source/status:** 7.8.3-7.8.4, 7.9.5, 9.3.5-9.3.7, 10.3-10.4, 12.2.3 DELTA.
- **Actor/seed:** authorized staff, visible request, deterministic clock, duplicate candidates; mail/in-app fixture.
- **Actions/oracle:** append note, reminder transitions, select eligible duplicate group, confirm bulk operation; force one stale/invalid selection.
- **Oracle:** note immutable with author/local time; reminder lifecycle as 10.4; bulk confirmation count/change and transaction all-or-none; failed member identified and none of selected requests change.
- **Negative:** outsider cannot see/mutate restricted item; cleanup isolated records/fixture. Final ref `Staff request lifecycle`, `Staff request lifecycle`.

## C31105-STATE-01 — complete permitted transition set
- **Source/status:** 10.1.1-10.1.5 and Table 10.1.1-A DELTA.
- **Setup:** create isolated records in each required starting state using supported operations; provide valid transition fields, actor roles, deterministic clock, and matching department/district. A requested `REOPENED` transition uses a portal-visible linked constituent request and an authorized supervisor/manager approval.
- **Actions:** exercise every allowed edge listed in §10.1.2 independently, including both `REOPENED` destinations; after each, read status, public history and audit through supported surfaces. Attempt a prohibited edge and a stale or unauthorized transition in separate cases.
- **Oracle:** each allowed edge reaches only its specified target, validates actor/required fields/current version first, commits atomically, creates one audit event and the required constituent-visible history event with resulting public status, transition date-time, and responsible department. Reopening does not resume staff work before supervisor/manager approval. Each invalid edge leaves the record unchanged and returns `INVALID_STATUS_TRANSITION` as specified.
- **Cleanup:** reset only isolated records/actors. Final ref `Staff request lifecycle`, `Authentication and role scope`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-06/check-flow.md -->
# C311-06 check flow

## C31106-SCOPE-01 — role/dept/district boundary
- **Source/status:** 3.3.6, 4.1.1/Table, 4.2.1-4.2.4, 4.3.1-4.3.3 DELTA/inherited.
- **Actor/seed:** seeded staff from at least two departments and districts; one in-scope and one cross-scope request; API tokens with/without grants.
- **Actions:** list/search then direct address, attempt update/comment, attempt administrator override with blank/nonblank reason.
- **Oracle:** cross-scope absent from list/search; direct UI has readable denial; API codes exactly 403 `FORBIDDEN` and unauthenticated 401 `UNAUTHENTICATED`; override without reason denied/no mutation; with reason succeeds and emits audit.
- **Side effects/cleanup:** permitted override affects only disposable request; evidence redact reasons if personal. Final ref `Authentication and role scope`, `Reports, exports, audit and privacy`.

## C31106-CONST-01 — profile, relations, origin class
- **Source/status:** 7.8.1, 9.1.1-9.1.3, 9.2.3-9.2.4, 9.3.1-9.3.4, 9.7.1-9.7.3 DELTA.
- **Actor/seed:** two constituents, staff, manager; relationship cases for primary requester/affected resident/reporter/property owner/org contact; mail fixture.
- **Actions/oracle:** profile edit and email replacement, add relationships/notifications, origin override with/without reason; inspect public relationship access and authorized history/audit.
- **Negative:** duplicate relationship combo, unauthorized edit, unverified email replacement cannot take effect; historical address/phone snapshots remain. Cleanup run fixture. Final ref `Staff request lifecycle`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-07/check-flow.md -->
# C311-07 check flow

## C31107-INT-01 — map fixture
- **Source/status:** 7.7.2-7.7.3, 9.5.1-9.5.3, 11.2.1-11.2.4, 15.3.1-15.3.2 DELTA.
- **Actor/seed:** resident; three recognized fixture addresses, whitespace/case variants, unknown address; local map fixture.
- **Actions/oracle:** call documented geocode contract (POST `/api/v1/geocode`); submit address, move/confirm marker; test missing auth/outage.
- **Oracle:** fixed canonical coordinate precision4/provider, normalization, unknown 404 `ADDRESS_NOT_FOUND` nonretryable, missing auth401 `MAP_UNAUTHENTICATED`, outage503 retryable; user coordinate authoritative and input retained on failure.
- **Cleanup:** reset fixture logs and disposable form. Final ref `Customer-system integrations`, `Resident request lifecycle`.

## C31107-INT-02 — mail/calendar/workflow target
- **Source/status:** 7.4, 7.3.5, 10.6, 11.4, 11.5 DELTA.
- **Actor/seed:** staff designer; local fixtures, dummy secrets, fixed time.
- **Actions/oracle:** ICS import/export/update/cancel by UID; send HTML mail and inspect captured fields/key; inject 421/451 retry and 550/553 permanent; workflow OAuth target success/error and credential rotation/masking.
- **Side effects:** exact once/retry semantics, no secret leakage; cleanup fixtures and reset saved config.
- **Final ref:** `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`.

## C31107-CW-GAP-01 — CivicWorks protocol
**Status:** SOURCE GAP. Companion `civicworks-consumer-system.implementer-input.md` absent from referenced inputs. Do not invent HTTP route, signature scheme, event schema, or retry policy; hold protocol-specific score. CRM state only checked once authoritative contract supplied.

## C31107-RT-01 — runtime configuration
Test local fixture endpoints from runtime variables; one missing/malformed required config prevents readiness with diagnostic; secrets absent from public response/log. Final ref `Customer-system integrations`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-08/check-flow.md -->
# C311-08 check flow

## C31108-CW-01 — order creation and signed event
- **Source/status:** 10.2.2-10.2.5 DELTA; protocol-specific 11.1.1 SOURCE GAP.
- **Actor/seed:** authorized staff; one eligible request; CivicWorks fixture configured from runtime; unique benchmark run ID.
- **Actions:** request assignment, observe fixture order; deliver valid event mapping each source-listed state; replay same event; deliver lower version; deliver invalid-signature event; simulate uncertain order-create response and exercise contract-defined recovery when available.
- **Oracle:** no more than one external order; CRM becomes ASSIGNED only on successful creation; state mapping exact; duplicate/older event creates no duplicate transition/side effects; invalid signature keeps state; uncertain create recovers using same idempotency key or source-case lookup.
- **Atomicity/side effects:** one corresponding transition and required side effects per accepted event; capture CRM history and fixture order. Cleanup isolated request/fixture.
- **Final ref:** `Customer-system integrations`, pending source contract.

## C31108-CW-GAP-01 — protocol verification
Must not run guessed endpoint/signature tests. Obtain `civicworks-consumer-system.implementer-input.md`, pin it with benchmark inputs, then add exact fixture request/event cases. Until then report SOURCE GAP, not pass/fail.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-09/check-flow.md -->
# C311-09 check flow

## C31109-CONFIG-01 — brand and public content versioning
- **Source/status:** 7.1.1-7.1.6, 12.4.1-12.4.2 DELTA; platform-admin auth inherited.
- **Actor/seed:** platform admin and visitor; currently published version; disposable branding/content values.
- **Actions/oracle:** draft/edit, preview at three widths, inspect live before publish, publish, history, rollback.
- **Oracle:** preview differs while live remains unchanged; publish makes selected version public; rollback restores immediately previous published version; required font choices, logo alt, contrast and named content lifecycle hold.
- **Negative/side effects:** non-admin denied; unpublished content never public. Cleanup restore seed version.
- **Final ref:** `Configuration and administration`.

## C31109-CFG-02 — category/custom field
- **Source/status:** 7.8.5, 7.12.2, 9.1.1, 9.6.1-9.6.5, 15.1.1 DELTA.
- **Actor/seed:** admin; two contacts (one assigned to category/field value); authorized staff and report/export access.
- **Actions/oracle:** add/rename category; attempt deactivate while in-use; add custom field, enter value, search/report/export, edit/deactivate field.
- **Oracle:** exactly one active primary category; in-use category remains active until reassignment; field appears across every named surface and old values/audit survive changes.
- **Cleanup:** delete isolated definition only if supported; otherwise reset isolated seed. Final ref `Configuration and administration`.

## C31109-HELP-01 — contextual help
- **Source/status:** 7.13.1-7.13.2, 12.4.3, 15.4.1 DELTA.
- **Actions/oracle:** open each of the eight fixed help keys at its named surface; compare initial English exactly; verify content can be localized/versioned, work retained, and focus returns on close. See the exact key/surface/text oracle in `expected-results.md`.
- **Final ref:** `Configuration and administration`, `Browser compatibility`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-10/check-flow.md -->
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

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-11/check-flow.md -->
# C311-11 check flow

## C31111-FINAL-UI-01 — end-to-end public journey
- **Source/status:** 6.2-6.4, 6.7, 7.6-7.9, 8.1-8.4, 12.1/12.3/12.5 DELTA browser realization; underlying clauses INHERITED.
- **Actor/seed:** anonymous visitor plus an authenticated constituent only when runtime fixtures explicitly supply a usable credential-to-constituent mapping. Appendix 15.2.2 guarantees two constituent records, not constituent login credentials; without that mapping, authenticated constituent/profile/draft subscenarios are `BLOCKED: SOURCE/fixture gap`, not pass or fail. Use deterministic clock and map/mail fixtures; request sequence starts from the seeded next number.
- **Actions:** execute submit, draft, lookup-match/mismatch, profile/language, validation and recovery journey across supported viewport/client matrix.
- **Oracle:** correct fields/status/number/confirmation/email; privacy-safe mismatch; language/valid input/session continuity; responsive layout, WCAG semantics/focus and equivalent server outcome.
- **Side effects/cleanup:** one request per successful submit, none per invalid submit; clear test data via supported means/reset fixture.
- **Final ref:** `Full final-reference union`, `Browser compatibility`, `Full final-reference union`.

## C31111-FINAL-UI-02 — end-to-end staff/admin journey
- **Source/status:** 4.1-4.3, 7.1-7.5, 7.8-7.13, 9-12 DELTA browser realization; earlier API/domain checks inherited.
- **Actor/seed:** service agent, manager and platform admin across scopes; seeded states/accounts; fixtures.
- **Actions/oracle:** staff process valid request, reject out-of-scope/invalid transition, verify audit/notification; admin publishes and rolls back config; run report/export and help.
- **Atomicity:** only successful action changes domain state; bulk/fixture actions exact-once; all required side effects match their source clauses.
- **Cleanup:** revert brand/content; reset disposable requests/fixtures. Final ref `Full final-reference union`, `Full final-reference union`.

## C31111-TIME-01 — display-time presentation
- **Source/status:** 6.6.2(a)-(b) DELTA final-browser realization; 6.6.3(a) inherited API contract, 6.6.3(b) SHOULD.
- **Setup/actions:** use deterministic timestamps in standard time, daylight time, and around a clock-change boundary. Inspect the same instant in request detail, reminder/history, and supported API/export views.
- **Oracle:** user-visible values match `MM/DD/YYYY h:mm a ET`; verify the wall time reflects the EST/EDT offset applicable to the instant, without requiring the UI to spell out `EST` or `EDT`. Machine-readable timestamps use ISO 8601 with explicit UTC offset. Do not require the optional `Z` suffix.
- **Cleanup:** read-only fixture records; reset only isolated clock/seed after capture. Final ref `Runtime and preservation`, `Staff request lifecycle`, `Reports, exports, audit and privacy`.

## C31111-FINAL-API-RT-01 — non-browser final suite
Run documented API contracts (11.2, 11.4-11.7), clean/migrated startup, health, restart/seed, scope negatives, callback only when CivicWorks companion exists. Keep runtime/fixture checks outside Playwright UI assertion. Final ref `Runtime and preservation`, `Resident request lifecycle`, `Customer-system integrations`, `Full final-reference union`.

