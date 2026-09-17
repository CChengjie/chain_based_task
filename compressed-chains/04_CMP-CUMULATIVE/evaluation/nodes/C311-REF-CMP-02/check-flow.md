# C311-REF-CMP-02 check flow

## CMP02-BEH-01 — inherited baseline CRUD/preservation

- **Source/status:** 3.3.3-3.3.4 — INHERITED.
- **Actor/seed:** authorized staff in the seeded department/district; one record with history/attachment/owner.
- **Actions:** find/open, perform an allowed update, refresh/reopen, and compare its stable ID and associations.
- **Oracle:** baseline record remains findable and writable; attachments/history/ownership/membership remain associated.
- **Negative/control:** out-of-scope actor cannot use detail/API to bypass its record scope.
- **Evidence/final suite:** redacted before/after view; `FIN-04-BASELINE-CRUD`, `FIN-04-BASELINE-REGRESSION`.

## CMP02-BEH-02/03 — staff/public request create and stable number

- **Source/status:** 7.6.1-7.6.6, 9.2.2-9.2.4 — DELTA allocation.
- **Actors/seed:** anonymous visitor, authenticated constituent, staff agent, scoped API client; deterministic clock and Appendix 15.2 seed.
- **Actions:** create a valid request through portal, staff-assisted flow, and API in separate isolated cases; replay API body/key; test same key with changed body; run concurrent submissions; also test a failed submission between successful requests.
- **Oracle:** each successful operation creates exactly one request with stable internal ID, unique `SR-YYYY-NNNNN` public number, correct status/source channel and source-defined origin default; staff-assisted record contains actor audit; request numbers remain unique across failed/deleted/successful and concurrent submissions.
- **Negative/control:** equivalent replay returns original; conflicting replay yields `IDEMPOTENCY_CONFLICT`; invalid submission does not consume a duplicate/ambiguous number contrary to 9.2.2.
- **Cleanup/evidence:** fixture reset by run ID; retain public responses/screenshots, mail fixture only where relevant, and redacted record count/IDs.
- **Final suite:** `FIN-04-REQUEST-CREATE`, `FIN-04-REQUEST-NUMBERS`.

## CMP02-BEH-04 — relationships and append-only follow-up

- **Source/status:** 9.3.1-9.3.7 — DELTA allocation.
- **Actions:** attach one primary requester and allowed secondary relationships; try duplicate/second primary; add a constituent note; create/snooze/complete/cancel a reminder; inspect public history/audit/notifications.
- **Oracle:** cardinality and relationship vocabulary hold; portal visibility grants access only for the specified relationship types; note/follow-up is append-only and records actor/times; reminders use required statuses and one recipient/channel; notifications go to the source-defined recipients for the listed events. Exactly-once delivery applies to due reminder notifications under 10.4.3, not to every notification type.
- **Negative/control:** duplicate relationship combination, second primary, unauthorized relationship, or mutation of an existing note/history item is rejected without partial state.
- **Final suite:** `FIN-04-RELATIONSHIPS-FOLLOWUP`.

## CMP02-BEH-05 — status machine

- **Source/status:** 10.1.1-10.1.5 — DELTA allocation.
- **Actions:** follow one valid sequence; attempt an invalid transition; attempt as unauthorized actor and with stale version; inspect status, public history, and audit.
- **Oracle:** valid transition is atomic and creates required audit/public-history event; invalid transition leaves the record unchanged and returns `INVALID_STATUS_TRANSITION`; required labels are text, API values uppercase.
- **Negative/control:** failure may not leave status changed without its corresponding history/audit.
- **Final suite:** `FIN-04-REQUEST-LIFECYCLE`.

## CMP02-BEH-06 — optimistic concurrency

- **Source/status:** 10.7.1-10.7.2 — DELTA allocation.
- **Setup/actions:** open one request/version in two Playwright browser contexts; context A updates; context B submits a different valid change using its stale state.
- **Oracle:** stale update returns HTTP 409 `VERSION_CONFLICT` with current version and current values retained; browser shows a recoverable conflict without silently overwriting A.
- **Cleanup/evidence:** restore test record through supported operation; retain both context traces and sanitized current-version response.
- **Final suite:** `FIN-04-CONCURRENCY`.

## CMP02-BEH-07/08 — queue filters and feedback

- **Source/status:** 12.2.2-12.2.3, 8.2.1-8.2.4 — DELTA allocation.
- **Seed:** records deliberately differ by status, type, department, district, origin/channel, assignee, collaborator, category, created range, and duplicate group.
- **Actions:** apply each required queue filter singly and in supported combinations; open a result; attempt invalid edit; trigger an empty result; simulate one retryable external failure where the relevant fixture supports it.
- **Oracle:** queue results match selected source-defined fields; detail actions reflect actor role/scope; invalid input retains valid values and focuses summary/first invalid input; empty list states zero and retains filters; retry path yields one operation.
- **Negative/control:** cross-department/district record never appears for out-of-scope actor; error/retry cannot duplicate request/work order/email/action.
- **Final suite:** `FIN-04-STAFF-QUEUE`, `FIN-04-ERROR-RECOVERY`.
