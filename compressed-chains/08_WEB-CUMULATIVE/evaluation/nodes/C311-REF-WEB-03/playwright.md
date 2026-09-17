# WEB-03 Playwright plan

**WEB03-UI-01:** Anonymous resident submits a valid request through named public form; assert exactly one `SUBMITTED` request number and confirmation. Repeat status lookup with matching credentials and then mismatch each credential; mismatch outcomes must be identical generic not-found/empty detail. Add invalid attachment and map failure controls, preserving valid form values.

**WEB03-UI-02:** Authorized staff opens queue/detail, triages/assigns, adds collaborator/note/reminder, transitions through valid states, and attempts an invalid transition. Assert visible available actions by role and resulting status/history/audit/notifications. Use APIRequestContext only for source-defined public request API; no Compose internal record route is an oracle. Runtime fixture side effects are listed in check-flow.
