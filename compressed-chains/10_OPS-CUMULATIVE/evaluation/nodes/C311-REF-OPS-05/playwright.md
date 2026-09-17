# OPS-05 Playwright Specification

## Matrix

Run the same source-defined journeys and compare server-visible outcomes on the minimum supported clients in §6.3.1. Playwright Chromium/Firefox/WebKit are useful runs but do not alone prove Edge, Chrome-branded, desktop Safari, iOS Safari, or Android Chrome requirements.

## Journey set

- Sign in and sign out.
- Public request submission with validation failure followed by successful submission.
- Anonymous status lookup with matching and mismatching credentials.
- Staff request update, including allowed and out-of-scope attempts.
- Keyboard-only path through form errors, modal/help, and primary actions; assert visible focus, labels, error association, and announcements.
- At each required viewport class, assert document width does not exceed viewport and primary navigation/actions remain operable.
- At minimum, cover the supported viewport-class endpoints and responsive breakpoints (360/767, 768/1023, 1024/1920 CSS px) on each required client; record exact widths and do not claim the entire continuous range was exhaustively tested.
- Reuse or rerun the C311-11/CMP-03-owned cross-device state-continuity scenario on distinct device/client runs (not only two viewports in one browser session); retain it as inherited regression evidence, not a new OPS-05 behavior point.

Record actual browser/version, OS/device class, viewport, locale, role/seed, and result. Do not claim a client that was not executed.
