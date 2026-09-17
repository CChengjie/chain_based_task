<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-01/source-clauses.md -->
# FED-01 source clauses

Node increment: federation node registration, trust handshake and node permissions.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| none for Corteza federation-node registration/trust | NO DIRECT SOURCE CLAUSE | City311 spec does not require Corteza-to-Corteza federation nodes, trust handshakes, or federation node permissions. |
| 7.5.1-7.5.4, 11.3.2-11.3.8 | Separate customer identity behavior; not this node's federation-node mechanism | City311 requires OIDC/SAML sign-in, validated claims, explicit account-link confirmation, safe failure, local session expiry/logout. Do not map these to generic data federation. |
| 4.3.3, 6.5.1 | PREREQUISITE/security constraint | Any exposed operation remains server-authorized independently of UI. |

No direct City311 behavior is scored for node handshake, remote-node trust, or generic federation ACL. Final ref retains identity-provider scenarios under the C311 identity node, not FED-01.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-02/source-clauses.md -->
# FED-02 source clauses

Node increment: federation structure/data sync, conflict handling and resumable federation jobs.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| none for generic federated structure/data synchronization | NO DIRECT SOURCE CLAUSE | The City311 spec does not require cross-Corteza structure synchronization, inter-node record replication, federation conflicts, or resumable federation jobs. |
| 3.4.2, 13.3.2 | INHERITED only for named City311 resources | Persistence across refresh/app-container restart applies to City311 server-saved state; it does not imply distributed synchronization. |
| 4.2.3, 4.3.3, 6.5.1 | PREREQUISITE/security constraint | Any City311 record exposure remains subject to department/district authorization. |

Do not derive sync semantics from the City311 requirement to preserve state. Final-ref City311 persistence scenarios remain local app/database observations.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-03/source-clauses.md -->
# FED-03 source clauses

Node increment: discovery resources, mappings, feeds, indexing and search APIs.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| none for generic federation discovery/feed/index | NO DIRECT SOURCE CLAUSE | City311 spec does not require federated discovery resources, peer feeds, or search indexes. |
| 7.9.3-7.9.4, 12.2.2 | INHERITED/owned by C311 request search | Constituent request history, public status and staff queue filters have source-defined behavior; these do not imply federation discovery. |
| 11.2.1-11.2.4, 15.3.1-15.3.2 | Separate mapping fixture contract | Deterministic geocoding is required; it is not Corteza federation discovery or a generic mapping API. |

Final-ref customer scenarios for request search and geocoding remain at their C311 owning nodes.

