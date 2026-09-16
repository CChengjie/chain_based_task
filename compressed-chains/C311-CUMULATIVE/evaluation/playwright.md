<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-01/playwright.md -->
# C311-01 Playwright plan

This node has no required browser UX for API projection. Use Playwright `APIRequestContext` only against the source-defined `POST /api/v1/service-requests` and `GET /api/v1/export/{entity}`. Validate exact controlled values, response shapes/statuses and public error behavior. Do not call generator routes, undocumented schema endpoints, or guessed CRUD paths.

Input cases: valid request with optional location/attachment/custom field; malformed field; missing auth; missing scope; equivalent idempotent replay; same key/different body. Export cases are deferred until the export behavior node if not present here. Browser UI flows are owned by C311-02/11.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-02/playwright.md -->
# C311-02 Playwright plan

**C31102-UI-01:** As anonymous resident, use the named submit form (service type, summary, description, email, address, map marker, attachments, consent); submit valid request and verify confirmation/request number. As authenticated member, save a draft, refresh, and submit it. Use matching number/email status lookup, then wrong-number and wrong-email cases; both mismatches must be indistinguishable and show no request details.

**APIRequestContext:** exact `POST /api/v1/service-requests` contract only. Test equivalent replay and conflicting key as 11.6.3 specifies; compare durable count and original response. No private lookup URL/route may be invented; if anonymous lookup endpoint is not specified, verify through its public UI only. Authenticated and anonymous flows share domain fields where source says so.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-03/playwright.md -->
# C311-03 Playwright plan

**C31103-UI-01:** Resident adds permitted attachments, submits, then opens/downloads them as an authorized viewer; another role outside request scope cannot download. Exercise count/size/MIME/name limits through the real form. Invalid uploads must be rejected before request creation and leave other valid form input intact.

**APIRequestContext:** Use only the documented service-request POST body (11.6.5) for API attachment tests; there is no source-defined staging/receipt route. If the browser uses a staging step, assert only source outcomes: eventual atomic request creation, no orphan causing user-visible wrong state, permitted download, and byte/metadata persistence after app-only restart. Staging receipt IDs/expiry are not customer oracles.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-04/playwright.md -->
# C311-04 Playwright plan

**C31104-ID-01:** Use supplied OIDC/SAML fixtures for new staff/member login, existing local account with matching verified email, explicit account-link confirmation, invalid/missing claims and provider logout. Assert account/profile identity, role-visible landing behavior, account count unchanged on invalid claim and local session invalid after logout.

**C31104-ID-02:** As a member, change password/forgot/reset through named views. Verify same public forgot response for eligible/ineligible email, one captured reset email for eligible account, token one-use/expiry under `BENCHMARK_NOW`, policy error classes, session revocation and security notification. Change identifier after reauthentication and test collision.

No SCIM UI/API. Use Playwright browser identity redirects and the public mail fixture; APIRequestContext only for fixture-specified public CRM operations, not guessed identity routes.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-05/playwright.md -->
# C311-05 Playwright plan

**C31105-STAFF-01:** As seeded service agent, filter queue by every source-named dimension and open an in-scope request. Triage and transition only along a legal edge; use supervisor/manager to reassign and manage collaborators. Assert exact status, assigned staff, preserved collaborators/state, notifications, audit and public history after each successful operation.

**C31105-STAFF-02:** Add a constituent note and create/snooze/complete/cancel reminder; verify append-only note content/author/time and reminder state/history/notification. Select duplicate-group requests and bulk-update/close; confirmation shows count/change, result is all-or-none. Negative cases: invalid transition, out-of-scope request, mixed department/group, non-RESOLVED bulk close, stale version. Use APIRequestContext only for documented API contracts; no internal queue routes.

**C31105-STATE-01:** From independent seeded/request states, exercise every allowed edge from §10.1.2: DRAFT -> SUBMITTED, SUBMITTED -> TRIAGED, TRIAGED -> ASSIGNED, ASSIGNED -> IN_PROGRESS, IN_PROGRESS -> RESOLVED, RESOLVED -> CLOSED, RESOLVED -> REOPENED, CLOSED -> REOPENED, and REOPENED -> ASSIGNED or IN_PROGRESS. Use the corresponding authorized actor and valid required fields. Then try a prohibited edge and a stale/unauthorized transition as separate controls.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-06/playwright.md -->
# C311-06 Playwright plan

**C31106-SCOPE-01:** Sign in as seeded staff from different departments/districts. Search/list then directly open the same in/out-of-scope request; test attempted read/write/comment and platform-admin override with and without reason. Assert user-readable denial, 403 for authenticated unauthorized API, and override audit.

