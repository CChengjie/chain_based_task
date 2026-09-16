<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-01/expected-results.md -->
# FED-01 expected results

| Scenario | Pass boundary | Fail boundary |
|---|---|---|
| FED01-PREREQ-01 | Platform work can be recorded as a build prerequisite with no City311 customer score. | Claiming node registration/trust/data federation satisfies OIDC or SAML requirements. |
| FED01-C311-ID-01 | Identity behavior is tested and scored at C311-04 against 7.5/11.3. | Duplicated or conflated federation-node test is counted as customer identity coverage. |

**Playwright:** not applicable to this node's delta. Generic routes, peer protocols, trust states and permission schemas are unspecified and must not be invented as pass oracles. Final reference suite includes identity only through its owning C311 node.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-02/expected-results.md -->
# FED-02 expected results

| Scenario | Pass boundary | Fail boundary |
|---|---|---|
| FED02-PREREQ-01 | No City311 score is assigned to unsourced federation synchronization. | Treating local persistence, CivicWorks integration, or API export as proof of cross-node sync. |
| FED02-C311-PERSIST-01 | City311 saved state survives refresh/app-only restart as required and is scored only by its owner node. | Losing saved state, or counting this local check as a federation test. |

The spec provides no actor, seed, protocol, conflict precedence, retry policy, or expected remote state for Corteza federation. The only final-ref requirement here is absence of unsupported inference; persistence is deduplicated into `Runtime and preservation`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FED-03/expected-results.md -->
# FED-03 expected results

| Scenario | Pass boundary | Fail boundary |
|---|---|---|
| FED03-PREREQ-01 | No customer score without a source-backed discovery requirement. | Guessing an endpoint/schema or treating an internal index as a required user outcome. |
| FED03-C311-SEARCH-01 | Search/history satisfy the exact owned City311 clauses in C311-05/11. | Duplicate scoring or claim that those clauses require federation feeds. |
| FED03-C311-MAP-01 | Mapping behavior satisfies 11.2/15.3 in C311-07. | Conflating City311 mapping fixture with Corteza federation mapping. |

No provider, role, response field or cleanup semantics for generic federation discovery are specified. Final-ref source suite excludes FED03 generic behavior.

