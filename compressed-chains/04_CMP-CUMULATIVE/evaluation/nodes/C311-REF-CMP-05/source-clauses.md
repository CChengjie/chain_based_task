# C311-REF-CMP-05 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups Compose REST APIs, generated type definitions, and compatibility fixtures. The City311 specification provides specific public API contracts; it does not require a generic Compose REST surface, generated protobuf/TypeScript types, or a particular fixture/test-library format.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.3.5 (PDF p. 6) | INHERITED | Existing API clients retain valid authentication and permission behavior on unchanged baseline endpoints. | CMP05-BEH-01 |
| 4.3.1-4.3.3, 6.5.1 (PDF pp. 9, 12) | INHERITED | API/service operations enforce authentication, role, and record scope with source-defined 401/403 outcomes. | CMP05-BEH-01 |
| 7.6.5-7.6.6 (PDF p. 17) | DELTA (node allocation author-derived) | Integration clients submit requests through the public API; equivalent idempotent replay returns original and exactly one record persists. | CMP05-BEH-02 |
| 11.6.1-11.6.6 (PDF pp. 36-37) | DELTA (node allocation author-derived) | Request API request schema, headers/scopes, response fields/statuses, errors, and error envelope are specified. | CMP05-BEH-02, CMP05-BEH-03 |
| 11.7.1-11.7.4 (PDF p. 37) | DELTA (node allocation author-derived) | CRM data-export entities, permission, pagination/filter/order, response shape/fields, error and rate-limit behavior are specified. | CMP05-BEH-04 |
| 14.1.1, 14.2.3-14.2.4 (PDF pp. 42-43) | PREREQUISITE | Public API and supported persisted/external state may be observed; each operation must create required domain state and side effects. | CMP05-PR-01 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic Compose REST endpoints, generated type files, protobuf schema layout, compatibility fixture implementation, and OpenAPI generation method are not specified. | CMP05-AD-01 |

## Attribution note

Customer API behaviors are source-backed; assigning their contract checks to CMP-05 is author-derived staging. Source code generation and fixture artifacts are not user requirements. Preserve the API behavior in the final ref suite even if another node owns implementation.

## Final-suite membership

CMP05-BEH-01..04 join the final public API contract suite; CMP05-PR-01 is evidence guidance only; CMP05-AD-01 is excluded from requirement score.
