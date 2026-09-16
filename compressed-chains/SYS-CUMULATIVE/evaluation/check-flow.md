<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-01/check-flow.md -->
# C311-REF-SYS-01 Check Flow

## Classification

- Source-backed black-box assertions: API authorization outcomes from `4.1.1`, Table `4.1.1-A`, `4.2.2`-`4.2.3`, `4.3.1`-`4.3.3`, and `6.5.1`.
- `PREREQUISITE`, not customer score: deployability and test identity setup.
- `AUTHOR-DERIVED`, not customer score: generic user/role CRUD and adapter route coverage.
- Browser UI behavior is deferred to the assembled reference (`FS-AUTH-UI-DENIAL`).

## Deterministic setup

1. Pin candidate commit, browser/runtime versions, isolated deployment, and published seed revision. Reset to the public seed (`3.4.1`, Appendix `15.2`) for the complete-ref run. Use a unique run namespace for any supported disposable test data.
2. Freeze time at fixture `BENCHMARK_NOW`; configure a no-network identity/session fixture using documented product setup. Never place credentials in traces or reports.
3. Load actor roles and department/district assignments from the public seed/fixture manifest. Record role, department, district, and authentication state in evidence, with secret values redacted.
4. Confirm the target operation and object are actual candidate public product operations. If unavailable, mark the case `BLOCKED/DEFERRED`, not pass, and do not call the staged reference adapter.

## Ordered checks

1. Run `SYS01-PW-API-01`: unauthenticated protected read and harmless mutation; record status/error code and before/after public state.
2. Run `SYS01-PW-API-02`: authenticated actor without grant; assert source-defined 403/`FORBIDDEN`, unchanged state, then (only if permission vocabulary is source-backed) grant the minimal role and verify the permitted action.
3. Run `SYS01-PW-API-03`: direct operation call independent of rendered controls; assert authorization still holds.
4. If the complete City311 fixture exists, run `SYS01-PW-API-04` with two departments and district scopes. Compare public list/search results and direct-access outcomes; attempt write/comment with the out-of-scope actor and verify no side effect.
5. In final assembly only, run true UI `FS-AUTH-UI-DENIAL` against the actual employee application and capture denial state without protected record content.
6. Restore fixture to public seed; revoke temporary grants; delete only records created by this run through supported product operations. Never truncate shared databases or remove unrelated audit history.

## Evidence to retain

Candidate SHA; seed/fixture version; actor-role/scope matrix with identifiers pseudonymized; Playwright request summaries (method, route template, status, error code); public before/after state; denial UI screenshot at final suite; redacted logs; cleanup result. No authorization header, password, secret, attachment body, or resident PII.

## Final suite IDs

Final union membership: `FS-AUTH-ROLE-MATRIX`, `FS-AUTH-RECORD-SCOPE`, `FS-AUTH-HTTP-ERRORS`, `FS-AUTH-UI-DENIAL`, and `FS-BASELINE-AUTH-CONTINUITY`. Keep SYS-01-only generic CRUD checks in author-derived platform evidence, not the source coverage score.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-02/check-flow.md -->
# C311-REF-SYS-02 Check Flow

## Deterministic setup

1. Pin candidate commit, browser versions, identity fixture version/config, mail fixture, seed revision, and isolated tenant. Reset from public seed (`3.4.1`, Appendix `15.2`) and use only synthetic identities.
2. Freeze clock at `BENCHMARK_NOW`; fixture must support advancing exactly to token issue time + 15 minutes and resetting. Set OIDC/SAML claims for valid, missing-required-claim, and verified-email-match actors.
3. Create isolated browser contexts for each actor/session. Prevent real external network, disable screenshots/traces that record secrets or redact them before retention.
4. Record initial public account/session state and baseline mail-fixture capture. Verify fixture can inject IdP failure and restore successful response.

## Ordered flow

