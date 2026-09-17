# AUT-04 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| AUT04-WF-01 | Workflow definition/execution views expose source-required behavior and fields; active/inactive gating and authorization hold; target status/failure visible. | Missing execution detail/history, inactive workflow effect, unauthorized access, or credential leak. |
| AUT04-API-PREREQ-01 | Generic workflow API internals are not assigned City311 score. | Invented route/JSON schema used as a MUST oracle. |

11.4's `/api/v1/actions` belongs to the external workflow-target fixture. Do not confuse it with the CRM's unspecified workflow REST API. Exact UI error text and internal endpoint names remain unspecified. Final ref membership: `Customer-system integrations`, `Authentication and role scope`, `Reports, exports, audit and privacy`.
