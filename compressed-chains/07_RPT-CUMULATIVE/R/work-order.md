# Work order RPT: reporting, audit, export, and privacy

Work order version: 2026.1-draft

The City is extending the supplied product with report definitions and execution, audit access, scoped exports, retention metadata, and account-deletion outcomes. City311-specific report catalogue entries are introduced with the City311 records they report on; this delivery establishes the reusable reporting contract over data already present in the supplied product.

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


## 3. Audit access

**3.1** The system MUST retain immutable audit events for the accepted product events that already generate them.

**3.2** An audit event:

**(a)** MUST contain an entity type;

**(b)** MUST contain an entity identifier;

**(c)** MUST contain an event type;

**(d)** MUST contain an actor type;

**(e)** MUST contain an actor identifier;

**(f)** MUST contain a UTC timestamp;

**(g)** MUST contain a source channel; and

**(h)** MUST contain before and after values for an applicable changed field.

**3.3** A department manager MUST be able to list and export audit events within that manager's department scope.

**3.4** A platform administrator MUST be able to list and export deployment-wide audit events.

**3.5** An audit-event list MUST support filters for entity, event, actor, source channel, and UTC range.

**3.6** No product operation MUST alter or delete an audit event.

**3.7** Audit events MUST cover create, update, status transition, assignment, collaborator change, note, attachment, reminder, category change, custom-field definition, workflow activation, workflow execution, identity link, identifier change, password reset, origin-class override, email send, report export, and data export when the corresponding event exists in the supplied product.


## 4. Report definitions and execution

**4.1** An authorised user MUST be able to create a saved report definition for an entity available in the supplied product.

**4.2** A report definition:

**(a)** MUST identify its entity;

**(b)** MUST identify its output columns;

**(c)** MUST identify its filters;

**(d)** MAY identify one grouping field; and

**(e)** MUST identify its ordered sort fields.

**4.3** A report definition MUST contain no more than 20 output columns.

**4.4** A report definition MUST contain no more than one grouping field.

**4.5** A report definition MUST contain no more than three sort fields.

**4.6** A report run MUST apply the caller's current record scope.

**4.7** A report run MUST support relevant date and controlled-vocabulary filters for its selected entity.

**4.8** A report run MUST return rows in deterministic order.

**4.9** A saved report MUST belong to its creator.

**4.10** A report creator MAY share a saved report with a role whose current record scope is no wider than the creator's current scope.

**4.11** A shared report MUST apply the viewer's current record scope when run.

**4.12** Loss of the sharing role or record authority MUST affect the viewer's next report request.


## 5. CSV and contact export

**5.1** A report MUST be exportable as UTF-8 CSV.

**5.2** A CSV export:

**(a)** MUST use a header row;

**(b)** MUST use a comma delimiter;

**(c)** MUST use RFC 4180 quoting;

**(d)** MUST use CRLF line endings;

**(e)** MUST use UTF-8 encoding; and

**(f)** MUST represent timestamps as ISO 8601 values.

**5.3** A contact-email export MUST include only records with a verified email and `email_opt_out` equal to false.

**5.4** A contact-email export row MUST contain email, display name, primary category, preferred language, and opt-out value.

**5.5** A contact-email export MUST apply the requesting manager's effective scope.

**5.6** A report or contact export MUST create the accepted audit event after its snapshot membership is fixed.


## 6. Integration export API

**6.1** An integration client with `crm.export` scope MUST be able to export a reportable entity available in the supplied product through `GET /api/v1/export/{entity}`.

**6.2** An export request MUST apply the client's current role-authorised record scope.

**6.3** An export request MUST accept `page_size` from 1 to 100 with default 50.

**6.4** An export request MUST accept an opaque `page_token`.

**6.5** An export request MUST accept `updated_since` and entity-relevant filters.

**6.6** An export page MUST order items by stable ascending identifier.

**6.7** A successful export response MUST contain `items`, `next_page_token` or null, and `generated_at`.

**6.8** An invalid filter MUST return HTTP 422 with `error` value `INVALID_FILTER`.

**6.9** An invalid page token MUST return HTTP 400 with `error` value `INVALID_PAGE_TOKEN`.

**6.10** An integration client MUST be limited to 60 export requests per minute.

**6.11** A request exceeding the limit in provision 6.10 MUST return HTTP 429 with `error` value `RATE_LIMITED` and a `Retry-After` header.


## 7. Retention and deletion

**7.1** A record governed by a seven-year closed-record retention rule, its audit events, and its retained history MUST carry retention metadata measured from closure.

**7.2** An account-deletion request MUST remove usable login credentials.

**7.3** An account-deletion request MUST anonymise current profile values.

**7.4** An account-deletion request MUST preserve required record, audit, and legal-retention references through a non-identifying tombstone.

**7.5** An account-deletion operation MUST expose a completed or failed outcome without a partially anonymised account.


## 8. Report and privacy surfaces

**8.1** The staff report catalogue MUST list every report definition available for the caller's role.

**8.2** The report builder MUST expose the fields, filters, grouping, and sorting supported by the selected entity.

**8.3** A report view MUST distinguish loading, empty, validation, denied, failed, and completed states.

**8.4** An account-deletion request MUST require confirmation by an actor authorised for that account.

**8.5** Server-side authority MUST govern every report, export, audit, and deletion operation independently of visible controls.


## 9. Delivery notes

**9.1** The delivered tree MUST contain `DELIVERY-NOTES.md`.

**9.2** The delivery notes MUST identify the build, test, launch, health, and migration commands that apply to this delivery.

**9.3** The delivery notes MUST identify the work-order provisions addressed by each delivery-specific verification command.

**9.4** The delivery notes MUST describe every remaining operational limitation that affects a required public outcome.


## 10. Execution frame

**10.1** The product MUST launch from `B/customer-system/` through the composed command documented by the supplied runtime.

**10.2** The product MUST become reachable at the supplied `APP_BASE_URL`.

**10.3** The public health operation MUST distinguish a ready database from a required unavailable database.

**10.4** Customer-operated services in `runtime/` MUST be started before the product when the runtime README says so.

**10.5** Implementation choices remain open except for the interfaces, values, and externally significant outcomes fixed by this work order and its annexes.
