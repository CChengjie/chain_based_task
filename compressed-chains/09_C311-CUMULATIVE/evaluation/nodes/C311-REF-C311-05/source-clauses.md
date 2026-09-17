# C311-05 source clauses

Node increment: staff queues/details, assignment, collaborators, notes, transitions, reopening, duplicates and bulk operations.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 4.1.1/Table 4.1.1-A, 4.2.1-4.2.6, 4.3.1-4.3.3 | DELTA | Role/scope actions, single primary assignee/multiple collaborators, reassignment permissions/notifications/audit, cross-scope omission and denial. |
| 7.8.2-7.8.4, 7.9.1, 7.9.5, 9.3.5-9.3.7 | DELTA | Assignment, append-only constituent notes, reminder lifecycle/history, duplicate identification/group operations. |
| 10.1.1-10.1.5, Table 10.1.1-A, 10.2.6, 10.3.1-10.3.5 | DELTA | Service requests use the exact specified state vocabulary and permitted transitions; updates are atomic/audited, reopening approval applies, reassignment preserves state, and duplicate/bulk outcomes follow source. `C31105-STATE-01` checks every permitted edge. |
| 12.2.1-12.2.3, 12.2.2 | DELTA UI | Queue/detail surfaces, exact filters, actions based on role/scope, updated visible status/assignment/history/audit/external order. |
| 8.2.1-8.2.4 | INHERITED/DELTA UX | Operation progress/final state, valid-input retention, retry behavior, empty filter state. |

Final-ref: `Staff request lifecycle`, `Staff request lifecycle`, `Customer-system integrations`, `Authentication and role scope`.
