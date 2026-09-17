# C311-05 Playwright plan

**C31105-STAFF-01:** As seeded service agent, filter queue by every source-named dimension and open an in-scope request. Triage and transition only along a legal edge; use supervisor/manager to reassign and manage collaborators. Assert exact status, assigned staff, preserved collaborators/state, notifications, audit and public history after each successful operation.

**C31105-STAFF-02:** Add a constituent note and create/snooze/complete/cancel reminder; verify append-only note content/author/time and reminder state/history/notification. Select duplicate-group requests and bulk-update/close; confirmation shows count/change, result is all-or-none. Negative cases: invalid transition, out-of-scope request, mixed department/group, non-RESOLVED bulk close, stale version. Use APIRequestContext only for documented API contracts; no internal queue routes.

**C31105-STATE-01:** From independent seeded/request states, exercise every allowed edge from §10.1.2: DRAFT -> SUBMITTED, SUBMITTED -> TRIAGED, TRIAGED -> ASSIGNED, ASSIGNED -> IN_PROGRESS, IN_PROGRESS -> RESOLVED, RESOLVED -> CLOSED, RESOLVED -> REOPENED, CLOSED -> REOPENED, and REOPENED -> ASSIGNED or IN_PROGRESS. Use the corresponding authorized actor and valid required fields. Then try a prohibited edge and a stale/unauthorized transition as separate controls.
