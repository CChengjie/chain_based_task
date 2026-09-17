# C311-REF-DATA-03 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| DATA03-BEH-01 | Successful fixture acceptance creates no more than one external work order and advances the request to ASSIGNED only after creation succeeds. | Duplicate work order, premature ASSIGNED state, or failed fixture call treated as successful assignment. |
| DATA03-BEH-02 | Request detail displays the associated external work-order state required by 12.2.3 to an authorized actor. | The public staff detail contradicts the actual successful assignment/mapped state or exposes it to an unauthorized actor. |
| DATA03-BEH-03 | Once callback contract is available, replaying the same valid event produces only one corresponding CRM transition and side-effect set. | Duplicate state transition, duplicate audit/notification, or duplicate external mapping is observed. |
| DATA03-BEH-04 | State never regresses on an older version; invalid signature leaves the request unchanged. | Older event overwrites newer state or invalid-signature event mutates state/side effects. |
| DATA03-BEH-05 | After an uncertain create response, contract-permitted recovery yields at most one work order linked to the request. | Retry creates duplicates or no supported recovery is possible when the contract requires recovery. |
| DATA03-BEH-06 | Required CivicWorks settings come from runtime configuration; credentials remain server-side. Payload assertions follow only the 11.1.1 companion contract once available. | A secret is exposed outside server-side runtime or the eventual companion contract is violated. |

## Negative cases and boundaries

- DATA03-BEH-03..05 cannot be released as executable scored tests until the 11.1.1 companion contract is available. Absence is an explicit source gap, not permission to define a callback protocol locally.
- Exact webhook route, signature bytes/header, callback status/body, retry count/delay, and external lookup behavior are not inferable from 10.2.4-10.2.5 alone.
- The SRS requires idempotency/version monotonicity/signature rejection, not a message broker or generic event bus. Such internals receive no score.
- Screenshots and logs must redact tokens, secrets, constituent PII, and attachment data.

## Permitted variation

The system may use synchronous or asynchronous integration internally and any suitable event-delivery mechanism. It must preserve the specified externally visible request/work-order state and side effects.

## Final suite IDs

`FIN-04-CIVICWORKS-ASSIGN`, `FIN-04-CIVICWORKS-CALLBACK`, `FIN-04-CIVICWORKS-CONFIG`.
