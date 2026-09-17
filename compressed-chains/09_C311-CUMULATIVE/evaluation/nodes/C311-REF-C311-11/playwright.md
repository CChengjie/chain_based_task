# C311-11 Playwright plan

**C31111-FINAL-UI-01 (resident):** At mobile/tablet/desktop widths, register/sign in, select language, submit request with map/attachment, inspect request number/email, save a draft when authenticated, and look up status with match and both credential mismatches. Include validation and recoverable fixture failures with retained inputs.

**C31111-TIME-01:** In request, reminder, and history surfaces, inspect fixed instants in standard time, daylight time, and around a clock-change boundary; assert §6.6.2 formatting and wall-time conversion for the applicable EST/EDT offset. Do not require the UI to spell out EST/EDT. Check machine timestamps separately through documented API/export operations per §6.6.3.

**C31111-FINAL-UI-02 (staff/admin):** As agent/manager/admin, queue-filter and process request, reassign/collaborate, notes/reminders, bulk action, report/export, contextual help, brand/content preview-publish-rollback and identity/integration configuration. Repeat relevant journeys keyboard-only. For every success assert domain state plus audit/mail/map/CivicWorks fixture side effects; for errors assert no partial state.

Run across every minimum client in 6.3.1; record unavailable clients as unverified. APIRequestContext and runtime fixture checks remain separate companion checks; Playwright does not replace them. Final suite is union of source-backed earlier node scenarios, deduplicated by behavior ID.
