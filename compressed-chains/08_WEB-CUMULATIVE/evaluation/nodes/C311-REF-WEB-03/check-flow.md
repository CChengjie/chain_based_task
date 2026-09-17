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
