# C311-REF-CMP-03 Playwright plan

## UI Playwright

This node has genuine browser-visible source behavior. Use Playwright with real browser input and accessible role/name locators. Required journeys include public submit/status lookup and staff queue/detail. Do not replace the browser with API-only tests for navigation, labels, focus, validation association, responsive layout, or announcement behavior.

Configure projects for the source's Edge 128+, Chrome 128+, Firefox 128+, macOS Safari 17+, iOS/iPadOS Safari 17+, and Android Chrome 128+ client matrix where actual supported runners/devices are available. A Playwright WebKit/mobile emulation run is useful but is not evidence that the named OS/browser minimum is met. Retain the exact real browser/OS versions used.

## Scenarios

- `CMP03-BEH-01`: traverse required public views/navigation; submit valid request and perform matching/mismatching status lookup.
- `CMP03-BEH-02`: use staff navigation, queue filters, request detail, and role-derived available actions.
- `CMP03-BEH-03/04`: trigger loading, validation, empty, denied, retryable, terminal, and success states where the corresponding source condition exists; check exact status text and one in-progress action.
- `CMP03-BEH-05`: repeat critical flows at 360, 768, 1024, and 1920 CSS px and verify layout/viewport/primary actions; check saved state after sign-in from another supported device/browser context.
- `CMP03-BEH-06`: run the same server-visible workflow in each declared minimum client; compare resulting public request ID/status/fixture effects.
- `CMP03-BEH-07`: keyboard-only journey, visible focus, associated labels/errors, summary focus, modal focus trap/return, route focus, and status/error announcements; also operate primary controls by pointer and touch. Exercise keyboard cases for menus, dialogs, tabs, autocomplete, date/file selection, map coordinates, table/card alternatives, and bulk controls when those surfaces are present. Pair Playwright checks with an accessibility tree/axe scan and manual assistive-technology review.

## Limits

Do not claim full WCAG conformance solely from axe/Playwright. Do not assert a particular CSS framework, route implementation, chart library, color/icon scheme, or builder UI. Exact UI text is scoreable only for identifiers/status/action wording fixed in the source.
