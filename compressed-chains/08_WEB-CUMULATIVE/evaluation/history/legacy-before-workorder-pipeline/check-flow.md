<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-01/check-flow.md -->
# WEB-01 check flow

## WEB01-UI-01 — navigation, locale, continuity
- **Source/status:** 8.1.1, 12.1.1, 6.7.1-6.7.3, 7.2.1-7.2.3, 8.4.1 DELTA; role/account behavior inherited.
- **Actor/seed:** anonymous visitor then seeded constituent; EN/ES/VI catalog, server-saved draft/value, deterministic locale fixture.
- **Actions:** visit named public surfaces, change language pre-login, enter valid form value, switch language, sign in, set preference, refresh and sign in in another supported browser context.
- **Oracle:** languages/default/fallback and selector availability/persistence meet clauses; current page, saved state and valid input are preserved as required; refresh retains session/route/server-saved state.
- **Negative:** language missing key falls back English; deleted/unauthorized route yields corresponding state; unsaved navigation cancel retains and confirm discards edits.
- **Cleanup:** clear test draft/locale account change via supported UI; isolate seed. Final ref: `Browser compatibility`, `Runtime and preservation`.

## WEB01-UI-02 — keyboard/a11y smoke
- **Source/status:** 6.4.1-6.4.4, 12.5.1-12.5.3 DELTA.
- **Actions/oracle:** keyboard-only login/status journey; force validation and asynchronous error; assert logical order, visible focus, programmatic labels/error association/form summary, status announcement and main landmark focus after route change. Test widths 360, 767, 768, 1023, 1024, 1920.
- **Side effect:** no persistent mutation except isolated invalid test submission; final ref `Browser compatibility`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-02/check-flow.md -->
# WEB-02 check flow

## WEB02-ADMIN-01 — brand/content administration
- **Source/status:** 2.1.4, 7.1.1-7.1.6, 12.4.1-12.4.2 DELTA; 4.1/4.3 authorization INHERITED.
- **Actor/seed:** supplied platform-admin and non-admin; existing published version; disposable organization branding/content.
- **Actions:** edit values, preview at mobile/tablet/desktop, inspect public portal before publication, explicitly publish, inspect after, view history, rollback.
- **Oracle:** preview is not live; only publication updates public surface; rollback restores previous published version; required objects support draft/preview/publication/history/rollback; alt text and source contrast requirement hold.
- **Negative/side effects:** non-admin cannot configure; unpublished draft never leaks publicly. Cleanup by restoring seeded published version.
- **Final ref:** `Configuration and administration`, `Authentication and role scope`.

## WEB02-ID-01 — federated sign-in/link/logout
- **Source/status:** 7.5.1-7.5.4, 11.3.2-11.3.9 DELTA; 4.3/6.5.1 INHERITED.
- **Actor/seed:** provider fixture supplies documented claims; existing local constituent with same verified email and separate new staff fixture account.
- **Actions/oracle:** complete OIDC/SAML sign-in, explicit link confirmation, negative invalid-claim cases, then IdP logout. Invalid provider outcomes preserve account set; logout invalidates local session immediately.
- **Side effects/cleanup:** use disposable identities; reset provider fixture. Final ref: `Authentication and role scope`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-03/check-flow.md -->
# WEB-03 check flow

## WEB03-PORTAL-01 — submission, attachments, map and lookup
- **Source/status:** 7.6.1-7.6.3, 7.7, 7.9.3-7.9.4, 9.2/9.4/9.5, 12.1.2-12.1.3 DELTA for UI; contract/domain inherited where earlier nodes provide it.
- **Actor/seed:** anonymous resident; deterministic mail/map fixtures; empty unique run marker; recognized and unknown address; valid/invalid attachments.
- **Actions:** submit valid request, count persisted requests via supported public surface; lookup matching ID/email and two mismatch variants; test attachment-before-create invalidity, 404/503 geocode recovery and pin correction.
- **Oracle:** one SUBMITTED request with public number and captured confirmation; identical generic not-found with empty details for either mismatch; failure leaves request count unchanged and valid form fields intact; confirmed coordinate/address retained.
- **Side effects/cleanup:** fixture captures bounded to run marker; delete disposable request only if supported, otherwise reset isolated seed.
- **Final ref:** `Resident request lifecycle`, `Resident request lifecycle`.

