# OPS-02 Playwright Specification

## Applicability

The source requires persistence/restart behavior, not a backup-management UI. Mark backup/restore controls `N/A` unless the product exposes one under a separately sourced requirement. Use Playwright `APIRequestContext` to create/read supported domain state; the runtime harness performs app-only restart while retaining declared volumes.

## Scenarios

- **OPS02-PW-01 Persisted request/draft:** create a request and authenticated server-saved draft via specified public flows; record stable IDs, status, and visible history.
- **OPS02-PW-02 Restart preservation:** restart only the app container; reopen the public portal/staff app and read the same state through authorized product operations.
- **OPS02-PW-03 Attachment persistence:** when attachment capability is present at this snapshot, upload an allowed file; after app-only restart verify its file metadata through a supported product surface and download through the authorized UI/API to compare bytes at the test harness boundary. If not yet introduced, defer to its owning node and require it in final acceptance.
- **OPS02-PW-04 Account/workflow/audit persistence:** retain the runtime-provided account, a saved workflow definition, and an audit entry across app-only restart; verify them through supported authenticated product surfaces and confirm their stable identities/relationships.
- **OPS02-PW-05 Integration recovery persistence:** establish a source-defined pending/recoverable integration state, restart only the app, then verify the recovery state remains observable and resumption does not duplicate the external side effect. Do not invent a recovery state absent from the applicable integration contract.
- **OPS02-PW-06 Scope preservation:** after restart, repeat one authorized and one out-of-scope read; the permission outcomes must remain unchanged.
