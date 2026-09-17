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
