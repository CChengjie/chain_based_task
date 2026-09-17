# FIN-04 Playwright Specification

This node runs the user-visible portion of the complete regression suite, not a new feature journey. Execute all final-ref Playwright scenarios referenced by `final-ref-suite.md` against the assembled product and the supported client/viewport matrix. The suite must include public submission/status lookup, staff request update, role/scope denials, admin preview/publish/rollback, profile/reset where applicable, notes/reminders, reports/exports, and keyboard/accessibility scenarios.

For each test, report stable scenario ID, source clause, actor/seed, viewport/client, UI assertions, server-visible outcome, fixture side effects, and artifact location. No source-code matching or static test-script string search is a Playwright pass.

