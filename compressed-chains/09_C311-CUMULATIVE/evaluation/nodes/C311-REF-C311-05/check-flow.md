# C311-05 check flow

## C31105-STAFF-01 — scoped request operations
- **Source/status:** 4.1/Table, 4.2, 4.3, 7.8.2-7.8.4, 7.9.1, 10.1-10.2.6, 12.2.1-12.2.3 DELTA.
- **Actor/seed:** service agent, supervisor, manager and platform admin with different dept/district memberships; requests across scopes/statuses; mail fixture.
- **Actions:** exercise each 12.2.2 queue filter; agent performs permitted triage/valid state transitions; attempt invalid edge; manager reassigns to authorized staff.
- **Oracle:** boundary row omitted from lists/search and direct access denied; allowed actions update state; invalid transition leaves record unchanged with `INVALID_STATUS_TRANSITION`; reassignment keeps status/collaborators and audit records actors/reason/time; notifications reach specified recipients.
- **Atomicity/cleanup:** each transition/audit unit consistent; clean isolated request and mail captures.
- **Final ref:** `Staff request lifecycle`, `Authentication and role scope`, `Customer-system integrations` if external order changes.

## C31105-STAFF-02 — notes, reminders, duplicates/bulk
- **Source/status:** 7.8.3-7.8.4, 7.9.5, 9.3.5-9.3.7, 10.3-10.4, 12.2.3 DELTA.
- **Actor/seed:** authorized staff, visible request, deterministic clock, duplicate candidates; mail/in-app fixture.
- **Actions/oracle:** append note, reminder transitions, select eligible duplicate group, confirm bulk operation; force one stale/invalid selection.
- **Oracle:** note immutable with author/local time; reminder lifecycle as 10.4; bulk confirmation count/change and transaction all-or-none; failed member identified and none of selected requests change.
- **Negative:** outsider cannot see/mutate restricted item; cleanup isolated records/fixture. Final ref `Staff request lifecycle`, `Staff request lifecycle`.

## C31105-STATE-01 — complete permitted transition set
- **Source/status:** 10.1.1-10.1.5 and Table 10.1.1-A DELTA.
- **Setup:** create isolated records in each required starting state using supported operations; provide valid transition fields, actor roles, deterministic clock, and matching department/district. A requested `REOPENED` transition uses a portal-visible linked constituent request and an authorized supervisor/manager approval.
- **Actions:** exercise every allowed edge listed in §10.1.2 independently, including both `REOPENED` destinations; after each, read status, public history and audit through supported surfaces. Attempt a prohibited edge and a stale or unauthorized transition in separate cases.
- **Oracle:** each allowed edge reaches only its specified target, validates actor/required fields/current version first, commits atomically, creates one audit event and the required constituent-visible history event with resulting public status, transition date-time, and responsible department. Reopening does not resume staff work before supervisor/manager approval. Each invalid edge leaves the record unchanged and returns `INVALID_STATUS_TRANSITION` as specified.
- **Cleanup:** reset only isolated records/actors. Final ref `Staff request lifecycle`, `Authentication and role scope`, `Reports, exports, audit and privacy`.
