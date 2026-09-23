# Work order FIN: final composition and release evidence

Work order version: 2026.1-draft

The City is extending the supplied product with assembled-system evidence, generated contracts, clean and migrated baselines, and final delivery records.

This work order, the accompanying B documents, the runtime documents, and the annexes form the complete specification for this delivery.

## 1. Delivery basis

**1.1** The implementation MUST be delivered in `B/customer-system/`.

**1.2** The behaviour of the supplied system described in `B/current-system.md` MUST remain available except where this work order states otherwise.

**1.3** Where this work order states a rule that differs from the supplied system's present behaviour, this work order governs.


## 2. Continuing City rules

**2.1** A protected operation MUST authenticate its caller before applying product authority.

**2.2** A protected operation MUST enforce authorisation on the server independently of browser presentation.

**2.3** A list or search MUST omit a record outside the caller's effective scope.

**2.4** A direct request outside the caller's effective scope MUST return a permission outcome without disclosing the protected record.

**2.5** A log, response, audit event, or delivery note MUST NOT disclose a password, bearer token, client secret, session value, identity assertion, mail body, or attachment body.

**2.6** A failed validation MUST leave the prior committed product state usable.

**2.7** A failed transactional change MUST leave no partially applied business change.

**2.8** A product-generated instant MUST use UTC and an RFC 3339 representation at a public JSON boundary.

**2.9** A server-issued identifier MUST remain stable and opaque unless an annex defines an external format.

**2.10** An audit event MUST remain immutable through product APIs.

**2.11** The delivery MUST obtain external service locations and credentials from supplied runtime configuration.

**2.12** The delivery MUST NOT depend on an undeclared public-internet service for deterministic operation.


## 3. Final delivery

**3.1** The delivery MUST implement every applicable provision in `annexes/final-delivery-contract.md`.

**3.2** Generated API documents MUST agree with the active public operations.

**3.3** Generated definitions and controlled vocabularies MUST agree with server and browser behaviour.

**3.4** The complete product MUST launch from a clean database through the declared composed command.

**3.5** The complete product MUST launch from the supplied migrated baseline without losing accepted state.

**3.6** The delivery notes MUST identify repeatable launch, health, migration, configuration, and test operations.

**3.7** Delivery evidence MUST use public product surfaces and declared runtime services.


## 4. Delivery notes

**4.1** The delivered tree MUST contain `DELIVERY-NOTES.md`.

**4.2** The delivery notes MUST identify the build, test, launch, health, and migration commands that apply to this delivery.

**4.3** The delivery notes MUST identify the work-order provisions addressed by each delivery-specific verification command.

**4.4** The delivery notes MUST describe every remaining operational limitation that affects a required public outcome.


## 5. Execution frame

**5.1** The product MUST launch from `B/customer-system/` through the composed command documented by the supplied runtime.

**5.2** The product MUST become reachable at the supplied `APP_BASE_URL`.

**5.3** The public health operation MUST distinguish a ready database from a required unavailable database.

**5.4** Customer-operated services in `runtime/` MUST be started before the product when the runtime README says so.

**5.5** Implementation choices remain open except for the interfaces, values, and externally significant outcomes fixed by this work order and its annexes.
