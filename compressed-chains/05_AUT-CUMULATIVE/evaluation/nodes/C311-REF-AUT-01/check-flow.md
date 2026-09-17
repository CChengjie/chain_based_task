# AUT-01 check flow

## AUT01-WF-01 — event-triggered behavior
- **Source/status:** 7.3.1 DELTA if introduced here; 7.3.2 MAY; server authorization 4.3.3/6.5.1 INHERITED.
- **Actor/seed:** workflow designer; one disposable request in a valid state; fixed benchmark time and isolated fixture.
- **Precondition/action:** use the named workflow surface to create and explicitly activate a trigger; perform the public request creation/status action once, then perform a non-matching action as control.
- **Oracle:** only matching event causes the configured externally visible operation. A denied role cannot cause the operation through a direct service/API attempt.
- **Side effects/atomicity:** compare one execution/one configured effect; do not infer a required execution schema unless exposed by 7.3.4. No duplicate is expected from a single event, but replay idempotency is not sourced by this node.
- **Cleanup:** deactivate/delete disposable workflow through supported surface; reset only run fixture.
- **Final ref:** `Customer-system integrations`, `Authentication and role scope` when applicable.

## AUT01-PREREQ-01 — platform event/script mechanism
- **Status:** PREREQUISITE / NO DIRECT SOURCE CLAUSE. No customer score; record build/runtime availability only. Do not assert internal function names, event catalog contents, or script route behavior.
