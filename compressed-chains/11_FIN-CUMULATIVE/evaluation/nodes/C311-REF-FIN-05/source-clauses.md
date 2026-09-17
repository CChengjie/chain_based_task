# FIN-05 Source-Clause Mapping

| Source | Meaning | Status |
| --- | --- | --- |
| Paper §2.2.1-2.2.5 | The reference repository is an authoring artifact for snapshots, requirements, and validators; candidates do not receive it and evaluators do not compare candidate source code to it. | Governing benchmark method; not a customer product requirement. |
| Implementer specification §3.1.1, §14.3 | Pin the supplied baseline revision and provide delivery evidence. | Provenance/delivery requirements only. |
| Node plan FIN-05 | Exact source-tree equivalence. | AUTHOR-DERIVED release/provenance gate; conflicts with using code equality as candidate evaluation. Keep outside behavior score. |

