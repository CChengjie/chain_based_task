# FIN-03 Playwright Specification

## User-visible subset

- **FIN03-PW-01 Resident composition:** submit a valid request, observe its public number/confirmation, and verify the required mail/map fixture effects correspond to exactly that durable CRM request. Component behavior remains attributed to its owning scenario; FIN-03 asserts cross-system consistency only.
- **FIN03-PW-02 Staff composition:** sign in as an in-scope staff actor, triage/assign a request, and verify the resulting CRM status/history/audit agrees with the CivicWorks work order and required notification. Reuse authorization and transition component outcomes from their owner contracts.
- **FIN03-PW-03 Restarted composition:** retain an introduced server-saved draft/request/configuration and any source-defined integration recovery state, restart only the app, then verify linked product/fixture state is still consistent without duplicate side effects.
- **FIN03-PW-04 Admin/integration composition:** publish source-defined content, submit through the portal, and verify the public result and required mail/map/CivicWorks fixture effects form one consistent workflow.

Run these against the assembled application, not a stage adapter. Give each composed assertion a stable FIN03 scenario ID and score only the cross-component consistency not already judged by component contracts. Migration, volume, and readiness checks are runtime checks in `check-flow.md`. FIN-04 consumes these results in its union; it does not award the same FIN03 assertion again.
