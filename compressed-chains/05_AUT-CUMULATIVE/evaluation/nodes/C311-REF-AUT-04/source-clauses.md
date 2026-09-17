# AUT-04 source clauses

Node increment: workflow REST APIs, automation management and operational execution inspection.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.3.3-7.3.5 | DELTA | Workflow definitions activate/deactivate with history retained; every execution exposes the required version/trigger/evaluation/actions/outcome/time/error to authorized designer; authenticated HTTP action uses configured OAuth client credentials and reports target status/failure. |
| 12.2.1 | DELTA | Staff app provides workflow definition/execution views. |
| 4.3.1-4.3.3, 6.5.1 | INHERITED | Service operations and UI routes enforce role/scope; API error codes for missing auth/permission are fixed. |
| Generic workflow REST route schema, automation management endpoint names | NO DIRECT SOURCE CLAUSE | City311 spec specifies public target contract in 11.4, not Corteza internal workflow CRUD API routes. |

The OAuth workflow target fixture is not the CRM's workflow-management API. Final-ref: `Customer-system integrations`, `Authentication and role scope`.
