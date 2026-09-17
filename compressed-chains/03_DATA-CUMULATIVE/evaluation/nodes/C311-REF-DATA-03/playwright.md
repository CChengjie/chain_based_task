# C311-REF-DATA-03 Playwright plan

## UI Playwright

Use the staff request-detail surface to initiate the source-required assignment to CivicWorks and observe the resulting public staff state. The SRS defines the request detail as reflecting external work-order state (12.2.3), but does not fix the button label or route. Bind selectors to accessible names in the supplied candidate and freeze them as implementation-facing locators, not customer requirements.

## Playwright APIRequestContext

Inbound callbacks are not a browser interaction. Once the missing 11.1.1 companion contract is supplied, use `APIRequestContext` to send the contract-defined callback to its contract-defined route with valid, invalid, duplicate, and older-version events. Until then do not invent path, headers, payload, or signature construction; mark callback tests blocked by `DATA03-GAP-01`.

## Scenarios

- `DATA03-BEH-01/02`: Playwright performs the assignment action; fixture state and request detail jointly show successful or failed assignment outcomes.
- `DATA03-BEH-03/04`: contract-defined API callback replays prove one transition for duplicate event and no state change for invalid signature.
- `DATA03-BEH-05`: simulate uncertain create response using a fixture fault mode only if the supplied companion contract defines it; retry/reconcile and observe at most one work order.
- `DATA03-BEH-06`: inspect the work-order fixture payload and configured dependency behavior without reading implementation source or secrets.

## Limits

No generic event bus or sink tests are customer requirement checks. Do not assert broker messages, queue names, retry counts, callback URL, or error envelope without explicit source support. Keep integration credentials out of traces and screenshots.
