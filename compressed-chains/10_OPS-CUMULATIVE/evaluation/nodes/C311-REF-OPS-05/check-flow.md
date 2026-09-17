# OPS-05 Check Flow

1. Pin candidate ref commit, runtime image versions, browser versions, locale, viewport, fixtures, seed, and benchmark time.
2. Start a clean runtime and reset fixtures for each browser/client run.
3. Execute the same four §6.4.1 journeys with equivalent actors/data on each required client; collect server-visible outcome IDs/statuses.
4. Execute keyboard/focus and viewport assertions. Run automated accessibility checks, then conduct documented manual keyboard/screen-reader review for criteria automation cannot establish.
5. For each minimum supported client, test the 6.2.1 class endpoints and relevant responsive breakpoints (360/767, 768/1023, 1024/1920 CSS px), with at least one representative width per class; record tested widths rather than claiming untested widths. Verify no overflow and primary controls remain operable during the named journeys.
6. Reuse the §6.2.4 cross-device state-continuity result from its owning C311-11/CMP-03 contract when revision/seed match; otherwise rerun that owner scenario and record it here as inherited regression evidence, not a second OPS-05 score.
7. Compare outputs across clients; visual differences are acceptable only if required task behavior, server outcomes, and layout expectations hold. Run the migrated-database/app-restart regression subset only where it adds state coverage not already present in the assigned baseline/persistence scenario; attribute that result to its source contract, not as a second OPS-05 point.
8. Retain redacted Playwright traces/screenshots and a structured results manifest. Mark unrun browser families/versions and untested widths as not tested; browser-engine emulation does not establish a different named client family.
