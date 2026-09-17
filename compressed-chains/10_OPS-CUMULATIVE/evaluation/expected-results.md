<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-01/expected-results.md -->
# OPS-01 Expected Results

| Scenario | Pass oracle | Fail oracle |
| --- | --- | --- |
| Clean seed | All enumerated §15.2 entities and controlled values are publicly observable with required cardinality; runtime credentials are accepted without hard-coded values. | Missing/wrong seed values, duplicate IDs, invented credentials, or unavailable required fixture configuration. |
| Seed replay | Counts and stable IDs remain unchanged; no duplicate seed records appear. | Any duplicate, regenerated stable ID, or overwritten user/action state. |
| Next identifier | First valid request at fixture instant returns `SR-2026-00041`. | Different sequence or duplicate request number. |
| Vocabulary | Public choices/API values match §15.1.1 exactly. | Missing, extra, or differently encoded controlled value where the value is source-fixed. |

No pass claim is made for private seed implementation. This node's externally verified result is the observable seeded product state.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-02/expected-results.md -->
# OPS-02 Expected Results

| State | Expected after app-only restart |
| --- | --- |
| Account | Same account identity and required authentication/session behavior remain available through supported product operations. |
| Request/draft | Same stable identifier and authorized visible values; no duplicate or lost record. |
| Workflow definition | Same saved definition and source-required active/configuration state remain available. |
| Audit entry | Same required actor/action/time/domain association remains observable. |
| File metadata and uploaded bytes | Metadata remains associated with the same record; authorized download yields the original bytes and unauthorized download remains denied. |
| Integration recovery state | Source-defined pending/recovery state remains observable; resumption does not duplicate required side effects. |

Failure is any lost/changed state, broken relationship, altered permission outcome, or duplicate external side effect. A generic sentinel alone is not evidence for the full list in §13.3.2. Backup format, RPO, and disaster recovery are excluded absent an additional source.

At an incremental snapshot, a not-yet-introduced state type is `DEFERRED` to its owning node, never N/A or pass. Final reference acceptance requires evidence for every §13.3.2 type.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-03/expected-results.md -->
# OPS-03 Expected Results

- Clean and already-migrated baseline both reach ready state using the documented launch path.
- Existing seeded users can sign in and sign out; authorized staff can still find/open/create/update baseline constituent and request records. Existing clients retain the required authentication/permission behavior on unchanged baseline API endpoints.
- The before/after public record set and stable IDs are unchanged by migration replay; ownership, department membership, workflow definitions, attachment associations, history, and audit remain usable.
- Separate department- and district-boundary tests each show list/search omission and direct-access denial for out-of-scope actors, while in-scope controls remain allowed.
- Repeating migration makes no additional externally visible change.

Any changed/missing stable ID, broken association, lost file/history, authentication regression, or boundary leak fails. Exact SQL schema and migration table names are not scored.

Score migration repeatability/launch under OPS-03. CRUD, auth/API compatibility, workflow definitions, attachment/history, and access-boundary outcomes are inherited regression assertions attributed to their owning nodes; this node records their migrated-state results but does not add them again to the new-capability score.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-04/expected-results.md -->
# OPS-04 Expected Results

Pass only when every failure mode follows its sourced retryability, user-work preservation, and idempotency contract. In particular:

- Invalid signature/claim/version does not change protected account/request state.
- A replayed valid CivicWorks event yields one CRM transition and one side-effect set.
- Retryable failure preserves user input and can resume; terminal failure is visible and does not falsely report success.
- Successful mail/work-order creation is visible exactly once in the fixture; failed attempts do not create a duplicate on retry.
- Under the map/mail/workflow owner contracts, the real initiating journey preserves user work through a recoverable failure and can resume without losing domain state or duplicating a required side effect.
- Component map response classes, mail capture/sanitization/retry outcomes, workflow target errors/credential rotation, and identity claims/session rules are reported from C311-07/C311-04 owner scenarios and are not additional OPS-04 points.
- Every assertion uses the external fixture's observable records plus product state; a UI toast alone is insufficient.

If the missing CivicWorks companion contract prevents determining signature/version semantics, mark the affected scenario `BLOCKED: SOURCE INPUT MISSING`, not pass/fail by guess.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-05/expected-results.md -->
# OPS-05 Expected Results

- Each minimum supported client completes the same named workflows with equivalent server-visible records/statuses.
- Mobile/tablet/desktop widths meet the applicable behavior in §6.2.1-6.2.3 without document-level horizontal overflow.
- The inherited §6.2.4 contract's cross-device result is recorded; OPS-05 does not count it again as a new feature.
- Report exact viewport samples and tested client families; breakpoint sampling does not support a claim that every possible width or unrun client was tested.
- The four specified journeys meet required keyboard focus, labels, error summary/association, announcement, and focus-order behavior.
- Any automated/manual finding affecting a MUST criterion fails that criterion; automated scanner success alone is insufficient.
- Report exact tested browser/OS/version. Chromium/Firefox/WebKit cannot be reported as proof of Safari/iOS Safari/Android Chrome unless executed or covered by an approved equivalence protocol.
- Do not score 24x7 uptime or treat SHOULD compatibility as a MUST failure.

