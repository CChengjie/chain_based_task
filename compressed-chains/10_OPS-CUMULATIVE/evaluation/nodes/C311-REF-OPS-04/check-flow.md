# OPS-04 Check Flow

1. Reset each deterministic external fixture to a named state; use a unique run ID, fixed benchmark clock, and synthetic accounts/data.
2. Initiate each operation through the real product UI/API using the appropriate role; record request ID and pre-state.
3. Apply one fault at a time: outage, retryable response, terminal response, invalid signature, duplicate event, stale version, invalid identity claim, or token failure as defined by the applicable source/companion contract.
4. Observe immediate user state and fixture state; invoke only the user-visible retry/resume action when available.
5. Verify final CRM status/history/audit, mail or CivicWorks record count, and whether the user’s input remains available.
6. Repeat duplicate/replay cases and assert no additional side effect.
7. Capture redacted UI/API, fixture, and domain-state evidence; reset only the isolated fixtures.

