# Long-horizon probe follow-up (not integrated)

This directory is a review draft. It does not replace runtime/long_horizon.py or constitute real elapsed-time product evidence.

The source hash in source-hashes.json binds the frozen runtime used for this review. Apply runtime.patch after the current diagnostic completes, integrate case-updates.json into the existing complete-real-time-lifetimes.4 assertion, refresh the evaluator manifest, then re-run setup and real lifetimes.

Changes:
- Sign-out and successful password reset accept any 2xx because their success status is not fixed by SYS 9.11–9.14 or 10.17–10.21. Reset confirmation additionally proves that the old password fails and the new password authenticates.
- Local login and successful linking still require the specified 8.7 projection, including actor_id, under 9.2(b) and 11.30.
- The default reset-link representation is a URL in Mailpit Text with a token query parameter. An evaluator-owned reset_link_adapter may declare source Text or HTML and a query_parameter identifier. The adapter parses data only; it never fetches the link or executes candidate commands. Unknown/ambiguous layouts raise ProbeError, not a product FAIL. Such a gap requires a reviewed adapter before certification.
- The idle-session probe now checks a successful request after the original expiry but before the renewed expiry. This rejects a fixed 30-minute expiry masquerading as a sliding expiry. Expiration is measured again from that new authenticated request.
- A before-expiry observation that starts or finishes outside its guaranteed valid window is a probe error. Scheduler delays are not misreported as product expiry defects.
- The attachment-token 17.9 observation gap remains explicit. No one-hour lifetime claim is added.

Run draft regressions:

    python3 -m unittest discover -s evaluation/review/long-horizon-followup -p 'test_*.py'

Six tests pass. The scheduler uses an injected clock only in unit tests; these tests are not product lifetime calibration. Before moving the test to evaluation/tools, change its draft-loader path to evaluation/runtime/long_horizon.py and use the normal runtime foundation import path.
