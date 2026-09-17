# AUT-04 Playwright plan

**AUT04-WF-01:** Authorized designer uses the staff workflow definition/execution views (12.2.1) to create, activate, deactivate and inspect an execution. Trigger a request-created/status-changed event and assert the 7.3.4 execution record; verify prior executions remain after deactivation.

**APIRequestContext:** No generic Corteza workflow CRUD/API routes are specified, so do not invent them. For the external OAuth target use only the source-defined `POST /api/v1/actions` fixture contract (11.4.3) and token/error contract (11.4.2/11.4.4); assert the CRM execution log exposes status/failure per 7.3.5. Unauthorized CRM service requests must follow 4.3.1-4.3.2.
