<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-01/source-clauses.md -->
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

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-02/source-clauses.md -->
# RPT-02 source clauses

Node increment: privacy requests, export/deletion, legal hold and retained audit semantics.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 9.7.5 | DELTA | User-requested account deletion anonymizes login credentials and current profile values, while requests/audits/legal-retention references remain through non-identifying soft deletion. |
| 9.7.4(a)-(b) | DELTA only for retention outcome | Requests, audit and related history remain seven years after closure; benchmark run retains retention metadata/records. |
| 9.7.1-9.7.3 | INHERITED audit obligations | Enumerated events are immutable through app/API; role-scoped read/export; managers/admins cannot edit. |
| Generic privacy request/export portal, legal-hold workflow | NO DIRECT SOURCE CLAUSE | The spec does not prescribe a DSAR request process, export bundle, legal-hold UI, or hold transitions. |

Final-ref: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`; no score for unsourced privacy-application features.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-03/source-clauses.md -->
# RPT-03 source clauses

Node increment: reporter/privacy client applications and their server contracts.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 12.2.1, 7.12.1, 9.8.1-9.8.6 | DELTA for browser report catalogue/builder | Required report views, filters/grouping/sorting/saved ownership/export and stable CSV. |
| 7.10.1, 9.7.1-9.7.3 | DELTA for audit view | Authorized staff filter/export immutable audit; department and platform scopes; no edit. |
| 9.7.5 | DELTA only for source-required account deletion outcome | User-requested deletion anonymizes account/profile values while retained records remain non-identifying; no required privacy portal is named. |
| Generic reporter product or privacy-request application | NO DIRECT SOURCE CLAUSE | Spec names a report catalogue/builder and deletion outcome, not separate Corteza Reporter or privacy application architecture. |

Final-ref: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.

