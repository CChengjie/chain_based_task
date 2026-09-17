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
