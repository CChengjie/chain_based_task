# OPS-02 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 13.3.1-13.3.2 | Declared persistent volumes retain PostgreSQL data and uploaded attachment bytes; app-only restart preserves accounts, requests, drafts, workflow definitions, audit entries, file metadata, and integration recovery state. | INHERITED regression from FND-02 and each resource's introducing node; OPS-02 is the consolidated restart check, not an additional feature score. Exercise every introduced type or explicitly defer it to its owner and include it in FIN-04/FIN-05 final acceptance. |
| 3.4.2 | With DB and persistent volume retained, server-saved changes survive browser refresh and app-container restart. | DELTA. |
| 14.2.1-14.2.4 | Restart is an allowed regression surface; observable persisted state and side effects must match applicable clauses. | INHERITED final acceptance. |

The supplied specification does not mandate a particular backup product, backup format, restore CLI, RPO/RTO, or disaster-recovery interval. Those are AUTHOR-DERIVED unless separately specified. Do not score those details as customer requirements.
