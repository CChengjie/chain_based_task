<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-01/expected-results.md -->
# RPT-01 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| RPT01-REPORT-01 | Report fields/filters/group/sort/save/share/CSV meet cited provisions; only in-scope records appear. | Missing required report/field, scope leak, incorrect CSV encoding/delimiters/line endings, or saved definition visible outside allowed scope. |
| RPT01-EXPORT-01 | Contact export excludes unverified/opt-out rows; API responses meet 11.7 pagination, ordering, fields, errors and rate limits. | Any forbidden row, unstable page ordering, incorrect status/error contract, or absent limit behavior. |

Do not infer visual chart types, report storage schema, renderer, exact labels beyond source-fixed vocabulary, or unsourced error messages. `9.8.5` requires UTF-8, header row, comma separator, RFC 4180 quoting, CRLF and ISO 8601 values. Include once in final suite: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-02/expected-results.md -->
# RPT-02 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| RPT02-PRIV-01 | Login credentials/profile values anonymized; request, audit and legally retained references remain non-identifying; audit cannot be edited by manager/admin. | Profile remains identifying, request/audit is physically lost, legal reference is broken, or audit mutates. |
| RPT02-RET-01 | Closed records retain seven-year retention metadata and stay present for benchmark observation. | Retention metadata absent or record removed during required interval. |

The source does **not** define a privacy-request submission workflow, downloadable subject-access package, or legal-hold management UI/API. Those are `NO DIRECT SOURCE CLAUSE`, not requirements. Deletion operation availability/details are a `SOURCE GAP` if the supported account surface lacks an observable route. Final suite membership: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-RPT-03/expected-results.md -->
# RPT-03 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| RPT03-REPORT-01 | Required report behavior and CSV hold; audit read/export obeys role scope and audit cannot be edited. | Report/CSV incorrect, scope leak, or audit edit succeeds. |
| RPT03-PRIV-01 | Where a supported account operation exists, deletion yields 9.7.5 outcome. | Identifying profile remains or retained legal references are destroyed. |

The source does not require a standalone Reporter app, privacy application, DSAR workflow, or specific account deletion route. Missing deletion operation is a source-to-surface gap, not permission to make up UI. Final-ref: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.

## Browser evidence

| Check | Expected output |
|---|---|
| RPT-UI-B-01 | B `/reports` states reports are unavailable at this chain stage. |
| RPT-UI-R-01 | ref-answer `/reports` renders `Report catalogue` and `No records match the current scope`. |
| RPT-UI-R-02 | `Export CSV` emits a download named `service-requests.csv`. |

These checks prove a runnable UI surface only; row correctness, scope, CSV encoding and retention remain covered by the data/API scenarios.
