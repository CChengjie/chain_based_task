# C311-08 source clauses

Node increment: CivicWorks callbacks, signature verification, idempotency, recovery and credential rotation.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 10.2.2-10.2.5 | DELTA | At most one CivicWorks order; store its public ID/URL/version/status; request becomes ASSIGNED only after successful creation; event mapping; signed-event idempotency and monotonic versions; invalid signature preserves request state; uncertain create recovers with same key or source-case lookup. |
| 10.2.3-10.2.4 | DELTA | CivicWorks ASSIGNED -> CRM ASSIGNED; IN_PROGRESS/PARTIALLY_COMPLETED -> IN_PROGRESS; COMPLETED -> RESOLVED; invalid signature leaves current state. |
| 11.1.1-11.1.3 | SOURCE GAP | Authoritative companion contract for service discovery/auth/work order/create/idempotency/lookup/signed events/retries/errors is not among audited docs. Runtime variable names are specified; protocol details are not. |
| Credential rotation UI beyond runtime vars | NO DIRECT SOURCE CLAUSE | Spec defines runtime inputs, but no CivicWorks credential rotation UI behavior. |

Final-ref: `Customer-system integrations` is pending companion contract; only non-conflicting CRM outcomes may be asserted meanwhile.
