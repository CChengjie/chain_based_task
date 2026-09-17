# RPT-03 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| RPT03-REPORT-01 | Required report behavior and CSV hold; audit read/export obeys role scope and audit cannot be edited. | Report/CSV incorrect, scope leak, or audit edit succeeds. |
| RPT03-PRIV-01 | Where a supported account operation exists, deletion yields 9.7.5 outcome. | Identifying profile remains or retained legal references are destroyed. |

The source does not require a standalone Reporter app, privacy application, DSAR workflow, or specific account deletion route. Missing deletion operation is a source-to-surface gap, not permission to make up UI. Final-ref: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`.
