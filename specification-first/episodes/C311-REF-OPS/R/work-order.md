# Work order OPS: operations, migration, backup, and recovery

Work order version: 2026.1-draft

The City is extending the supplied product with clean and migrated launch, persistence, backup and restore, controlled outages, recovery, and operational evidence.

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


## 3. Operational delivery

**3.1** The delivery MUST implement every applicable provision in `annexes/operations-delivery-contract.md`.

**3.2** The clean launch path MUST provision the accepted public dataset exactly once.

**3.3** The migrated launch path MUST preserve accepted identifiers and records.

**3.4** An application-only restart MUST preserve state held in declared persistent stores.

**3.5** The delivery notes MUST identify a non-interactive backup command.

**3.6** The delivery notes MUST identify a non-interactive restore command.

**3.7** A completed backup MUST contain the PostgreSQL state required by the delivered product.

**3.8** A completed backup MUST contain uploaded attachment bytes and metadata.

**3.9** A completed backup MUST contain queued recovery state and integration mappings needed to resume accepted operations.

**3.10** A backup MUST NOT contain a runtime credential supplied outside persistent product state.

**3.11** Restoring a completed backup into clean declared stores:

**(a)** MUST recover the accepted accounts represented by that backup;

**(b)** MUST recover the accepted business records represented by that backup;

**(c)** MUST recover the attachments represented by that backup;

**(d)** MUST recover the audit history represented by that backup;

**(e)** MUST recover the workflows and reminders represented by that backup; and

**(f)** MUST recover the queued recovery state and integration mappings represented by that backup.

**3.12** A failed backup MUST return a non-zero outcome without presenting an incomplete archive as complete.

**3.13** A failed restore MUST return a non-zero outcome without reporting the product ready.

**3.14** A controlled dependency outage MUST expose the specified degraded outcome without leaking credentials.

**3.15** Recovery of a dependency MUST restore the corresponding operation without requiring loss of accepted business state.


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
