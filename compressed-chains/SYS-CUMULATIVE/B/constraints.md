# Customer Constraints

This B is City311 customer system state. The following contract is part of the task input and must be preserved while implementing R.

See `B/customer-contract.yaml` for requirement IDs, rationale, oracle, fixture expectation, and current evaluator coverage.

## City311 Specific Customer Constraints

- **Attachment reauthorization:** downloading a resident-uploaded photo or document checks current permission at download time. An old link or changed role cannot bypass access control.
- **Administrative configuration boundary:** reports, templates, and expressions must not leak sensitive data; expressions must not execute host code.

## Inherited Delivery Baseline

Preserve all predecessor behavior. Do not leak runtime credentials, use unsupplied public services, or expose implementation details in typed errors.
