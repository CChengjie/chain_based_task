# AUT-02 check flow

## AUT02-WF-01 — explicit activation/deactivation
- **Source/status:** 7.3.1, 7.3.3(a)-(b) DELTA; 7.3.2 MAY.
- **Actor/seed:** workflow designer; isolated request and harmless observable action; deterministic time.
- **Actions:** create/save inactive; trigger once; activate; trigger once; deactivate; trigger once.
- **Oracle:** first and last trigger do not affect records; active trigger performs exactly the configured action. Compare domain state and permitted public history, not engine internals.
- **Negative/side effects:** ordinary staff cannot activate if not authorized; no effect outside active interval. Do not invent idempotency guarantees beyond applicable clauses.
- **Cleanup:** disable/remove disposable workflow and reset fixture-created request.
- **Final ref:** `Customer-system integrations`.

## AUT02-WF-02 / AUT02-RT-01 — execution history and persistence
- **Source/status:** 7.3.4 DELTA; 7.3.3(c), 3.4.2/13.3.2 INHERITED as workflow surface becomes available.
- **Actor/seed:** authorized designer and one workflow with one success plus one controlled failure.
- **Actions/oracle:** inspect authorized execution history for version, trigger, evaluated outcome, attempted actions, outcome, time and error details; deactivate workflow and re-open history. Refresh and app-only restart with volumes retained; confirm definition/history remain available.
- **Negative:** unauthorized user cannot inspect restricted workflow history; deactivation must not erase prior executions.
- **Cleanup:** isolated run only. Final ref: `Customer-system integrations`, `Runtime and preservation`.
