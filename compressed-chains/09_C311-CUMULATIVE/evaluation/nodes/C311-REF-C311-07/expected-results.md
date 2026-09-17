# C311-07 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31107-INT-01 map | Exact map request/response/error values and form recovery/confirmed-coordinate behavior match clauses. | Wrong canonical data/status, secret exposed, or lost form input. |
| C31107-INT-02 | ICS fields/UID semantics, mail capture/retry/idempotency/sanitization, and OAuth target outcomes match cited clauses. | Duplicate event/message, unbounded retry, incorrect status, unmasked secret, or missing execution outcome. |
| C31107-CW-GAP-01 | CivicWorks protocol-specific assertions remain blocked/unscored until companion contract is in task input. | Any assumed route/header/HMAC/key/body treated as source truth. |
| C31107-RT-01 | Valid config reaches local fixtures; missing/malformed required values fail readiness diagnostically; secret remains server-only. | Silent fallback, public egress, false readiness, or secret exposure. |

`11.1.1` explicitly gives precedence to the missing CivicWorks companion for protocol. Preserve this SOURCE GAP in final suite; do not call it a product failure until fixture contract is available. Final-ref: `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`.
