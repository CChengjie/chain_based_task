# AUT-04 check flow

## AUT04-WF-01 — workflow operations and execution inspection
- **Source/status:** 7.3.3-7.3.5 and 12.2.1 DELTA; 4.3.1-4.3.3/6.5.1 INHERITED.
- **Actor/seed:** workflow designer; non-designer control; disposable request and local OAuth target fixture.
- **Actions:** create inactive workflow, activate, trigger, inspect execution, deactivate, inspect history again. Cause valid/invalid target responses using fixture-supported controls.
- **Oracle:** active-only effect; retained history with all 7.3.4 fields; target response status or connection failure in log; auth enforced at UI and service layer. When testing fixture itself, exact 202/401/403/503 results are those in 11.4.2-11.4.4.
- **Side effects/atomicity:** one controlled execution per trigger; no secrets in UI/log; cleanup test workflow, request, fixture state.
- **Final ref:** `Customer-system integrations`, `Authentication and role scope`, `Reports, exports, audit and privacy`.

## AUT04-API-PREREQ-01 — generic workflow CRUD route
No customer-source endpoint is specified. Do not assert guessed route, JSON shape, or API version; document public API availability only as an author-derived platform prerequisite.
