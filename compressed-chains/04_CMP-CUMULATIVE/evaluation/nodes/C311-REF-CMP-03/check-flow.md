# C311-REF-CMP-03 check flow

## CMP03-BEH-01/03 — public navigation, submit, and lookup

- **Source/status:** 8.1.1, 12.1.1-12.1.3, 12.3.1-12.3.2 — DELTA allocation.
- **Actor/seed:** anonymous visitor, then authenticated constituent; fixed service type/location and unique request number/email fixture.
- **Setup:** run isolated seeded environment, clear browser storage, record viewport/browser. Use source-defined accessible view names where supplied; otherwise discover and freeze semantic locators without scoring exact wording.
- **Actions:** navigate to all required public views; open submit form and confirm source-listed controls; enter valid data and submit; wait for one in-progress state followed by confirmation; look up with matching values, then independently wrong request number and wrong email.
- **Oracle:** required views/controls reachable; successful request appears once, displays its assigned number, and the mail fixture captures that number at the submitted address; matching credentials reveal allowed status/history; either mismatch yields the same generic not-found and empty detail payload; progress/result and applicable empty/error states are visible. Constituent-visible history includes the public action, timestamp, and responsible department as its complete payload.
- **Negative/control:** double-click/retry during in-progress must not create two requests; compare normalized mismatch outcomes without requiring secret-dependent distinctions.
- **Cleanup/evidence:** delete/reset unique request; retain Playwright trace/screenshots with email and request PII redacted.
- **Final suite:** `FIN-04-PUBLIC-BROWSER`, `FIN-04-LOOKUP-PRIVACY`.

## CMP03-BEH-02 — staff navigation, queue, and detail

- **Source/status:** 8.1.2-8.1.3, 12.2.1-12.2.3 — DELTA allocation.
- **Actor/seed:** service agent and platform administrator in known department/district; records seeded across scopes and each queue filter value.
- **Actions:** sign in through the supplied staff authentication flow; navigate to Requests and other required role-appropriate areas; apply each 12.2.2 filter; open an in-scope detail and an out-of-scope route; perform one permitted update.
- **Oracle:** required surfaces are reachable according to role; queue filters match selected dimensions; detail shows listed values according to permission; available actions derive from role/scope; successful action updates visible state/history/audit.
- **Negative/control:** out-of-scope direct route displays access denied or not found per source; UI cannot expose an operation the API would allow incorrectly.
- **Cleanup/evidence:** restore request state through a supported action; retain redacted traces and actor/resource scope IDs.
- **Final suite:** `FIN-04-STAFF-BROWSER`, `FIN-04-AUTHZ-BROWSER`.

## CMP03-BEH-04/05 — status states, responsive layout, and continuity

- **Source/status:** 6.2.1-6.2.5, 8.2.1-8.2.4, 8.4.1-8.4.3, 12.3.3 — DELTA allocation.
- **Actions:** at viewport boundaries 360, 767, 768, 1023, 1024, and 1920 CSS px execute request submit, queue/detail, validation, empty list, and language change; refresh after a server-saved update; sign in to the same account in a second supported device context.
- **Oracle:** status is text with exact displayed labels; viewport does not exceed device width; wide staff data uses responsive cards, controlled horizontal scroll within its data area, or a compact column set; navigation/form/validation/primary actions remain visible and operable; language change preserves route/server-saved state/valid input; saved account/records are available on another supported device.
- **Negative/control:** invalid form input retains other valid values; retryable failure offers retry and one operation; empty list says zero and keeps active filters.
- **Final suite:** `FIN-04-RESPONSIVE`, `FIN-04-REFRESH-CONTINUITY`.

## CMP03-BEH-06 — minimum client equivalence

- **Source/status:** 6.3.1-6.3.2 — DELTA allocation.
- **Setup/actions:** run the same public and staff workflow with each actually available minimum supported browser/OS; use one logical fixture per run.
- **Oracle:** every client completes the same workflow with equivalent server-visible request state and fixture side effects; visual differences are permitted unless a clause constrains them.
- **Negative/control:** do not substitute user-agent spoofing or emulation for a claimed named-client pass.
- **Final suite:** `FIN-04-BROWSER-MATRIX`.

## CMP03-BEH-07 — keyboard/focus/accessibility behavior

- **Source/status:** 6.4.1-6.4.4, 12.5.1-12.5.3 — DELTA allocation.
- **Actions:** use keyboard only through login, submit, lookup, and staff update; open/close dialogs; trigger field errors, status updates, async failure, and route changes; inspect accessibility tree and announcements.
- **Oracle:** logical keyboard order/visible focus; associated labels/errors and form summary; focus contained and restored for modal; route focus at main heading/landmark; status/error announced without losing context.
- **Negative/control:** interactive control inaccessible without pointer, missing associated error, lost focus, or silent asynchronous state fails the corresponding clause.
- **Evidence:** Playwright keyboard trace plus accessibility tree/axe output and signed manual assistive-technology checklist. Automated output alone is not an AA conformance certificate.
- **Final suite:** `FIN-04-ACCESSIBILITY`.
