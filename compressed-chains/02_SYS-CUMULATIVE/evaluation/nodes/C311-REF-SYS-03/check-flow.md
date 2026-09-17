# C311-REF-SYS-03 Check Flow

## Deterministic setup

1. Pin reference commit, browser/runtime matrix, public seed revision, locale catalog, and isolated app origin. Reset product data to public seed (`3.4.1`, Appendix `15.2`); record public branding/content baseline through the actual app.
2. Seed only fixture-approved synthetic platform-admin, department-manager, constituent, published brand/content version, prior version, and translation catalog. Freeze `BENCHMARK_NOW`; make each write use a unique run marker.
3. Capture the relevant public English/Spanish/Vietnamese views and pre-run version tokens using public views/operations; no direct SQL as primary oracle.

## Ordered checks

1. Execute `SYS03-PW-UI-01`: allowed admin edit/preview/publish/rollback and denied non-admin publish. Compare public portal before preview, after publish, and after rollback.
2. Execute `SYS03-PW-UI-02` on source-defined content objects. Verify draft remains private, selected publish visible, rollback restores prior visible content.
3. Execute `SYS03-PW-UI-03`: English default; Spanish and Vietnamese selector before/after login; browser-session/account choice; missing-key English fallback.
4. Execute `SYS03-PW-UI-04`: preserve route, valid values, and saved state while changing language.
5. Execute API concurrency pair `SYS03-PW-API-02`: first write with version V succeeds; stale write with V receives 409/`VERSION_CONFLICT`; re-read verifies current value/version unchanged by stale attempt.
6. Direct-call non-admin publish (`SYS03-PW-API-01`) even if button is hidden; assert server-side denial.
7. At final assembly, refresh and restart only app container with DB/volumes retained, then verify published state and language/account preference persistence where source requires it (`3.4.2`, `6.7.2`).
8. Restore public seed and original brand/content fixture through supported UI/API; remove only this run's drafts/versions where removal is allowed. Never delete baseline versions or audit evidence.

## Evidence and final suite

Retain candidate SHA, fixture/catalog revision, actor roles, anonymized operation summaries, screenshots of preview/published/rollback and locale journeys, public before/after view hashes/content excerpts excluding secrets, API statuses/error codes, version tokens (non-secret), restart result, and cleanup result. Final IDs: `FS-ADMIN-ROLE-GATES`, `FS-BRANDING-CONTENT`, `FS-PORTAL-LOCALIZATION`, `FS-BRAND-CONTENT-CONCURRENCY`, `FS-BRAND-CONTENT-PERSISTENCE`, `FS-BASELINE-CONTINUITY`.
