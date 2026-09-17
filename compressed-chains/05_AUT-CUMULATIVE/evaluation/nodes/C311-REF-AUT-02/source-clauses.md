# AUT-02 source clauses

Node increment: workflow definitions, graph validation, execution, sessions and persistence.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.3.1, 7.3.3(a)-(c) | DELTA | Designer can create request-created/status-changed workflows; definition has no effect before explicit activation, can later be deactivated, and execution history remains after deactivation. |
| 7.3.4 | DELTA | Each execution exposes workflow version, trigger, evaluated outcome, attempted actions, success/failure, time and error detail to authorized designers. |
| 7.3.2(a)-(b) | MAY | Conditions/action families are optional; if provided, only their public effect is testable. |
| 3.4.2, 13.3.2 | INHERITED when definitions/history are introduced | Server-saved workflow definitions and audit/execution state persist across refresh and app-only restart. |
| Workflow graph representation, sessions/engine internals | PREREQUISITE / NO DIRECT SOURCE CLAUSE | No source-defined graph schema, session protocol, or validation error code. |

No internal graph, storage, or workflow route is an oracle. Final-ref membership: `Customer-system integrations`, `Runtime and preservation`.
