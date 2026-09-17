# C311-REF-CMP-03 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The plan groups pages, layouts, navigation, charts, icons, and application linkage. The City311 specification requires particular public/staff surfaces, responsive behavior, visible states, keyboard/focus behavior, and accessibility outcomes. It does not require a Compose page/layout builder, chart library, icon catalogue, or application-linkage data model.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 8.1.1-8.1.3 (PDF p. 20) | DELTA (node allocation author-derived) | Public navigation reaches submit/status/help/language/sign-in; staff navigation exposes role-appropriate sections; request detail presents required information according to permission. | CMP03-BEH-01, CMP03-BEH-02 |
| 12.1.1-12.1.3 (PDF p. 38) | DELTA (node allocation author-derived) | Public portal has all listed views; submission form exposes named controls; anonymous lookup asks request number/email and returns the same generic not-found with empty details for either mismatch. | CMP03-BEH-01, CMP03-BEH-03 |
| 12.2.1-12.2.3 (PDF p. 38) | DELTA (node allocation author-derived) | Staff app exposes required views; queue filters by listed dimensions; request detail actions and post-success state follow role/scope. | CMP03-BEH-02 |
| 12.3.1-12.3.3 (PDF pp. 38-39) | DELTA (node allocation author-derived) | Data regions expose applicable loading/empty/populated/denied/not-found/validation/retryable/terminal states; submit has one progress state and resulting confirmation; status labels are exact text and API values uppercase. | CMP03-BEH-03, CMP03-BEH-04 |
| 8.3.1-8.3.3 (PDF p. 21) | DELTA (node allocation author-derived) | Status is text as well as color/icon; successful submission displays and emails request number; constituent-visible history shows complete public action/time/department payload. | CMP03-BEH-03, CMP03-BEH-04 |
| 6.2.1-6.2.5, Table 6.2.1-A (PDF p. 10) | DELTA (node allocation author-derived) | Supported mobile/tablet/desktop viewport bands preserve layout, operable controls, and responsive web behavior; signed-in account/saved state is available across supported devices. | CMP03-BEH-05 |
| 6.3.1-6.3.3, Table 6.3.1-A (PDF p. 11) | DELTA (node allocation author-derived) | Listed minimum browser/client families complete the same workflows with equivalent server-visible outcomes; newer same-family versions SHOULD remain compatible. | CMP03-BEH-06 |
| 6.4.1-6.4.4 (PDF p. 12) | DELTA (node allocation author-derived) | Login, submit, lookup, and staff-update journeys meet WCAG 2.2 AA; keyboard order/focus, programmatic labels/errors, summaries, and assistive announcements are required. | CMP03-BEH-07 |
| 8.2.1-8.2.4, 8.4.1-8.4.3 (PDF pp. 20-21) | DELTA (node allocation author-derived) | Operations show progress/result; validation and retry preserve recoverability; empty states preserve filters; language change preserves work; mobile datasets and primary actions remain operable. | CMP03-BEH-03, CMP03-BEH-05, CMP03-BEH-07 |
| 12.5.1-12.5.3 (PDF p. 39) | DELTA (node allocation author-derived) | Named interactive controls are keyboard-operable; modal focus opens/returns/is contained; route changes move focus to main heading/landmark. | CMP03-BEH-07 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic Compose page/layout editor, chart creation, icon catalog, and application-linkage implementation are not specified. | CMP03-AD-01 |

## Attribution and coverage limitation

The UI outcomes are source-backed; assigning them to CMP-03 is author-derived staging. Playwright can verify selected interactions and accessibility rules, but automated browser assertions alone do not establish full WCAG 2.2 AA conformance. The final release needs an additional documented accessibility evaluation for all applicable journeys and supported clients.

## Final-suite membership

CMP03-BEH-01..07 join `FIN-04-BROWSER-MATRIX`. CMP03-AD-01 is excluded from source requirement coverage.
