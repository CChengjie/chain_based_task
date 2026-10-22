# Dynamic authorization review and repair

The original reference returned HTTP 200 and recipient addresses when a service agent read a delivery belonging to another department, or to another district in the same department. The first handler-level reproductions and the product regression both failed before the repair. Work-order 7.1, 7.7, 7.8, 7.10, 7.11 and 8.3 require the current caller to remain within the record scope.

The delivery read now applies the existing audit scope predicate to the persisted `mail.created` event. That event and the delivery are committed in the same transaction. Changing the sender's membership does not relocate old delivery records. An unknown creation scope does not grant any non-administrator authority. Platform administrators retain deployment-wide access.

The legacy SCIM Users read also returned HTTP 401 to authenticated non-administrators. It now uses the common role gate: anonymous 401, authenticated unauthorized 403, administrator 200. This corrects work-order 8.3 without making SCIM a new required public interface.

`sys_dynamic_authorization_test.go` contains 11 role/scope combinations, current-session membership and role changes, missing-provenance denial, SCIM outcomes, and a real PostgreSQL test for restart persistence and delivery/audit atomicity. Full Go and race runs each passed 72 tests with no skipped tests. The database and STARTTLS/AUTH Mailpit services were isolated and cleaned. `validation.json` binds the current product source and run logs.

Two setup failures are preserved separately: an incorrectly selected read-only module-cache layout, and omission of MAIL_SENDER from the SMTP test environment. Neither was treated as a product failure or used as passing evidence.

The earlier read-only audit also exercised existing-session audit department/district/role changes and attachment download ownership/deactivation; those temporary tests passed without product changes. Product tests are not a replacement for the independent evaluator's remaining adapters, mutation calibration or long-duration requirements.
