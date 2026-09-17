# AUT-01 source clauses

Node increment: event types, trigger registration, script loading and permission checks.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.3.1 | DELTA only if exposed as City311 workflow behavior | A workflow designer can create a workflow triggered by service-request creation or status change; the corresponding workflow action occurs only for the specified event. |
| 7.3.2(a)-(b) | MAY, not scored as a MUST | Conditions and assignment/notification/field-update/authenticated-HTTP actions are optional. If present, test their declared externally visible result. |
| 4.3.3, 6.5.1 | INHERITED security constraint | UI visibility does not substitute for server-side authorization; unauthorized service operations are denied. |
| Event registry, script loading, generic script permission model | PREREQUISITE / NO DIRECT SOURCE CLAUSE | The City311 spec does not require these internal platform mechanisms or prescribe a script API. |

No requirement is inferred from the node's internal implementation labels. Final-ref membership: workflow behavior from 7.3.1 and authorization regression only; no points for generic event/script machinery.
