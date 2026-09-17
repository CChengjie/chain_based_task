# C311-REF-CMP-01 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The plan groups namespaces, modules, fields, record schemas, validation, and permissions. The source requires City311 constituent/request data and custom-field behavior; it does not require Corteza namespace/module objects, a low-code schema builder as an implementation, or a particular internal permission store.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 9.1.1 and Table 9.1.1-A (PDF pp. 21-22) | DELTA (node allocation author-derived) | Constituent records expose the required fields and rules, including immutable ID, contact multiplicity, one active primary category, EN/ES/VI language default, and opt-out. | CMP01-BEH-01 |
| 9.1.2-9.1.3 (PDF p. 22) | DELTA (node allocation author-derived) | Constituent editability and verified-email replacement rules apply; historical request snapshots and audit retain address/phone values at each event. | CMP01-BEH-01, CMP01-BEH-06 |
| 9.2.1 and Table 9.2.1-A (PDF pp. 22-23) | DELTA (node allocation author-derived) | Service requests expose required fields and rules, including immutable ID, request-number/status semantics, valid service type, department, source channel, origin, and timestamps. | CMP01-BEH-02 |
| 9.6.1-9.6.3 (PDF p. 25) | DELTA (node allocation author-derived) | Initial category vocabulary and custom-field types/definition properties are as specified. | CMP01-BEH-03, CMP01-BEH-04 |
| 7.8.5(a)-(d) (PDF p. 18) | DELTA (node allocation author-derived) | Each contact has one active primary category; administrators may add/rename categories; an in-use category stays active until contacts are reassigned. | CMP01-BEH-03 |
| 7.12.2, 12.2.1 (PDF pp. 19, 38) | DELTA (node allocation author-derived) | Administrators can add custom fields with supported types, validation/default/form/search/report behavior; staff admin view includes custom fields. | CMP01-BEH-04, CMP01-BEH-05 |
| 9.6.4-9.6.5 (PDF p. 26) | DELTA (node allocation author-derived) | Active custom fields appear in authorized forms/search/detail/reports/CSV/API; changing/deactivating a definition preserves stored values and audit history. | CMP01-BEH-05, CMP01-BEH-06 |
| 4.3.1-4.3.3, 6.5.1 (PDF pp. 9, 12) | INHERITED | Role and record scope govern UI and service operations; server enforces permission and source-specified 401/403 results. | CMP01-BEH-07; final family `Authentication and role scope` |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Compose namespaces/modules, generic schema editor mechanics, internal field storage representation, and platform-wide schema APIs are not specified. | CMP01-AD-01 |

## Attribution note

This node allocation is author-derived. The source provisions are customer behaviors; it does not say that they first become due in a Compose node. The final suite must test the field's complete projection and persistence when the corresponding customer surface is available.

## Final-suite membership

CMP01-BEH-01..06 map to constituent/request schema, category, custom-field, and audit acceptance; `CMP01-BEH-07` is inherited into `Authentication and role scope` / `FIN-04-API-AUTHZ`. CMP01-AD-01 is excluded from source-requirement coverage.
