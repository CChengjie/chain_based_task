# C311-REF-SYS-01 Source Clauses

## Node boundary

This increment adds generic users, roles, memberships, and flattened RBAC. Its source anchor names Corteza system services and REST resources; those are implementation decomposition, not customer requirements. The only directly scoreable City311 outcomes here are the public role/scope authorization outcomes below. Generic user/role CRUD and flattened permission representation are author-derived platform prerequisites, not independently scored customer behavior.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 4.1.1(a)-(c) | Public roles and permissions follow Table 4.1.1-A; permissions accumulate only where the table says; every attempted action is governed by actor role and record scope. | DELTA for first authorization outcomes; role definitions themselves are customer vocabulary, not mandated storage model. | BE-SYS01-01, BE-SYS01-02, BE-SYS01-03 |
| Table 4.1.1-A | Public Visitor, Constituent, Service Agent, Supervisor, Department Manager, Platform Administrator, Workflow Designer, and Integration Client have the listed scopes/capabilities. | DELTA, limited to action outcomes exercised at this stage; full role matrix is final-suite scope. | BE-SYS01-01, BE-SYS01-02; all rows remain in final suite FS-AUTH-ROLE-MATRIX |
| 4.2.2 | Department and district membership determines employee read/write/comment access. | PREREQUISITE at generic RBAC stage; actual City311 record-scope enforcement is exercised when domain records exist. | BE-SYS01-03 (only if seeded record scopes exist); otherwise deferred to FS-AUTH-RECORD-SCOPE |
| 4.2.3(a)-(b) | Out-of-boundary records are omitted from lists/search and direct addressing returns a permission error. | PREREQUISITE / deferred: SYS-01 generic RBAC lacks City311 request and scope semantics. | No SYS-01 customer score; FS-AUTH-RECORD-SCOPE |
| 4.3.1 | Authenticated API request without permission receives HTTP 403 and `FORBIDDEN`. | DELTA | BE-SYS01-02 |
| 4.3.2 | Unauthenticated protected API request receives HTTP 401 and `UNAUTHENTICATED`. | DELTA if protected API route is available; otherwise deferred to SYS-02 auth route. | BE-SYS01-01 (public outcome only); FS-AUTH-HTTP-ERRORS |
| 4.3.3 | Role and record-scope model governs UI routes and corresponding service operations, with user-readable denial for out-of-scope attempts. | DELTA for server-side authorization and denial; UI manifestation is deferred until City311 UI routes exist. | BE-SYS01-02, BE-SYS01-03; FS-AUTH-UI-DENIAL |
| 6.5.1 | Every server operation independently enforces authentication and authorization. | DELTA | BE-SYS01-01, BE-SYS01-02, BE-SYS01-04 |
| 3.2.2 | Extend the baseline while continuing to use its persistent records, authentication, and permission model. | PREREQUISITE / regression contract, not a mandate for a particular RBAC implementation. | FS-BASELINE-AUTH-CONTINUITY |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: generic CRUD endpoints, flattened RBAC representation, role membership API, exact test-role names, fixture endpoint shapes, and a “next authorization check” revocation timing interpretation.
- `SOURCE GAP`: the source defines business-role capabilities and record scope, but does not define the platform permission vocabulary, admin UI routes, role-edit UI, token/session revocation protocol, or which operation is the minimal permission grant. These must be bound to the actual reference product before executable UI selectors are authored.
- Source clauses do not justify scoring arbitrary protected “sentinel records” as City311 product behavior. A sentinel may only be a harness readiness check, marked `PREREQUISITE`.

## Behavior contracts

- **BE-SYS01-01** (`4.3.2`, `6.5.1`): unauthenticated actor cannot read or mutate any protected operation; public contract is 401 / `UNAUTHENTICATED` where the route uses the source-defined API error contract.
- **BE-SYS01-02** (`4.1.1`, Table 4.1.1-A, `4.3.1`, `4.3.3`, `6.5.1`): authenticated actor without the required role/scope is denied server-side; API denial is 403 / `FORBIDDEN`; UI denial is user-readable when UI exists.
- **BE-SYS01-03** (`4.1.1`, Table 4.1.1-A, `4.2.2`): the same role cannot cross its declared department/district boundary. For generic records with no City311 scope metadata, mark not applicable rather than inventing equivalent semantics.
- **BE-SYS01-04** (`6.5.1`): directly invoking the server operation, bypassing/altering client visibility, does not bypass authorization.

## Final suite membership

Include applicable behaviors in deduplicated `FS-AUTH-ROLE-MATRIX`, `FS-AUTH-RECORD-SCOPE`, `FS-AUTH-HTTP-ERRORS`, and `FS-AUTH-UI-DENIAL`. SYS-01 adapter-specific role CRUD and flattened-policy assertions are not customer-requirement suite members.
