# C311-REF-CMP-01 check flow

## CMP01-BEH-01/02 — constituent and request field/value rules

- **Source/status:** 9.1.1/Table 9.1.1-A and 9.2.1/Table 9.2.1-A — DELTA allocation (author-derived staging).
- **Actors/seed:** authorized platform admin for setup; constituent and service agent for user operations; deterministic seed with known category, department, and request-number sequence.
- **Setup:** reset only namespaced test records. Select a baseline constituent and one request form through required product surfaces.
- **Actions:** inspect required fields; submit representative valid values; try invalid multiplicities, missing required values, invalid enum codes, duplicate verified email, invalid phone/address, and malformed request data; replace a verified email and verify the replacement address; change a constituent address/phone after creating a request and inspect the prior request snapshot/audit; refresh and reopen successful records.
- **Oracle:** required fields and rules match source tables; immutable IDs remain stable; primary category is exactly one active code; language defaults to EN; request status/channel/origin and request-number rules match Chapters 9 and 10; verified-email replacement requires verification; historical snapshot/audit retains old address/phone values.
- **Negative/control:** invalid submission creates no partial record; unauthenticated/prohibited actor cannot bypass access policy. Do not assert data types or UI controls not described by the tables.
- **Cleanup/evidence:** delete only namespaced test records when supported; retain redacted field-level result and before/after public state.
- **Final suite:** `FIN-04-DOMAIN-SCHEMA`.

## CMP01-BEH-03 — category lifecycle

- **Source/status:** 7.8.5(a)-(d), 9.6.1 — DELTA allocation.
- **Actor/seed:** platform administrator; contact fixture assigned to an active category.
- **Actions:** inspect the initial vocabulary; add a category; assign it as the contact's primary category; rename it; attempt to deactivate/remove while in use; reassign the contact and repeat.
- **Oracle:** initial codes are available; category addition/rename works for admin; each contact has one active primary category; an in-use category remains active until contacts are reassigned.
- **Negative/control:** non-admin category changes are denied; invalid/inactive category cannot be selected for a new contact.
- **Cleanup/evidence:** remove only test category after reassigning its test contact; record UI state and authorized actor.
- **Final suite:** `FIN-04-CATEGORY-LIFECYCLE`.

## CMP01-BEH-04/05 — custom-field definition and projection

- **Source/status:** 7.12.2, 9.6.2-9.6.4, 12.2.1 — DELTA allocation.
- **Actor/seed:** platform administrator creates a field; authorized staff/constituent submits data appropriate to its entity; report/export actor has scoped permission.
- **Setup:** define unique stable key and localized label for a TEXT field; also run the final matrix with INTEGER, DECIMAL, DATE, DATETIME, BOOLEAN, SINGLE_CHOICE, and MULTI_CHOICE.
- **Actions:** via browser admin view add the field and required/default/active/validation properties; visit authorized create/edit form, search, detail, report, CSV and Chapter 11 export surfaces; save/search/export a test value.
- **Oracle:** all eight supported types and definition properties behave per source; active fields appear in every 9.6.4 surface; invalid values are rejected with recoverable validation.
- **Negative/control:** an unauthorized actor cannot add or use restricted fields; inactive fields do not appear as active inputs but historical values are not erased.
- **Cleanup/evidence:** remove test records and deactivate test definitions only after retaining redacted field/value/oracle evidence.
- **Final suite:** `FIN-04-CUSTOM-FIELDS`.

## CMP01-BEH-06 — definition change preserves history

- **Source/status:** 9.6.5, 9.7.1-9.7.3 — DELTA allocation.
- **Actions:** populate a custom field, capture public detail/export and audit record; change then deactivate its definition through admin UI; reopen and export the historical record.
- **Oracle:** previously stored value and audit history remain; audit remains immutable through application/public API; access follows audit scope rules.
- **Negative/control:** attempt to edit/delete the audit record or reveal another department's entry.
- **Final suite:** `FIN-04-CUSTOM-FIELDS`, `FIN-04-AUDIT`.

## CMP01-BEH-07 — field/schema authorization

- **Source/status:** 4.3.1-4.3.3, 6.5.1 — INHERITED.
- **Actions:** attempt the same category/custom-field operation as a platform admin, an authenticated actor lacking permission, and an unauthenticated actor, through UI and corresponding public service operation where defined.
- **Oracle:** server-side 403/FORBIDDEN or 401/UNAUTHENTICATED as applicable; no state mutation on denial.
- **Cleanup/evidence:** reset test fixtures; preserve redacted status and before/after public data only.
- **Final suite:** `FIN-04-API-AUTHZ`, `Authentication and role scope`.
