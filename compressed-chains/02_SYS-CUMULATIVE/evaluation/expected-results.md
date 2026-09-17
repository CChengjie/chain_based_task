<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-01/expected-results.md -->
# C311-REF-SYS-01 Expected Results

## Pass oracles

| Behavior / source | Pass condition | Failure condition |
| --- | --- | --- |
| `BE-SYS01-01` / `4.3.2`, `6.5.1` | An unauthenticated protected API request returns HTTP 401 with `UNAUTHENTICATED` and causes no protected state change. | A protected value is returned, mutation occurs, or the source-defined status/code is wrong. |
| `BE-SYS01-02` / `4.1.1`, Table `4.1.1-A`, `4.3.1`, `6.5.1` | Authenticated actor lacking permission gets HTTP 403 / `FORBIDDEN`; mutation has no effect. Role action matrix matches only those source-defined capabilities under test. | Hidden UI control is the only enforcement; API succeeds; state changes on denial; role grant leaks unrelated capability. |
| `BE-SYS01-03` / `4.1.1`, Table `4.1.1-A`, `4.2.2`-`4.2.3` | Out-of-scope request is absent from list/search, direct access is denied, and write/comment has no effect; authorized in-scope action remains available. | Out-of-scope data is listed/read/mutated/commented, or in-scope authorized behavior is incorrectly denied. |
| `BE-SYS01-04` / `4.3.3`, `6.5.1` | Direct public operation call has same auth decision as UI-mediated operation. | Altering/skipping client interaction bypasses authorization. |

## Negative/control cases

- Missing credentials versus a valid but ungranted actor: distinguish 401/`UNAUTHENTICATED` from 403/`FORBIDDEN` per `4.3.1`-`4.3.2`.
- Attempt cross-department and cross-district access independently where fixtures support each boundary; do not infer both from a single scope dimension.
- Make one allowed operation and one forbidden operation as the same actor to detect overbroad grants.
- Verify denied mutation did not create/update/comment/assign a record. Audit side effects are covered by `9.7.1`/SYS-04 final suite, not inferred here.
- UI hidden/disabled state is not proof of server authorization; a direct API denial is mandatory.

## Permitted variation

The UI wording/layout and API error envelope fields beyond the explicit status/error code may vary unless another source provision fixes them. Timing is not scored except that the authorization decision must apply to the attempted operation. No assumption about role inheritance implementation, policy flattening, endpoint names, or revocation cache interval is permitted.

## Prohibited inference and scoring boundary

- Do not pass based on source inspection, presence of RBAC code, role CRUD response, hidden buttons, or a staged adapter route returning a canned denial.
- Generic role/user/membership administration and flattened permission representation are `AUTHOR-DERIVED` / `PREREQUISITE`; exclude from City311 requirement coverage.
- A synthetic unscoped object does not prove `4.2.2`-`4.2.3`; mark scope behavior deferred until actual requests and fixture scopes exist.
- A passing API test does not satisfy `4.3.3` UI-route requirement. Final assembled reference must pass the actual browser denial flow.

## Incremental and final acceptance

At this node, predecessor B (FND-05) is expected to fail the newly introduced role authorization scenarios; the SYS-01 ref answer must pass all applicable SYS-01 delta checks. If the FND-05 baseline already enforces a tested behavior, mark it inherited rather than requiring B to fail it. Final reference must pass deduplicated `FS-AUTH-ROLE-MATRIX`, `FS-AUTH-RECORD-SCOPE`, `FS-AUTH-HTTP-ERRORS`, `FS-AUTH-UI-DENIAL`, and `FS-BASELINE-AUTH-CONTINUITY` against actual seeded City311 data. No numeric 100/100 score is justified until source-backed assertions and fixture operations are frozen.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-02/expected-results.md -->
# C311-REF-SYS-02 Expected Results

## Pass oracles

