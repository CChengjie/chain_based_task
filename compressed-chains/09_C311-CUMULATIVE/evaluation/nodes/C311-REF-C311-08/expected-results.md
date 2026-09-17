# C311-08 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31108-CW-01 | CRM/external outcomes satisfy 10.2: one order max, success-gated assignment, exact state map, signature/idempotency/version protection, defined recovery. | Duplicate order/transition, wrong mapping, assignment before order success, invalid signature changes CRM state, or retry creates duplicates. |
| C31108-CW-GAP-01 | Protocol assertions are marked blocked by absent authoritative companion, with no inferred route or cryptographic detail. | Treating an invented HMAC scheme/path/body as customer requirement or declaring complete protocol conformance without source. |

No credential-rotation UX, callback endpoint, signature scheme, payload schema, retry schedule, or dead-letter workflow is specified in audited docs. 11.1.1 delegates those to missing companion; mark a release blocker for full integration acceptance. Final-ref: `Customer-system integrations` only after companion is pinned.
