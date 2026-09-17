# FED-02 expected results

| Scenario | Pass boundary | Fail boundary |
|---|---|---|
| FED02-PREREQ-01 | No City311 score is assigned to unsourced federation synchronization. | Treating local persistence, CivicWorks integration, or API export as proof of cross-node sync. |
| FED02-C311-PERSIST-01 | City311 saved state survives refresh/app-only restart as required and is scored only by its owner node. | Losing saved state, or counting this local check as a federation test. |

The spec provides no actor, seed, protocol, conflict precedence, retry policy, or expected remote state for Corteza federation. The only final-ref requirement here is absence of unsupported inference; persistence is deduplicated into `Runtime and preservation`.