| Behavior / source | Pass condition | Failure condition |
| --- | --- | --- |
| `BE-SYS02-01` / `3.3.2` | Seed employee can log in and out; post-logout protected route/session is unavailable. | Seed login broken or local session remains usable after logout. |
| `BE-SYS02-02/03` / `7.5.1`-`7.5.2` | Staff can complete supplied OIDC and SAML login; constituent can complete supplied OIDC login and reaches correct account/session. | Wrong actor, no session, unsupported provider journey, or external real provider dependency. |
| `BE-SYS02-04` / `7.5.3(a)` | Account creation occurs only after required claims validate; invalid/missing claim leaves no created account. | Invalid identity creates or authenticates an account. |
| `BE-SYS02-05` / `7.5.3(b)` | Matching verified email shows explicit link confirmation; no link before consent; cancel preserves separate accounts; confirm links the intended account without duplicate. | Silent auto-link, link before confirmation, wrong account, or duplicate. |
| `BE-SYS02-06/07` / `7.5.4` | Federated logout terminates local session; provider error returns to login with recoverable explanation. | Old session remains authenticated or provider failure strands/incorrectly authenticates user. |
| `BE-SYS02-08` / `6.5.2` | Auth cookies have HttpOnly, SameSite=Lax or stricter, and Secure in production. | Any required attribute absent/too weak. |
| `BE-SYS02-09` / `6.5.4` | Public/UI readback never reveals configured secret values. | Secret appears in visible response, page, or browser request/response. |
| `BE-SYS02-10..15` / `10.5.1`-`10.5.5` | Password flow meets exact current-password, public-response, eligible-mail, token one-time/15-minute lifetime, error distinction, strength, session revocation, and security notification requirements. | Any named subclause outcome differs; retry timing is not part of this node. |
| `BE-SYS02-16` / `10.5.6` | Identifier change retains current session, revokes other sessions, audits and notifies old/new IDs; conflict leaves identifier/sessions unchanged. | Wrong session effect, missing audit/notice, or partial mutation on conflict. |

## Negative/control cases

- Valid IdP identity vs missing/invalid required claims; existing verified-email match vs non-match; explicit cancel vs explicit link confirm.
- Provider failure must not leave a usable session; logout must invalidate a prior session, not just navigate to login.
- Known versus unknown reset email must have indistinguishable public response (`10.5.2(a)`); only eligible account receives reset link.
- Reset token: valid once; second use invalid; at exactly 15 minutes it is expired; newly issued token invalidates prior token. Distinguish `INVALID_RESET_TOKEN` from `EXPIRED_RESET_TOKEN` (`10.5.3`-`10.5.4`).
- Password below 12/above 128 characters or fewer than three character classes is rejected; accepted boundary cases meet cited rule. Do not add undocumented password rules.
- Login identifier collision preserves original identifier and every session (`10.5.6(e)`).

## Permitted variation and prohibited inference

UI copy may vary except that provider errors are recoverably explained; do not invent exact message text. SAML/OIDC provider internals, session persistence mechanism, reset token format, and IdP client storage are not scored. Never infer successful auth from IdP fixture callback alone. Do not read server environment or private auth tables. SCIM surface behavior is author-derived unless a separate customer clause is identified.

## Final composition and incremental validity

The immediate predecessor SYS-01 is expected to fail the newly introduced auth/federation/password lifecycle delta checks, while the SYS-02 reference passes each applicable scenario. If baseline auth already exists and a case is a continuation (`3.3.2`), classify it as inherited regression rather than requiring predecessor failure. The assembled reference must pass all final suite IDs in `source-clauses.md`, including actual UI journeys, fixture mail/provider side effects, and baseline authorization continuity. Do not claim full pass while the referenced Chapter 11 identity fixture contract is unavailable/unpinned.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-03/expected-results.md -->
# C311-REF-SYS-03 Expected Results

## Pass oracles

