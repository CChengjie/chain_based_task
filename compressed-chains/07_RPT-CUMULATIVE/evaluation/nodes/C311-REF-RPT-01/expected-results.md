# RPT-01 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| RPT01-REPORT-01 | Report fields/filters/group/sort/save/share/CSV meet cited provisions; only in-scope records appear. | Missing required report/field, scope leak, incorrect CSV encoding/delimiters/line endings, or saved definition visible outside allowed scope. |
| RPT01-EXPORT-01 | Contact export excludes unverified/opt-out rows; API responses meet 11.7 pagination, ordering, fields, errors and rate limits. | Any forbidden row, unstable page ordering, incorrect status/error contract, or absent limit behavior. |

Do not infer visual chart types, report storage schema, renderer, exact labels beyond source-fixed vocabulary, or unsourced error messages. `9.8.5` requires UTF-8, header row, comma separator, RFC 4180 quoting, CRLF and ISO 8601 values. Include once in final suite: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Authentication and role scope`.
