# C311-11 source clauses

Node increment: final City311 browser delivery across resident, staff and admin journeys.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 2.1.1-2.1.3 | DELTA at final composed outcome; detailed behavior owned by feature nodes | Constituent submits/tracks public requests; staff triages/assigns/collaborates/fulfils/reports/audits; product exchanges CivicWorks work orders and delivers fixture-backed communications. Completeness check only, not duplicate score. |
| 6.2.1-6.2.5, 6.3.1-6.3.2, 6.4.1-6.4.4, 8.4.2-8.4.3 | DELTA as full browser realization; API/domain rules inherited | Viewport ranges/behavior, equivalent supported clients, four WCAG journeys, responsive staff views and supported input methods. |
| 6.6.2(a)-(b) | DELTA for final browser-visible date/time presentation | User-visible instants use exact `MM/DD/YYYY h:mm a ET` form; the wall time is converted using the EST/EDT offset applicable to the instant. The source does not require spelling out `EST` or `EDT` in the displayed label. |
| 6.6.3(a)-(b) | INHERITED public API/event/export timestamp contract | Machine timestamps use ISO 8601 with explicit UTC offset; `Z` suffix is SHOULD. |
| 7.6-7.9, 8.1-8.4, 12.1-12.5 | UI DELTA; domain contract inherited from C311-02..10 | Complete submit/status/account/staff/report/admin journeys; visible states, exact labels, focus, contextual help, role-driven actions. |
| 14.1.1/Table 14.1.1-A, 14.2.2-14.2.4 | INHERITED/final composition | Every public operation exposes corresponding outcome; cross-role results and domain state/side effects are observable. |
| 6.3.3, 5.1-5.3 | SHOULD | New browser versions, general UX principles are recommendations and not hard MUST score. |
| Separate mobile application, arbitrary design/animation/route architecture | NO DIRECT SOURCE CLAUSE | Source explicitly requires responsive web, not native apps or a particular frontend stack. |

Final-ref: complete deduplicated union `Browser compatibility`, `Full final-reference union`, `Full final-reference union`.
