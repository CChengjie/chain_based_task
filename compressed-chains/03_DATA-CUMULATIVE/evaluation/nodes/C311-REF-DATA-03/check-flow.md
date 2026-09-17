# C311-REF-DATA-03 check flow

## DATA03-BEH-01/02 — assign and reflect CivicWorks work order

- **Source/status:** 10.2.2-10.2.3, 12.2.1, 12.2.3 — DELTA allocation (author-derived staging).
- **Actor/seed:** authorized staff member with a request in a state eligible for assignment; deterministic CivicWorks fixture; unique run identifier.
- **Setup:** reset the named test request and fixture. Configure the CivicWorks fixture through runtime values from 11.1.2; never paste credentials into test data.
- **Actions:** in Playwright, open the request detail and select the source-supported assignment to CivicWorks. Run once with fixture success, then in an isolated case with a controlled fixture failure.
- **Oracle:** on success, exactly one external work order exists, its public identifier/URL/version/status are associated with the request, and the request becomes ASSIGNED only after fixture success. The detail shows the source-required state. On failure, do not advance the request to ASSIGNED.
- **Negative/control:** repeated user action after an uncertain response must not produce a second work order; exact recovery procedure is governed by DATA03-GAP-01.
- **Cleanup/evidence:** clear only this run's fixture records/request; retain sanitized UI trace, request state, and fixture work-order count/fields.
- **Final suite:** `FIN-04-CIVICWORKS-ASSIGN`.

## DATA03-BEH-03/04 — signed callback, idempotency, and monotonic version

- **Source/status:** 10.2.4 and 11.1.1 — DELTA plus SOURCE GAP.
- **Actor/fixture:** CivicWorks fixture acting as callback producer; a request linked to a known external work order.
- **Setup:** BLOCKED until the companion contract supplies route, signature algorithm/canonicalization, event schema, and expected protocol outcomes.
- **Actions after gap resolution:** send one valid event, replay the same event, send an older event version after a newer version, and send a byte-identical event with invalid signature. Use only the companion-contract callback protocol.
- **Oracle:** duplicate delivery yields only one corresponding CRM transition/side-effect set; state version never regresses; invalid signature leaves the request unchanged. The source does not specify an error status/body for invalid signatures.
- **Negative/control:** invalid signature must not mutate request, audit, notification, or external mapping state; do not infer a particular rejection code.
- **Cleanup/evidence:** reset fixture event queue and test request. Retain redacted callback transcript, before/after public state, audit/history and fixture call count.
- **Final suite:** `FIN-04-CIVICWORKS-CALLBACK`.

## DATA03-BEH-05 — recover uncertain create outcome

- **Source/status:** 10.2.5 plus 11.1.1 — DELTA plus SOURCE GAP.
- **Setup/actions:** blocked until contract defines how to inject an uncertain response and whether recovery uses idempotent retry or source-case lookup. After resolution, trigger one ambiguous create and retry exactly as allowed by that contract.
- **Oracle:** one external work order maximum is associated with the request; no duplicate is created. Do not prescribe which recovery branch is used if the contract permits either.
- **Cleanup/evidence:** isolate request/fixture by benchmark run ID; retain external-work-order count and public request detail.
- **Final suite:** `FIN-04-CIVICWORKS-ASSIGN`, `FIN-04-CIVICWORKS-CALLBACK`.

## DATA03-BEH-06 — configuration and payload boundary

- **Source/status:** 11.1.2 — DELTA allocation; 11.1.3 — SOURCE GAP/PERMISSIVE.
- **Actions:** launch with fixture endpoints/credentials supplied only via runtime configuration; trigger the CivicWorks operation; inspect the fixture's received payload using its public fixture record surface.
- **Oracle:** the required CivicWorks settings are supplied through runtime configuration. Clause 11.1.3 is permissive, not an exhaustive payload schema; assert payload fields only after the companion contract resolves them. Verify credentials remain confined to server-side runtime under 6.5.4.
- **Negative/control:** omit or invalidate credentials only as the companion contract specifies; do not assert an invented status or message.
- **Cleanup/evidence:** destroy only unique fixture records; retain redacted config-key presence and payload field names/values with PII removed.
- **Final suite:** `FIN-04-CIVICWORKS-CONFIG`.
