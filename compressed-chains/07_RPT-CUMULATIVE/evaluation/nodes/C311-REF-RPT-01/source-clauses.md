# RPT-01 source clauses

Node increment: report definitions, data sources, renderer, exports and sharing.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.12.1, 9.8.1-9.8.3, 9.8.6 | DELTA | Required report catalogue and fields; date/vocabulary filters, multi-column sort, one group, saved definitions, UTF-8 CSV; owner and role-scope sharing; builder entities/fields/column and sort limits. |
| 7.10.4, 9.8.4-9.8.5 | DELTA | Authorized manager exports only verified, non-opt-out contact addresses; CSV has exact header/comma/RFC4180/CRLF/UTF-8/ISO timestamp properties. |
| 7.12.3, 11.7.1-11.7.4 | DELTA | Authorized integration client paginates filtered scoped export API with stable ordering and prescribed errors/rate limit. |
| 4.2.3, 4.3.3, 6.5.1 | INHERITED | Export/report rows remain within role/department/district scope; unauthorized API receives required denial. |
| Renderer technology, report-definition storage schema | PREREQUISITE / NO DIRECT SOURCE CLAUSE | Only observable report content/behavior is scored. |

Final-ref: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Authentication and role scope`.
