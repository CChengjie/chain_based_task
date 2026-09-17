# FED-02 check flow

## FED02-PREREQ-01 — generic federation sync
- **Source/status:** NO DIRECT SOURCE CLAUSE. No customer-score scenario.
- **Actor/seed/precondition:** none; no cross-node fixture is specified.
- **Actions/oracle:** no Playwright or API flow is justified by the customer spec. Do not call a guessed sync route or assert conflict/job semantics.
- **Negative/side effects:** do not create remote copies or alter tenant data for a source-backed test; any platform smoke is labeled PREREQUISITE and isolated.
- **Cleanup:** no customer data mutation.
- **Final ref:** excluded from C311 requirement suite.

## FED02-C311-PERSIST-01 — local state persistence (owned elsewhere)
Use the supported City311 create/read surface; save a server-side request or draft, refresh and restart only the app container with volumes retained, then read the same public ID/value. This verifies 3.4.2/13.3.2, not federation. Own under C311-02 and OPS-02.