1. Run `SYS02-PW-UI-01` for seeded staff local login/logout (`3.3.2`). Confirm protected access is unavailable after logout.
2. Run staff OIDC and SAML journeys (`SYS02-PW-UI-02`) and constituent OIDC (`SYS02-PW-UI-03`); capture final actor identity, callback outcome, and account state.
3. Test invalid/missing claims and assert no user/account side effect (`7.5.3(a)`).
4. Test verified-email collision twice: decline/cancel link and verify no relationship change; then explicitly confirm and verify one intended account linkage (`7.5.3(b)`).
5. Inject provider failure and assert recoverable login return; then perform successful login/federated logout and test old local session (`7.5.4`).
6. Inspect cookie attributes and public configuration/readback for secrets (`6.5.2`, `6.5.4`). Redact all cookie values.
7. Exercise password change, forgot-password parity, reset issuance/expiration/reuse, strength boundaries, reset session invalidation, identifier change session/audit/mail outcomes, and collision atomicity (`10.5.1`-`10.5.6`). Drive time via fixture, not sleeps.
8. Verify prior sessions against an actual protected public product operation after each required invalidation; collect mail and audit through supported fixture/product views.
9. Restore public seed and IdP/mail fixtures; remove only test identities/data created for this run through supported operations. Preserve baseline seeded actors and audit evidence required for evaluation.

## Evidence and final suite

Retain candidate SHA, seed/fixture versions, actor pseudonyms, claim class (not claim values), UI journey outcomes, public request status/error classes, cookie attribute names only, before/after account/session counts, redacted mail capture metadata, audit event metadata, and cleanup result. Final IDs: `FS-BASELINE-LOGIN`, `FS-STAFF-FEDERATION`, `FS-CONSTITUENT-OIDC`, `FS-FEDERATION-FIRST-LINK`, `FS-FEDERATION-LOGOUT-ERROR`, `FS-SESSION-COOKIE`, `FS-SECRET-REDACTION`, `FS-PASSWORD-LIFECYCLE`, `FS-ACCOUNT-MAINTENANCE`, `FS-BASELINE-AUTH-CONTINUITY`.

## Isolation warning

The test must not use the staged SYS-02 adapter as identity evidence. An IdP fixture response alone does not prove the product created the correct account, linked only after consent, terminated sessions, emitted audit/notice side effects, or enforced cookie attributes.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-03/check-flow.md -->
# C311-REF-SYS-03 Check Flow

## Deterministic setup

1. Pin reference commit, browser/runtime matrix, public seed revision, locale catalog, and isolated app origin. Reset product data to public seed (`3.4.1`, Appendix `15.2`); record public branding/content baseline through the actual app.
2. Seed only fixture-approved synthetic platform-admin, department-manager, constituent, published brand/content version, prior version, and translation catalog. Freeze `BENCHMARK_NOW`; make each write use a unique run marker.
3. Capture the relevant public English/Spanish/Vietnamese views and pre-run version tokens using public views/operations; no direct SQL as primary oracle.

## Ordered checks

1. Execute `SYS03-PW-UI-01`: allowed admin edit/preview/publish/rollback and denied non-admin publish. Compare public portal before preview, after publish, and after rollback.
2. Execute `SYS03-PW-UI-02` on source-defined content objects. Verify draft remains private, selected publish visible, rollback restores prior visible content.
3. Execute `SYS03-PW-UI-03`: English default; Spanish and Vietnamese selector before/after login; browser-session/account choice; missing-key English fallback.
4. Execute `SYS03-PW-UI-04`: preserve route, valid values, and saved state while changing language.
5. Execute API concurrency pair `SYS03-PW-API-02`: first write with version V succeeds; stale write with V receives 409/`VERSION_CONFLICT`; re-read verifies current value/version unchanged by stale attempt.
6. Direct-call non-admin publish (`SYS03-PW-API-01`) even if button is hidden; assert server-side denial.
7. At final assembly, refresh and restart only app container with DB/volumes retained, then verify published state and language/account preference persistence where source requires it (`3.4.2`, `6.7.2`).
8. Restore public seed and original brand/content fixture through supported UI/API; remove only this run's drafts/versions where removal is allowed. Never delete baseline versions or audit evidence.

