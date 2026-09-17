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
