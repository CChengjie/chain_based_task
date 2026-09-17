# FED-02 source clauses

Node increment: federation structure/data sync, conflict handling and resumable federation jobs.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| none for generic federated structure/data synchronization | NO DIRECT SOURCE CLAUSE | The City311 spec does not require cross-Corteza structure synchronization, inter-node record replication, federation conflicts, or resumable federation jobs. |
| 3.4.2, 13.3.2 | INHERITED only for named City311 resources | Persistence across refresh/app-container restart applies to City311 server-saved state; it does not imply distributed synchronization. |
| 4.2.3, 4.3.3, 6.5.1 | PREREQUISITE/security constraint | Any City311 record exposure remains subject to department/district authorization. |

Do not derive sync semantics from the City311 requirement to preserve state. Final-ref City311 persistence scenarios remain local app/database observations.
