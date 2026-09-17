# OPS-04 Playwright Specification

## Observation mode

Use Playwright UI for the initiating user journey and `APIRequestContext` for public callbacks or HTTP workflow contracts. A deterministic fixture/fault harness supplies outages, response codes, malformed signatures, stale versions, and recovery. Fixture-admin controls are setup, not product behavior.

## Scenarios

- **OPS04-PW-01 Map failure recovery:** use the C311-07-owned map fixture contract to configure its source-defined temporary outage, then initiate geocoding through the real product form. Assert user input/correction remains available and the source-defined recovery path can complete without losing the request. Map response/auth/normalization assertions are inherited from C311-07, not scored again here.
- **OPS04-PW-02 CivicWorks replay/invalid callback:** send a valid event, exact replay, stale version, and invalid signature; assert exactly one valid CRM transition and no state change for invalid events.
- **OPS04-PW-03 Mail failure recovery:** use the C311-07-owned mail fixture contract to create a specified recoverable delivery failure during a real user action; assert the user's entered work remains available for the documented recovery path and that the composed operation reaches one required final effect. Component delivery/capture/sanitization assertions are inherited from C311-07. Keep the documented 10.6.2/11.5.6 conflict blocked; do not choose an interpretation here.
- **OPS04-PW-04 Workflow target recovery:** use the C311-07-owned OAuth target contract to make an authorized user-triggered workflow target unavailable; verify the user/workflow's source-defined recovery state remains available and resumption does not create duplicate domain effects. Component status codes, credential rotation, and secret masking are inherited from C311-07.

Identity claim/session behavior is exercised under C311-04 and is inherited in the final suite; OPS-04 does not add a second identity-provider journey or score.