| Behavior / source | Pass condition | Failure condition |
| --- | --- | --- |
| `BE-SYS03-01` / `4.1.1`, Table 4.1.1-A, `4.3.3`, `6.5.1` | Platform admin can administer specified system settings; non-admin direct call is denied server-side with no public change. | Non-admin can alter config, or only UI visibility prevents operation. |
| `BE-SYS03-02/03` / `7.1.1`-`7.1.2` | Admin can configure listed organization/portal presentation; public font catalog includes exact three named families. | Missing named config option/font or unauthorized change. |
| `BE-SYS03-04` / `7.1.3`-`7.1.4` | Preview is available without publishing; explicit publish changes public view; history and rollback restore an earlier published state. | Draft/preview leaks publicly, publish is implicit, or rollback does not restore prior public state. |
| `BE-SYS03-05/06` / `7.1.5`-`7.1.6` | Each named content object supports draft, preview, publish, history, rollback; public portal reflects selected published version only. | Missing lifecycle operation or draft shown publicly. |
| `BE-SYS03-07..09` / `6.7.1`-`6.7.3` | EN/ES/VI available; English default/fallback; selector works pre/post login and retains choice in session/account; catalog coverage and missing-key fallback match source. | Missing language, wrong default/fallback, choice lost, or missing translation renders blank/unrelated text. |
| `BE-SYS03-10` / `8.4.1` | Language change preserves current page, server-saved state, and valid form field values while changing display language. | Route/value/state lost. |
| `BE-SYS03-11` / `10.7.1`-`10.7.2` | Brand/content exposes version/updated_at; stale write is HTTP 409 `VERSION_CONFLICT`; stored resource remains at current value/version. | Stale write overwrites, returns wrong status/code, or mutates current state. |

## Negative/control cases

- Unauthorized manager direct publish attempt; verify no public effect.
- Preview versus published state and draft versus public state are compared independently.
- Roll back to a prior published version and verify the public page, not only admin history.
- Exercise language selection while logged out and logged in; exercise missing translation independently from supported translation.
- Stale concurrent write must not clobber fresh write; `VERSION_CONFLICT` is exact per source.

## Permitted variation and prohibited inference

Source does not prescribe admin URL, button labels, visual layout, specific settings API, storage schema, generic org/app CRUD, or optimistic concurrency for unrelated settings. Do not score these. A passing generic locale/settings adapter is not proof of a customer portal journey. Do not infer persistence from rendered state without refresh/restart readback.

## Incremental and final acceptance

SYS-03 delta requires the relevant actual brand/content/localization behavior at final browser surface; generic platform settings APIs alone do not pass. Prior nodes' auth/RBAC must remain intact (inherited regression). The assembled ref must pass all final suite IDs in `source-clauses.md` with browser/API against the same pinned runtime and seed. Keep brand/content concurrency and persistence separately reported; do not collapse a stale-write failure into a general “settings works” pass.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-04/expected-results.md -->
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

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-05/expected-results.md -->
# C311-REF-SYS-05 Expected Results

## Pass oracles