**C31106-CONST-01:** Authorized constituent updates profile allowed fields, verifies new email before it replaces old, links/unlinks supported request relationships, and changes origin class only as department manager/admin with reason. Verify historical request snapshot remains unchanged, linked-view permissions and notifications match relation type/flags, and audit records old/new/reason/actor/time. No internal RBAC API/schema is an oracle.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-07/playwright.md -->
# C311-07 Playwright plan

**C31107-UI-01:** Through named public/staff/reminder surfaces, geocode a canonical address and normalized variants, move marker, import/export ICS (same UID twice and cancellation), and send a templated message to local fixtures. Assert visible results and fixture records.

**C31107-UI-02:** Authorized admin configures the named OAuth workflow-target connection, saves, verifies secret masking, revokes/replaces; trigger an authenticated HTTP action and inspect execution result. Map/mail/calendar/target integrations are exercised via their exact public contracts in APIRequestContext or fixture interface. CivicWorks-specific signature/endpoint/body details remain SOURCE GAP pending companion contract; do not guess routes or headers.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-08/playwright.md -->
# C311-08 Playwright plan

**C31108-CW-01:** Through authorized staff request detail, dispatch to CivicWorks using configured fixture; observe external record and CRM detail. Deliver signed event(s) through the supplied fixture surface, then verify CRM status mapping and visible history. Replay same event and older version; send invalid-signature event and verify no CRM status change.

Use Playwright for staff action and resulting visible state; use the authoritative companion fixture API for callbacks and external-record assertions. **The referenced CivicWorks companion contract is missing from the audited inputs.** Until supplied, callback path, signature header/algorithm, event body, version field and retry codes are SOURCE GAP; do not author guessed HTTP routes or score them.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-09/playwright.md -->
# C311-09 Playwright plan

**C31109-UI-01:** As platform admin, edit branding and content; preview at mobile/tablet/desktop; verify draft not live, publish, view version history, rollback, and verify public view restored. Test logo alternative text and color contrast.

**C31109-UI-02:** Add a contact category and a custom field of each supported representative type; use it in authorized form, search, detail, report, CSV and export API, then change/deactivate definition and verify old value/history remains. Open each help key at its named surface, confirm required initial English content, preserve unsaved user work, and close with focus returned. Do not invent labels or key aliases; exact initial help text is Appendix 15.4.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-10/playwright.md -->
# C311-10 Playwright plan

**C31110-UI-01:** As authorized manager, run each required report and export eligible contact addresses, scoped records and audits; verify contents, filters, counts and exact CSV. As authorized staff, preview/send rich HTML communication and observe delivery or terminal failure; create/due/snooze/complete/cancel reminders and observe exactly one effect.

**APIRequestContext:** Test 11.7 export endpoint pagination, stable IDs, filters, authorization and errors; inspect mail capture API as specified. Negative cases include opt-out/unverified contacts, cross-scope rows, unsafe HTML, retryable/permanent mail responses, repeated reminder transition, and bulk export with zero rows. Never query internal SQL as sole oracle.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-11/playwright.md -->
# C311-11 Playwright plan

**C31111-FINAL-UI-01 (resident):** At mobile/tablet/desktop widths, register/sign in, select language, submit request with map/attachment, inspect request number/email, save a draft when authenticated, and look up status with match and both credential mismatches. Include validation and recoverable fixture failures with retained inputs.

**C31111-TIME-01:** In request, reminder, and history surfaces, inspect fixed instants in standard time, daylight time, and around a clock-change boundary; assert §6.6.2 formatting and wall-time conversion for the applicable EST/EDT offset. Do not require the UI to spell out EST/EDT. Check machine timestamps separately through documented API/export operations per §6.6.3.

**C31111-FINAL-UI-02 (staff/admin):** As agent/manager/admin, queue-filter and process request, reassign/collaborate, notes/reminders, bulk action, report/export, contextual help, brand/content preview-publish-rollback and identity/integration configuration. Repeat relevant journeys keyboard-only. For every success assert domain state plus audit/mail/map/CivicWorks fixture side effects; for errors assert no partial state.

Run across every minimum client in 6.3.1; record unavailable clients as unverified. APIRequestContext and runtime fixture checks remain separate companion checks; Playwright does not replace them. Final suite is union of source-backed earlier node scenarios, deduplicated by behavior ID.
## 压缩包可运行 UI 验证

`node evaluation/run-ui-playwright.mjs` 使用真实浏览器访问 B/ref-answer 的 `/` 页面，验证公共提交表单、必填控件、请求创建和状态查询。它是本包的轻量验收 UI，不替代下文要求的完整 Corteza Vue `/c311*` 页面；完整 UI 仍标记为待物化。

