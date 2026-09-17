# FED-03 expected results

| Scenario | Pass boundary | Fail boundary |
|---|---|---|
| FED03-PREREQ-01 | No customer score without a source-backed discovery requirement. | Guessing an endpoint/schema or treating an internal index as a required user outcome. |
| FED03-C311-SEARCH-01 | Search/history satisfy the exact owned City311 clauses in C311-05/11. | Duplicate scoring or claim that those clauses require federation feeds. |
| FED03-C311-MAP-01 | Mapping behavior satisfies 11.2/15.3 in C311-07. | Conflating City311 mapping fixture with Corteza federation mapping. |

No provider, role, response field or cleanup semantics for generic federation discovery are specified. Final-ref source suite excludes FED03 generic behavior.
