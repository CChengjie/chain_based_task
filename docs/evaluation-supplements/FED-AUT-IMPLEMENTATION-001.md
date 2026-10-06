# FED-AUT-IMPLEMENTATION-001 — real inherited automation runtime

Applies to 06 FED ref-answer; changes only the AUT implementation and two CMP
source-event enqueue points. Requires the separately prepared SYS City directory
user scope fields. No evaluator scoring rules are changed.

Implemented and tested:

- Workorder 4.5, 4.10, 4.13: durable CMP create/update/delete source-event outbox
  with committed value snapshots. Source HTTP transactions enqueue before saving;
  the worker reads after releasing the source lock.
- Workorder 5.20, 7.5, 7.13-7.16: selected definitions are persisted independently
  of later drafts. The current trigger.enabled remains the immediate live gate.
- Workorder 6.11-6.13, 6.17: self and mutual invocation cycles are rejected.
- Workorder 10: genuine candidate-owned execution records with conditions,
  attempted actions, status/count/acquisition, start/end/results and sanitized
  errors. Started action progress survives restart; interrupted actions fail
  with INTERRUPTED and are not resumed. Dry-run creates no execution.
- Workorder 11: one-shot and recurring schedule claims, missed occurrence
  coalescing, stable next-due cursor, concurrent claim exclusion.
- Workorder 8 and 12: HTTP_CALL uses actual OAuth client credentials, exact
  action/request_id/payload body, stable idempotency per action, cached tokens,
  one INVALID_TOKEN refresh, classified 503/connection retry. CREATE_RECORD,
  SET_FIELD, ASSIGN and SEND_MAIL perform actual inherited effects.
- Current account activation and department/district record scope are checked
  at the trigger and each record mutation. No inactive run-as effects.

Validation: full product Go suite; AUT race suite; HTTP OAuth/target request tests;
actual external-customer-mock binary on an isolated local port. The real mock test
obtained its actual opaque token, performed its real workflow action, and verified
that the candidate persisted its own execution history. This proves the workflow
interface, not signed OIDC or CivicWorks callback orchestration.

Apply: `python3 apply-aut-patch.py <customer-system>` and format changed Go files.
The script preserves main.go, sys_session.go, DATA code and cmpFieldErrors. It
refuses unexpected edits inside the minimal AUT context replacements.

Known remaining limitations (do not report these as implemented):

- The inherited CMP module model does not represent its full permission-rule
  language. Scope checking is based on current account and department/district
  fields; complete per-module rules still require a CMP permission implementation.
- Claim and creation of the first execution record currently span separate saves.
  A process crash in that narrow window can claim an occurrence without history.
  Claim and execution initialization must be made one durable operation.
- Token-endpoint connection failures are currently terminal; they need the same
  bounded retry budget/classification as the target connection path.
- The serial worker can wait on a slow action past one scheduler tick. Due work
  remains claimable later, but strict per-tick evaluation needs a separate claim
  loop and managed execution workers.
- Definition validation does not yet fully check module field references/types,
  action target permissions, creator-scoped administration/history visibility,
  or every list-filter/pagination contract.
- The patch has been applied to 06/ref-answer and product Go/race tests pass; full evaluation acceptance is still pending.