## WEB03-STAFF-01 — staff record operation
- **Source/status:** 4.2, 7.8-7.9, 10.1/10.2.6, 12.2.2-12.2.3 DELTA UI / INHERITED domain.
- **Actor/seed:** service agent + supervisor/manager in different scope; requests in valid statuses.
- **Actions/oracle:** queue filters, detail, authorized transition/reassignment/comment/reminder; confirm visible status/assignment/history/audit/effect. Invalid transition leaves record unchanged and returns source error at API surface.
- **Negative:** cross-boundary list omission/direct denial; no unauthorized actions. Cleanup isolated data. Final ref `Staff request lifecycle`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-04/check-flow.md -->
# WEB-04 check flow

## WEB04-WF-01 — workflow authoring and execution view
- **Source/status:** 7.3.1, 7.3.3-7.3.4, 12.2.1 DELTA; 4.3/6.5 INHERITED.
- **Actor/seed:** workflow designer; isolated request and workflow; non-designer control account.
- **Actions/oracle:** create inactive workflow, trigger and verify no effect; activate and trigger; inspect each 7.3.4 history field; deactivate and confirm history remains.
- **Negative/side effects:** unauthorized user cannot manage/read restricted workflow; no effect before/after active interval. Cleanup deactivates/removes test workflow.
- **Final ref:** `Customer-system integrations`, `Authentication and role scope`.

## WEB04-WF-02 — authenticated HTTP target
- **Source/status:** 7.3.5, 11.4.1-11.4.5 DELTA.
- **Actor/seed:** authorized admin/designer; local workflow target fixture; dummy runtime credential.
- **Actions/oracle:** trigger action and observe fixture's 202/execution outcome in the workflow execution log; test missing scope, invalid client/token, outage; rotate/revoke config and inspect masked secret after saving.
- **Negative/atomicity:** fixture failure appears as response/connection failure in log and must not expose secrets. Cleanup fixture + test connection.
- **Final ref:** `Customer-system integrations`, `Reports, exports, audit and privacy`.

## WEB04-PREREQ-01 — Discovery UI
NO DIRECT SOURCE CLAUSE. No customer check; do not invent a discovery page/API.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-05/check-flow.md -->
# WEB-05 check flow

## WEB05-UI-01 — browser/client matrix
- **Source/status:** 6.2, 6.3.1-6.3.2, 6.4, 8.4.2-8.4.3, 12.5, 15.1.1 INHERITED requirements / DELTA final delivery.
- **Actor/seed:** resident, staff and admin accounts from runtime; seeded request in each required status; pinned browsers/versions and isolated data.
- **Actions/oracle:** execute same representative public submit/lookup, staff update and admin view on minimum supported clients; compare server-visible domain outcome; sweep specified viewport boundaries; keyboard-operate/focus-test controls.
- **Negative:** overflow, hidden/unusable controls, wrong vocabulary or differing server outcomes fail. Record unavailable client as unverified, not pass.
- **Cleanup:** reset browser context and disposable seed. Final ref: `Browser compatibility`, `Browser compatibility`.

## WEB05-UI-02 — brand/locale final presentation
- **Source/status:** 7.1, 6.7, 8.4.1, 12.4.1-12.4.2 INHERITED.
- **Actions/oracle:** preview is not live; publish changes it; rollback restores prior live view; locale selection/fallback and API vocabulary remain exact. Cleanup restores previous published version.
- **Final ref:** `Configuration and administration`, `Browser compatibility`.

## WEB05-RT-01 — production browser delivery
Use declared `docker compose up --build -d`; APP_BASE_URL/browser smoke and source-defined health. Build/static file internals are PREREQUISITE unless their public availability fails. Final ref: `Runtime and preservation`.

