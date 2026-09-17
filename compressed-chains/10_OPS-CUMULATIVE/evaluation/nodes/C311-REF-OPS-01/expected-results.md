# OPS-01 Expected Results

| Scenario | Pass oracle | Fail oracle |
| --- | --- | --- |
| Clean seed | All enumerated §15.2 entities and controlled values are publicly observable with required cardinality; runtime credentials are accepted without hard-coded values. | Missing/wrong seed values, duplicate IDs, invented credentials, or unavailable required fixture configuration. |
| Seed replay | Counts and stable IDs remain unchanged; no duplicate seed records appear. | Any duplicate, regenerated stable ID, or overwritten user/action state. |
| Next identifier | First valid request at fixture instant returns `SR-2026-00041`. | Different sequence or duplicate request number. |
| Vocabulary | Public choices/API values match §15.1.1 exactly. | Missing, extra, or differently encoded controlled value where the value is source-fixed. |

No pass claim is made for private seed implementation. This node's externally verified result is the observable seeded product state.
