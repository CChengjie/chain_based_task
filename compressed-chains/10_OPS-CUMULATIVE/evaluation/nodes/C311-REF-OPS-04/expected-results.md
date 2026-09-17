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
