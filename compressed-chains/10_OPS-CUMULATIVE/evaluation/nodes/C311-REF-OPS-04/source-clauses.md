# OPS-04 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 5.3.2-5.3.3 | Recoverable external failures preserve user work and expose retry/resumption; integrations receive the data explicitly required by their contract. | DELTA across applicable integrations. |
| 10.2.4-10.2.5 | CivicWorks event signature/version/idempotency produce exactly one corresponding CRM transition and side-effect set; indeterminate create is recoverable without duplicate. | DELTA; protocol details require companion contract cited by §11.1.1. |
| 10.6.1-10.6.3; 11.5.5-11.5.8 | Mail delivery/capture, retry classes, idempotency, sanitization, and attachment constraints follow the named fixture contract. | INHERITED from C311-07 for component behavior; OPS-04 adds only composed preservation/recovery evidence under 5.3.2. The 10.6.2/11.5.6 wording conflict remains tracked in `critical-review-findings.md`. |
| 11.2.1-11.2.4; 15.3.1-15.3.2 | Map authentication, fixed geocode responses, normalization, and failure classes follow the named fixture contract. | INHERITED from C311-07 for component behavior; OPS-04 adds only composed preservation/recovery evidence under 5.3.2. |
| 11.3.5-11.3.9 | Federated claim validation, account/session lifecycle, logout, and API-client scope behavior. | INHERITED from C311-04; no identity component behavior is independently scored in OPS-04. |
| 11.4.1-11.4.5 | Workflow OAuth target behavior, error outcomes, credential replacement, and secret masking follow the named contract. | INHERITED from C311-07 for component behavior; OPS-04 adds only composed recovery evidence under 5.3.2. |
| 14.1.1 table; 14.2.3-14.2.4 | External fixture records/callbacks and domain side effects are valid observation surfaces. | INHERITED. |

Fault injection varies one external condition at a time. Unspecified retry counts, timeout thresholds, or error codes are not inferred. Component contract outcomes are reused from their owner nodes; this node scores only user-work preservation/recovery and any distinct composed CRM/fixture consistency contract.