## Evidence and final suite

Retain candidate SHA, fixture/catalog revision, actor roles, anonymized operation summaries, screenshots of preview/published/rollback and locale journeys, public before/after view hashes/content excerpts excluding secrets, API statuses/error codes, version tokens (non-secret), restart result, and cleanup result. Final IDs: `FS-ADMIN-ROLE-GATES`, `FS-BRANDING-CONTENT`, `FS-PORTAL-LOCALIZATION`, `FS-BRAND-CONTENT-CONCURRENCY`, `FS-BRAND-CONTENT-PERSISTENCE`, `FS-BASELINE-CONTINUITY`.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-04/check-flow.md -->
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

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-05/check-flow.md -->
# C311-REF-SYS-05 Check Flow

## Deterministic setup

1. Pin candidate SHA, browser/API/runtime versions, seed, object-storage fixture and mail fixture. Reset isolated tenant to public seed (`3.4.1`, Appendix `15.2`); preserve a fixture baseline attachment for migration continuity.
2. Load synthetic dataset for all five Table 9.8.1-A reports, department/district scopes, verified and unverified emails, opted-in/out contacts, custom fields, and known timestamps. Freeze `BENCHMARK_NOW` and timezone expectations from source (`6.6.1`).
3. Prepare synthetic allowed files at exact boundary sizes/types and invalid files: 5/6 attachments, 10 MiB/over-limit, supported/disallowed MIME, 1/120/over-120 filename characters after path stripping. Avoid storing file bytes in Playwright traces.
4. Configure separate Dept A/B employee, platform admin, and constituent accounts. Confirm object storage and mail fixture are isolated and externally observable through supported fixture interfaces.

## Ordered checks

1. Upload valid attachment through public portal; verify same request association and authorized download. Run invalid matrix and compare public request counts before/after (`9.4.1`-`9.4.3`).
2. Attempt attachment download anonymously and cross-department; check list visibility, direct URL, and a request after permissions change. Verify no file bytes leak (`9.4.4`, Chapter 4).
3. Refresh and restart app only with volume retained; re-download authorized baseline/new attachment and confirm association (`3.3.4`, `3.4.2`, `13.3.1`).
4. Through actual report directory, open each minimum report, compare displayed fields against Table 9.8.1-A, then test filters, multi-sort, one grouping dimension, save/reopen, narrower/equal share, and export (`7.12.1`, `9.8.1`-`9.8.3`, `9.8.6`).
5. Validate contact email export rows/fields and exclusion conditions; validate CSV bytes exactly (`9.8.4`-`9.8.5`).
6. Verify active custom fields in authorized form, search, details, report, CSV/API; change/deactivate a field and confirm old value and audit history remain (`9.6.4`-`9.6.5`).
7. Create/select email template, include allowed/disallowed markup, preview and send via fixture. Inspect rendered/sent HTML and capture; assert only source-allowed tags/attributes remain (`6.5.3`, `11.5.7`, `7.10.3`).
8. Observe CivicWorks payload only through public fixture capture and compare permitted projection; do not inspect internal serializer (`11.1.3`, companion fixture contract).
9. Reset fixture/test data via supported operations or destroy only the isolated run tenant. Preserve baseline evidence; do not clean shared DB/object storage.

## Evidence to retain

Candidate/fixture hashes, actor scope pseudonyms, request counts before/after invalid submissions, upload/download public outcomes, file metadata and non-sensitive test-file hashes, sanitized HTML DOM/fixture capture, report screenshots, report row summaries, CSV raw bytes for synthetic data, role/share matrix, before/after custom-field observations, CivicWorks captured payload projection, restart result, and cleanup status. Final suite IDs as listed in `source-clauses.md`.

