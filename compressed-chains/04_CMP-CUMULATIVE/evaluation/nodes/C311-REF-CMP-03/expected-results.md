# C311-REF-CMP-03 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| CMP03-BEH-01 | Required public views and controls are reachable; valid submit has one progress/result; correct lookup shows allowed data; both mismatch cases share the required generic result and empty detail. | Required view/control is absent, duplicate request is created, lookup leaks whether one credential matched, or progress/result behavior is missing. |
| CMP03-BEH-02 | Required staff surfaces and all queue filters work; detail values/actions reflect role and record scope; successful changes update visible result. | Required surface/filter absent, out-of-scope data/action exposed, or UI remains stale after successful operation. |
| CMP03-BEH-03/04 | Each applicable data-region state exists; validation and retry preserve recoverability; status label is text and exact source label, API status uses uppercase vocabulary. | State absent, invalid entry silently lost, retry duplicates operation, empty state loses filters, or status is icon/color only. |
| CMP03-BEH-05 | Every supported band boundary remains usable without document overflow; wide data uses one permitted responsive presentation; language/device continuity and primary actions satisfy source behavior. | Horizontal document overflow, no permitted wide-data presentation, inaccessible primary action, lost route/state/form values, or saved state unavailable after another-device sign-in. |
| CMP03-BEH-06 | Each actually tested minimum browser/OS completes the same workflow with equivalent server-visible result. | A named client cannot complete the flow or yields different server state/side effects. |
| CMP03-BEH-07 | The tested journeys satisfy the enumerated keyboard/focus/label/error/announcement rules, supported by manual review. | Any specified interaction cannot be completed, focus behavior fails, form error is unassociated/unannounced, or applicable manual review identifies an AA blocker. |

## Negative cases and boundaries

- Playwright and axe provide evidence for specific observable checks, not a complete proof of WCAG 2.2 AA. Full claim requires a documented evaluation of all named journeys and relevant content/components.
- Browser emulation does not establish actual Edge/Chrome/Firefox/Safari and OS support. Track actual browser and OS coverage separately.
- Source does not require Compose page editor, chart editor, icon system, layout data model, or a specific navigation framework. Those are `NO DIRECT SOURCE CLAUSE`.
- Do not score pixel equality across browsers or infer exact labels not fixed by the specification.

## Permitted variation

Layout composition, CSS framework, chart implementation, and navigation internals may vary if every required user-visible interaction, responsive constraint, status, access rule, and accessibility outcome is met.

## Final suite IDs

`FIN-04-PUBLIC-BROWSER`, `FIN-04-LOOKUP-PRIVACY`, `FIN-04-STAFF-BROWSER`, `FIN-04-AUTHZ-BROWSER`, `FIN-04-RESPONSIVE`, `FIN-04-REFRESH-CONTINUITY`, `FIN-04-BROWSER-MATRIX`, `FIN-04-ACCESSIBILITY`.
