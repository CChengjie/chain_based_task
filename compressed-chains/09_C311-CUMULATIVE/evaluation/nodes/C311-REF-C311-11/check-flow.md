# C311-11 check flow

## C31111-FINAL-UI-01 — end-to-end public journey
- **Source/status:** 6.2-6.4, 6.7, 7.6-7.9, 8.1-8.4, 12.1/12.3/12.5 DELTA browser realization; underlying clauses INHERITED.
- **Actor/seed:** anonymous visitor plus an authenticated constituent only when runtime fixtures explicitly supply a usable credential-to-constituent mapping. Appendix 15.2.2 guarantees two constituent records, not constituent login credentials; without that mapping, authenticated constituent/profile/draft subscenarios are `BLOCKED: SOURCE/fixture gap`, not pass or fail. Use deterministic clock and map/mail fixtures; request sequence starts from the seeded next number.
- **Actions:** execute submit, draft, lookup-match/mismatch, profile/language, validation and recovery journey across supported viewport/client matrix.
- **Oracle:** correct fields/status/number/confirmation/email; privacy-safe mismatch; language/valid input/session continuity; responsive layout, WCAG semantics/focus and equivalent server outcome.
- **Side effects/cleanup:** one request per successful submit, none per invalid submit; clear test data via supported means/reset fixture.
- **Final ref:** `Full final-reference union`, `Browser compatibility`, `Full final-reference union`.

## C31111-FINAL-UI-02 — end-to-end staff/admin journey
- **Source/status:** 4.1-4.3, 7.1-7.5, 7.8-7.13, 9-12 DELTA browser realization; earlier API/domain checks inherited.
- **Actor/seed:** service agent, manager and platform admin across scopes; seeded states/accounts; fixtures.
- **Actions/oracle:** staff process valid request, reject out-of-scope/invalid transition, verify audit/notification; admin publishes and rolls back config; run report/export and help.
- **Atomicity:** only successful action changes domain state; bulk/fixture actions exact-once; all required side effects match their source clauses.
- **Cleanup:** revert brand/content; reset disposable requests/fixtures. Final ref `Full final-reference union`, `Full final-reference union`.

## C31111-TIME-01 — display-time presentation
- **Source/status:** 6.6.2(a)-(b) DELTA final-browser realization; 6.6.3(a) inherited API contract, 6.6.3(b) SHOULD.
- **Setup/actions:** use deterministic timestamps in standard time, daylight time, and around a clock-change boundary. Inspect the same instant in request detail, reminder/history, and supported API/export views.
- **Oracle:** user-visible values match `MM/DD/YYYY h:mm a ET`; verify the wall time reflects the EST/EDT offset applicable to the instant, without requiring the UI to spell out `EST` or `EDT`. Machine-readable timestamps use ISO 8601 with explicit UTC offset. Do not require the optional `Z` suffix.
- **Cleanup:** read-only fixture records; reset only isolated clock/seed after capture. Final ref `Runtime and preservation`, `Staff request lifecycle`, `Reports, exports, audit and privacy`.

## C31111-FINAL-API-RT-01 — non-browser final suite
Run documented API contracts (11.2, 11.4-11.7), clean/migrated startup, health, restart/seed, scope negatives, callback only when CivicWorks companion exists. Keep runtime/fixture checks outside Playwright UI assertion. Final ref `Runtime and preservation`, `Resident request lifecycle`, `Customer-system integrations`, `Full final-reference union`.
