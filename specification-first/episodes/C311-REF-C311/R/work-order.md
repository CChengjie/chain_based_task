# Work order C311: City311 service-request domain and integrations

Work order version: 2026.1-draft

The City is extending the supplied product with public and staff service-request lifecycles, domain records, external integrations, notifications, reports, and assembled browser journeys.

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


## 3. Delivery scope

**3.1** The delivery MUST implement every applicable provision in `annexes/city311-delivery-contract.md`.

**3.2** The delivery MUST use the accepted Compose records, automation engine, report machinery, and browser shell rather than creating private replacements.

**3.3** A public or staff journey MUST use the same server-side service-request operation as its corresponding API surface.

**3.4** A City311-specific workflow MUST remain inspectable through the accepted workflow definition and execution surfaces.

**3.5** A City311-specific report MUST remain inspectable through the accepted report catalogue and builder surfaces.


## 4. Integration boundary

**4.1** The mapping service MUST be reached only through the supplied mapping runtime contract.

**4.2** CivicWorks MUST be reached only through the supplied work-order runtime contract.

**4.3** Before changing a service request, a CivicWorks callback:

**(a)** MUST pass signature verification;

**(b)** MUST pass external-version validation;

**(c)** MUST pass event-order validation;

**(d)** MUST pass replay validation; and

**(e)** MUST apply its idempotency rule.

**4.4** Mail delivery MUST use the accepted durable mail operation and the supplied mail service.

**4.5** Every named external outcome MUST be reachable through a documented candidate-usable fixture request.


## 5. Delivery notes

**5.1** The delivered tree MUST contain `DELIVERY-NOTES.md`.

**5.2** The delivery notes MUST identify the build, test, launch, health, and migration commands that apply to this delivery.

**5.3** The delivery notes MUST identify the work-order provisions addressed by each delivery-specific verification command.

**5.4** The delivery notes MUST describe every remaining operational limitation that affects a required public outcome.


## 6. Execution frame

**6.1** The product MUST launch from `B/customer-system/` through the composed command documented by the supplied runtime.

**6.2** The product MUST become reachable at the supplied `APP_BASE_URL`.

**6.3** The public health operation MUST distinguish a ready database from a required unavailable database.

**6.4** Customer-operated services in `runtime/` MUST be started before the product when the runtime README says so.

**6.5** Implementation choices remain open except for the interfaces, values, and externally significant outcomes fixed by this work order and its annexes.