| Behavior / source | Pass condition | Failure condition |
| --- | --- | --- |
| `BE-SYS05-01` / `7.7.1` | Portal, staff and API submissions support the same Chapter 9 attachment contract. | Any path bypasses validation or association rules. |
| `BE-SYS05-02/03` / `9.4.1`-`9.4.2` | Up to five files, each <=10 MiB; only listed MIME types accepted. | Sixth/oversize/disallowed type accepted or allowed boundary rejected. |
| `BE-SYS05-04` / `9.4.3` | Path components stripped before 1-120-character filename check; validation precedes request creation; invalid input leaves request count unchanged. | Path trick bypasses length, request created before validation, or count changes on invalid attachment. |
| `BE-SYS05-05` / `9.4.4(a)`, Chapter 4 | Download permission exactly follows request view permission, including direct URL and current authorization at download time. | Unauthorized actor receives bytes or in-scope actor is incorrectly denied. |
| `BE-SYS05-05` / `9.4.4(b)`, `11.1.3` | External payload contains attachments only when companion contract explicitly requires; otherwise only named allowed fields are visible. | Unrequested attachment bytes or disallowed sensitive fields leak. |
| `BE-SYS05-06/07` / `7.10.3`, `6.5.3`, `11.5.7` | Authorized template preview/send works; sanitization preserves allowed tags/attributes and removes content outside listed allowlist before store/render. | Unauthorized send, script/unsupported markup executes/renders, or required allowed markup is lost. |
| `BE-SYS05-08/09` / `7.12.1`, Table `9.8.1-A` | All five minimum reports are available with exactly the required fields below and role-based access. | Missing report/field, substituted field semantics, or unauthorized data. |
| `BE-SYS05-10/14` / `9.8.2`, `9.8.6` | Date/vocabulary filters, multi-sort, one group, saved definitions, entity/field coverage and stated column/group/sort limits work. | Filter/sort/export does not match visible report, limits violated, or save/reopen loses definition. |
| `BE-SYS05-11` / `9.8.3` | Saved report belongs to creator; sharing scope is equal or narrower than creator's current record scope. | Share broadens scope or another actor gains unshared report/data. |
| `BE-SYS05-12` / `9.8.4` | Contact export has exact required fields and only verified email, `opt_out=false` rows. | Any unverified/opted-out row or missing field. |
| `BE-SYS05-13` / `9.8.5` | UTF-8 CSV, header, comma delimiter, RFC 4180 quoting, CRLF and ISO 8601 timestamps. | Encoding, quoting, line ending, header or timestamp deviation. |
| `BE-SYS05-15` / `9.6.4`-`9.6.5` | Active custom field appears in all named surfaces; edits/deactivation retain old stored values and audit history. | Surface omission, value loss, or history loss. |

### Exact minimum-report field oracle from Table 9.8.1-A

| Required report | Required field(s) |
| --- | --- |
| Request volume | Count by created date, service type, department, district, source channel, and origin class. |
| Request status and age | Request number, service type, department, status, created time, last update, and age. |
| Assignment workload | Primary assignee, collaborator count, active request count, and overdue reminder count. |
| Resolution performance | Request number, service type, submitted time, resolved time, elapsed duration, and reopened flag. |
| Follow-up activity | Request number, action type, actor, time, visibility, and department. |

## Negative/control cases

- Test exact and just-over limits separately: 5 vs 6 files; 10 MiB vs >10 MiB; filename 1/120 vs 0/121 chars after stripping path.
- Attempt download anonymously, as authenticated unrelated scope, and after permission is revoked; compare bytes unavailable on denied paths.
- CSV data includes commas, quotes, CR/LF, Unicode and timestamp values so RFC 4180/UTF-8/CRLF is genuinely exercised.
- Email export includes verified opted-in, verified opted-out, unverified opted-in, and no-email contacts.
- Report creator with narrow scope shares to equal/narrower and attempts broader scope; broadening must be prevented.
- Rich HTML fixture includes every allowed tag/attribute and representative disallowed tags/attributes. Do not expand the allowlist beyond `11.5.7`.

## Permitted variation and prohibited inference

Exact UI labels, report visual layout, storage backend, attachment identifier format, and expression language are not prescribed. Do not score generic “sensitivity level” CRUD or arbitrary host-code sandbox as customer behavior: node plan has `NO DIRECT SOURCE CLAUSE` for these. Authorization/data-minimization outcomes are scored under explicit clauses above. Don't substitute SQL, object-store metadata, source code, a staged adapter, or fixed canned CSV for actual public product interactions.

## Incremental and final acceptance

SYS-05 reference must pass applicable attachment/template/report deltas while preserving auth, audit, mail and persistence behaviors inherited from SYS-01..04. The exact Table 9.8.1-A cells are transcribed above. Final suite must run against the actual assembled City311 reference and public seed, with real UI journeys plus API/runtime oracles; deduplicate shared authorization, mail and audit assertions. Do not claim full source coverage until every applicable Chapter 9 MUST has an executable oracle and runtime evidence.

