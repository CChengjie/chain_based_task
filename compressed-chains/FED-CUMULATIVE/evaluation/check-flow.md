<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-01/check-flow.md -->
# FED-01 check flow

## FED01-PREREQ-01 — platform federation prerequisite
- **Source/status:** NO DIRECT SOURCE CLAUSE for federation node registration, handshake, or node ACL; 4.3.3/6.5.1 apply only as general authorization constraints to actual exposed operations.
- **Actor/seed:** none required for a City311 customer scenario.
- **Actions/oracle:** no customer-facing test is defined. If a generic platform smoke is needed for build progression, label it PREREQUISITE and observe only that the exposed operation rejects an unauthorized actor; do not assume federation semantics.
- **Negative / side effects:** avoid registering external nodes or sending data between tenants in a customer-scored run; these behaviors are not in the source spec.
- **Cleanup:** no state mutation for the City311 suite.
- **Final ref:** no City311 requirement-score membership; record separately as platform prerequisite.

## FED01-C311-ID-01 — source-mapped identity behavior (owned elsewhere)
The final ref must test OIDC/SAML per 7.5/11.3, but this node does not own generic Corteza federation registration. Link to C311-04 rather than duplicating the test.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-02/check-flow.md -->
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

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-03/check-flow.md -->
# FED-03 check flow

## FED03-PREREQ-01 — generic discovery index/feed
- **Source/status:** NO DIRECT SOURCE CLAUSE.
- **Actor/seed/actions:** none specified by City311 spec; no customer-facing check is defined.
- **Oracle:** none. Do not invent a discovery resource or use an internal index as a substitute for the source-defined request queue/search results.
- **Side effects/cleanup:** no customer data or fixture mutation.
- **Final ref:** excluded from customer score.

## FED03-C311-SEARCH-01 / FED03-C311-MAP-01 — owner-node references
At C311-05/11 test role-scoped request filters and public history; at C311-07 test recognized/canonical map fixture addresses, whitespace/case normalization, unknown address 404 and controlled 503. These are separate source behaviors, not federation discovery. No duplicate scoring here.

